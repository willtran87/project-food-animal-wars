import test from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS, RECIPES, CLASSES } from '../src/data/items.js';
import { ATLAS, ICONS, PX } from '../src/data/atlas.js';
import { COLS, ROWS, shape, cellsOf, test as check, starLinks, fusions, contents, floating, findSpot } from '../src/core/grid.js';
import { describe, STATUS } from '../src/core/text.js';

const it = (uid, id, x, y, r = 0) => ({ uid, id, x, y, r, gl: [] });
const floor = [it(1, 'crate', 0, 0), it(2, 'crate', 2, 0), it(3, 'crate', 0, 2), it(4, 'crate', 2, 2)];

test('turning an item swaps its width and height and keeps every cell and star', () => {
  for (const id in ITEMS) {
    const a = shape(id, 0), b = shape(id, 1);
    assert.equal(a.cells.length, b.cells.length, id);
    assert.equal(a.stars.length, b.stars.length, id);
    assert.deepEqual([a.w, a.h], [b.h, b.w], id);
  }
});

test('gear needs a rack under every cell and reports what it would bump', () => {
  assert.ok(check(floor, it(9, 'plating', 0, 0)).ok);
  assert.ok(check(floor, it(9, 'plating', 3, 0)).unsupported);
  const full = [...floor, it(5, 'buckler', 0, 0)];
  assert.deepEqual(check(full, it(9, 'whetstone', 1, 1)).hits.map(h => h.id), ['buckler']);
  assert.equal(floating([it(5, 'buckler', 6, 4)]).length, 1);
});

test('racks may not overlap or leave the bench', () => {
  assert.ok(!check(floor, it(9, 'crate', 1, 1)).ok);
  assert.ok(!check(floor, it(9, 'crate', COLS - 1, ROWS - 1)).ok);
  assert.ok(check(floor, it(9, 'crate', 4, 0)).ok);
});

test('one neighbour fills only one star of an item', () => {
  const host = Object.values(ITEMS).find(d => d.type !== 'bag' && shape(d.id).stars.length > 2);
  const h = it(5, host.id, 1, 1), stars = shape(host.id).stars;
  const s = stars[0], links = starLinks([...floor, h, it(6, 'whetstone', 1 + s.x, 1 + s.y)], h);
  assert.equal(links.length, stars.length);
  assert.ok(links.filter(l => l.item?.uid === 6).length <= 1);
});

test('recipe parts fuse only when touching, and held gear never fuses', () => {
  const [a, b] = RECIPES.find(r => r.out === 'urchinshield').parts;
  const near = [...floor, it(5, a, 0, 0), it(6, b, 2, 0)], far = [...floor, it(5, a, 0, 0), it(6, b, 3, 3)];
  assert.deepEqual(fusions(near).map(f => f.out), ['urchinshield']);
  assert.equal(fusions(far).length, 0);
  near.at(-1).hold = true;
  assert.equal(fusions(near).length, 0);
});

test('a rack carries only what is fully inside it', () => {
  const inside = it(5, 'whetstone', 0, 0), over = it(6, 'plating', 1, 1);
  assert.deepEqual(contents([...floor, inside, over], floor[0]).map(i => i.uid), [5]);
});

test('findSpot returns a legal place or nothing', () => {
  const s = findSpot(floor, it(9, 'plating', 0, 0));
  assert.ok(check(floor, { ...it(9, 'plating', 0, 0), ...s }).ok);
  assert.ok(!findSpot([it(1, 'crate', 0, 0)], it(9, 'plating', 0, 0)));
});

test('every item has art in four rotations, and a readable tooltip', () => {
  for (const [id, d] of Object.entries(ITEMS)) {
    assert.equal(ATLAS[id]?.length, 4, `${id} art`);
    for (let r = 0; r < 4; r++) assert.deepEqual(ATLAS[id][r].slice(2), [shape(id, r).w * PX, shape(id, r).h * PX], `${id} size at ${r}`);
    assert.ok(d.name && d.cost >= 0 && cellsOf(it(1, id, 0, 0)).length, id);
    for (const [, text] of describe(id)) {
      assert.doesNotMatch(text, /undefined|NaN|\[object/, `${id}: ${text}`);
      for (const [, k] of text.matchAll(/\{(\w+)\}/g)) assert.ok((k === 'star' || STATUS[k]) && ICONS.includes(k), `${id} uses {${k}}`);
    }
    if (d.recipe) d.recipe.forEach(p => assert.ok(ITEMS[p], `${id} part ${p}`));
  }
  for (const c of Object.values(CLASSES)) [...c.packs.flat().map(p => p[0]), ...c.cores].forEach(id => assert.ok(ITEMS[id], id));
});
