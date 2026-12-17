import * as THREE from 'three';

const loader = new THREE.TextureLoader();
export const pending = [];
const tex = (file, srgb, size) => {
  const t = loader.load('assets/real/' + file, ...(() => { let ok, no; pending.push(new Promise((a, b) => { ok = a; no = () => b(Error('Could not load ' + file)); })); return [() => ok(), undefined, no]; })());
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(1 / size, 1 / size);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
};
export const set = (n, size) => ({ map: tex(n + '_d.jpg', true, size), normalMap: tex(n + '_n.jpg', false, size), roughnessMap: tex(n + '_r.jpg', false, size) });

export const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.1)*.27+vn(p*4.1+3.7)*.15+vn(p*8.3+1.9)*.08;}`;

// Adds world position + raw metre UVs, then runs `frag` after the colour map and `rough` after the roughness map.
export const patch = (m, { uniforms = {}, frag = '', rough = '', normal = '', light = '', vert = '', head = '', vhead = '' }) => {
  m.onBeforeCompile = q => {
    Object.assign(q.uniforms, uniforms);
    q.vertexShader = q.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;varying vec2 vM;varying vec3 vWN;${vhead}`)
      .replace('#include <project_vertex>', `${vert}\n#include <project_vertex>
      {vec4 wp=vec4(transformed,1.);vec3 wn=objectNormal;
      #ifdef USE_INSTANCING
      wp=instanceMatrix*wp;wn=mat3(instanceMatrix)*wn;
      #endif
      vWP=(modelMatrix*wp).xyz;vWN=mat3(modelMatrix)*wn;}
      #ifdef USE_UV
      vM=uv;
      #endif`);
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;varying vec2 vM;varying vec3 vWN;${NOISE}\n${head}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${frag}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${rough}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${normal}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${light}`);
  };
  m.customProgramCacheKey = () => frag + rough + normal + light + vert + head;
  m.defines = { ...(m.defines || {}), USE_UV: '' };
  return m;
};

export const makeMaterials = () => {
  const M = {}, std = o => new THREE.MeshStandardMaterial(o);
  const road2 = tex('road2_d.jpg', true, 1), stain = tex('stain_d.jpg', true, 1);

  // Road: two scans mixed so the tiling never shows, oil down the lanes, polished wheel tracks, repairs, damp, worn paint
  M.road = patch(std({ ...set('road', 3.4), normalScale: new THREE.Vector2(.8, .8) }), {
    uniforms: { tR2: { value: road2 } }, head: 'uniform sampler2D tR2;float gWet,gPaint;',
    frag: `{vec2 m=vM;float big=fbm(m*.09),mid=fbm(m*.45+3.);
      vec3 a=diffuseColor.rgb,b=texture2D(tR2,m/5.3).rgb,c2=texture2D(tR2,m.yx/2.1).rgb;
      vec3 c=mix(a*1.05,b*.62,smoothstep(.35,.65,big));c=mix(c,c*(c2/.45),.35);
      c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.35)*vec3(1.02,1.,.97);
      float w=3.6,o=m.x<12.5?.3:13.9,l=(m.x-o)/w,f=fract(l)-.5;
      float tr=smoothstep(.10,.0,abs(abs(f)-.24));                                  // wheel tracks
      float oil=smoothstep(.13,.0,abs(f))*smoothstep(.3,.7,fbm(m*vec2(1.5,.12)+9.));
      c*=1.-.14*tr;c*=1.-.34*oil;c*=.72+.55*mid;
      vec2 cell=floor(m/vec2(3.6,17.)),r=vec2(h21(cell),h21(cell+9.)),q=fract(m/vec2(3.6,17.));  // trench repairs
      vec2 e=min(q-r*.35-.08,r*.3+.62-q)*vec2(3.6,17.);float pt=step(.74,h21(cell+3.))*smoothstep(0.,.05,min(e.x,e.y)+(vn(m*6.)-.5)*.07);
      c=mix(c,vec3(.045,.045,.047)*(.7+.6*vn(m*38.)),pt*.72);
      float seam=step(.74,h21(cell+3.))*smoothstep(.05,.0,abs(min(e.x,e.y)+(vn(m*6.)-.5)*.07));c*=1.-.45*seam;
      float ed=min(min(abs(m.x-.3),abs(m.x-11.1)),min(abs(m.x-13.9),abs(m.x-24.7)));                 // dust in the gutters
      c=mix(c,vec3(.24,.22,.19),.42*smoothstep(.75,.0,ed+(fbm(m*1.6)-.5)*1.0));
      gWet=0.;
      float lane=m.x<12.5?m.x-.3:m.x-13.9,ln=min(abs(lane-3.6),abs(lane-7.2)),aa=fwidth(m.x);
      float p=smoothstep(.065+aa,.065-aa*.2,ln)*step(fract(m.y/9.),.36);
      p=max(p,smoothstep(.06+aa,.06-aa*.2,min(abs(lane-.28),abs(lane-10.5))));
      float zs=abs(m.y-62.);if(zs<2.)p=max(p,step(fract(m.x/1.05),.5)*step(.5,10.8-abs(0.)));           // zebra
      p=max(p,smoothstep(.17,.15,abs(abs(m.y-62.)-3.4))*step(m.x<12.5?0.:1.,1.));
      float wear=smoothstep(.30,.62,fbm(m*3.1)+.28*vn(m*21.)-.16*tr-.10*oil);gPaint=p*wear*(1.-pt*.8);
      c=mix(c,vec3(.56,.54,.49)*(.78+.3*mid),gPaint*.86);diffuseColor.rgb=c;}`,
    rough: 'roughnessFactor=mix(clamp(roughnessFactor*1.05+.1,.0,1.),.07,gWet);roughnessFactor=mix(roughnessFactor,.55,gPaint*.7);',
    normal: 'normal=normalize(mix(normal,normalize(vNormal),gWet*.96));',
  });

  // Promenade slabs and the far footpath: sun-bleached, trodden, stained
  const paving = (n, size, tint, k) => patch(std({ ...set(n, size), normalScale: new THREE.Vector2(.9, .9) }), {
    head: 'float gD;', frag: `{vec3 c=diffuseColor.rgb;float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,${k})*${tint};float b=fbm(vM*.35),s=fbm(vM*1.3+4.);
      c*=.74+.52*b;gD=smoothstep(.56,.72,s);c*=1.-.30*gD;float sp=smoothstep(.80,.86,vn(vM*3.7))*step(.55,vn(vM*.6+8.));c*=1.-.35*sp;diffuseColor.rgb=c;}`,
    rough: 'roughnessFactor=clamp(roughnessFactor*.95-.12*gD,.25,1.);',
  });
  M.prom = paving('prom', 2.6, 'vec3(1.50,1.45,1.38)', '.30'); M.foot = paving('foot', 2.2, 'vec3(1.35,1.3,1.24)', '.35');

  // Raw concrete: parapet, kerbs, tetrapods. Vertex colour tints it; low down it turns wet, green and black
  const conc = wet => patch(std({ ...set('conc', 2.4), vertexColors: true, normalScale: new THREE.Vector2(1.1, 1.1) }), {
    head: 'float gW;', frag: `{vec3 c=diffuseColor.rgb;c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.55)*1.1;c*=.75+.5*fbm(vM*.7+vWP.xz*.3);gW=0.;
      ${wet ? `float y=vWP.y+(fbm(vWP.xz*.8)-.5)*1.1;gW=1.-smoothstep(-3.3,-2.5,y);c*=mix(1.,.30,gW);c=mix(c,vec3(.05,.065,.028),.55*smoothstep(-2.1,-2.9,y)*smoothstep(.35,.6,fbm(vWP.zx*1.7)));c*=.82+.25*smoothstep(-3.,-.8,vWP.y);`
      : `float up=smoothstep(.6,.95,normalize(vWN).y);c*=mix(.80,1.06,up);c*=1.-.35*(1.-up)*smoothstep(.45,.75,fbm(vec2(vM.x*2.2,vM.y*.35)));`}
      diffuseColor.rgb=c;}`, rough: 'roughnessFactor=mix(roughnessFactor,.22,gW);',
  });
  M.conc = conc(false); M.rock = conc(true);

  // Painted plaster: vertex colour is the paint. Monsoon streaks under every slab, soot on ledges, damp at the foot, patched paint
  M.plaster = patch(std({ ...set('plaster', 3.1), vertexColors: true, normalScale: new THREE.Vector2(.9, .9) }), {
    uniforms: { tSt: { value: stain } }, head: 'uniform sampler2D tSt;float gS;',
    frag: `{vec3 tx=texture2D(map,vMapUv).rgb,c=vColor.rgb*(dot(tx,vec3(.3,.6,.1))/.46);c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.92)*.88;vec2 m=vM;vec3 N=normalize(vWN);float wall=1.-smoothstep(.3,.7,abs(N.y)),y=vWP.y,ix=h21(floor(vWP.xz*.03));
      vec3 st=texture2D(tSt,m/4.7).rgb/vec3(.42,.39,.33);st=mix(vec3(dot(st,vec3(.333))),st,.5);float big=fbm(m*.16+ix*9.),md=fbm(m*.9);
      c*=mix(vec3(1.),st,.30+.35*smoothstep(.45,.7,big));c*=.86+.26*big;
      float d=fract((y-4.4)/3.3),run=smoothstep(.40,.78,vn(vec2(m.x*2.6,y*.10+ix*7.))*.65+vn(vec2(m.x*9.,y*.35))*.35);
      gS=wall*run*(.26+.74*smoothstep(.15,1.,d))*step(0.,y);c*=1.-.54*gS;
      c=mix(c,c*vec3(.52,.50,.47),(1.-wall)*step(0.,N.y)*.75);
      float dmp=wall*smoothstep(1.5,.1,y+(md-.5)*1.6);c=mix(c,c*vec3(.50,.47,.40),dmp*.75);
      float peel=wall*smoothstep(.70,.73,fbm(m*.75+ix*31.));c=mix(c,vec3(.40,.375,.335)*(.75+.5*md),peel*.6);
      diffuseColor.rgb=c;}`,
    rough: 'roughnessFactor=clamp(roughnessFactor+.1,.5,1.);',
  });

  // Window glass: vertex colour is what hangs behind it. Dusty, slightly wavy panes so each reflects a different bit of sky
  M.glass = patch(std({ vertexColors: true, roughness: .07, metalness: 0, envMapIntensity: 1.25 }), {
    head: 'float gDu;', frag: `{vec3 c=diffuseColor.rgb;float f=sin(vM.x*38.+3.*vn(vM*2.))*.5+.5;c*=.55+.45*f;c*=.45+.55*smoothstep(.0,1.,fract((vWP.y-4.4)/3.3));
      gDu=smoothstep(.4,.8,fbm(vM*1.4));c=mix(c,vec3(.30,.28,.25),.10+.14*gDu);diffuseColor.rgb=c;}`,
    rough: 'roughnessFactor=.05+.16*gDu;', normal: `{vec2 p=floor(vM/vec2(.62,1.7));vec3 j=vec3(h21(p)-.5,h21(p+5.)-.5,h21(p+9.)-.5)*.05+vec3(vn(vM*2.3)-.5,vn(vM*2.3+7.)-.5,0.)*.035;normal=normalize(normal+j);}`,
  });
  M.metal = patch(std({ vertexColors: true, roughness: .5, metalness: .35 }), {
    frag: `{float r=smoothstep(.55,.75,fbm(vWP.xy*2.3+vWP.z*1.7));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.085,.045),r*.35);diffuseColor.rgb*=.8+.35*vn(vWP.xy*5.+vWP.z*4.);}`,
    rough: 'roughnessFactor=mix(.42,.85,smoothstep(.5,.75,fbm(vWP.xy*2.3+vWP.z*1.7)));',
  });
  M.soil = patch(std({ ...set('grass', 2.2) }), { frag: `{float k=smoothstep(.40,.62,fbm(vM*.8));diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.95,.82,.62),vec3(.15,.105,.065)*(.6+.7*fbm(vM*5.)),k*.8);}` });
  M.trunk = patch(std({ ...set('palm', 1.1), vertexColors: true }), { frag: 'diffuseColor.rgb*=.8+.4*fbm(vM*2.);' });
  return M;
};

// Leaves: lit on both sides, glowing when the sun is behind them, moving a little in the sea breeze. colour.a = 1 on leaves, 0 on wood
export const leafMaterial = (time, { sway = .05, glow = .55, shape = 1 } = {}) => {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .62, alphaToCoverage: shape > 0 });
  patch(m, {
    uniforms: { uT: time }, vhead: 'uniform float uT;varying float vLeaf;',
    vert: `vLeaf=color.a;{float p=dot(position,vec3(1.7,.9,1.3));
      #ifdef USE_INSTANCING
      p+=instanceMatrix[3].x*.7+instanceMatrix[3].z*.31;
      #endif
      float g=.6+.4*sin(uT*.35+p*.05);transformed+=color.a*g*${sway.toFixed(3)}*vec3(sin(uT*1.7+p),.4*sin(uT*2.3+p*1.7),cos(uT*1.4+p*1.3));}`,
    head: 'varying float vLeaf;', frag: `diffuseColor.a=1.;${shape ? `if(vLeaf>.5){float l=vM.x,w=abs(vM.y),e=${shape === 2 ? 'min(pow(max(sin(l*3.0+.12),0.),.6)-w,max((.40-abs(fract(l*8.-w*1.1)-.5))*.9,.07-w))' : 'pow(max(sin(l*3.1416),0.),.75)*(1.-.25*l)-w'};diffuseColor.a=clamp(e/max(fwidth(e),.001)*.8+.5,0.,1.);if(diffuseColor.a<.02)discard;diffuseColor.rgb*=.86+.28*smoothstep(.0,.1,w);}` : ''}if(vLeaf<.5)diffuseColor.rgb*=.65+.7*fbm(vWP.xy*vec2(9.,2.5)+vWP.z*7.);`,
    rough: 'roughnessFactor=mix(.95,.50,vLeaf);',
    light: `#if NUM_DIR_LIGHTS>0
      {vec3 L=directionalLights[0].direction;float bk=pow(max(dot(-L,normalize(vViewPosition)),0.),3.)*.8+.35*max(0.,-dot(normal,L));
      vec3 sh=reflectedLight.directDiffuse;float lit=1.;
      #if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0
      lit=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowIntensity,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]);
      #endif
      reflectedLight.directDiffuse+=vLeaf*${glow.toFixed(2)}*bk*(.3+.7*lit)*directionalLights[0].color*diffuseColor.rgb*vec3(1.1,1.25,.35)*.32;}
      #endif`,
  });
  const old = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => key + shape;
  m.onBeforeCompile = q => { old(q); q.fragmentShader = q.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;'); };
  return m;
};
