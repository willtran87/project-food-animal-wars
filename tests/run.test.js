import test from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS, CLASSES } from '../src/data/items.js';
import * as R from '../src/core/run.js';
import { shape, isBag, floating } from '../src/core/grid.js';
import { opponent, challenge } from '../src/core/match.js';
import { Fight } from '../src/core/fight.js';

const legal = run => {
  assert.equal(floating(run.items).length, 0);
  const seen = { true: new Set(), false: new Set() };
  for (const i of run.items) for (const c of shape(i.id, i.r).cells) {
    const k = `${i.x + c.x},${i.y + c.y}`;
    assert.ok(!seen[isBag(i)].has(k), `${i.id} overlaps at ${k}`);
    seen[isBag(i)].add(k);
  }
};

test('a run starts with 14 cells, 13 scrap, five offers and a weapon to buy', () => {
  for (const cls in CLASSES) for (let seed = 1; seed < 120; seed++) {
    const run = R.newRun(cls, seed);
    assert.equal(run.items.reduce((n, i) => n + shape(i.id).cells.length, 0), 14);
    assert.equal(run.scrap, 13); assert.equal(run.shop.length, 5);
    assert.ok(run.shop.some(o => ITEMS[o.id].weapon && R.priceOf(o) <= 13));
    assert.ok(run.shop.every(o => !ITEMS[o.id].cls || ITEMS[o.id].cls === cls));
    legal(run);
  }
});

test('rerolls cost 1 four times, then 2, and reset next round', () => {
  const run = R.newRun('toast', 5); run.scrap = 50;
  const paid = Array.from({ length: 6 }, () => { const b = run.scrap; R.reroll(run); return b - run.scrap; });
  assert.deepEqual(paid, [1, 1, 1, 1, 2, 2]);
  R.nextRound(run);
  assert.equal(R.rerollCost(run), 1);
});

test('held offers survive a reroll and the next round', () => {
  const run = R.newRun('berry', 5), o = run.shop[2];
  o.held = true;
  R.reroll(run); assert.equal(run.shop[2], o);
  R.nextRound(run); assert.equal(run.shop[2], o);
});

test('sale and resale prices round up', () => {
  assert.equal(R.priceOf({ id: 'crouton', sale: true }), Math.ceil(ITEMS.crouton.cost / 2));
  assert.equal(R.sellValue({ id: 'crouton', gl: ['blood1'] }), Math.ceil(ITEMS.crouton.cost / 2) + Math.ceil(ITEMS.blood1.cost / 2));
});

test('buying takes scrap once and fails without enough', () => {
  const run = R.newRun('sushi', 9), price = R.priceOf(run.shop[0]);
  assert.ok(R.buy(run, 0)); assert.equal(run.scrap, 13 - price); assert.equal(R.buy(run, 0), null);
  run.scrap = 0; assert.equal(R.buy(run, 1), null); assert.ok(run.shop[1]);
});

test('dropping on gear sends the old gear to storage', () => {
  const run = R.newRun('toast', 9), a = R.make(run, 'buckler'), b = R.make(run, 'whetstone');
  run.stash.push(a, b);
  assert.ok(R.place(run, a.uid, 3, 2, 0).ok);
  assert.deepEqual(R.place(run, b.uid, 4, 3, 0).bumped, [a]);
  assert.ok(run.stash.includes(a)); legal(run);
});

test('moving a rack carries its contents; straddling gear drops to storage', () => {
  const run = R.newRun('toast', 9), crate = run.items.find(i => i.id === 'crate'), a = R.make(run, 'whetstone'), b = R.make(run, 'buckler');
  run.stash.push(a, b);
  R.place(run, a.uid, crate.x, crate.y, 0); R.place(run, b.uid, crate.x + 1, crate.y, 0);
  const from = { x: a.x, y: a.y };
  assert.ok(run.items.includes(b));
  assert.ok(R.place(run, crate.uid, crate.x, crate.y + 3, 0).ok);
  assert.deepEqual([a.x, a.y], [from.x, from.y + 3]);
  assert.ok(run.stash.includes(b)); legal(run);
});

test('random handling never breaks the board or loses an item', () => {
  let seed = 7; const rnd = n => (seed = (seed * 48271) % 2147483647) % n;
  for (let k = 0; k < 30; k++) {
    const run = R.newRun(['toast', 'berry', 'sushi'][k % 3], k + 1), ids = Object.keys(ITEMS).filter(id => !ITEMS[id].core);
    for (let i = 0; i < 25; i++) run.stash.push(R.make(run, ids[rnd(ids.length)]));
    const total = run.items.length + run.stash.length;
    for (let i = 0; i < 150; i++) {
      const all = run.items.concat(run.stash), it = all[rnd(all.length)];
      if (rnd(8)) R.place(run, it.uid, rnd(9), rnd(7), rnd(4)); else R.stow(run, it.uid);
      legal(run);
      assert.equal(run.items.length + run.stash.length, total);
    }
  }
});

test('glands socket, come back out and carry over when gear fuses', () => {
  const run = R.newRun('toast', 9), a = R.make(run, 'buckler'), b = R.make(run, 'urchin'), g = R.make(run, 'blood1');
  run.stash.push(a, b, g);
  R.place(run, a.uid, 3, 2, 0); R.place(run, b.uid, 5, 2, 0);
  assert.ok(R.socket(run, g.uid, a.uid));
  assert.ok(R.eject(run, a.uid)); assert.equal(run.stash.at(-1).id, 'blood1');
  assert.ok(R.socket(run, run.stash.at(-1).uid, a.uid));
  assert.deepEqual(R.fuse(run).map(m => m.id), ['urchinshield']);
  assert.deepEqual(run.items.find(i => i.id === 'urchinshield').gl, ['blood1']); legal(run);
});

test('round 8 offers three cores, once, and cores cannot be sold', () => {
  const run = R.newRun('berry', 9);
  while (run.round < 8) R.nextRound(run);
  assert.equal(run.pick.length, 3);
  const c = R.takeCore(run, run.pick[1]);
  assert.equal(run.pick, null); assert.equal(R.sell(run, c.uid), 0);
  R.nextRound(run); assert.equal(run.pick, null);
});

test('a run ends at five losses, pauses at ten wins and stops after round 18', () => {
  const lose = R.newRun('toast', 1);
  assert.deepEqual([1, 1, 1, 1, 1].map(x => R.resolve(lose, x)), ['next', 'next', 'next', 'next', 'lost']);
  const win = R.newRun('toast', 1);
  let phase; for (let i = 0; i < 10; i++) { phase = R.resolve(win, i % 2 ? 'draw' : 0); if (i < 9) R.nextRound(win); }
  assert.equal(phase, 'won');
  win.survival = true;
  while (win.round < 18) { R.nextRound(win); phase = R.resolve(win, 0); }
  assert.equal(phase, 'done');
});

test('a saved run continues with the same shops', () => {
  const a = R.newRun('sushi', 77); R.reroll(a);
  const b = JSON.parse(JSON.stringify(a));
  R.reroll(a); R.reroll(b); R.nextRound(a); R.nextRound(b);
  assert.deepEqual(a, b);
});

test('rarity odds match the table', () => {
  const run = R.newRun('toast', 3); run.round = 6;
  const n = {}, N = 20000; for (let i = 0; i < N; i++) { const r = ITEMS[R.rollOffer(run, false).id].rarity; n[r] = (n[r] || 0) + 1; }
  for (const k of 'crelg') assert.ok(Math.abs((n[k] || 0) / N * 100 - R.ODDS[k][5]) < 1.5, `${k}: ${n[k] / N * 100}`);
  assert.ok(!n.u);
});

test('opponents are repeatable, fightable and tougher when you are winning', () => {
  const run = R.newRun('toast', 1234);
  for (run.round = 1; run.round <= 18; run.round++) {
    const foe = opponent(run);
    assert.deepEqual(foe, opponent(run));
    assert.notEqual(new Fight(R.buildOf(run), foe, 5).finish(), 0, 'an empty bench should not win');
  }
  assert.ok(challenge({ round: 8, wins: 7, lives: 5 }) > challenge({ round: 8, wins: 3, lives: 1 }));
});
