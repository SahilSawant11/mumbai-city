import * as THREE from 'three';
// Collects quads with explicit normals, metre UVs and vertex colours
export class Geo {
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
  build() {
    const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.Float32BufferAttribute(a, n);
    g.setAttribute('position', f(this.p, 3)); g.setAttribute('normal', f(this.n, 3)); g.setAttribute('uv', f(this.t, 2)); g.setAttribute('color', f(this.c, 3));
    g.setIndex(this.i); return g;
  }
}
export const col = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
export const mesh = (geo, mat, cast = true, recv = true) => { const m = new THREE.Mesh(geo.build ? geo.build() : geo, mat); m.castShadow = cast; m.receiveShadow = recv; return m; };
