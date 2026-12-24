// Slopes of small waves, as a tile that repeats: red and green hold the slope along x and z. Each wave fits the tile a whole number of
// times both ways, so all the angles it needs are in one short table: two million cosines would stop the page for half a second.
export const SIZE = 256;

/** The pixels of the tile, four bytes each. */
export function swell() {
  const data = new Uint8Array(SIZE * SIZE * 4), slopes = new Float64Array(SIZE * SIZE * 2);
  let seed = 77; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const cos = Float64Array.from({ length: SIZE }, (_, i) => Math.cos(i / SIZE * 2 * Math.PI)), sin = cos.map((_, i) => Math.sin(i / SIZE * 2 * Math.PI));
  for (let n = 0; n < 34; n++) {
    const a = rnd() * 6.283, f = 2 + rnd() ** 1.6 * 20, u = Math.round(Math.cos(a) * f), v = Math.round(Math.sin(a) * f);
    if (!u && !v) continue;
    const q = rnd() * 6.283, l = Math.hypot(u, v), k = l ** -.55, c = Math.cos(q) * k, s = Math.sin(q) * k, x = u / l, z = v / l;
    for (let j = 0, p = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++, p += 2) {
      const at = (u * i + v * j) & (SIZE - 1), slope = cos[at] * c - sin[at] * s;
      slopes[p] += slope * x; slopes[p + 1] += slope * z;
    }
  }
  for (let p = 0, o = 0; p < slopes.length; p += 2, o += 4) {
    data[o] = Math.max(0, Math.min(255, 128 + slopes[p] * 22));
    data[o + 1] = Math.max(0, Math.min(255, 128 + slopes[p + 1] * 22));
    data[o + 3] = 255;
  }
  return data;
}
