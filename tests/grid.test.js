import test from 'node:test';
import { outline } from '../src/ui/art.js';
import assert from 'node:assert/strict';
import { ITEMS, RECIPES, CLASSES } from '../src/data/items.js';
import { readFileSync } from 'node:fs';
import { ICONS } from '../src/data/atlas.js';
import { COLS, ROWS, shape, cellsOf, test as check, starLinks, fusions, contents, floating, findSpot, relations, isBag } from '../src/core/grid.js';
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

/** Width and height of a .webp with transparency. */
const size = file => {
  const b = readFileSync(file);
  assert.equal(b.toString('latin1', 12, 16), 'VP8X');
  return [b.readUIntLE(24, 3) + 1, b.readUIntLE(27, 3) + 1];
};
test('every item has art in four rotations, and a readable tooltip', () => {
  for (const [id, d] of Object.entries(ITEMS)) {
    for (let r = 0; r < 4; r++) assert.deepEqual(size(new URL(`../assets/mechs/pack/${id}-${r}.webp`, import.meta.url)), [shape(id, r).w * 128, shape(id, r).h * 128], `${id} size at ${r}`);
    assert.ok(d.name && d.cost >= 0 && cellsOf(it(1, id, 0, 0)).length, id);
    for (const [, text] of describe(id)) {
      assert.doesNotMatch(text, /undefined|NaN|\[object/, `${id}: ${text}`);
      for (const [, k] of text.matchAll(/\{(\w+)\}/g)) assert.ok((k === 'star' || k === 'dia' || STATUS[k]) && ICONS.includes(k), `${id} uses {${k}}`);
    }
    if (d.recipe) d.recipe.forEach(p => assert.ok(ITEMS[p], `${id} part ${p}`));
  }
  for (const c of Object.values(CLASSES)) [...c.packs.flat().map(p => p[0]), ...c.cores].forEach(id => assert.ok(ITEMS[id], id));
});

test('the tile under an item covers exactly its own slots', () => {
  for (const id in ITEMS) for (let r = 0; r < 4; r++) {
    const loops = outline(id, r, 1, 0, 0).split('Z').filter(Boolean).map(l => [...l.matchAll(/Q(\S+) (\S+) /g)].map(m => [+m[1], +m[2]]));
    const area = loops.reduce((sum, p) => sum + p.reduce((a, [x, y], i) => { const [u, v] = p[(i + 1) % p.length]; return a + (x * v - u * y) / 2; }, 0), 0);
    assert.equal(area, shape(id, r).cells.length, `${id} at ${r}`);
  }
});

test('a star lights up for the right neighbour, or for an empty rack slot if the item wants room', () => {
  const lit = (items, uid) => starLinks(items, items.find(i => i.uid === uid)).map(l => l.lit);
  const lance = [it(1, 'crate', 0, 0), it(2, 'crate', 2, 0), it(3, 'crate', 4, 0), it(4, 'rotbore', 0, 0, 1), it(5, 'hardtack', 5, 0)];
  assert.deepEqual(lit(lance, 4).sort(), [false, false, false, true]); // one slot free, one taken, two without a rack
  const mitts = [it(1, 'crate', 0, 0), it(2, 'crate', 2, 0), it(4, 'butchers', 1, 0), it(5, 'hardtack', 0, 0), it(6, 'fork', 3, 0)];
  assert.deepEqual(lit(mitts, 4).sort(), [false, true]); // it wants weapons, not food
});

test('relations say which gear feeds which, and why', () => {
  const rel = items => relations(items).map(r => `${r.from.id}>${r.to.id} ${r.via}`).sort();
  const row = [it(1, 'crate', 0, 0), it(2, 'crate', 2, 0), it(3, 'crate', 4, 0)];
  assert.deepEqual(rel([...row, it(5, 'butchers', 1, 0), it(6, 'fork', 3, 0)]), ['butchers>fork *']); // the mitts help the weapon
  assert.deepEqual(rel([...row, it(5, 'butchers', 1, 0), it(6, 'hardtack', 3, 0)]), []); // but not food
  // every link has an effect behind it that can be read out, and joins two different pieces of gear
  for (const id in ITEMS) {
    const host = it(5, id, 3, 3), spots = shape(id).stars;
    for (const s of spots.slice(0, 4)) for (const other of ['fork', 'hardtack', 'plating', 'whetstone', 'tsteak']) {
      const items = [it(1, 'crate', 0, 0), host, it(6, other, 3 + s.x, 3 + s.y)];
      for (const r of relations(items)) {
        assert.notEqual(r.from, r.to);
        assert.ok(r.fx.length || ITEMS[r.owner.id].link, `${id} with ${other}`);
      }
      const lit = starLinks(items, host).filter(l => l.item).length;
      assert.equal(relations(items).filter(r => r.owner === host && r.via !== 'in' && r.via !== 'all').length, isBag(host) ? 0 : lit, `${id} with ${other}`);
    }
  }
});

test('the paths of an arc turn with the item and name the gear on their way', () => {
  const cell = r => shape('lemoncell', r).arcs[0].map(c => [c.x, c.y].join()).join(' ');
  assert.equal(cell(0), '0,-1 0,-2 0,-3 0,-4'); assert.equal(cell(1), '1,0 2,0 3,0 4,0'); assert.equal(cell(2), '0,1 0,2 0,3 0,4');
  assert.deepEqual([0, 1, 2, 3].map(r => shape('citrine', r).arcs.map(a => a.length).join()), Array(4).fill('2,3,2,3'));
  const all = [...floor, it(5, 'lemoncell', 0, 1, 1), it(6, 'plating', 1, 1), it(7, 'fusewire', 3, 1), it(8, 'spark', 0, 0)], arcs = relations(all).filter(r => r.via === 'arc');
  assert.deepEqual(arcs.map(r => [r.from.uid, r.to.uid, r.x, r.y]), [[5, 6, 1, 1], [5, 7, 3, 1]]);
  for (const d of Object.values(ITEMS)) if (d.arcs || d.map.join('').includes('~')) for (const r of [0, 1, 2, 3]) { // no path comes back through its own item, or visits a cell twice
    const s = shape(d.id, r), own = new Set(s.cells.map(c => `${c.x},${c.y}`)); for (const a of [...s.arcs, s.zone]) { const seen = a.map(c => `${c.x},${c.y}`); assert.ok(seen.every(c => !own.has(c)) && new Set(seen).size === seen.length, `${d.id} ${r}`); }
  }
});
