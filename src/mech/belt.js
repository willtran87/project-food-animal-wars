// The path of a tank track. No 3D library, so that it can be tested on its own.

/** A belt pulled tight round wheels [along, up, radius]. Returns its length and at(t), t from 0 to 1: along, up and direction. The same sum as in tools/blender/mech/boar.py. */
export function belt(wheels) {
  const n = wheels.length, tangent = wheels.map(([y, z, r], i) => {
    const [y1, z1, r1] = wheels[(i + 1) % n];
    return Math.atan2(z1 - z, y1 - y) - Math.PI / 2 + Math.asin((r - r1) / Math.hypot(y1 - y, z1 - z));
  });
  const legs = wheels.flatMap(([y, z, r], i) => {
    const [y1, z1, r1] = wheels[(i + 1) % n], a = tangent[i], b = tangent[(i + 1) % n], full = 2 * Math.PI, turn = ((b - a) % full + full) % full;
    const p = [y + r * Math.cos(a), z + r * Math.sin(a)], q = [y1 + r1 * Math.cos(a), z1 + r1 * Math.sin(a)], L = Math.hypot(q[0] - p[0], q[1] - p[1]), way = Math.atan2(q[1] - p[1], q[0] - p[0]);
    return [{ L, at: k => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, way] }, { L: r1 * turn, at: k => { const e = a + turn * k; return [y1 + r1 * Math.cos(e), z1 + r1 * Math.sin(e), e + Math.PI / 2]; } }];
  });
  const length = legs.reduce((s, l) => s + l.L, 0);
  return { length, at(t) { let s = (t - Math.floor(t)) * length; for (const l of legs) { if (s <= l.L) return l.at(s / l.L); s -= l.L; } return legs[0].at(0); } };
}
