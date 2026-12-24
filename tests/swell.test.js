import test from 'node:test';
import assert from 'node:assert/strict';
import { swell, SIZE } from '../src/mech/places/swell.js';

/** The same waves, each cosine worked out where it is needed. */
function slowly() {
  const data = new Uint8Array(SIZE * SIZE * 4), waves = [];
  let seed = 77; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < 34; i++) { const a = rnd() * 6.283, f = 2 + rnd() ** 1.6 * 20, x = Math.round(Math.cos(a) * f), z = Math.round(Math.sin(a) * f); if (x || z) waves.push([x, z, rnd() * 6.283, 1 / Math.hypot(x, z) ** .55]); }
  for (let j = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++) {
    let x = 0, z = 0;
    for (const [u, v, q, k] of waves) { const l = Math.hypot(u, v), c = Math.cos((u * i + v * j) / SIZE * 2 * Math.PI + q) * k; x += c * u / l; z += c * v / l; }
    data.set([128 + x * 22, 128 + z * 22, 0, 255].map(n => Math.max(0, Math.min(255, n))), (j * SIZE + i) * 4);
  }
  return data;
}

test('the table of angles draws the same waves', () => {
  const quick = swell(), slow = slowly();
  assert.equal(quick.length, slow.length);
  assert.ok(quick.every((v, i) => Math.abs(v - slow[i]) <= 1));
  assert.ok(new Set(quick).size > 50); // there are waves at all
});
