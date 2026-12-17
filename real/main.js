import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { at, toStreet, rng, X, HALF, NEAR, R } from './layout.js';
import { makeMaterials, pending } from './materials.js';
import { makeBuilding, towerMaterial } from './buildings.js';
import { buildStreet, buildSea, instances, place } from './street.js';
import { buildTraffic, buildPeople, buildHero } from './life.js';
import { makePost } from './post.js';
import { Geo, col, mesh } from './mesh.js';

const $ = q => document.querySelector(q), say = t => { $('#msg').textContent = t; };
const ren = new THREE.WebGLRenderer({ canvas: $('#view'), antialias: false, powerPreference: 'high-performance' });
ren.shadowMap.enabled = true; ren.shadowMap.type = THREE.PCFSoftShadowMap; ren.shadowMap.autoUpdate = false; ren.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .12, 9000), time = { value: 0 };
const SUN = new THREE.Vector3(-.90, .36, .40).normalize(), HAZE = new THREE.Color(.74, .70, .62);
const sun = new THREE.DirectionalLight(new THREE.Color(1, .80, .57), 7.6); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.00025; sun.shadow.normalBias = .035; sun.shadow.radius = 2.2;
const SH = 62; Object.assign(sun.shadow.camera, { left: -SH, right: SH, top: SH, bottom: -SH, near: 10, far: 420 }); scene.add(sun, sun.target);
const post = makePost(ren, SUN, HAZE); post.exposure.value = 1.5;

const getSky = async () => {          // turn the photographed sky so its sun sits over the sea, and cap the disc: the lamp above does that job
  const t = await new RGBELoader().setDataType(THREE.FloatType).loadAsync('assets/real/sky.hdr'), { data, width: w, height: h } = t.image, from = .6001, to = Math.atan2(SUN.z, SUN.x) / (2 * Math.PI) + .5, sh = Math.round((to - from) * w), out = new Float32Array(data.length);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const a = (y * w + x) * 4, b = (y * w + ((x + sh) % w + w) % w) * 4; for (let k = 0; k < 3; k++) out[b + k] = Math.min(data[a + k], 14); out[b + 3] = 1; }
  t.image.data = out; t.mapping = THREE.EquirectangularReflectionMapping; t.needsUpdate = true; return t;
};
const getPlants = async () => {
  const [J, B] = await Promise.all([fetch('assets/real/plants.json').then(r => r.json()), fetch('assets/real/plants.bin').then(r => r.arrayBuffer())]), out = {};
  for (const [k, e] of Object.entries(J)) {
    const g = new THREE.BufferGeometry(), c = new Uint8Array(B, ...e.c), f = new Float32Array(c.length); for (let i = 0; i < c.length; i++) f[i] = i % 4 === 3 ? c[i] / 255 : (c[i] / 255) ** 2.2;
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(B, ...e.p), 3)); const n = new Int8Array(B, ...e.n), nf = new Float32Array(n.length); n.forEach((x, i) => { nf[i] = x / 127; }); g.setAttribute('normal', new THREE.BufferAttribute(nf, 3));
    if (k === 'covered') { const q = new Float32Array(f.length / 4 * 3); for (let i = 0; i < q.length / 3; i++) for (let j = 0; j < 3; j++) q[i * 3 + j] = f[i * 4 + j]; g.setAttribute('color', new THREE.BufferAttribute(q, 3)); } else g.setAttribute('color', new THREE.BufferAttribute(f, 4));
    const u = new Int8Array(B, ...e.u), uf = new Float32Array(u.length); u.forEach((x, i) => { uf[i] = x / 127; }); g.setAttribute('uv', new THREE.BufferAttribute(uf, 2)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(B, ...e.i), 1)); out[k] = g;
  } return out;
};
const gl = new GLTFLoader(), getModel = async u => { const g = await gl.loadAsync('models/' + u), o = {}; g.scene.updateMatrixWorld(true); g.scene.traverse(m => { if (m.isMesh && !m.isSkinnedMesh) { const c = m.geometry.attributes.color; if (c && c.itemSize === 4) { const n = new Float32Array(c.count * 3); for (let i = 0; i < c.count; i++) { n[i * 3] = c.getX(i); n[i * 3 + 1] = c.getY(i); n[i * 3 + 2] = c.getZ(i); } m.geometry.setAttribute('color', new THREE.BufferAttribute(n, 3)); } o[m.name] = m.geometry; } }); o.gltf = g; return o; };

const buildings = (M, plots) => {
  const variants = [0, 1, 2, 3, 4, 5].map(i => ({ W: [31, 29, 32, 30, 31, 29][i], D: 18, floors: [6, 5, 6, 6, 5, 6][i], style: i, seed: i + 3 })), near = variants.map(v => makeBuilding({ ...v, near: true })), far = variants.map(v => makeBuilding({ ...v, near: false })), L = variants.map(() => [[], []]);
  plots.forEach(({ s, i }) => L[i % 6][Math.abs(s) > NEAR + 10 ? 1 : 0].push(place(X.face + 9, 0, s, -Math.PI / 2).clone()));
  const one = m => instances(m[0], m[1], m[2], { cast: m[3] }); variants.forEach((_, i) => [near[i], far[i]].forEach((b, f) => { if (L[i][f].length) for (const [k, mt] of [['plaster', M.plaster], ['glass', M.glass], ['metal', M.metal]]) scene.add(one([b[k], mt, L[i][f], !f && k === 'plaster'])); }));
  const blocks = plots.map(({ s, i }) => ({ s, W: variants[i % 6].W, H: near[i % 6].H }));
  // streets behind, Nariman Point to the south, Malabar Hill to the north
  const r = rng(8), box = new THREE.BoxGeometry(1, 1, 1).translate(0, .5, 0), T = [], O = new THREE.Object3D(), A = {}, put = (u, s, w, d, h, y = 0) => { at(u, s, A); O.position.set(A.x, y, A.z); O.rotation.set(0, A.rot + (r() - .5) * .2, 0); O.scale.set(w, h, d); O.updateMatrix(); T.push(O.matrix.clone()); };
  for (let s = -HALF; s < HALF; s += 24) for (const u of [78, 112, 160]) if (r() < .8) put(u + r() * 14, s + r() * 12, 14 + r() * 10, 14 + r() * 10, 14 + r() * 16 + (r() < .12 ? 34 : 0) * (u > 100 ? 1 : 0));
  for (let s = HALF + 10; s < 1900; s += 26) for (let k = 0; k < 3; k++) { const p = Math.exp(-(((s - 1300) / 420) ** 2)); if (r() < .75) put(16 + k * 46 + r() * 20, s, 20 + r() * 18, 20 + r() * 18, 14 + r() * 14 + p * (12 + r() * r() * 85)); }
  for (let s = -HALF - 10; s > -2300; s -= 24) for (let k = 0; k < 3; k++) { const hill = Math.max(0, Math.min(1, (-s - 1050) / 500)) * 38; if (r() < .6) put(22 + k * 45 + r() * 22, s, 15 + r() * 12, 15 + r() * 12, 15 + r() * 18 + (r() < .16 ? 15 + r() * 60 : 0), hill * (.7 + .3 * k) * .8); }
  const tint = ['#b9b2a4', '#cfc8b8', '#a59d90', '#c2b49b', '#989b99', '#b7a592', '#d2cec4'], tw = instances(box, towerMaterial(), T, { cast: false, tint: (i, c) => c.set(tint[i % 7]) }); tw.frustumCulled = false; scene.add(tw);
  const G = new Geo(), q = {}, pt = (u, y, s) => { at(u, s, q); return [q.x, y, q.z]; }; for (let s = -2400; s < 2000; s += 40) { const h = k => -.2 + Math.max(0, Math.min(1, (-k - 1050) / 500)) * 34, a = s, b = s + 40, far = s < -HALF || s >= HALF; G.quad(pt(far ? -7 : 60, far ? h(a) - .1 : -.1, a), pt(far ? -7 : 60, far ? h(b) - .1 : -.1, b), pt(420, h(b), b), pt(420, h(a), a), [0, 1, 0], [[0, a], [0, b], [400, b], [400, a]], col(h(a) > 1 ? '#3c4a2a' : '#8d8676')); if (far) G.quad(pt(-7, -5, a), pt(-7, -5, b), pt(-7, h(b) - .1, b), pt(-7, h(a) - .1, a), [-1, 0, 0], [[a, 0], [b, 0], [b, 1], [a, 1]], col(h(a) > 1 ? '#39452a' : '#6d675b')); }
  scene.add(mesh(G, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, side: THREE.DoubleSide }), false, false)); return blocks;
};

const start = async () => {
  say('Loading the street…'); const M = makeMaterials(); let done = 0; pending.forEach(p => p.then(() => { done++; say(`Loading the street… ${Math.round(done / pending.length * 100)}%`); }, () => {}));
  const [sky, plants, cars, folk, hero] = await Promise.all([getSky(), getPlants(), getModel('vehicles-ml.gltf.json'), getModel('people-core.gltf.json'), getModel('hero-core.gltf.json'), ...pending]);
  scene.background = sky; const pm = new THREE.PMREMGenerator(ren); scene.environment = pm.fromEquirectangular(sky).texture; scene.environmentIntensity = 1.0;
  const { plots } = buildStreet(scene, M, plants, time); const blocks = buildings(M, plots); buildSea(scene, time);
  const traffic = buildTraffic(scene, cars, plots, plants), people = buildPeople(scene, folk), me = buildHero(scene, hero.gltf, blocks);
  // ---- controls
  const look = { yaw: Math.PI + .12, pitch: .10, dist: 3.6 }, keys = {}, joy = { x: 0, y: 0 }; let on = false, drag = null;
  const go = () => { on = true; document.body.classList.add('on'); }; $('#go').onclick = go;
  let tapped = 0, hintT = 0; const hint = t => { const h = $('#hint'); h.textContent = t; h.style.opacity = 1; clearTimeout(hintT); hintT = setTimeout(() => { h.style.opacity = 0; }, 2200); };
  const fly = () => { if (!me.toggleFly()) hint('Nowhere to land here. Head back to the promenade.'); document.body.classList.toggle('fly', me.fly); $('#bfly').textContent = me.fly ? 'Land' : 'Fly'; };
  const space = () => { const n = performance.now(); if (!me.fly && n - tapped < 380) fly(); tapped = n; };
  $('#bfly').onclick = fly; for (const [q, k] of [['#bup', 'Space'], ['#bdown', 'KeyC']]) { $(q).onpointerdown = e => { $(q).setPointerCapture(e.pointerId); keys[k] = true; if (k === 'Space') space(); }; $(q).onpointerup = $(q).onpointercancel = () => { keys[k] = false; }; }
  addEventListener('keydown', e => { if (on && !e.repeat) { if (e.code === 'KeyF') fly(); if (e.code === 'Space') space(); } keys[e.code] = true; if (on && /^Arrow|^Space$/.test(e.code)) e.preventDefault(); }); addEventListener('keyup', e => { keys[e.code] = false; }); addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
  const cv = $('#view'); cv.onpointerdown = e => { drag = [e.clientX, e.clientY, e.pointerId]; cv.setPointerCapture(e.pointerId); }; cv.onpointermove = e => { if (!drag || drag[2] !== e.pointerId) return; look.yaw -= (e.clientX - drag[0]) * .005; look.pitch = Math.max(me.fly ? -1.1 : -.25, Math.min(1.1, look.pitch + (e.clientY - drag[1]) * .004)); drag[0] = e.clientX; drag[1] = e.clientY; }; cv.onpointerup = cv.onpointercancel = () => { drag = null; }; cv.addEventListener('wheel', e => { e.preventDefault(); look.dist = Math.max(1.8, Math.min(9, look.dist * (1 + e.deltaY * .001))); }, { passive: false });
  const J = $('#joy'), K = $('#knob'), jm = e => { const b = J.getBoundingClientRect(); let x = (e.clientX - b.left) / b.width * 2 - 1, y = (e.clientY - b.top) / b.height * 2 - 1; const m = Math.max(1, Math.hypot(x, y)); joy.x = x / m; joy.y = y / m; K.style.transform = `translate(${joy.x * 34}px,${joy.y * 34}px)`; }; J.onpointerdown = e => { J.setPointerCapture(e.pointerId); jm(e); }; J.onpointermove = e => { if (J.hasPointerCapture(e.pointerId)) jm(e); }; J.onpointerup = J.onpointercancel = () => { joy.x = joy.y = 0; K.style.transform = ''; };
  let scale = 1, avg = 16; const fit = () => { const pr = Math.min(devicePixelRatio, 1.5) * scale, w = Math.floor(innerWidth * pr), h = Math.floor(innerHeight * pr); ren.setPixelRatio(1); ren.setSize(w, h, false); post.size(w, h); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; addEventListener('resize', fit); fit();
  const tgt = new THREE.Vector3(), want = new THREE.Vector3(), f = new THREE.Vector3(); let ext = 0, frame = 0, first = true, fixed = null, lt = new THREE.Matrix4(), inv = new THREE.Matrix4(); lt.lookAt(SUN, new THREE.Vector3(), new THREE.Vector3(0, 1, 0)); inv.copy(lt).invert();
  const tick = dt => {
    time.value += dt; let x = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x, y = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) - joy.y; if (!on) x = y = 0;
    const st = look.yaw, dx = Math.sin(st) * y - Math.cos(st) * x, ds = Math.cos(st) * y + Math.sin(st) * x; me.step(dt, dx, ds, keys.ShiftLeft || keys.ShiftRight || Math.hypot(joy.x, joy.y) > .92, on && keys.Space, -Math.sin(look.pitch - .08) * y, on && keys.KeyC); if (document.body.classList.contains('fly') !== me.fly) { document.body.classList.toggle('fly', me.fly); $('#bfly').textContent = me.fly ? 'Land' : 'Fly'; } if (!me.fly) look.pitch = Math.max(-.25, look.pitch);
    ext += ((me.fly ? 2.2 + me.vel.length() * .07 : 0) - ext) * Math.min(1, dt * 3); const D = look.dist + ext, fv = 50 + Math.min(16, me.fly ? me.vel.length() * .42 : 0); if (!fixed && Math.abs(cam.fov - fv) > .05) { cam.fov += (fv - cam.fov) * Math.min(1, dt * 3); cam.updateProjectionMatrix(); }
    const a = -me.s / R, p = me.root.position, w = look.yaw + a; tgt.set(p.x, p.y + 1.45, p.z); const cp = Math.cos(look.pitch), sd = .42; want.set(tgt.x - Math.sin(w) * cp * D - Math.cos(w) * sd, tgt.y + Math.sin(look.pitch) * D + .1, tgt.z - Math.cos(w) * cp * D + Math.sin(w) * sd);
    let q = toStreet(want.x, want.z); if (me.u < X.compound && me.y < 2 && q.u > X.compound - .5 && want.y < 6) { at(X.compound - .5, q.s, q); want.x = q.x; want.z = q.z; }
    for (let k = 1; k <= 10; k++) { const t = k / 10, c = toStreet(tgt.x + (want.x - tgt.x) * t, tgt.z + (want.z - tgt.z) * t), h = tgt.y + (want.y - tgt.y) * t, b = c.u > 36.2 && c.u < 57 && blocks.find(b => Math.abs(b.s - c.s) < b.W / 2 + .8); if (b && h < b.H + 1.5) { want.lerpVectors(tgt, want, Math.max(.12, t - .1)); break; } }
    q = toStreet(want.x, want.z); want.y = Math.max(q.u < X.wallOut ? -2.9 : .3, want.y);
    if (fixed) { cam.position.set(...fixed[0]); cam.lookAt(...fixed[1]); } else { first ? cam.position.copy(want) : cam.position.lerp(want, 1 - Math.exp(-dt * 12)); first = false; cam.lookAt(tgt.x - Math.cos(w) * sd, tgt.y, tgt.z + Math.sin(w) * sd); }
    traffic(dt, cam, me); people(dt, cam, me, time.value);
    if (frame++ % 2 && !fixed) return;            // shadows refresh every second frame
    ren.shadowMap.needsUpdate = true; cam.getWorldDirection(f); f.y = 0; f.normalize().multiplyScalar(SH * .72).add(cam.position); f.y = 0; const tx = 2 * SH / 4096; f.applyMatrix4(inv); f.x = Math.round(f.x / tx) * tx; f.y = Math.round(f.y / tx) * tx; f.applyMatrix4(lt); sun.target.position.copy(f); sun.position.copy(f).addScaledVector(SUN, 200); sun.target.updateMatrixWorld();
  };
  window.__real = { cam, me, look, scene, ren, post, sun, at, tick, go, fix: (u, y, s, u2, y2, s2, fov) => { const a = at(u, s, {}), b = at(u2, s2, {}); fixed = [[a.x, y, a.z], [b.x, y2, b.z]]; if (fov) { cam.fov = fov; cam.updateProjectionMatrix(); } }, free: () => { fixed = null; } };
  for (let i = 0; i < 90; i++) tick(.05); ren.compile(scene, cam); $('#msg').remove(); document.body.classList.add('ready'); let last = performance.now(), n = 0;
  ren.setAnimationLoop(() => { const now = performance.now(), dt = Math.min(.05, (now - last) / 1000); avg = avg * .96 + (now - last) * .04; last = now; tick(dt); post.render(scene, cam, time.value); if (++n % 150 === 0 && !window.__still) { if (avg > 19.5 && scale > .6) { scale = Math.max(.6, scale - .1); fit(); } } window.__ms = avg; window.__scale = scale; });
};
start().catch(e => { console.error(e); say('Could not load the street: ' + e.message); });
