// The stretch is laid out in street coordinates and bent onto the curve of the bay.
// u = metres across the road (sea is negative), s = metres along it (+s is south). y is up.
export const R = 1400;
export const HALF = 620;          // road runs this far each way
export const NEAR = 150;          // full detail inside this
export const X = {
  rocksOut: -17, wallOut: -7.6, wallIn: -6.5, promIn: 0,       // sea, parapet, promenade
  roadA: [0.3, 11.1], median: [11.1, 13.9], roadB: [13.9, 24.7],
  footOut: 25, footIn: 28.6, compound: 28.8, face: 37.5,
};
export const ROAD_Y = -0.17;
export const SEA_Y = -3.9;
export const at = (u, s, out = {}) => {
  const a = s / R;
  out.x = (R + u) * Math.cos(a) - R; out.z = (R + u) * Math.sin(a); out.rot = -a; return out;
};
export const toStreet = (x, z) => ({ u: Math.hypot(x + R, z) - R, s: Math.atan2(z, x + R) * R });
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
