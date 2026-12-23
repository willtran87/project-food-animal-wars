import test from 'node:test';
import assert from 'node:assert/strict';
import { belt } from '../src/mech/belt.js';
import { FRAMES } from '../src/mech/frames.js';

test('a track is a closed belt that touches every wheel and runs backwards along the floor', () => {
  const { loop, links } = FRAMES.boar.track, b = belt(loop), N = 2000, pts = Array.from({ length: N }, (_, i) => b.at(i / N));
  const step = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  for (let i = 0; i < N; i++) assert.ok(Math.abs(step(pts[i], pts[(i + 1) % N]) - b.length / N) < b.length / N * .02, `a jump at ${i}`); // even speed, no gaps
  for (const [y, z, r] of loop) assert.ok(Math.abs(Math.min(...pts.map(p => Math.hypot(p[0] - y, p[1] - z))) - r) < .01);
  const low = Math.min(...pts.map(p => p[1])), floor = pts.filter(p => p[1] < low + .001);
  assert.ok(floor.length > N * .2 && floor.every(p => Math.abs(Math.cos(p[2]) - 1) < 3e-3)); // forwards is towards -y, so the links on the floor go towards +y
  assert.ok(Math.abs(b.length / links - .29) < .015, `links ${b.length / links} m apart`); // as long as one link of the model
});
