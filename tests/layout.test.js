import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COLS, ROWS } from '../src/core/grid.js';
import { fill, outline, slotFor, used, ZOOM } from '../src/mech/framing.js';
import { PACKS, build } from '../src/mech/packs.js';

const room = { up: 322, down: 372, side: 770, feet: 500 };
const mech = (x, top, bottom, half) => [{ x: x - half, y: top }, { x: x + half, y: bottom, low: true }];
const placed = (points, { zoom, lift }) => points.map(p => ({ ...p, x: p.x * zoom, y: p.y * zoom + lift }));

test('the mechs fill the room between the bars and the buttons, and stay inside it', () => {
  for (const [name, points] of Object.entries({
    small: [...mech(-300, 150, -200, 110), ...mech(300, 120, -210, 110)], usual: [...mech(-300, 240, -200, 130), ...mech(300, 200, -210, 130)],
    tall: [...mech(-300, 420, -220, 130), ...mech(300, 200, -210, 130)], broad: [...mech(-400, 240, -200, 300), ...mech(400, 200, -210, 300)],
  })) {
    const shot = fill(points, room), at = placed(points, shot);
    assert.ok(shot.zoom >= ZOOM[0] && shot.zoom <= ZOOM[1], name);
    assert.ok(at.every(p => p.y <= room.up + 1 && p.y >= -room.down - 1), `${name}: behind the bars or the buttons`);
    const over = room.up - Math.max(...at.map(p => p.y)), under = room.down + Math.min(...at.map(p => p.y));
    assert.ok(Math.abs(over - under) < 1, `${name}: not in the middle`);
  }
  assert.ok(fill([...mech(-300, 420, -220, 130)], room).zoom > 1, 'a tall mech uses the height');
  assert.ok(fill(mech(300, 240, -200, 130), room).zoom < fill(mech(300, 240, -200, 130), { ...room, feet: 700 }).zoom, 'smaller racks leave more room');
});

test('a few points of a shape are enough to know its size', () => {
  const n = 5000, xyz = Array.from({ length: n }, (_, i) => [Math.sin(i) * 2, Math.cos(i * 1.7), Math.sin(i * .3) * 3]);
  const shape = { attributes: { position: { count: n, getX: i => xyz[i][0], getY: i => xyz[i][1], getZ: i => xyz[i][2] } } }, points = outline(shape);
  assert.ok(points.length <= 18);
  [2, 1, 3].forEach((size, axis) => assert.ok(Math.max(...points.map(p => p[axis])) > size * .97 && Math.min(...points.map(p => p[axis])) < -size * .97));
  assert.equal(outline(shape), points, 'it is looked at only once');
});

test('the racks in battle show everything that is packed, and no slot is smaller than before', () => {
  for (const id of Object.keys(PACKS)) {
    const { items } = build(id), part = used(items), size = slotFor([part]);
    assert.ok(part.x0 >= 0 && part.y0 >= 0 && part.x0 + part.w <= COLS && part.y0 + part.h <= ROWS, id);
    assert.ok(items.every(it => it.x >= part.x0 && it.y >= part.y0 && it.x < part.x0 + part.w && it.y < part.y0 + part.h), id);
    assert.ok(size >= 40, `${id}: ${size}`);
  }
  assert.ok(slotFor([{ w: 7, h: 2 }]) > slotFor([{ w: COLS, h: ROWS }]));
  assert.equal(slotFor([{ w: 7, h: 2 }, { w: COLS, h: ROWS }]), slotFor([{ w: COLS, h: ROWS }]), 'both sides use the same size');
  assert.equal(slotFor([{ w: 7, h: 2 }, { w: COLS, h: ROWS }], { w: 360, h: 350, cell: 60 }), 40, 'the report has a room of its own for each pack');
});
