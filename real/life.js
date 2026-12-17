import * as THREE from 'three';
import { at, rng, X, HALF, ROAD_Y, SEA_Y } from './layout.js';
import { NOISE, patch } from './materials.js';

const O = new THREE.Object3D(), A = {}, C = new THREE.Color();
const setAt = (m, i, u, y, s, yaw, sc = 1) => { at(u, s, A); O.position.set(A.x, y, A.z); O.rotation.set(0, A.rot + yaw, 0); O.scale.setScalar(sc); O.updateMatrix(); m.setMatrixAt(i, O.matrix); };

// ---------------------------------------------------------------- cars
// The models carry their parts as colours: white = body paint, blue-black = glass, warm near-white = headlamps, red = tail lamps
const carMaterial = () => {
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .4, clearcoat: 1, clearcoatRoughness: .06, envMapIntensity: 1.1 });
  m.onBeforeCompile = q => {
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vK,vB,vT;varying float vP;vec3 sr(vec3 c){return mix(c*12.92,1.055*pow(max(c,0.),vec3(.41666))-.055,step(.0031308,c));}')
      .replace('#include <color_vertex>', `vK=sr(color.rgb);vP=step(.97,min(vK.r,min(vK.g,vK.b)));vB=position;vColor=vec3(1.);vT=vec3(1.);
      #ifdef USE_INSTANCING_COLOR
      vT=instanceColor.rgb;
      #endif`);
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vK,vB,vT;varying float vP;float gs_,tl_,lm_,rb_,du_;${NOISE}`)
      .replace('#include <color_fragment>', `{vec3 k=vK;float np=1.-step(.5,vP);gs_=np*step(abs(k.r-.11),.035)*step(k.r*1.45,k.b)*step(k.b,.27);lm_=np*step(.90,k.r)*step(.82,k.g)*step(k.b,k.r*.82);tl_=np*step(.81,k.r)*step(k.g,.42)*step(k.b,.30)*step(.17,k.g);
      float mx=max(k.r,max(k.g,k.b));rb_=np*(1.-gs_)*step(mx,.24);vec3 c=pow(k,vec3(2.2));c=mix(c,vec3(dot(c,vec3(.333))),np*step(k.r,.75)*.8);c=mix(c,vec3(.018),rb_*.6);c=mix(c,vT,step(.5,vP));c=mix(c,vec3(.012,.015,.016),gs_);
      if(k.r>.75&&k.g<.25&&np>.5)c=vec3(.42,.028,.022);if(k.r>.85&&k.g>.6&&k.b<.25&&np>.5&&lm_<.5)c=vec3(.66,.36,.02);
      du_=smoothstep(.95,.12,vB.y+(fbm(vB.xz*2.+vB.y)-.5)*.5)*.55+.10*fbm(vB.xz*5.);c=mix(c,vec3(.24,.20,.155),du_*mix(1.,.35,gs_)*mix(.55,.28,rb_));diffuseColor.rgb=c;}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.34,.90,rb_),.04,gs_);roughnessFactor=mix(roughnessFactor,.8,du_*.7);')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=(1.-rb_)*(1.-.75*du_);material.specularColor=mix(material.specularColor,vec3(.10),gs_);')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=vec3(1.,.9,.72)*lm_*.25+vec3(.7,.03,.015)*tl_*.35;');
  };
  return m;
};
const PAINTS = ['#c9cac8', '#d8d7d2', '#8b9093', '#3a3d40', '#17181a', '#5a1a1c', '#26364c', '#a39a88', '#cfcfca', '#6d7276'];
const SIZE = { Bus: 10.6, Car: 4, Coupe: 4.7, Lux: 5.4, Sedan: 4.6, Suv: 4.4, Taxi: 4.2 };

export const buildTraffic = (scene, models, plots, plants) => {
  const r = rng(77), mat = carMaterial(), cars = [], kinds = Object.keys(SIZE), M = {}, CAP = 46, NCAP = 12;
  for (const k of kinds) { M[k] = [new THREE.InstancedMesh(models[k], mat, NCAP), new THREE.InstancedMesh(models[k + 'Far'], mat, CAP)]; for (const m of M[k]) { m.frustumCulled = false; m.castShadow = m.receiveShadow = true; for (let i = 0; i < m.instanceMatrix.count; i++) m.setColorAt(i, C.set('#fff')); m.count = 0; scene.add(m); } }
  const lanes = [2.0, 5.6, 9.2, 15.7, 19.3, 22.9];
  lanes.forEach((u, l) => { let s = -HALF + r() * 20; while (s < HALF - 12) { const q = r(), k = q < .30 ? 'Taxi' : q < .50 ? 'Car' : q < .68 ? 'Sedan' : q < .84 ? 'Suv' : q < .89 ? 'Lux' : (l === 0 || l === 5) && q > .93 ? 'Bus' : 'Car'; cars.push({ u, l, s, k, dir: l < 3 ? -1 : 1, v: 0, top: [8.5, 10.5, 12.5, 12.5, 10.5, 8.5][l] + r() * 2, c: PAINTS[r() * PAINTS.length | 0], w: (r() - .5) * .5 }); s += SIZE[k] + 8 + r() * r() * 46; } });
  const parked = []; plots.forEach(({ s, i }) => { if (Math.abs(s) > 260) return; if (i % 2) parked.push({ k: 'Sedan', u: 33, s: s + 8, yaw: .1, c: PAINTS[i % 10] }); if (i % 3 === 0) parked.push({ k: 'Suv', u: 32.5, s: s - 13, yaw: 3.2, c: PAINTS[(i + 4) % 10] }); });
  if (plants.covered) { const m = new THREE.InstancedMesh(plants.covered, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide }), 3); [[33, -27], [32.7, 47], [33.2, 88]].forEach(([u, s], i) => setAt(m, i, u, 0, s, .06)); m.castShadow = m.receiveShadow = true; scene.add(m); }
  const byLane = lanes.map((_, l) => cars.filter(c => c.l === l)), cp = new THREE.Vector3();
  return (dt, cam, hero) => {
    for (const L of byLane) {
      L.sort((a, b) => (b.s - a.s) * a.dir);
      L.forEach((c, i) => {
        const a = L[(i - 1 + L.length) % L.length]; let gap = (a.s - c.s) * c.dir; if (gap <= 0) gap += 2 * HALF; gap -= (SIZE[a.k] + SIZE[c.k]) / 2;
        if (hero && hero.y < 2.5 && Math.abs(hero.u - c.u) < 1.7) { const g = (hero.s - c.s) * c.dir - SIZE[c.k] / 2 - 1; if (g > -1 && g < gap) gap = g; }
        const want = Math.min(c.top, Math.max(0, (gap - 2.5) * .75)); c.v += Math.max(-7 * dt, Math.min(2.2 * dt, want - c.v)); c.s += c.v * c.dir * dt;
        if (c.s > HALF) c.s -= 2 * HALF; if (c.s < -HALF) c.s += 2 * HALF;
      });
    }
    for (const k of kinds) M[k][0].count = M[k][1].count = 0; cp.copy(cam.position);
    const put = (k, u, s, yaw, c) => { at(u, s, A); const near = Math.hypot(A.x - cp.x, A.z - cp.z) < 42 && M[k][0].count < NCAP, m = M[k][near ? 0 : 1]; if (m.count >= m.instanceMatrix.count) return; const i = m.count++; setAt(m, i, u, u > 26 ? 0 : ROAD_Y, s, yaw); m.setColorAt(i, C.set(k === 'Taxi' ? '#0e0f10' : k === 'Bus' ? '#7d120f' : c)); };
    for (const c of cars) put(c.k, c.u + c.w, c.s, c.dir > 0 ? 0 : Math.PI, c.c); for (const c of parked) put(c.k, c.u, c.s, c.yaw, c.c);
    for (const k of kinds) for (const m of M[k]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; }
  };
};

// ---------------------------------------------------------------- people
// uv = signed arm and leg weights, uv1.x = cloth flag. Walk and sit are bent in the vertex shader (from blender/walk.js)
const BEND = `attribute vec2 aP;varying vec3 vBp;varying vec2 vKd;varying float vSd;
vec3 rX(vec3 p,float py,float a){float c=cos(a),s=sin(a),y=p.y-py;return vec3(p.x,py+c*y+s*p.z,c*p.z-s*y);}`;
const BN = `float wA=abs(uv.x),wL=abs(1.-uv.y),am=max(aP.y,0.),sA=uv.x<0.?-1.:1.,sL=(1.-uv.y)<0.?-1.:1.,ph=aP.x;vec3 bp=position;
float sit=step(aP.y,-.5),swA=sin(ph)*am*sA,swL=sin(ph)*am*sL,lf=max(0.,cos(ph)*sL)*am;
float aE=((.22+.28*max(0.,-swA))*am+sit*.62)*smoothstep(1.13,1.03,bp.y)*wA,aS=(-swA*.42+.04*am+sit*.36)*wA;
float aK=-(lf*.95+.10*am)*smoothstep(.54,.42,bp.y)*wL*wL,aH=(swL*.44+.04*am)*wL,aF=(.25*max(0.,swL)+.30*lf)*smoothstep(.15,.06,bp.y)*wL*wL;
float sK=-sit*1.42*smoothstep(.55,.41,bp.y)*(1.-wA),sH=sit*1.45*smoothstep(1.0,.80,bp.y)*(1.-wA);`;
const BP = `vBp=position;vSd=fract(float(gl_InstanceID)*.6180340+aP.y*.37);{vec3 p=transformed;p=rX(p,.10,aF);p=rX(p,.47,aK+sK);p=rX(p,1.09,aE);p=rX(p,1.36,aS);p=rX(p,.89,aH+sH);transformed=p;}
transformed.y+=sit*.07;transformed.x+=sin(ph)*am*.012*smoothstep(.6,1.4,position.y);`;
const bendDepth = () => { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.defines = { USE_UV: '' }; m.onBeforeCompile = q => { q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\n' + BEND.replace(/varying[^;]*;/g, '') ).replace('#include <begin_vertex>', BN + '\n#include <begin_vertex>\n' + BP.replace('vBp=position;', '').replace(/vSd=[^;]*;/, '')); }; return m; };
// Cloth folds, weave and prints; skin with warm light bleeding through thin parts; hair with a soft sheen
const SKINCLOTH = (cloth, skin, hair) => `float sk_=${skin},hr_=${hair},cl_=${cloth};`;
const peopleMaterial = () => {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = q => {
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1;' + BEND).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + BN + 'objectNormal=rX(objectNormal,0.,aE+aS+aK+aH+aF+sK+sH);').replace('#include <begin_vertex>', '#include <begin_vertex>\n' + BP)
      .replace('#include <color_vertex>', `vKd=vec2(uv1.x,1.-uv1.y);vColor.xyz=color.xyz;
      #ifdef USE_INSTANCING_COLOR
      vColor.xyz=mix(color.xyz,instanceColor.xyz,step(.8,uv1.x));
      #endif`);
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vBp;varying vec2 vKd;varying float vSd;float gSk,gHr,gH;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      {vec3 c=diffuseColor.rgb;float y=vBp.y,a=atan(vBp.x,vBp.z),cl=step(.8,vKd.x),lum=dot(c,vec3(.3,.6,.1)),pt=floor(fract(vSd*7.31)*8.);gSk=step(.3,vKd.x)*(1.-step(.7,vKd.x));gHr=(1.-gSk)*(1.-cl)*step(1.42,y)*step(lum,.05);
      vec2 g=vec2(a*.155,y);vec3 lt=mix(c,vec3(.8,.74,.62),.55),d=c;float nr=1.-smoothstep(5.,22.,length(vViewPosition));
      if(cl>.5){if(pt<1.)d=mix(c,lt,.7*step(.8,fract(g.x/.024)));else if(pt<2.)d=mix(c,c*.5,.5*(step(.6,fract(g.x/.036))+step(.6,fract(g.y/.036))));else if(pt<3.){vec2 k=fract(vec2(g.x,y)/.04)-.5;d=mix(c,lt,.8*step(length(k),.16));}}
      c=mix(c,d,nr);float f1=fbm(vec2(vBp.x*9.+y*6.+vSd*9.,y*13.-vBp.x*5.)),wv=vn(vec2(vBp.x,y)*420.);float ct=(1.-gSk)*(1.-gHr);gH=ct*(f1*.010+wv*.0004*nr)+gHr*vn(vec2(a*60.,y*9.))*.0011;
      c*=mix(1.,.72+.5*f1,ct);c*=mix(vec3(1.),mix(vec3(.72,.66,.62),vec3(1.18,1.14,1.10),fract(vSd*5.3)),gSk);
      if(gSk>.5&&y>.90&&y<1.035&&abs(vBp.x)<.17)discard;
      if(gSk>.5){float b=vn(vBp.xy*38.)*.5+vn(vBp.zy*95.)*.5;c*=.90+.2*b;c=mix(c,c*vec3(1.10,.86,.80),.35*smoothstep(1.50,1.58,y)*(1.-smoothstep(1.62,1.68,y)));}
      c*=mix(.72,1.,smoothstep(.25,.95,vKd.y));c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.86);diffuseColor.rgb=c;}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.92,.50,gSk);roughnessFactor=mix(roughnessFactor,.42,gHr);')
      .replace('#include <normal_fragment_maps>', `{vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hx=dFdx(gH),hy=dFdy(gH);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)*(1.-smoothstep(6.,24.,length(vViewPosition))));}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      #if NUM_DIR_LIGHTS>0
      {float w=dot(normal,directionalLights[0].direction);reflectedLight.directDiffuse+=gSk*diffuseColor.rgb*directionalLights[0].color*vec3(.30,.10,.06)*smoothstep(-.45,.05,w)*smoothstep(.45,.0,w)*.32;}
      #endif`);
  };
  return m;
};
const CLOTH = ['#b9b5aa', '#24272c', '#333a45', '#8e8d86', '#57614b', '#5d6f86', '#7d3b2c', '#2d3b56', '#a07d35', '#5f3247', '#777f86', '#c2b8a2'];
export const buildPeople = (scene, models) => {
  const r = rng(31), mat = peopleMaterial(), dep = bendDepth(), kinds = ['Man', 'Saree', 'Office', 'Salwar', 'Worker'], P = [], M = {}, NC = 7, FC = 46;
  for (const k of kinds) M[k] = [k, k + 'Far'].map((n, j) => { const cap = j ? FC : NC, g = models[n].clone(); g.setAttribute('aP', new THREE.InstancedBufferAttribute(new Float32Array(cap * 2), 2)); const m = new THREE.InstancedMesh(g, mat, cap); m.customDepthMaterial = dep; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; for (let i = 0; i < cap; i++) m.setColorAt(i, C.set('#fff')); m.count = 0; scene.add(m); return m; });
  const add = o => P.push({ c: CLOTH[r() * CLOTH.length | 0], h: .95 + r() * .09, ph: r() * 6.28, ...o });
  const any = () => kinds[r() * kinds.length | 0];
  for (let i = 0; i < 70; i++) { const dir = r() < .5 ? 1 : -1, u = -5.6 + r() * 4.6, s = (r() - .5) * 300, v = 1 + r() * .45, k = any(); add({ k, u, s, dir, v, m: 1 }); if (r() < .45) add({ k: any(), u: u + .62, s: s + .15, dir, v, m: 1 }); }
  for (let i = 0; i < 34; i++) { const dir = r() < .5 ? 1 : -1; add({ k: any(), u: 25.8 + r() * 2.2, s: (r() - .5) * 300, dir, v: 1 + r() * .5, m: 1 }); }
  for (let s = -140; s < 140; s += 2.2 + r() * 7) { const sea = r() < .5, n = r() < .5 ? 2 : 1; for (let j = 0; j < n; j++) add({ k: ['Man', 'Office'][r() * 2 | 0], u: sea ? -7.42 : -6.62, s: s + j * .62, yaw: (sea ? -1 : 1) * Math.PI / 2 + (r() - .5) * .35, m: 2 }); }
  for (let i = 0; i < 12; i++) { const s = (r() - .5) * 240, u = -5.2 + r() * 3.6; add({ k: any(), u, s, yaw: r() * 6, m: 0 }); add({ k: any(), u: u + .35, s: s + .75, yaw: r() * 6, m: 0 }); }
  const cp = new THREE.Vector3(), yawOf = p => p.yaw ?? (p.dir > 0 ? 0 : Math.PI);
  return (dt, cam, hero, t) => {
    cp.copy(cam.position); for (const k of kinds) M[k][0].count = M[k][1].count = 0;
    const L = P.map(p => {
      let du = 0; if (p.m === 1) { if (hero) { const ds = (hero.s - p.s) * p.dir, d = hero.u - p.u; if (ds > -.3 && ds < 2.4 && Math.abs(d) < .8) du = -(Math.sign(d) || 1) * dt * .9; } p.u = Math.max(p.u < 10 ? -6.1 : 25.5, Math.min(p.u < 10 ? -.5 : 28.2, p.u + du)); p.s += p.v * p.dir * dt; p.ph += p.v * dt * 4.35; if (p.s > 150) p.s -= 300; if (p.s < -150) p.s += 300; }
      at(p.u, p.s, A); return [Math.hypot(A.x - cp.x, A.z - cp.z), p];
    }).sort((a, b) => a[0] - b[0]);
    for (const [d, p] of L) {
      if (d < 1.5) continue;                         // never fill the screen with someone's face
      const n = M[p.k][0], m = d < 20 && n.count < NC ? n : M[p.k][1]; if (m.count >= m.instanceMatrix.count) continue; const i = m.count++;
      setAt(m, i, p.u, p.m === 2 ? -.275 : .015, p.s, yawOf(p), p.h); m.geometry.attributes.aP.setXY(i, p.m === 0 ? Math.sin(t * .6 + p.ph) * .3 : p.ph, p.m === 1 ? .85 : p.m === 2 ? -1 : .12); m.setColorAt(i, C.set(p.c));
    }
    for (const k of kinds) for (const m of M[k]) { m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = m.geometry.attributes.aP.needsUpdate = true; }
  };
};

// ---------------------------------------------------------------- the player
export const buildHero = (scene, gltf, blocks) => {
  const root = new THREE.Group(); gltf.scene.traverse(o => { if (o.isSkinnedMesh) {
    o.frustumCulled = false; o.castShadow = o.receiveShadow = true; const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide });
    patch(m, { head: 'float gK;', frag: `{vec3 c=diffuseColor.rgb;gK=step(c.b*1.5,c.r)*step(.10,c.r);float f=fbm(vWP.xy*9.+vWP.z*7.);c=mix(c*(.8+.4*f)+.006,c,gK);diffuseColor.rgb=c;}`, rough: 'roughnessFactor=mix(.9,.52,gK);' }); m.defines = {}; o.material = m; } });
  scene.add(root); const mix = new THREE.AnimationMixer(gltf.scene), act = {}; gltf.animations.forEach(c => { const a = mix.clipAction(c); a.play(); a.setEffectiveWeight(c.name === 'Idle' ? 1 : 0); act[c.name] = a; });
  const pivot = new THREE.Group(); pivot.position.y = 1; gltf.scene.position.y = -1; pivot.add(gltf.scene); root.add(pivot); pivot.rotation.order = 'ZXY';
  const st = { u: -3, s: 20, yaw: Math.PI, v: 0, y: 0, vy: 0, fly: false, vel: new THREE.Vector3(), root };
  const block = (u, s) => u > 37 && u < 56 && blocks.find(b => Math.abs(b.s - s) < b.W / 2 + .4);      // the building at this spot, if any
  const ground = (u, s) => { const b = block(u, s); if (b) return b.H + .06; if (u < X.wallOut) return SEA_Y; if (u < X.wallIn + .1) return .57; return (u > .04 && u < 11.1) || (u > 13.9 && u < 24.95) ? ROAD_Y : u > 11 && u < 14 ? .12 : .012; };
  const bank = { x: 0, z: 0 };
  // returns false when there is nothing to stand on below (open water)
  st.toggleFly = () => { if (st.fly && st.u < X.wallIn) return false; st.fly = !st.fly; st.vel.set(Math.sin(st.yaw) * st.v, st.fly ? 5 : 0, Math.cos(st.yaw) * st.v); st.vy = 0; return true; };
  st.step = (dt, dx, ds, run, jump, climb = 0, down = false) => {
    const moving = Math.hypot(dx, ds) > .01, turn = k => { if (!moving) return 0; const a = Math.atan2(dx, ds), d = Math.atan2(Math.sin(a - st.yaw), Math.cos(a - st.yaw)); st.yaw += d * Math.min(1, dt * k); return d; }; let air = false, T;
    if (st.fly) {
      const d = turn(5), top = run ? 38 : 15, l = Math.hypot(dx, ds) || 1, w = new THREE.Vector3(dx / l, moving ? climb : 0, ds / l).multiplyScalar(moving ? top : 0); w.y += (jump ? 9 : 0) - (down ? 9 : 0); st.vel.lerp(w, 1 - Math.exp(-dt * 2.6));
      let u = Math.max(-420, Math.min(64, st.u + st.vel.x * dt)), s = Math.max(-560, Math.min(560, st.s + st.vel.z * dt)), y = Math.min(150, st.y + st.vel.y * dt); const b = block(u, s);
      if (b && st.y < b.H - .4) { if (!block(st.u, s)) u = st.u; else if (!block(u, st.s)) s = st.s; else { u = st.u; s = st.s; } }       // slide along walls
      st.u = u; st.s = s; const g = ground(u, s) + (u < X.wallIn ? 1.4 : 0); if (y < g + .05) { y = g + .05; if (st.vel.y < 0) { st.vel.y = 0; if (u > X.wallIn && down) st.fly = false; } } st.y = y; st.v = Math.hypot(st.vel.x, st.vel.z);
      const sp = st.vel.length(), f = Math.max(0, Math.min(1, (sp - 6) / 10)), e = Math.min(1, dt * 5); bank.x += (f * (1.36 - Math.asin(Math.max(-1, Math.min(1, st.vel.y / (sp || 1)))) * .9) - bank.x) * e; bank.z += (-Math.max(-.8, Math.min(.8, d * .9)) * f - bank.z) * e; T = { Fly: f, Hover: 1 - f };
    } else {
      const want = moving ? (run ? 5.6 : 1.75) : 0; st.v += (want - st.v) * Math.min(1, dt * 9); turn(11); const e = Math.min(1, dt * 8); bank.x -= bank.x * e; bank.z -= bank.z * e;
      let u = st.u + Math.sin(st.yaw) * st.v * dt, s = Math.max(-560, Math.min(560, st.s + Math.cos(st.yaw) * st.v * dt)); const roof = block(st.u, st.s), low = st.y < 2;
      if (roof && st.y > 3) { u = Math.max(38, Math.min(55, u)); s = Math.max(roof.s - roof.W / 2 + .6, Math.min(roof.s + roof.W / 2 - .6, s)); }   // the parapet keeps you on the roof
      else if (low) {
        u = Math.max(X.wallIn + .34, Math.min(64, u)); const C = X.compound, was = st.u > C, now = u > C - .4; if (was ? u < C + .65 : now) u = was ? C + .65 : C - .4;
        if (u > 11 && u < 14 && !(st.u > 11 && st.u < 14) && Math.abs(s - 62) > 2.4) u = st.u; if (block(u, s)) { u = st.u; if (block(u, s)) s = st.s; }
      } else u = Math.max(X.wallIn + .34, Math.min(64, u));
      st.u = u; st.s = s; const g = ground(u, s); if (jump && st.y <= g + .02) st.vy = 4.3; st.vy = Math.max(-28, st.vy - 12 * dt); st.y = Math.max(g, st.y + st.vy * dt); if (st.y <= g) st.vy = Math.max(0, st.vy); if (st.y < g + .25 && st.vy <= 0) st.y += (g - st.y) * Math.min(1, dt * 14);
      air = st.y > g + .12; const rn = Math.max(0, Math.min(1, (st.v - 2.2) / 2.4)), mv = Math.min(1, st.v / .9); T = air ? { Jump: 1 } : { Idle: 1 - mv, Walk: mv * (1 - rn), Run: mv * rn };
    }
    st.air = air; for (const k in act) { const w = act[k].getEffectiveWeight(); act[k].setEffectiveWeight(w + ((T[k] || 0) - w) * Math.min(1, dt * 10)); } if (act.Walk) act.Walk.timeScale = Math.max(.6, st.v / 1.7); if (act.Run) act.Run.timeScale = Math.max(.7, Math.min(1.9, st.v / 6.2)); mix.update(dt);
    pivot.rotation.x = bank.x; pivot.rotation.z = bank.z; at(st.u, st.s, A); root.position.set(A.x, st.y, A.z); root.rotation.y = A.rot + st.yaw;
  }; return st;
};
