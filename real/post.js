import * as THREE from 'three';
import { NOISE } from './materials.js';
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const pass = (uniforms, fs) => new THREE.ShaderMaterial({ uniforms, vertexShader: VS, fragmentShader: fs, depthTest: false, depthWrite: false, toneMapped: false });
const DEPTH = `uniform sampler2D tD;uniform float uN,uF;float ld(vec2 p){float z=texture2D(tD,p).x*2.-1.;return 2.*uN*uF/(uF+uN-z*(uF-uN));}`;

// HDR scene with MSAA, contact shading from depth, bloom, distance haze, filmic tone curve
export const makePost = (ren, sun, haze) => {
  const T = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
  const main = T({ depthBuffer: true, samples: 4 }); main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const ao = T({ type: THREE.UnsignedByteType }), ao2 = T({ type: THREE.UnsignedByteType }), mips = Array.from({ length: 6 }, () => T());
  const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad);
  const run = (m, rt) => { quad.material = m; ren.setRenderTarget(rt); ren.render(qs, qc); };
  const D = { tD: { value: main.depthTexture }, uN: { value: .1 }, uF: { value: 100 } }, px = { value: new THREE.Vector2() }, tan = { value: new THREE.Vector2() };
  const mAO = pass({ ...D, uT: tan, uPx: px }, `${DEPTH}uniform vec2 uT,uPx;varying vec2 v;vec3 P(vec2 q){float d=ld(q);return vec3((q*2.-1.)*uT*d,-d);}
  void main(){vec3 p=P(v);float d=-p.z;if(d>220.){gl_FragColor=vec4(1.);return;}
   vec3 l=p-P(v-vec2(uPx.x,0.)),r=P(v+vec2(uPx.x,0.))-p,b=p-P(v-vec2(0.,uPx.y)),t=P(v+vec2(0.,uPx.y))-p;vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t));
   float an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,o=0.;
   for(int k=0;k<2;k++){float R=k==0?.45:1.8;vec2 s=R/(d*uT);s=min(s,vec2(.16));for(int i=0;i<7;i++){float f=(float(i)+.5)/7.,a=an+float(i)*2.39996+float(k);vec3 q=P(v+vec2(cos(a),sin(a))*s*sqrt(f))-p;float L=length(q);o+=max(0.,dot(q/L,n)-.06)*smoothstep(R*1.6,R*.3,L);}}
   gl_FragColor=vec4(clamp(1.-o/14.*2.1,0.,1.),0.,0.,1.);}`);
  const mBl = pass({ ...D, t: { value: null }, uD: { value: new THREE.Vector2() } }, `${DEPTH}uniform sampler2D t;uniform vec2 uD;varying vec2 v;void main(){float d=ld(v),s=0.,w=0.;for(int i=-3;i<=3;i++){vec2 q=v+uD*float(i);float k=exp(-abs(ld(q)-d)/(d*.02+.03))*(1.-abs(float(i))*.18);s+=texture2D(t,q).r*k;w+=k;}gl_FragColor=vec4(vec3(s/w),1.);}`);
  const mDn = pass({ t: { value: null }, p: { value: new THREE.Vector2() }, k: { value: 0 } }, `uniform sampler2D t;uniform vec2 p;uniform float k;varying vec2 v;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-1.:1.,i<2?-1.:1.);vec3 s=min(texture2D(t,v+o*p).rgb,vec3(24.));c+=s*(k>.5?1./(1.+max(s.r,max(s.g,s.b))):1.);}c*=.25;gl_FragColor=vec4(c,1.);}`);
  const mUp = pass({ t: { value: null }, p: { value: new THREE.Vector2() } }, `uniform sampler2D t;uniform vec2 p;varying vec2 v;void main(){vec3 c=texture2D(t,v).rgb*4.;for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-1.:1.,i<2?-1.:1.);c+=texture2D(t,v+o*p).rgb*2.;c+=texture2D(t,v+(i<2?vec2(i==0?-1.:1.,0.):vec2(0.,i==2?-1.:1.))*p*1.4).rgb;}gl_FragColor=vec4(c/16.,1.);}`); mUp.blending = THREE.AdditiveBlending; mUp.transparent = true;
  const iv = { value: new THREE.Matrix4() };
  const mEnd = pass({ ...D, t: { value: main.texture }, tA: { value: ao.texture }, tB: { value: mips[0].texture }, uI: iv, uSun: { value: sun }, uHz: { value: haze }, uC: { value: new THREE.Vector3() }, uTm: { value: 0 }, uEx: { value: 1 }, uPx: px }, `${DEPTH}${NOISE}uniform sampler2D t,tA,tB;uniform mat4 uI;uniform vec3 uSun,uHz,uC;uniform float uTm,uEx;uniform vec2 uPx;varying vec2 v;
  vec3 agx(vec3 c){const mat3 a=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859),b=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
   const mat3 S=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956),Q=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
   c=a*(S*c);c=clamp((log2(max(c,1e-10))+12.47393)/16.5,0.,1.);vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
   float l=dot(c,vec3(.2126,.7152,.0722));c=pow(max(c,0.),vec3(1.22));c=l*0.+mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.22);c=b*c;c=pow(max(c,0.),vec3(2.2));return clamp(Q*c,0.,1.);}
  void main(){vec3 c=texture2D(t,v).rgb;float z=texture2D(tD,v).x,d=ld(v);vec3 D=normalize((uI*vec4(v*2.-1.,-1.,0.)).xyz);float A=texture2D(tA,v).r;c*=mix(vec3(A*.8+.2*A*A),vec3(1.),smoothstep(90.,220.,d));
   float s=max(dot(D,uSun),0.);vec3 hz=uHz*(.85+.30*s)+vec3(1.,.72,.42)*(pow(s,6.)*.30+pow(s,60.)*.5);float hy=max(uC.y+D.y*d*.5,0.);
   if(z<.99999)c=mix(c,hz,(1.-exp(-pow(d/2000.,1.15)))*exp(-hy/700.));else c=mix(c,hz,.75*exp(-max(D.y,0.)*11.));
   c=mix(c,texture2D(tB,v).rgb/6.,.055);c*=uEx;vec2 q=v-.5;c*=1.-.32*dot(q,q)*1.6;c=agx(c);c=mix(c,c*c*(3.-2.*c),.38);
   c=mix(c*12.92,1.055*pow(max(c,0.),vec3(.41666))-.055,step(.0031308,c));c+=(h21(gl_FragCoord.xy*.37+fract(uTm)*91.)-.5)*.016;gl_FragColor=vec4(c,1.);}`);
  let W = 4, H = 4;
  return {
    exposure: mEnd.uniforms.uEx, size(w, h) { W = w; H = h; main.setSize(w, h); ao.setSize(w >> 1, h >> 1); ao2.setSize(w >> 1, h >> 1); mips.forEach((m, i) => m.setSize(Math.max(2, w >> i + 1), Math.max(2, h >> i + 1))); px.value.set(1 / w, 1 / h); },
    render(scene, cam, time) {
      D.uN.value = cam.near; D.uF.value = cam.far; tan.value.set(Math.tan(cam.fov * Math.PI / 360) * cam.aspect, Math.tan(cam.fov * Math.PI / 360));
      ren.setRenderTarget(main); ren.render(scene, cam); run(mAO, ao); mBl.uniforms.t.value = ao.texture; mBl.uniforms.uD.value.set(2 / W, 0); run(mBl, ao2); mBl.uniforms.t.value = ao2.texture; mBl.uniforms.uD.value.set(0, 2 / H); run(mBl, ao);
      mips.forEach((m, i) => { const s = i ? mips[i - 1] : main; mDn.uniforms.t.value = s.texture; mDn.uniforms.p.value.set(1 / s.width, 1 / s.height); mDn.uniforms.k.value = 0; run(mDn, m); });
      const ac = ren.autoClear; ren.autoClear = false; for (let i = mips.length - 1; i > 0; i--) { mUp.uniforms.t.value = mips[i].texture; mUp.uniforms.p.value.set(1 / mips[i].width, 1 / mips[i].height); run(mUp, mips[i - 1]); } ren.autoClear = ac;
      const e = cam.matrixWorld.elements, a = tan.value.x, b = tan.value.y; iv.value.set(e[0] * a, e[4] * b, e[8], 0, e[1] * a, e[5] * b, e[9], 0, e[2] * a, e[6] * b, e[10], 0, 0, 0, 0, 1); mEnd.uniforms.uC.value.copy(cam.position); mEnd.uniforms.uTm.value = time; run(mEnd, null);
    },
  };
};
