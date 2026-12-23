// The living parts of the shop: critters, the pilots' moods and the mess rat.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { CLASSES, ITEMS } from '../src/data/items.js';
import { BENCH, POSES } from '../src/data/poses.js';
import { friends, isAlive } from '../src/ui/critters.js';

const node = () => ({ style: { setProperty() {} }, classList: { add() {}, remove() {}, toggle() {} }, dataset: {}, append() {}, prepend() {}, remove() { this.gone = true; }, setAttribute() {} });
globalThis.addEventListener ??= () => {};
globalThis.document ??= { createElement: node, createTextNode: node, querySelector: () => null };
globalThis.Node ??= class {};
const { Rat } = await import('../src/ui/rat.js');

test('critters are alive, tools are not, and they greet only living neighbours', () => {
  assert.ok(isAlive('jelly') && isAlive('dumplet') && !isAlive('fork') && !isAlive('crate'));
  assert.ok(Object.keys(ITEMS).filter(isAlive).length > 60);
  const it = (uid, id, x, y) => ({ uid, id, x, y, r: 0 }), jelly = it(1, 'jelly', 3, 2);
  assert.deepEqual(friends([jelly, it(2, 'messrat', 5, 2), it(3, 'hardtack', 3, 1), it(4, 'dumplet', 0, 0)], jelly).map(i => i.uid), [2]);
});

test('every pilot has its moods', () => {
  for (const c in CLASSES) assert.ok(existsSync(new URL(`../assets/pilots/${c}-bench.webp`, import.meta.url)), c);
  assert.ok(BENCH.every(p => !POSES.includes(p)));
});

test('the rat fetches every crumb, flees when touched, and stays away with reduced motion', () => {
  let still = false;
  const room = { still: () => still, front: node(), crumbs() {} }, rat = new Rat(room), run = (s, stop = () => false) => { for (let i = 0; i < s * 60 && !stop(); i++) rat.tick(1 / 60); };
  rat.feed(['#c96']);
  assert.equal(rat.scraps.length, 3);
  run(20, () => !rat.scraps.length && !rat.plan);
  assert.equal(rat.scraps.length, 0); assert.equal(rat.food, null); assert.ok(rat.el.hidden);
  rat.feed(['#c96']); run(20, () => rat.food);
  const left = rat.scraps.length;
  rat.scare(true);
  assert.equal(rat.plan, 'flee'); assert.equal(rat.scraps.length, left + 1); // it lets go of what it had
  run(5, () => !rat.plan);
  assert.ok(rat.el.hidden);
  run(20, () => rat.plan); assert.ok(rat.plan); // and comes back for it
  still = true; run(1);
  assert.ok(!rat.plan && rat.el.hidden);
});
