// The numbers that rise from a fight stay readable: they never lie on each other while there is room, and small gains are added up.
import test from 'node:test';
import assert from 'node:assert/strict';
import { meet, partner, place, rise } from '../src/ui/floats.js';

const ROOM = { left: 24, right: 1576, top: 204, bottom: 876 };
const one = (x, y, text = '12', size = 30, more = {}) => ({ x, y, from: { x, y }, text, size, wide: text.length * size * .5, t: 0, life: .9, kind: null, ...more });
/** Where one is after another dt seconds. */
const box = (f, dt) => { const y = f.y - rise(Math.min(1, (f.t + dt) / f.life)); return { l: f.x - f.wide / 2, r: f.x + f.wide / 2, t: y - f.size * .4, b: y + f.size * .4 }; };
const touch = (a, b) => a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b;

test('fourteen numbers from one spot in half a second never lie on each other', () => {
  const floats = [];
  for (let i = 0; i < 14; i++) {
    for (const f of floats) f.t += .04;
    const f = one(620, 420, ['7', '14', '+9', 'stunned', '31'][i % 5], [30, 44, 30, 34, 58][i % 5]);
    floats.push(Object.assign(f, place(floats, f, ROOM)));
  }
  for (let dt = 0; dt < .9; dt += .02) floats.forEach((a, i) => floats.slice(i + 1).forEach(b => {
    if (a.t + dt < a.life && b.t + dt < b.life) assert.ok(!touch(box(a, dt), box(b, dt)), `${a.text} and ${b.text} after ${dt.toFixed(2)}s`);
  }));
});

test('a number with nothing in its way comes up where it belongs', () => {
  assert.deepEqual(place([], one(700, 500), ROOM), { x: 700, y: 500 });
  const far = one(1100, 500);
  assert.equal(meet(one(700, 500), far), false);
  assert.deepEqual(place([far], one(700, 500), ROOM), { x: 700, y: 500 });
});

test('nothing rises out of the window or into the bars', () => {
  for (const [x, y] of [[0, 0], [1600, 0], [0, 900], [1600, 900], [800, 100]]) {
    const f = one(x, y, 'protected', 24), at = place([], f, ROOM);
    assert.ok(at.x - f.wide / 2 >= ROOM.left && at.x + f.wide / 2 <= ROOM.right, `x ${at.x}`);
    assert.ok(at.y >= ROOM.top && at.y <= ROOM.bottom, `y ${at.y}`);
  }
});

test('a place is found even when everything is full', () => {
  const floats = Array.from({ length: 46 }, (_, i) => one(400 + i % 8 * 30, 300 + Math.floor(i / 8) * 30, '999', 58));
  const at = place(floats, one(500, 400), ROOM);
  assert.ok(Number.isFinite(at.x) && Number.isFinite(at.y));
});

test('only gains of one kind that come up together, close to each other, are added up', () => {
  const f = one(300, 700, '+1', 24, { kind: 'broth 0' });
  assert.equal(partner([f], 'broth 0', { x: 340, y: 720 }), f);
  assert.equal(partner([f], 'charge 0', { x: 340, y: 720 }), undefined, 'another kind');
  assert.equal(partner([f], 'broth 0', { x: 520, y: 700 }), undefined, 'too far');
  assert.equal(partner([{ ...f, t: .5 }], 'broth 0', { x: 300, y: 700 }), undefined, 'too late');
});
