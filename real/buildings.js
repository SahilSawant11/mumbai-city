import * as THREE from 'three';
import { Geo, col } from './mesh.js';
import { rng } from './layout.js';

// Marine Drive Art Deco: rounded corners, ribbon windows, curved balconies, eyebrow slabs, a stepped tower over the door.
// Local frame: x along the street, z towards the sea, front face at z = D/2.
const PAINT = [['#e6d3a3', '#f0e8d6', '#9b6650'], ['#ddd8ca', '#f1ede3', '#6f8085'], ['#e0bf8a', '#eee2cb', '#8d6149'], ['#ccd2b8', '#ece8d8', '#68806d'], ['#e2bfa4', '#f0e5d6', '#9a6258'], ['#c6d2cf', '#eeeae0', '#a37c52']];
const HANG = ['#23272a', '#1b1f22', '#2b2c2b', '#6f6656', '#837b6c', '#565e60', '#5d3f35', '#3d4c4b', '#908874'];

export const makeBuilding = ({ W = 30, D = 18, floors = 6, style = 0, seed = 1, near = true }) => {
  const r = rng(seed * 977 + 13), P = new Geo(), G = new Geo(), M = new Geo(), [base, trim, accent] = PAINT[style % PAINT.length].map(col);
  const pick = a => a[r() * a.length | 0], GH = 4.4, FH = 3.3, H = GH + floors * FH, rc = 4.6;
  // outline: up the left side, round the corner, along the front, round, back down the right side
  const pts = [[-W / 2, -D / 2, -1, 0]], N = near ? 9 : 4;
  for (let i = 0; i <= N; i++) { const a = Math.PI - i / N * Math.PI / 2; pts.push([-W / 2 + rc + Math.cos(a) * rc, D / 2 - rc + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]); }
  for (let i = 0; i <= N; i++) { const a = Math.PI / 2 - i / N * Math.PI / 2; pts.push([W / 2 - rc + Math.cos(a) * rc, D / 2 - rc + Math.sin(a) * rc, Math.cos(a), Math.sin(a)]); }
  pts.push([W / 2, -D / 2, 1, 0]);
  const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = cum[cum.length - 1], cL = [cum[1], cum[1 + N]], cR = [cum[2 + N], cum[2 + 2 * N]], mid = (cL[1] + cR[0]) / 2;
  const on = t => { t = Math.max(0, Math.min(L, t)); let i = 1; while (i < cum.length - 1 && cum[i] < t - 1e-6) i++; const a = pts[i - 1], b = pts[i], k = (t - cum[i - 1]) / (cum[i] - cum[i - 1] || 1), nx = a[2] + (b[2] - a[2]) * k, nz = a[3] + (b[3] - a[3]) * k, l = Math.hypot(nx, nz); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, nx / l, nz / l]; };
  // a strip that follows the outline: t0..t1 along, y0..y1 up, o0..o1 outwards
  const band = (g, t0, t1, y0, y1, o0, o1, c) => {
    if (t1 - t0 < .004) return;
    const T = [t0, ...cum.filter(q => q > t0 + .01 && q < t1 - .01), t1].map(t => [t, ...on(t)]), at = (q, o, y) => [q[1] + q[3] * o, y, q[2] + q[4] * o];
    for (let i = 1; i < T.length; i++) {
      const a = T[i - 1], b = T[i], na = [a[3], 0, a[4]], nb = [b[3], 0, b[4]];
      g.quad(at(a, o1, y0), at(b, o1, y0), at(b, o1, y1), at(a, o1, y1), [na, nb, nb, na], [[a[0], y0], [b[0], y0], [b[0], y1], [a[0], y1]], c);
      if (o1 - o0 > .015) {
        g.quad(at(a, o1, y1), at(b, o1, y1), at(b, o0, y1), at(a, o0, y1), [0, 1, 0], [[a[0], o1], [b[0], o1], [b[0], o0], [a[0], o0]], c);
        g.quad(at(a, o0, y0), at(b, o0, y0), at(b, o1, y0), at(a, o1, y0), [0, -1, 0], [[a[0], o0], [b[0], o0], [b[0], o1], [a[0], o1]], c);
      }
    }
    if (o1 - o0 > .015) for (const [q, s] of [[T[0], -1], [T[T.length - 1], 1]]) {
      const n = [q[4] * s, 0, -q[3] * s], A = [at(q, o0, y0), at(q, o1, y0), at(q, o1, y1), at(q, o0, y1)], u = [[o0, y0], [o1, y0], [o1, y1], [o0, y1]];
      s < 0 ? g.quad(...A, n, u, c) : g.quad(A[1], A[0], A[3], A[2], n, [u[1], u[0], u[3], u[2]], c);
    }
  };
  const IN = -.24;
  const pane = (t0, t1, y0, y1, n) => {          // recessed glass with aluminium or timber frames
    const w = (t1 - t0) / n, fc = r() < .5 ? col('#d8d4ca') : r() < .5 ? col('#5a3d2a') : col('#8b8d8c');
    for (let i = 0; i < n; i++) {
      const open = near && r() < .12, h = r() < .25 ? y0 + (y1 - y0) * (.35 + r() * .4) : y0;
      band(G, t0 + i * w, t0 + (i + 1) * w, y0, y1, IN, IN + .01, col(open ? '#0d0f10' : pick(HANG)));
      if (h > y0 && near) band(M, t0 + i * w + .04, t0 + (i + 1) * w - .04, h, y1 - .05, IN + .005, IN + .02, col(pick(['#b9b09c', '#8d9596', '#a08a6a'])));
      if (near) band(M, t0 + i * w - .025, t0 + i * w + .025, y0, y1, IN, IN + .07, fc);
    }
    if (near) { band(M, t0, t1, y0, y0 + .05, IN, IN + .08, fc); band(M, t0, t1, y1 - .05, y1, IN, IN + .08, fc); band(M, t0, t1, y0 + (y1 - y0) * .72, y0 + (y1 - y0) * .72 + .04, IN, IN + .06, fc); }
  };
  const wall = (t0, t1, y, h, ops, sill, head, c = base) => {   // wall with real openings
    band(P, t0, t1, y, y + sill, IN, 0, c); band(P, t0, t1, y + head, y + h, IN, 0, c); let q = t0;
    for (const [a, b, n, bl] of ops) {
      if (a > q) band(P, q, a, y + sill, y + head, IN, 0, c); q = b; pane(a, b, y + sill, y + head, n);
      if (near) band(P, a - .08, b + .08, y + sill - .09, y + sill, -.02, .09, trim);
      if (bl !== 0) band(P, a - .25, b + .25, y + head + .06, y + head + .15, -.02, bl || .55, trim);
    }
    if (q < t1) band(P, q, t1, y + sill, y + head, IN, 0, c);
  };
  const balcony = (t0, t1, y, o, kind) => {
    band(P, t0, t1, y - .12, y + .05, 0, o, trim);
    if (kind === 0) { band(P, t0, t1, y + .05, y + .88, o - .12, o - .01, base); band(P, t0, t1, y + .88, y + .97, o - .17, o + .05, trim); if (near) for (const h of [.28, .48, .68]) band(P, t0 + .05, t1 - .05, y + h, y + h + .06, o - .02, o + .025, accent); }
    else {
      const ic = col('#3c3f3f'); for (const h of near ? [.18, .46, .74, .98] : [.5, .98]) band(M, t0, t1, y + h, y + h + .035, o - .07, o - .03, ic);
      if (near) { const n = Math.round((t1 - t0) / .9); for (let i = 0; i <= n; i++) { const t = t0 + .03 + (t1 - t0 - .06) * i / n; band(M, t - .018, t + .018, y + .05, y + 1, o - .07, o - .03, ic); } }
      else band(M, t0, t1, y + .1, y + .95, o - .07, o - .05, col('#6a6a66'));
    }
    for (const [a, b] of [[t0, t0 + .1], [t1 - .1, t1]]) band(P, a, b, y + .05, y + .92, 0, o - .02, base);
  };
  const ac = (t, y) => {                          // split AC outdoor unit on its bracket
    const [x, z, nx, nz] = on(t), c = col(pick(['#cfcdc4', '#bdbab0', '#d6d3cb'])); band(M, t - .42, t + .42, y, y + .58, .1, .42, c);
    const o = .425, k = M.vert([x + nx * o, y + .29, z + nz * o], [nx, 0, nz], [0, 0], col('#1c1d1d')); for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI * 2; M.vert([x + nx * o + nz * Math.cos(a) * .22, y + .29 + Math.sin(a) * .22, z + nz * o - nx * Math.cos(a) * .22], [nx, 0, nz], [0, 0], col('#2b2c2c')); if (i) M.i.push(k, k + i + 1, k + i); }
    band(M, t - .45, t - .4, y - .06, y, 0, .45, col('#4a4a48')); band(M, t + .4, t + .45, y - .06, y, 0, .45, col('#4a4a48'));
  };
  // ---- body, floor by floor
  const tw = 5.2, t0 = mid - tw / 2, t1 = mid + tw / 2, frontL = [cL[1] + .3, t0], frontR = [t1, cR[0] - .3];
  const spread = (a, b, w, n, gap = 1.1) => { const k = Math.max(1, Math.floor((b - a + gap) / (w + gap))), s = (b - a - k * w) / (k + 1); return Array.from({ length: k }, (_, i) => [a + s + i * (w + s), a + s + i * (w + s) + w, n]); };
  const kind = style % 2, proj = kind ? 1.25 : 1.1;
  for (let f = 0; f < floors; f++) {
    const y = GH + f * FH;
    wall(0, cL[0], y, FH, spread(.4, cL[0] - .4, 1.7, 2), .95, 2.5); wall(cR[1], L, y, FH, spread(cR[1] + .4, L - .4, 1.7, 2), .95, 2.5);
    for (const c of [cL, cR]) { wall(c[0], c[1], y, FH, [[c[0] + .5, c[1] - .5, 5, .9]], .62, 2.62); if (f % (kind ? 1 : 2) === 0) balcony(c[0] - 1.2, c[1] + 1.2, y, proj, kind); }
    wall(cL[1], cL[1] + .3, y, FH, [], .95, 2.5); wall(cR[0] - .3, cR[0], y, FH, [], .95, 2.5);
    for (const [a, b] of [frontL, frontR]) {
      const m = (a + b) / 2, bw = Math.min(3.8, (b - a) * .5); if (b - a < 2) { wall(a, b, y, FH, [], .95, 2.5); continue; }
      const side = spread(a + .2, m - bw / 2 - .3, 1.45, 2).concat([[m - bw / 2, m + bw / 2, 4, 0]], spread(m + bw / 2 + .3, b - .2, 1.45, 2));
      wall(a, b, y, FH, (b - a) > 6 ? side : [[m - bw / 2, m + bw / 2, 3, 0]], .35, 2.55); if ((f + style) % 3 !== 2) balcony(m - bw / 2 - .35, m + bw / 2 + .35, y, 1.05, 1 - kind);
      else band(P, m - bw / 2 - .4, m + bw / 2 + .4, y + 2.68, y + 2.78, 0, .8, trim);
      if (near) for (const q of [a + .75, b - .75]) if (r() < .55) ac(q, y + .05 + r() * .1);
    }
    wall(t0, t1, y, FH, [[mid - 1.1, mid + 1.1, 3, 0]], .5, 2.8);
    if (near) for (const q of spread(1, cL[0] - 1, .9, 1)) if (r() < .5) ac(q[0] - .6, y + .1);
    band(P, 0, L, y - .07, y + .06, 0, .05, trim);
  }
  // tower fins, crown and name
  for (const q of [-2.2, -1.45, 1.45, 2.2]) band(P, mid + q - .16, mid + q + .16, GH - .3, H + 1.6 + (Math.abs(q) < 2 ? .9 : 0), 0, .42, q * q > 4 ? trim : base);
  band(P, t0 + .1, t1 - .1, H, H + 2.2, -1.6, .2, base); band(P, t0, t1, H + 2.2, H + 2.4, -1.7, .5, trim); band(P, mid - 1.5, mid + 1.5, H + 2.4, H + 3.4, -1.3, .25, base); band(P, mid - 1.6, mid + 1.6, H + 3.4, H + 3.55, -1.4, .4, trim); band(P, mid - .7, mid + .7, H + 3.55, H + 4.3, -1, .1, trim);
  if (near) { const [x, z] = on(mid); M.tube([[x, H + 4.3, z - .4, .045], [x, H + 8, z - .4, .025]], 6, col('#55585a')); }
  // roof, parapet, tanks, stair head
  band(P, 0, L, H, H + 1.05, -.2, 0, base); band(P, 0, L, H + 1.05, H + 1.17, -.26, .1, trim); band(P, 0, L, H - .16, H + .02, 0, .7, trim);
  P.quad([-W / 2, H + .05, D / 2 - .2], [W / 2, H + .05, D / 2 - .2], [W / 2, H + .05, -D / 2], [-W / 2, H + .05, -D / 2], [0, 1, 0], [[-W / 2, D / 2], [W / 2, D / 2], [W / 2, -D / 2], [-W / 2, -D / 2]], col('#8b857a'));
  P.box(-3, 2, H, H + 2.7, -D / 2 + 1, -D / 2 + 5, base); P.box(-3.2, 2.2, H + 2.7, H + 2.85, -D / 2 + .8, -D / 2 + 5.2, trim);
  for (let i = 0; i < (near ? 4 : 2); i++) { const x = -W / 2 + 3 + r() * (W - 6), z = -D / 2 + 2 + r() * (D - 9), k = r() < .6 ? col('#17181a') : col('#c9c7be'); if (Math.abs(x) < 4) continue; P.box(x - .8, x + .8, H, H + .9, z - .8, z + .8, col('#97907f')); M.tube([[x, H + .9, z, .72], [x, H + 2.1, z, .72], [x, H + 2.35, z, .5], [x, H + 2.5, z, .22]], near ? 14 : 7, k); }
  P.quad([W / 2, 0, -D / 2], [-W / 2, 0, -D / 2], [-W / 2, H + 1, -D / 2], [W / 2, H + 1, -D / 2], [0, 0, -1], [[W / 2, 0], [-W / 2, 0], [-W / 2, H], [W / 2, H]], base);
  // ---- ground floor
  const dk = trim; band(P, 0, L, 0, .55, 0, .12, col('#8f887b'));
  wall(0, cL[0], 0, GH, spread(.4, cL[0] - .4, 1.8, 3), 1.2, 3.2); wall(cR[1], L, 0, GH, spread(cR[1] + .4, L - .4, 1.8, 3), 1.2, 3.2);
  for (const c of [cL, cR]) wall(c[0], c[1], 0, GH, [[c[0] + .6, c[1] - .6, 5]], 1.1, 3.3);
  wall(cL[1], t0, 0, GH, spread(cL[1] + .3, t0 - .3, 2.1, 3), 1.1, 3.2); wall(t1, cR[0], 0, GH, spread(t1 + .3, cR[0] - .3, 2.1, 3), 1.1, 3.2);
  wall(t0, t1, 0, GH, [[mid - 1.5, mid + 1.5, 4, 0]], .35, 3.2);
  band(P, t0 - .6, t1 + .6, 3.55, 3.95, 0, 3.4, dk); band(P, t0 - .65, t1 + .65, 3.68, 3.8, 3.35, 3.46, accent);
  for (const q of [-2.5, 2.5]) { const [x, z] = on(mid + q); P.tube([[x, 0, z + 3, .2], [x, 3.55, z + 3, .2]], near ? 14 : 6, dk, false); }
  for (let i = 0; i < 2; i++) band(P, t0 + i * .3, t1 - i * .3, i * .17, i * .17 + .17, 0, 2.2 - i * .4, col('#a39c8d'));
  // pipes down the sides, stained where they meet the wall
  if (near) for (const q of [cL[0] - .5, cR[1] + .5, cL[1] + .15, cR[0] - .15, 4, L - 4]) { const [x, z, nx, nz] = on(q), o = .12; M.tube([[x + nx * o, .2, z + nz * o, .055], [x + nx * o, H - .2, z + nz * o, .055]], 6, col(pick(['#6b665c', '#8a857a', '#4d4f4e'])), false); }
  // eaves light line and box grilles on a few windows
  return { plaster: P.build(), glass: G.build(), metal: M.build(), W, D, H, mid: [on(mid)[0], on(mid)[1]] };
};

// Simple towers for the streets behind and the skyline over the water: window grid drawn in the shader
export const towerMaterial = () => {
  const m = new THREE.MeshStandardMaterial({ roughness: .8 });
  m.onBeforeCompile = q => {
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vL,vLN;varying float vId;').replace('#include <begin_vertex>', `#include <begin_vertex>
      {vec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vL=position*sc;vLN=normal;vId=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.073);}`);
    q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL,vLN;varying float vId;float gG;float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}')
      .replace('#include <color_fragment>', `#include <color_fragment>
      {float a=abs(vLN.x)>.5?vL.z:vL.x,w=1.-step(.5,abs(vLN.y)),bw=2.2+vId*1.6;vec2 c=vec2(a/bw+40.,vL.y/3.3),f=fract(c),i=floor(c);float aw=fwidth(c.x)+fwidth(c.y),k=1.-smoothstep(.25,.9,aw);
      float r=step(vId,.45),win=r>.5?smoothstep(.30,.34,f.y)*smoothstep(.86,.82,f.y):smoothstep(.2,.24,f.x)*smoothstep(.8,.76,f.x)*smoothstep(.28,.32,f.y)*smoothstep(.84,.8,f.y);
      win=mix(.36,win,k)*w;gG=win;vec3 g=mix(vec3(.05,.06,.065),vec3(.22,.21,.18),step(.72,hh(i+vId*50.)));diffuseColor.rgb*=.82+.3*hh(vec2(floor(a*.4),vId*9.));diffuseColor.rgb=mix(diffuseColor.rgb,g,win);
      diffuseColor.rgb*=mix(1.,.72,w*smoothstep(.92,1.,f.y)*k);}`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(.85,.12,gG);');
  };
  return m;
};
