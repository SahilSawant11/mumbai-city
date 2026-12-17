import * as THREE from 'three';
import { Geo, col, mesh } from './mesh.js';
import { at, rng, X, HALF, NEAR, ROAD_Y, SEA_Y, R } from './layout.js';
import { NOISE, leafMaterial } from './materials.js';

const O = new THREE.Object3D(), C3 = new THREE.Color(), A = {};
export const place = (u, y, s, yaw = 0, sc = 1) => { at(u, s, A); O.position.set(A.x, y, A.z); O.rotation.set(0, A.rot + yaw, 0); O.scale.setScalar(sc); O.updateMatrix(); return O.matrix; };
export const instances = (geo, mat, list, { cast = true, recv = true, tint, chunk } = {}) => {
  if (chunk) {       // split along the street so what is off screen is not drawn
    const G = new THREE.Group(), B = new Map(); list.forEach(q => { const k = Math.floor(q.elements[14] / chunk); B.has(k) ? B.get(k).push(q) : B.set(k, [q]); });
    for (const l of B.values()) G.add(instances(geo, mat, l, { cast, recv, tint })); return G;
  }
  const m = new THREE.InstancedMesh(geo, mat, Math.max(1, list.length)); m.count = list.length;
  list.forEach((q, i) => { m.setMatrixAt(i, q.isMatrix4 ? q : place(...q)); if (tint) m.setColorAt(i, tint(i, C3)); });
  m.castShadow = cast; m.receiveShadow = recv; if (list.length) m.computeBoundingSphere(); return m;
};
// extrudes a cross-section [[u,y],...] along the street, flat-shaded per face
const sweep = (g, sec, s0, s1, step, c, gap) => {
  const n = Math.round((s1 - s0) / step), P = {}, pt = (u, y, s) => { at(u, s, P); return [P.x, y, P.z]; };
  for (let i = 0; i < n; i++) {
    const a = s0 + i * step, b = a + step; if (gap && gap(a, b)) continue; const cc = typeof c === 'function' ? c(i) : c; let d = 0;
    for (let k = 1; k < sec.length; k++) {
      const [u0, y0] = sec[k - 1], [u1, y1] = sec[k], l = Math.hypot(u1 - u0, y1 - y0), t = -(a + b) / 2 / R, nu = -(y1 - y0) / l, ny = (u1 - u0) / l, N = [nu * Math.cos(t), ny, -nu * Math.sin(t)];
      const fl = Math.abs(ny) > .6, uv = (u, s, q) => fl ? [u, s] : [s, q];
      g.quad(pt(u0, y0, a), pt(u0, y0, b), pt(u1, y1, b), pt(u1, y1, a), N, [uv(u0, a, y0), uv(u0, b, y0), uv(u1, b, y1), uv(u1, a, y1)], cc); d += l;
    }
  }
};

export const buildStreet = (scene, M, plants, time) => {
  const r = rng(42), strip = (u0, u1, y, mat, sub = 1) => { const g = new Geo(); for (let k = 0; k < sub; k++) sweep(g, [[u0 + (u1 - u0) * k / sub, y], [u0 + (u1 - u0) * (k + 1) / sub, y]], -HALF, HALF, 10, [1, 1, 1]); const m = mesh(g, mat, false); scene.add(m); return m; };
  strip(X.promIn, X.footOut, ROAD_Y, M.road); strip(X.wallIn - .1, -.02, 0, M.prom); strip(X.footOut + .25, X.footIn + .3, 0, M.foot);
  const back = new Geo(); sweep(back, [[28.8, -.02], [64, -.02]], -HALF, HALF, 10, [1, 1, 1]); scene.add(mesh(back, M.foot, false));
  const soil = new Geo(); sweep(soil, [[X.median[0] + .2, .06], [X.median[1] - .2, .06]], -HALF, HALF, 10, [1, 1, 1]); scene.add(mesh(soil, M.soil, false));

  // ---- kerbs (faded black and yellow on the median), parapet
  const K = new Geo(), cw = col('#b7b1a4'), yl = col('#b59a52'), bk = col('#3b3935'), gr = col('#a8a297');
  sweep(K, [[-.25, .012], [.02, .012], [.05, -.02], [.07, ROAD_Y]], -HALF, HALF, 1, i => (i % 9 ? cw : gr));
  sweep(K, [[24.92, ROAD_Y], [24.95, -.02], [24.98, .012], [25.25, .012]], -HALF, HALF, 1, i => (i % 7 ? cw : gr));
  sweep(K, [[X.median[0] - .02, ROAD_Y], [X.median[0] + .02, .1], [X.median[0] + .05, .13], [X.median[0] + .25, .13], [X.median[0] + .25, .04]], -HALF, HALF, 1, i => (i % 2 ? yl : bk));
  sweep(K, [[X.median[1] - .25, .04], [X.median[1] - .25, .13], [X.median[1] - .05, .13], [X.median[1] - .02, .1], [X.median[1] + .02, ROAD_Y]], -HALF, HALF, 1, i => (i % 2 ? yl : bk));
  const pw = col('#e6dfd0'), p2 = col('#d6cfc0');
  sweep(K, [[X.wallOut, -4.6], [X.wallOut, .40], [X.wallOut - .06, .42], [X.wallOut - .06, .54], [X.wallOut - .02, .57], [X.wallIn + .04, .57], [X.wallIn + .08, .54], [X.wallIn + .08, .42], [X.wallIn, .40], [X.wallIn, 0]], -HALF, HALF, 5, i => (i % 3 ? pw : p2));
  scene.add(mesh(K, M.conc));

  // ---- tetrapods
  const tetra = n => { const T = new Geo(), tet = [[0, 1, 0], [.943, -.333, 0], [-.471, -.333, .816], [-.471, -.333, -.816]]; tet.forEach(d => T.tube([[0, 0, 0, .42], [d[0] * .55, d[1] * .55, d[2] * .55, .38], [d[0] * 1.12, d[1] * 1.12, d[2] * 1.12, .27], [d[0] * 1.2, d[1] * 1.2, d[2] * 1.2, .2]], n, [1, 1, 1])); return T.build(); };
  const TL = []; for (let s = -HALF; s < HALF; s += 1.35) for (let k = 0; k < 6; k++) {
    const f = (k + r() * .8) / 6, far = Math.abs(s) > 260; if (far && (k + (s * 7 | 0)) % 2) continue; at(-8.6 - f * 8, s + r(), A); O.position.set(A.x, -.95 - f * 3.5 + (r() - .5) * .5, A.z); O.rotation.set(r() * 6, r() * 6, r() * 6); O.scale.setScalar(far ? 1.35 : .95 + r() * .3); O.updateMatrix(); TL.push(O.matrix.clone());
  }
  const tt = { chunk: 60, tint: (i, c) => c.setScalar(.62 + (i * 37 % 100) / 260) }, tf = m => Math.abs(m.elements[14]) > 90; scene.add(instances(tetra(9), M.rock, TL.filter(m => !tf(m)), tt), instances(tetra(5), M.rock, TL.filter(tf), { ...tt, cast: false }));

  // ---- lamp posts with twin arms down the median
  const L = new Geo(), st = col('#7d8285'), dk = col('#3d4042');
  L.tube([[0, .05, 0, .17], [0, 1.1, 0, .16], [0, 1.15, 0, .115], [0, 9.6, 0, .07]], 10, st); L.box(-.28, .28, 0, .16, -.28, .28, col('#8d887d'));
  for (const d of [-1, 1]) { L.tube([[0, 9.1, 0, .05], [d * .8, 9.75, 0, .045], [d * 2.3, 10.05, 0, .04]], 8, st); L.box(d > 0 ? 2.2 : -2.95, d > 0 ? 2.95 : -2.2, 9.98, 10.1, -.16, .16, dk); L.box(d > 0 ? 2.3 : -2.85, d > 0 ? 2.85 : -2.3, 9.965, 9.982, -.12, .12, [1.6, 1.55, 1.4]); }
  const LP = []; for (let s = -HALF + 12; s < HALF; s += 29) LP.push([12.5, .05, s]); scene.add(instances(L.build(), M.metal, LP));
  const Bn = new Geo(); Bn.tube([[0, 0, 0, .24], [0, .75, 0, .27], [0, .78, 0, .25]], 14, col('#31523f')); Bn.tube([[0, .78, 0, .29], [0, .86, 0, .27], [0, .93, 0, .12]], 14, col('#26302b'));
  const BL = []; for (let s = -280; s < 280; s += 37) BL.push([-.9, 0, s + 5]); scene.add(instances(Bn.build(), M.metal, BL));

  // ---- compound walls, gates, railings
  const CW = new Geo(), CR = new Geo(), plots = [];
  for (let s = -HALF + 20, i = 0; s < HALF - 20; s += 37, i++) plots.push({ s, i });
  const tones = ['#d9cfb8', '#cdc8bb', '#cdbb9d', '#c6c8b8', '#d3c0b0', '#bfc5c1'].map(col);
  plots.forEach(({ s, i }) => {
    const c = tones[i % 6], gate = (a, b) => Math.abs((a + b) / 2 - s) < 2.4, u = X.compound;
    sweep(CW, [[u, 0], [u, .95], [u - .06, .98], [u - .06, 1.06], [u + .3, 1.06], [u + .3, .98], [u + .24, .95], [u + .24, 0]], s - 18.5, s + 18.5, .5, c, gate);
    for (let q = -18; q <= 18; q += 3) { if (Math.abs(q) < 2.2) continue; const g = new Geo(); g.box(-.17, .17, 0, 1.5, -.17, .17, c); g.box(-.22, .22, 1.5, 1.6, -.22, .22, col('#cfc7b4')); append(CW, g, place(u + .12, 0, s + q)); }
    for (const q of [-2.6, 2.6]) { const g = new Geo(); g.box(-.3, .3, 0, 2.1, -.3, .3, c); g.box(-.38, .38, 2.1, 2.24, -.38, .38, col('#cfc7b4')); g.box(-.2, .2, 2.24, 2.32, -.2, .2, c); append(CW, g, place(u + .12, 0, s + q)); }
    if (Math.abs(s) < NEAR + 40) for (let q = -18; q <= 18; q += 3) { if (Math.abs(q + 1.5) < 3.4) continue; const g = new Geo(), ic = col('#2f3331'); g.box(-.02, .02, 1.14, 1.18, 0, 3, ic); g.box(-.02, .02, 1.44, 1.48, 0, 3, ic); for (let k = .2; k < 3; k += .16) g.box(-.009, .009, 1.04, 1.56, k - .009, k + .009, ic); append(CR, g, place(u + .12, 0, s + q)); }
    if (Math.abs(s) < NEAR + 40) { const g = new Geo(), ic = col('#3a2f28'); for (const d of [-1, 1]) { for (let k = .08; k < 2.2; k += .14) g.box(-.012, .012, .12, 1.75 + .25 * (k / 2.2), d * k - .012, d * k + .012, ic); g.box(-.02, .02, .14, .2, d > 0 ? .03 : -2.25, d > 0 ? 2.25 : -.03, ic); g.box(-.02, .02, 1.1, 1.16, d > 0 ? .03 : -2.25, d > 0 ? 2.25 : -.03, ic); } append(CR, g, place(u + .12, 0, s)); }
  });
  scene.add(mesh(CW, M.plaster), mesh(CR, M.metal));

  planting(scene, M, plants, time, plots); return { plots };
};
const append = (g, h, m) => {
  const v = new THREE.Vector3(), n3 = new THREE.Matrix3().getNormalMatrix(m), o = g.p.length / 3;
  for (let i = 0; i < h.p.length; i += 3) { v.set(h.p[i], h.p[i + 1], h.p[i + 2]).applyMatrix4(m); g.p.push(v.x, v.y, v.z); v.set(h.n[i], h.n[i + 1], h.n[i + 2]).applyMatrix3(n3).normalize(); g.n.push(v.x, v.y, v.z); }
  g.t.push(...h.t); g.c.push(...h.c); for (const k of h.i) g.i.push(k + o);
};

// ---- coconut palm: every leaflet is its own narrow blade hanging off a drooping midrib
const palm = (seed, near) => {
  const r = rng(seed), H = 8.2 + r() * 2.6, lean = .5 + r() * 1.1, T = new Geo(), P = [], N = near ? 12 : 5;
  const top = t => [lean * t * t, H * t, .25 * Math.sin(t * 3 + seed)];
  for (let i = 0; i <= N; i++) { const t = i / N; P.push([...top(t), .125 + .11 * Math.exp(-t * 9) + .012 * Math.sin(i * 2.4)]); } T.tube(P, near ? 12 : 6, [1, 1, 1]);
  const V = [], Nn = [], Cc = [], I = [], cr = top(1), v = new THREE.Vector3(), d = new THREE.Vector3(), sd = new THREE.Vector3(), up = new THREE.Vector3(), q = new THREE.Vector3(), out = new THREE.Vector3();
  const vert = (p, n, c, a) => { V.push(p.x, p.y, p.z); Nn.push(n.x, n.y, n.z); Cc.push(c[0], c[1], c[2], a); return V.length / 3 - 1; };
  const F = near ? 25 : 15;
  for (let f = 0; f < F; f++) {
    const age = f / F, az = f * 2.39996 + r() * .3, dead = age > .955, el = 1.32 - age * 1.75 + (r() - .5) * .18, len = (3.5 + r() * .9) * (dead ? .8 : 1) * (age < .1 ? .75 : 1), n = near ? 42 : 13, hue = r();
    const g = dead ? [.20, .12, .055] : [.050 + .030 * hue + .035 * age, .098 + .040 * hue + .02 * age, .020 + .010 * hue]; v.set(cr[0], cr[1] + .05, cr[2]); let e = el; const st = len / n, rib = []; let pa = -1;
    for (let i = 0; i <= n; i++) {
      const t = i / n; e -= (1.15 + .5 * age) * (.35 + t) / n * (dead ? .6 : 1.25); d.set(Math.cos(az) * Math.cos(e), Math.sin(e), Math.sin(az) * Math.cos(e)); v.addScaledVector(d, st); sd.set(-Math.sin(az), 0, Math.cos(az)); up.crossVectors(sd, d).normalize(); if (up.y < 0 && e > -1.5) up.negate();
      rib.push(v.clone()); const w = .022 * (1 - t * .85) + .003, c = [.16, .17, .06], a0 = vert(q.copy(v).addScaledVector(sd, w), up, c, 1); vert(q.copy(v).addScaledVector(sd, -w), up, c, 1); if (pa >= 0) I.push(pa, pa + 1, a0 + 1, pa, a0 + 1, a0); pa = a0;
      if (t < .08) continue; const L = .88 * Math.sin(Math.PI * Math.min(1, .18 + t * .86)) ** .7 * (near ? 1 : 1.1), bw = (near ? .052 : .12) * (1 - .3 * t);
      for (const z of [-1, 1]) {
        const dr = .30 + .65 * t + .35 * age + r() * .22 + (dead ? .9 : 0), fw = .55 + .5 * t + (r() - .5) * .12; out.copy(sd).multiplyScalar(z * Math.cos(fw)).addScaledVector(d, Math.sin(fw)); const m1 = q.copy(v).addScaledVector(out, L * .5).addScaledVector(up, .10 * L - dr * L * .13).clone(), m2 = q.copy(v).addScaledVector(out, L * .94).clone(); m2.y -= dr * L * .62;
        const s = new THREE.Vector3().copy(d).multiplyScalar(bw), nn = new THREE.Vector3().copy(up).addScaledVector(out, .35).normalize(), k = .8 + r() * .45, cc = g.map(x => x * k), tip = g.map((x, j) => x * k * [1.35, 1.12, .9][j]);
        const a = vert(q.copy(v), nn, cc, .4), b = vert(q.copy(m1).add(s), nn, cc, 1), c1 = vert(q.copy(m1).sub(s), nn, cc, 1), e1 = vert(m2, nn, tip, 1); I.push(a, b, c1, b, e1, c1);
      }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 4)); g.setIndex(I);
  if (near) for (let i = 0; i < 7; i++) { const a = i * .9, x = cr[0] + Math.cos(a) * .26, z = cr[2] + Math.sin(a) * .26, y = cr[1] - .12 - .1 * (i % 2); T.tube([[x, y + .13, z, .04], [x, y + .06, z, .115], [x, y - .04, z, .125], [x, y - .14, z, .05]], 8, [.75, .8, .3]); }
  return { trunk: T.build(), leaf: g };
};

// a metre of clipped hedge: leaves scattered over a rounded box, most facing out, a few stray shoots on top
const hedge = (count, size) => {
  const r = rng(3), P = [], N = [], U = [], C = [], I = [], n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), p = new THREE.Vector3(), o = new THREE.Vector3();
  for (let i = 0; i < count; i++) {
    const top = r() < .42, sd = r() < .5 ? -1 : 1, stray = r() < .05; if (top) p.set((r() - .5) * .74, .66 + r() * .07 + (stray ? r() * .16 : 0), r() - .5); else p.set(sd * (.34 + r() * .06), r() * .7, r() - .5);
    n.set(top ? p.x * 1.2 : sd, top ? 1 : .25, 0).normalize(); o.copy(n).add(a.set(r() - .5, r() - .5, r() - .5).multiplyScalar(1.5)).normalize(); a.set(r() - .5, r() * .6, r() - .5).cross(o).normalize(); b.crossVectors(o, a); const L = (.030 + r() * .024) * size, W = L * .55, k = P.length / 3, y = r(), g = .75 + .5 * r();
    for (const [x, w] of [[0, -1], [1, -1], [1, 1], [0, 1]]) { const q = p.clone().addScaledVector(a, (x * 2 - 1) * L).addScaledVector(b, w * W); P.push(q.x, q.y, q.z); const m = n.clone().lerp(o, .4).normalize(); N.push(m.x, m.y, m.z); U.push(x, w); C.push((.046 + .035 * y) * g, (.088 + .032 * y) * g, .022 * g, 1); } I.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  const g = new THREE.BufferGeometry(), f = (v, k) => new THREE.Float32BufferAttribute(v, k); g.setAttribute('position', f(P, 3)); g.setAttribute('normal', f(N, 3)); g.setAttribute('uv', f(U, 2)); g.setAttribute('color', f(C, 4)); g.setIndex(I); return g;
};
const planting = (scene, M, plants, time, plots) => {
  const r = rng(5), leaf = leafMaterial(time, { glow: .38 }), low = leafMaterial(time, { sway: .006, glow: .3 }), frond = leafMaterial(time, { sway: .09, glow: .7, shape: 0 }), pin = leafMaterial(time, { shape: 2, glow: .38 });
  const V = [1, 2, 3].map(i => [palm(i * 11, true), palm(i * 11, false)]), PL = V.map(() => [[], []]);
  const put = (u, s, sc) => { const k = r() * 3 | 0, f = Math.abs(s) > NEAR ? 1 : 0; PL[k][f].push(place(u, u < 14 ? .03 : -.02, s, r() * 6.28, sc).clone()); };
  for (let s = -HALF + 5; s < HALF; s += 9.7) if ((s - 12 + HALF) % 29 > 2) put(12.5 + (r() - .5) * .3, s + r() * 2, .72 + r() * .28);
  plots.forEach(({ s }) => { for (const q of [-14, 13.5]) put(31.2 + r(), s + q + r() * 2, .95 + r() * .35); });
  V.forEach((v, k) => v.forEach((p, f) => { scene.add(instances(p.trunk, M.trunk, PL[k][f], { cast: !f, chunk: 70 }), instances(p.leaf, frond, PL[k][f], { cast: !f, chunk: 70 })); }));
  // shade trees in the compounds and along the far footpath
  const TR = { rain: [[], []], small: [[], []], broad: [[], []] };
  plots.forEach(({ s, i }) => { const f = Math.abs(s) > NEAR ? 1 : 0; TR.rain[f].push(place(33.5, 0, s + 18.5 + r() * 2, r() * 6, .82 + r() * .25).clone()); TR.broad[f].push(place(32.6, 0, s - 7.5 + r(), r() * 6, .72 + r() * .2).clone()); if (i % 2) TR.small[f].push(place(27.9, 0, s + 8 + r() * 3, r() * 6, .8 + r() * .2).clone()); });
  for (const k in TR) TR[k].forEach((l, f) => scene.add(instances(plants[k + (f ? 'Far' : '')], k === 'rain' ? pin : leaf, l, { chunk: 70, tint: (i, c) => c.setRGB(.58 + .2 * ((i * 7) % 5) / 5, .66 + .12 * ((i * 3) % 4) / 4, .55) })));
  // clipped hedges on the median and inside the compound walls
  const SH = [];
  const sink = mat4 => SH.push(mat4.clone());
  for (let s = -NEAR - 60; s < NEAR + 60; s += 1) { sink(place(12.5, .1, s, (r() < .5 ? 0 : Math.PI) + (r() - .5) * .06, .92 + r() * .14)); }
  plots.forEach(({ s }) => { if (Math.abs(s) < NEAR + 60) for (let q = -18; q < 18; q++) if (Math.abs(q + .5) > 3) sink(place(29.75, 0, s + q, (r() < .5 ? 0 : Math.PI) + (r() - .5) * .08, 1.35 + r() * .2)); });
  const hg = hedge(900, 1), hf = hedge(300, 1.65), far = m => Math.abs(m.elements[14]) > 75, tn = { chunk: 30, tint: (i, c) => c.setRGB(.8 + (i * 13 % 10) / 28, .85 + (i * 7 % 10) / 34, .8) }, dark = new THREE.MeshStandardMaterial({ color: 0x0b1207, roughness: 1 }), core = new THREE.BoxGeometry(.62, .62, 1.05).translate(0, .33, 0);
  scene.add(instances(hg, low, SH.filter(m => !far(m)), tn), instances(hf, low, SH.filter(far), { ...tn, cast: false }), instances(core, dark, SH, { chunk: 60 }));
  // median hedge past the detailed part
  const H = new Geo(); for (const [a, b] of [[-HALF, -NEAR - 60], [NEAR + 60, HALF]]) sweep(H, [[11.6, .1], [11.7, .65], [12.5, .8], [13.3, .65], [13.4, .1]], a, b, 2, col('#2c3d17')); scene.add(mesh(H, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), false));
};

// ---- the Arabian Sea at four in the afternoon
export const buildSea = (scene, time) => {
  const S = 256, d = new Uint8Array(S * S * 4), r = rng(9), W = Array.from({ length: 46 }, () => { const k = 2 + r() * 15, a = r() * 6.28; return [Math.round(Math.cos(a) * k), Math.round(Math.sin(a) * k), r() * 6.28, 1 / k ** .9]; });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let gx = 0, gy = 0; for (const [a, b, p, m] of W) { const c = Math.cos((a * x + b * y) / S * 6.2832 + p) * m; gx += a * c; gy += b * c; } const i = (y * S + x) * 4; d[i] = 128 + Math.max(-127, Math.min(127, gx * 9)); d[i + 1] = 128 + Math.max(-127, Math.min(127, gy * 9)); d[i + 2] = 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
  const m = new THREE.MeshStandardMaterial({ color: 0x24423f, roughness: .12, metalness: 0 });
  m.onBeforeCompile = q => {
    q.uniforms.tW = { value: t }; q.uniforms.uT = time;
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;uniform sampler2D tW;uniform float uT;float gF;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      {float u=length(vWP.xz+vec2(${R.toFixed(1)},0.))-${R.toFixed(1)},s=atan(vWP.z,vWP.x+${R.toFixed(1)})*${R.toFixed(1)};float sh=smoothstep(-34.,-15.,u);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.115,.075),sh*.7);
      float sw=sin(u*.42-uT*.8+fbm(vec2(s*.06,uT*.05))*7.);float n=fbm(vec2(s*.55,u*.8+uT*.35))*.7+vn(vec2(s*3.1,u*3.6-uT*.9))*.3;
      gF=smoothstep(.52,.74,n+.17*sw+sh*.22-.22)*smoothstep(-26.,-16.5,u);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.66,.68,.64),gF*.85);}`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nfloat wd=length(vWP-cameraPosition);roughnessFactor=mix(mix(.10,.30,smoothstep(30.,900.,wd)),.8,gF);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      {vec2 p=vWP.xz,a=texture2D(tW,p/31.+uT*vec2(.010,.006)).xy*2.-1.,b=texture2D(tW,p.yx/11.-uT*vec2(.017,.011)).xy*2.-1.,c=texture2D(tW,p/3.1+uT*vec2(.05,-.03)).xy*2.-1.;
      float f=1./(1.+wd/260.);vec2 n=(a*.17+b*.12*f+c*.10/(1.+wd/45.))*(.35+.65*f);normal=normalize((viewMatrix*vec4(normalize(vec3(n.x,1.,n.y)),0.)).xyz);}`);
  };
  const g = new THREE.PlaneGeometry(16000, 16000).rotateX(-Math.PI / 2); const w = new THREE.Mesh(g, m); w.position.set(-8000 + 4, SEA_Y, 0); w.receiveShadow = false; scene.add(w);
};
