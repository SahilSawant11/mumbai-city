// Marine Drive buildings with real depth, and one material for all their parts (colour alpha: 0 plaster, .5 glass, 1 metal and cloth)
const mdB=[];let mdMat=null;
{class Geo {
  constructor() { this.p = []; this.n = []; this.t = []; this.c = []; this.i = []; }
  get empty() { return !this.i.length; }
  vert(p, n, uv, c) { this.p.push(...p); this.n.push(...n); this.t.push(...uv); this.c.push(...c); return this.p.length / 3 - 1; }
  // corners anticlockwise seen from outside; n may be one normal or four
  quad(a, b, c, d, n, uv, col) {
    const N = n[0].length ? n : [n, n, n, n], k = this.vert(a, N[0], uv[0], col); this.vert(b, N[1], uv[1], col); this.vert(c, N[2], uv[2], col); this.vert(d, N[3], uv[3], col);
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  box(x0, x1, y0, y1, z0, z1, c) {
    const q = this.quad.bind(this);
    q([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], c);
    q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], [[x1, y0], [x0, y0], [x0, y1], [x1, y1]], c);
    q([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], [[z1, y0], [z0, y0], [z0, y1], [z1, y1]], c);
    q([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], [[z0, y0], [z1, y0], [z1, y1], [z0, y1]], c);
    q([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [[x0, z1], [x1, z1], [x1, z0], [x0, z0]], c);
    q([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], c);
  }
  // tube along points [x,y,z,r]
  tube(P, seg, c, cap = true) {
    const base = this.p.length / 3, v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(); let len = 0;
    P.forEach((q, i) => {
      const o = P[Math.max(0, i - 1)], e = P[Math.min(P.length - 1, i + 1)]; v.set(e[0] - o[0], e[1] - o[1], e[2] - o[2]).normalize();
      a.set(Math.abs(v.y) > .9 ? 1 : 0, Math.abs(v.y) > .9 ? 0 : 1, 0).cross(v).normalize(); b.crossVectors(v, a); if (i) len += Math.hypot(q[0] - o[0], q[1] - o[1], q[2] - o[2]);
      for (let j = 0; j <= seg; j++) { const t = j / seg * Math.PI * 2, x = Math.cos(t), y = Math.sin(t), n = [a.x * x + b.x * y, a.y * x + b.y * y, a.z * x + b.z * y]; this.vert([q[0] + n[0] * q[3], q[1] + n[1] * q[3], q[2] + n[2] * q[3]], n, [j / seg * Math.max(.3, q[3] * 6.28), len], c); }
    });
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < seg; j++) { const k = base + i * (seg + 1) + j, m = k + seg + 1; this.i.push(k, k + 1, m + 1, k, m + 1, m); }
    if (cap) { const e = P[P.length - 1], k = this.vert([e[0], e[1], e[2]], [v.x, v.y, v.z], [0, 0], c), m = base + (P.length - 1) * (seg + 1); for (let j = 0; j < seg; j++) this.i.push(m + j, m + j + 1, k); }
  }
}

const col=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]},rng=seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const pack=A=>{const n=A.reduce((s,g)=>s+g.p.length/3,0),m=A.reduce((s,g)=>s+g.i.length,0),P=new Float32Array(n*3),N=new Int8Array(n*4),T=new Float32Array(n*2),C=new Uint8Array(n*4),I=new Uint32Array(m);let v=0,q=0;
  A.forEach((g,k)=>{const c=g.p.length/3;P.set(g.p,v*3);T.set(g.t,v*2);for(let i=0;i<c;i++){for(let j=0;j<3;j++){N[4*(v+i)+j]=Math.round(g.n[3*i+j]*127);C[4*(v+i)+j]=Math.round(g.c[3*i+j]*255)}C[4*(v+i)+3]=k*127}for(let i=0;i<g.i.length;i++)I[q+i]=g.i[i]+v;v+=c;q+=g.i.length});
  const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.BufferAttribute(P,3));o.setAttribute('normal',new THREE.BufferAttribute(N,4,true));o.setAttribute('uv',new THREE.BufferAttribute(T,2));o.setAttribute('aC',new THREE.BufferAttribute(C,4,true));o.setIndex(new THREE.BufferAttribute(I,1));o.computeBoundingSphere();return o};
const PAINT = [['#e6d3a3', '#f0e8d6', '#9b6650'], ['#ddd8ca', '#f1ede3', '#6f8085'], ['#e0bf8a', '#eee2cb', '#8d6149'], ['#ccd2b8', '#ece8d8', '#68806d'], ['#e2bfa4', '#f0e5d6', '#9a6258'], ['#c6d2cf', '#eeeae0', '#a37c52']];
const HANG = ['#23272a', '#1b1f22', '#2b2c2b', '#6f6656', '#837b6c', '#565e60', '#5d3f35', '#3d4c4b', '#908874'];

const makeBuilding = ({ W = 30, D = 18, floors = 6, paint = 0, kind = 0, style = 0, seed = 1, near = true }) => {
  const r = rng(seed * 977 + 13), P = new Geo(), G = new Geo(), M = new Geo(), [base, trim, accent] = PAINT[paint % PAINT.length].map(col);
  const pick = a => a[r() * a.length | 0], GH = 4.2, FH = 3.35, H = GH + floors * FH, rc = Math.min(4.6, W * .17, D * .3);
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
  const proj = kind ? 1.25 : 1.1;
  const bays = [frontL, frontR].flatMap(([a, b]) => { const n = Math.max(1, Math.round((b - a) / 10)); return Array.from({ length: n }, (_, i) => [a + (b - a) * i / n, a + (b - a) * (i + 1) / n]); });
  // what people add: steel window cages, washing on the rails, dish aerials
  const cage = (a, b, y0, y1) => { const c = col(pick(['#4a4f50', '#6d6a62', '#3b5a55', '#7a7466'])), o = .42; for (const h of [y0, (y0 + y1) / 2, y1]) band(M, a, b, h - .015, h + .015, o - .03, o, c); const n = Math.round((b - a) / .14); for (let i = 0; i <= n; i++) { const t = a + (b - a) * i / n; band(M, t - .008, t + .008, y0, y1, o - .02, o, c); } for (const t of [a, b]) for (const h of [y0, y1]) band(M, t - .015, t + .015, h - .015, h + .015, 0, o, c); band(M, a, b, y0 - .03, y0 - .01, 0, o, c); if (r() < .5) band(M, a - .1, b + .1, y1 + .02, y1 + .05, 0, o + .25, col(pick(['#8c9ea6', '#7a5a48', '#5f7a6c']))); };
  const wash = (a, b, y, o) => { let t = a + .2; while (t < b - .5) { const w = .35 + r() * .55, h = .45 + r() * .5; if (r() < .6) band(M, t, Math.min(b, t + w), y + 1.02 - h, y + 1.04, o + .02, o + .03, col(pick(['#c9c2b4', '#8a3b34', '#3f5f80', '#d0a552', '#5d7f68', '#b7a9b8', '#e2ded4', '#39424f']))); t += w + .08; } };
  for (let f = 0; f < floors; f++) {
    const y = GH + f * FH;
    wall(0, cL[0], y, FH, spread(.4, cL[0] - .4, 1.7, 2), .95, 2.5); wall(cR[1], L, y, FH, spread(cR[1] + .4, L - .4, 1.7, 2), .95, 2.5);
    for (const c of [cL, cR]) { wall(c[0], c[1], y, FH, [[c[0] + .5, c[1] - .5, 5, .9]], .62, 2.62); if (f % (kind ? 1 : 2) === 0) balcony(c[0] - 1.2, c[1] + 1.2, y, proj, kind); }
    wall(cL[1], cL[1] + .3, y, FH, [], .95, 2.5); wall(cR[0] - .3, cR[0], y, FH, [], .95, 2.5);
    for (const [a, b] of bays) {
      const m = (a + b) / 2, bw = Math.min(3.8, (b - a) * .5); if (b - a < 2) { wall(a, b, y, FH, [], .95, 2.5); continue; }
      const side = spread(a + .2, m - bw / 2 - .3, 1.45, 2).concat([[m - bw / 2, m + bw / 2, 4, 0]], spread(m + bw / 2 + .3, b - .2, 1.45, 2));
      wall(a, b, y, FH, (b - a) > 6 ? side : [[m - bw / 2, m + bw / 2, 3, 0]], .35, 2.55); if ((f + style) % 3 !== 2) { balcony(m - bw / 2 - .35, m + bw / 2 + .35, y, 1.05, 1 - kind); if (near && r() < .34) wash(m - bw / 2 - .2, m + bw / 2 + .2, y, 1.05); }
      else band(P, m - bw / 2 - .4, m + bw / 2 + .4, y + 2.68, y + 2.78, 0, .8, trim);
      if (near) { for (const q of [a + .6, b - .6]) if (r() < .42) ac(q, y - .02 + r() * .06 + .12); if (b - a > 6) for (const q of side) if (q[2] === 2 && r() < .2) cage(q[0] - .06, q[1] + .06, y + .3, y + 2.5); }
    }
    wall(t0, t1, y, FH, [[mid - 1.1, mid + 1.1, 3, 0]], .5, 2.8);
    if (near) for (const [a, b] of [[.4, cL[0] - .4], [cR[1] + .4, L - .4]]) for (const q of spread(a, b, 1.7, 2)) { const k = r(); if (k < .28) cage(q[0] - .06, q[1] + .06, y + .9, y + 2.45); else if (k < .62) ac((q[0] + q[1]) / 2, y + .12); }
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
  const dk = trim; band(P, 0, L, -2, .55, 0, .12, col('#8f887b'));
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
  return pack([P, G, M]);
};


var MDK={Geo,pack,col};
mdMat=(k='m')=>mdMat[k]||(mdMat[k]=new THREE.ShaderMaterial({uniforms:U,vertexShader:`attribute vec4 aC;varying vec3 vW,vN;varying vec4 vK;varying vec2 vT;varying float vI;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vK=aC;
  #ifdef USE_INSTANCING
  p=instanceMatrix*p;n=mat3(instanceMatrix)*(n/vec3(dot(instanceMatrix[0].xyz,instanceMatrix[0].xyz),dot(instanceMatrix[1].xyz,instanceMatrix[1].xyz),dot(instanceMatrix[2].xyz,instanceMatrix[2].xyz)));
  #endif
  #ifdef USE_INSTANCING_COLOR
  vK.rgb*=instanceColor;
  #endif
  p=modelMatrix*p;vW=p.xyz;vN=mat3(modelMatrix)*n;vT=uv;vI=fract(modelMatrix[3].x*.137+modelMatrix[3].z*.073);gl_Position=projectionMatrix*viewMatrix*p;}`,
fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT;varying vec3 vW,vN;varying vec4 vK;varying vec2 vT;varying float vI;${FOG}${NOISE}${SHF}${ENV}
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun),c;float dV=length(cameraPosition-vW),nr=1.-smoothstep(40.,140.,dV),y=vT.y,sh=shF(vW+N*.14+vec3(0.,.04,0.)),fy=fract((y-4.2)/3.35),day=1.-smoothstep(.1,.8,uNight);
 if(vK.a>.25&&vK.a<.75){ // glass: a furnished room or a curtain behind a slightly uneven pane
  vec3 T=normalize(vec3(N.z,0.,-N.x)),D=vec3(dot(-V,T),-V.y,max(dot(V,N),.04));vec2 cs=vec2(3.6,3.35),cp=vec2(vT.x,y-4.2)/cs,id=floor(cp),f=fract(cp)*cs;float r1=h2(id+vI*31.),r2=h2(id+7.3+vI*17.),r3=h2(id+3.1+vI*5.),dep=3.2+2.*r2;
  vec3 tt=vec3(((D.x>0.?cs.x:0.)-f.x)/(abs(D.x)<1e-3?1e-3:D.x),((D.y>0.?cs.y:0.)-f.y)/(abs(D.y)<1e-3?1e-3:D.y),dep/D.z);float tm=min(tt.x,min(tt.y,tt.z));vec3 h=vec3(f,0.)+D*tm;
  vec3 wc=mix(vec3(.62,.57,.48),r1<.5?vec3(.45,.58,.56):vec3(.66,.50,.42),r3),rc=tm==tt.y?(D.y>0.?vec3(.72):vec3(.34,.27,.21)):wc;if(tm==tt.z){float a=step(abs(h.x-cs.x*(.3+.4*r2)),.55)*step(abs(h.y-1.9),.4);rc=mix(rc,vec3(.25,.2,.17)+.3*r3,a);rc=mix(rc,vec3(.28,.2,.15),step(h.y,.95)*step(abs(h.x-cs.x*r1),1.));}
  float lit=step(.50,h2(id+11.7+vI*3.)),fall=1./(1.+.35*h.z*h.z);vec3 lamp=r1<.7?vec3(1.,.72,.42):vec3(.85,.95,1.);
  vec3 inn=rc*(uAmb*.55+uSunCol*.10)*fall+rc*.02;vec3 em=rc*lamp*lit*(.55+.45*fall)*uNight;
  float cu=smoothstep(.22,.3,lu(vK.rgb)),fo=.82+.18*sin(vT.x*46.+sin(vT.x*9.)*3.)*nr;vec3 cc=vK.rgb*fo*1.15;inn=mix(inn,cc*(uAmb*.75+uSunCol*.5*sh*max(dot(N,S),0.)),cu);em=mix(em,cc*lamp*lit*uNight*.55,cu);
  vec2 pn=floor(vec2(vT.x/.82,y/.9));vec3 n2=normalize(N+(vec3(h2(pn),h2(pn+3.),h2(pn+5.))-.5)*.035+(vec3(vn(vT*1.7),vn(vT*1.7+9.),0.)-.5)*.02);float nv=max(dot(n2,V),0.),F=.09+.91*pow(1.-nv,4.);vec3 R=reflect(-V,n2);
  float du=.06+.16*vn(vT*vec2(2.,3.))*smoothstep(.2,.9,vn(vT*.7+vI*9.));c=mix(LIN(mix(inn,vec3(.42,.40,.36)*(uAmb+uSunCol*.6*sh),du)),envR(R,S,uNight),F)+LIN(em)*1.5;
  c+=LIN(uSunCol)*pow(max(dot(R,S),0.),700.)*18.*sh*day;gl_FragColor=vec4(c,1.);return;}
 float mt=step(.75,vK.a),wl=1.-smoothstep(.3,.7,abs(N.y));vec3 d=vK.rgb;
 if(mt<.5){vec3 pl=det(tPl,vT/3.1,.64,.35);d*=mix(vec3(1.),pl,.5);float b1=vn(vW.xz*.21+y*.17+vI*40.),b2=vn(vec2(vT.x*.8,y*.6)+vI*20.);d*=.90+.14*b1;d=mix(d,d*vec3(1.05,1.02,.94),smoothstep(.6,.75,b2)*.5);
  float st=vn(vec2(vT.x*5.3,y*.22+vI*8.))*.6+vn(vec2(vT.x*13.,y*.5))*.4,run=smoothstep(.50,.80,st)*smoothstep(.15,1.,fy)*wl;d*=1.-.30*run;d*=1.-.20*smoothstep(.80,1.,fy)*wl;
  d=mix(d,vec3(.34,.32,.28),smoothstep(1.4,0.,y+(st-.5)*1.2)*.45*wl);d*=1.-.28*smoothstep(.6,1.,N.y)*vn(vW.xz*1.3);if(nr>.01)N=normalize(mix(N,bumpW(nPl,vT/3.1,N,.55),nr*wl));}
 float nl=max(dot(N,S),0.),oc=N.y<-.5?.50:mix(.80,1.,clamp(.5+.5*N.y+.3*(1.-fy),0.,1.));
 c=LIN(d*(uAmb*(.84+.24*N.y)*oc+vec3(.02)+uSunCol*(nl*1.45*sh+.10*(1.-abs(N.y))*day)));
 if(mt>.5)c+=envR(reflect(-V,N),S,uNight)*(.04+.4*pow(1.-max(dot(N,V),0.),4.))*.5;
 c+=LIN(d*vec3(1.,.70,.42)*smoothstep(9.,0.,y)*.42*uNight);gl_FragColor=vec4(c,1.);}`}));
var mdBuild=(b,y0)=>{const o={W:b.W,D:b.D,floors:b.fl,paint:b.pl,kind:b.st==='B'?1:0,style:b.k,seed:b.k+3},mk=n=>{const m=new THREE.Mesh(makeBuilding({...o,near:n}),mdMat());m.position.set(b.x,y0,b.z);m.rotation.y=Math.atan2(b.fx,b.fz);m.updateMatrixWorld();scene.add(m);return m};
  const N=mk(true),F=mk(false);N.visible=false;mdB.push({x:b.x,z:b.z,N,F,r:Math.hypot(b.W,b.D)/2});return[N.geometry.index.count/3,F.geometry.index.count/3]};
}
const mdLOD=()=>{const c=cam.position;for(const b of mdB){const d=Math.hypot(b.x-c.x,b.z-c.z,c.y*.6)-b.r,n=d<(b.N.visible?105:95);b.N.visible=n;b.F.visible=!n}};
