import test from 'node:test';
import assert from 'node:assert/strict';
import { toss, slide, press, pop } from '../src/ui/flight.js';

const numbers = f => f.transform.match(/-?[\d.]+/g).map(Number);

test('a path starts where the item was seen and ends at rest', () => {
  for (const way of [{ dx: -400, dy: -550, scale: 1.4, turn: 90 }, { dx: 300, dy: 200, scale: .5, turn: -90 }, { dx: 0, dy: -96 }, { dx: 12, dy: 0 }]) {
    for (const [name, { frames, ms, land }] of Object.entries({ toss: toss(way), drop: toss(way, { lift: 0, spin: 0 }), stop: toss(way, { stop: true }), slide: slide(way), press: press(way) })) {
      const [x, y, , , turn] = numbers(frames[0]);
      assert.ok(Math.abs(x - way.dx) < .2 && Math.abs(y - way.dy) < .2 && Math.abs(turn - (way.turn || 0)) < .2, `${name} starts at ${frames[0].transform}`);
      assert.deepEqual(numbers(frames.at(-1)), [0, 0, 1, 1, 0], name);
      assert.ok(ms > 0 && ms < 1600 && land > 0 && land <= ms, `${name} takes ${ms} ms`);
    }
  }
});

test('the moments of a path are in order, and nothing in it is out of range', () => {
  for (let i = 0; i < 400; i++) {
    const way = { dx: (i * 73) % 1500 - 750, dy: (i * 131) % 1200 - 600, scale: .4 + (i % 9) * .3, turn: (i % 4) * 90 - 180 };
    for (const { frames } of [toss(way), toss(way, { lift: i % 60, spin: i % 30, stop: i % 2 === 0 }), pop()]) {
      let last = 0;
      for (const f of frames) {
        assert.ok(numbers(f).every(Number.isFinite) && !f.transform.includes('NaN'), f.transform);
        if (f.offset === undefined) continue;
        assert.ok(f.offset >= last && f.offset <= 1, `${f.offset} after ${last}`);
        last = f.offset;
      }
    }
  }
});
