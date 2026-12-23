import test from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS, CLASSES, RECIPES } from '../src/data/items.js';
import * as R from '../src/core/run.js';
import { shape, isBag, isMain, floating, findSpot, worn } from '../src/core/grid.js';
import { carried, placeOf, LIMIT } from '../src/core/arms.js';
import { opponent, challenge } from '../src/core/match.js';
import { Fight } from '../src/core/fight.js';

const legal = run => {
  assert.equal(floating(run.items).length, 0);
  for (const p of ['hands', 'back']) assert.ok(carried(worn(run.items), p).length <= LIMIT, `too much in ${p}`);
  const seen = { true: new Set(), false: new Set() };
  for (const i of run.items) for (const c of shape(i.id, i.r).cells) {
    const k = `${i.x + c.x},${i.y + c.y}`;
    assert.ok(!seen[isBag(i)].has(k), `${i.id} overlaps at ${k}`);
    seen[isBag(i)].add(k);
  }
};

const bare = (cls, seed = 9) => { const run = R.newRun(cls, seed); run.items = run.items.filter(isBag); return run; }; // starting racks at x 1 to 7, y 2 and 3
const give = (run, id) => { const it = R.make(run, id); run.stash.push(it); return it; };
const rack = (run, id, x, y, r = 0) => { const it = give(run, id); assert.ok(R.place(run, it.uid, x, y, r).ok, `${id} at ${x},${y}`); return it; };

test('a run starts with a rack, a weapon, 13 scrap and five offers', () => {
  for (const cls in CLASSES) for (const [k, pack] of CLASSES[cls].packs.entries()) for (let seed = 1; seed < 80; seed++) {
    const run = R.newRun(cls, seed, k), cells = run.items.filter(isBag).reduce((n, i) => n + shape(i.id).cells.length, 0);
    assert.ok(isMain(run.items[0])); assert.equal(run.items.filter(isMain).length, 1);
    if (pack[0][0] === 'mysterydrop') { // left to chance, but never empty-handed
      assert.ok(cells > 8 && cells < 24, `${cells} slots`); assert.ok(!R.find(run, null, 'mysterydrop'));
      const worth = [...run.items, ...run.stash].reduce((n, i) => n + (isMain(i) ? 0 : ITEMS[i.id].cost), 0);
      assert.ok(worth >= 13 && worth <= 24, `worth ${worth}`);
    } else { assert.equal(run.items.length, pack.length); assert.equal(run.stash.length, 0); assert.ok(cells >= 12 && cells <= 14, `${cells} slots`); }
    assert.ok(worn(run.items).some(i => ITEMS[i.id].weapon));
    assert.equal(run.scrap, 13 + run.items.filter(i => i.id === 'tipjar').length); assert.equal(run.shop.length, 5);
    assert.ok(run.shop.every(o => (!ITEMS[o.id].tier || run.items.some(i => i.id === 'cooler')) && (!ITEMS[o.id].cls || ITEMS[o.id].cls === cls || run.items.some(i => i.id === 'goodwill'))));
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
  const run = bare('toast'), a = R.make(run, 'buckler'), b = R.make(run, 'whetstone');
  run.stash.push(a, b);
  assert.ok(R.place(run, a.uid, 3, 2, 0).ok);
  assert.deepEqual(R.place(run, b.uid, 4, 3, 0).bumped, [a]);
  assert.ok(run.stash.includes(a)); legal(run);
});

test('a mech wears two things in its hands and two on its back, all touching the starting rack', () => {
  const run = bare('toast'), give = id => { const it = R.make(run, id); run.stash.push(it); return it; }; // starting rack at 3-5, 2-3; crates left and right of it
  R.place(run, give('crate').uid, 1, 4, 0); R.place(run, give('crate').uid, 3, 4, 0);
  const fork = give('fork'), shield = give('buckler'), third = give('knife'), wears = () => worn(run.items).map(i => i.uid).sort((x, y) => x - y);
  assert.ok(R.place(run, fork.uid, 3, 2, 0).ok); assert.ok(R.place(run, shield.uid, 4, 2, 0).ok);
  assert.deepEqual(wears(), [fork.uid, shield.uid]);
  assert.deepEqual(R.place(run, third.uid, 5, 3, 0), { ok: false, bumped: [] }); // room on the rack, but no hand
  assert.ok(run.stash.includes(third));
  assert.ok(R.place(run, third.uid, 1, 2, 0).ok); assert.deepEqual(wears(), [fork.uid, shield.uid]); // any other rack will do
  assert.deepEqual(R.place(run, third.uid, 3, 2, 0).bumped, [fork]); // or a swap
  assert.deepEqual(wears(), [shield.uid, third.uid]); legal(run);
  R.stow(run, third.uid); R.stow(run, shield.uid);
  const cannon = give('cannon');
  assert.ok(R.place(run, cannon.uid, 2, 3, 2).ok); // one cell on the starting rack is enough
  assert.deepEqual(wears(), [cannon.uid]); legal(run);
});

test('weapons go to the mech first, then to any other rack', () => {
  const run = bare('toast'), at = [];
  for (let i = 0; i < 4; i++) {
    const it = R.make(run, 'fork'), s = findSpot(run.items, it);
    run.stash.push(it); assert.ok(R.place(run, it.uid, s.x, s.y, s.r).ok);
    at.push(worn(run.items).includes(it));
  }
  assert.deepEqual(at, [true, true, false, false]); legal(run);
});

test('what a weapon fuses into goes to another rack if the mech has no place for it', () => {
  const run = bare('toast'), put = (id, x, y, r = 0) => { const it = R.make(run, id); run.stash.push(it); assert.ok(R.place(run, it.uid, x, y, r).ok, `${id} at ${x},${y}`); return it; };
  put('crate', 1, 4); put('crate', 3, 4); put('crate', 5, 4);
  const guns = [put('sporelob', 3, 2), put('sporelob', 4, 3)], pea = put('peashooter', 5, 2);
  put('spore', 7, 2);
  assert.deepEqual(worn(run.items), [...guns, pea]); // the pea shooter is held, what it becomes goes on the back
  assert.deepEqual(R.fuse(run).map(m => m.id), ['sporelob']);
  assert.equal(run.items.filter(i => i.id === 'sporelob').length, 3);
  assert.deepEqual(worn(run.items), guns); legal(run);
});

test('a run saved before the limit takes the smallest extras off the starting rack', () => {
  const run = bare('toast');
  run.items.push(R.make(run, 'fork', 3, 2), R.make(run, 'knife', 4, 2), R.make(run, 'knife', 5, 2));
  const extra = R.unload(run);
  assert.deepEqual(extra.map(i => i.id), ['fork']);
  assert.ok(run.items.includes(extra[0]) && !worn(run.items).includes(extra[0])); // there was space on a crate
  assert.deepEqual(R.unload(run), []); legal(run);
});

test('a saved run whose gear has a new shape since is sorted out again', () => {
  const run = bare('toast'), pan = R.make(run, 'skillet', 3, 1), bun = R.make(run, 'hardtack', 3, 3);
  run.items.push(R.make(run, 'crate', 3, 0), pan, bun);
  R.unload(run); legal(run);
  assert.equal([...run.items, ...run.stash].filter(i => i === pan || i === bun).length, 2);
});

test('the starting rack cannot be sold', () => {
  const run = R.newRun('berry', 9), rack = run.items.find(isMain), scrap = run.scrap;
  assert.equal(R.sell(run, rack.uid), 0);
  assert.ok(run.items.includes(rack)); assert.equal(run.scrap, scrap);
});

test('every weapon and shield has a place, and nothing else does', () => {
  for (const id in ITEMS) assert.equal(!!placeOf(id), !!ITEMS[id].weapon || ITEMS[id].type === 'shield', id);
});

test('moving a rack carries its contents; straddling gear drops to storage', () => {
  const run = bare('toast'), crate = run.items.find(i => i.id === 'crate'), a = R.make(run, 'whetstone'), b = R.make(run, 'buckler');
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
    const run = R.newRun(Object.keys(CLASSES)[k % 4], k + 1), ids = Object.keys(ITEMS).filter(id => !ITEMS[id].core);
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
  const run = bare('toast'), a = R.make(run, 'buckler'), b = R.make(run, 'urchin'), g = R.make(run, 'blood1');
  run.stash.push(a, b, g);
  R.place(run, a.uid, 3, 2, 0); R.place(run, b.uid, 5, 2, 0);
  assert.ok(R.socket(run, g.uid, a.uid));
  assert.ok(R.eject(run, a.uid)); assert.equal(run.stash.at(-1).id, 'blood1');
  assert.ok(R.socket(run, run.stash.at(-1).uid, a.uid));
  assert.deepEqual(R.fuse(run).map(m => m.id), ['urchinshield']);
  assert.deepEqual(run.items.find(i => i.id === 'urchinshield').gl, ['blood1']); legal(run);
});

const until = (run, round) => { while (run.round < round) { if (run.menu) R.reroll(run); R.nextRound(run); } return run; };

test('round 8 sells five cores first; one can be bought, and it cannot be sold', () => {
  for (const cls in CLASSES) {
    const run = until(R.newRun(cls, 9), 8);
    assert.equal(run.menu, 'core'); assert.deepEqual(run.shop.map(o => o.id), CLASSES[cls].cores);
    for (const o of run.shop) assert.equal(R.priceOf(o), o.sale ? 5 : 10);
    const it = R.buy(run, 1);
    assert.ok(ITEMS[it.id].core); assert.equal(run.menu, null); assert.equal(R.sell(run, it.uid), 0);
    assert.ok(run.shop.length === 5 && run.shop.every(o => o && !ITEMS[o.id].core));
  }
});

test('rounds 3 and 10 sell five tunings first, and skipping them is free', () => {
  for (let seed = 1; seed < 40; seed++) for (const [round, always] of [[3, 'frame3'], [10, 'frame10']]) {
    const run = until(R.newRun('berry', seed), round), ids = run.shop.map(o => o.id), scrap = run.scrap;
    assert.equal(run.menu, 'tuning'); assert.equal(new Set(ids).size, 5);
    assert.ok(ids.includes(always) && ids.includes('envelope'));
    assert.ok(ids.every(id => ITEMS[id].type === 'tuning' && (!ITEMS[id].cls || ITEMS[id].cls === 'berry')));
    assert.ok(R.reroll(run)); assert.equal(run.scrap, scrap); assert.equal(run.rerolls, 0); assert.equal(run.menu, null);
    assert.ok(run.shop.every(o => ITEMS[o.id].type !== 'tuning'));
  }
});

test('a sealed envelope turns into a tuning', () => {
  const run = until(R.newRun('toast', 4), 3);
  const it = R.buy(run, run.shop.findIndex(o => o.id === 'envelope'));
  assert.equal(ITEMS[it.id].type, 'tuning'); assert.ok(!ITEMS[it.id].always);
});

test('held offers wait behind tunings and cores', () => {
  const run = until(R.newRun('sushi', 6), 2), o = run.shop[3];
  o.held = true;
  R.nextRound(run); assert.equal(run.menu, 'tuning'); assert.ok(!run.shop.includes(o));
  R.reroll(run); assert.equal(run.shop[3], o);
});

test('fighting without choosing a tuning skips it', () => {
  const run = until(R.newRun('sushi', 6), 2), o = run.shop[3];
  o.held = true;
  R.nextRound(run); R.nextRound(run);
  assert.equal(run.menu, null); assert.equal(run.wait, undefined); assert.equal(run.shop[3], o); assert.equal(R.rerollCost(run), 1);
});

test('salvage turns up when the hatch opens, at the set rate, one at a time and patches first', () => {
  const seen = { 1: 0, 4: 0 }, N = 3000;
  for (const round of [1, 4]) for (let seed = 1; seed <= N; seed++) {
    const run = bare('toast', seed); run.round = round; run.shop = [];
    R.enterShop(run);
    const found = run.shop.filter(o => R.isSalvage(o.id));
    assert.ok(found.length <= 1); seen[round] += found.length;
    if (found.length) { assert.notEqual(ITEMS[found[0].id].patch, 'toast'); if (round < 4) assert.ok(ITEMS[found[0].id].patch); }
    R.rollShop(run); assert.ok(!run.shop.some(o => R.isSalvage(o.id)));
  }
  assert.ok(Math.abs(seen[1] / N - .3) < .03, `round 1: ${seen[1] / N}`); assert.ok(Math.abs(seen[4] / N - .07) < .02, `round 4: ${seen[4] / N}`);
  const run = bare('toast'); give(run, 'heart'); run.round = 5;
  for (let i = 0; i < 200; i++) { run.shop = []; R.enterShop(run); assert.ok(!run.shop.some(o => R.isSalvage(o.id))); }
});

test('glands are only sold, and grow, while a cooler is racked', () => {
  const run = bare('toast'), glands = () => { let n = 0; for (let i = 0; i < 200; i++) { run.shop = []; R.rollShop(run); n += run.shop.filter(o => ITEMS[o.id].tier).length; } return n; };
  assert.equal(glands(), 0);
  const box = give(run, 'cooler'); assert.equal(glands(), 0); // storage does not count
  R.place(run, box.uid, 1, 2, 0); assert.ok(glands() > 100);
  const before = run.stash.length;
  R.enterShop(run); assert.equal(run.stash.length, before + 1); assert.equal(ITEMS[run.stash.at(-1).id].tier, 1);
  assert.deepEqual(run.news.map(n => n.id), ['cooler']);
});

test('patches change whose gear is sold', () => {
  const kinds = run => { const s = new Set(); for (let i = 0; i < 400; i++) { run.shop = []; R.rollShop(run); run.shop.forEach(o => s.add(ITEMS[o.id].cls)); } s.delete(null); return [...s].sort(); };
  const run = bare('toast'); assert.deepEqual(kinds(run), ['toast']);
  const a = rack(run, 'patchberry', 1, 2); assert.deepEqual(kinds(run), ['berry', 'toast']);
  const b = rack(run, 'straytag', 2, 2); assert.deepEqual(kinds(run), ['berry']);
  R.stow(run, a.uid); assert.deepEqual(kinds(run), []);
  R.stow(run, b.uid); rack(run, 'fleetpass', 1, 2); assert.deepEqual(kinds(run), Object.keys(CLASSES).sort());
});

test('a tip jar pays, a magnet finds gear, sealed rations replace the pay', () => {
  const run = bare('toast'); rack(run, 'tipjar', 1, 2); rack(run, 'magnet', 2, 2); run.scrap = 0;
  R.enterShop(run); assert.equal(run.scrap, R.GOLD[0] + 1); assert.ok(ITEMS[run.stash.at(-1).id].cost <= 3);
  const other = bare('toast'); rack(other, 'sealed', 1, 2); other.scrap = 0;
  R.enterShop(other);
  assert.equal(other.stash.reduce((n, i) => n + ITEMS[i.id].cost, other.scrap), Math.round(R.GOLD[0] * 1.4)); assert.ok(other.scrap < 2);
});

test('a slop pot turns itself and its stars into gear of the same value, a stew stays', () => {
  for (const [pot, stays] of [['slop', false], ['stew', true]]) {
    const run = bare('toast'), it = rack(run, pot, 4, 2), a = rack(run, 'whetstone', 3, 2), b = rack(run, 'kiln', 6, 2); run.scrap = 0;
    if (!stays) b.hold = true; // fusing turned off: this one is left alone
    const value = ITEMS.whetstone.cost + (stays ? ITEMS.kiln.cost : ITEMS.slop.cost + 1);
    R.enterShop(run);
    assert.equal(run.items.includes(it), stays); assert.ok(!run.items.includes(a)); assert.equal(run.items.includes(b), !stays);
    assert.equal(run.stash.reduce((n, i) => n + ITEMS[i.id].cost, run.scrap - R.GOLD[0]), value);
    assert.ok(run.stash.every(i => !['whetstone', pot].includes(i.id))); legal(run);
  }
});

test('a punch card moves offers up and brings swaps of equal value or one more', () => {
  const run = bare('toast'), share = () => { let n = 0; for (let i = 0; i < 400; i++) { run.shop = []; R.rollShop(run); n += run.shop.filter(o => ITEMS[o.id].rarity !== 'c').length; } return n / 2000; };
  const plain = share(); assert.equal(run.swap, null);
  rack(run, 'punchcard', 1, 2); assert.ok(share() > plain + .12);
  const old = rack(run, 'whetstone', 3, 2, 0);
  let n = 0;
  while (run.swap?.uid !== old.uid) { assert.ok(++n < 500); R.rollShop(run); }
  const to = run.swap.id, gain = ITEMS[to].cost - ITEMS.whetstone.cost;
  assert.ok(gain === 0 || gain === 1);
  const it = R.swap(run);
  assert.equal(it.id, to); assert.ok(!R.find(run, old.uid)); assert.ok(R.find(run, it.uid)); assert.equal(run.swap, null); legal(run);
});

test('some parts of a recipe only have to touch', () => {
  const run = bare('toast'), kiln = rack(run, 'kiln', 3, 2); rack(run, 'pepper', 4, 2);
  assert.deepEqual(R.fuse(run).map(m => m.id), ['smoked']);
  assert.ok(run.items.includes(kiln)); legal(run);
});

test('a layout comes back only while the same gear is owned', () => {
  const run = bare('toast'), a = rack(run, 'whetstone', 3, 2), was = R.layout(run);
  R.place(run, a.uid, 5, 2, 0); R.stowAll(run); assert.ok(run.stash.includes(a) && run.items.every(isBag));
  assert.ok(R.restore(run, was)); assert.deepEqual([a.x, a.y], [3, 2]); assert.ok(run.items.includes(a) && !run.stash.includes(a)); legal(run);
  R.sell(run, a.uid); assert.equal(R.restore(run, was), false);
});

test('a spare core comes back after round 7 and after ten wins, up to five', () => {
  const run = R.newRun('toast', 2); run.lives = 3;
  until(run, 7); assert.equal(run.lives, 3); until(run, 8); assert.equal(run.lives, 4);
  R.survive(run); R.survive(run); assert.equal(run.lives, 5); assert.ok(run.survival);
});

test('a run saved by the first version still opens', () => {
  const run = bare('berry'); Object.assign(run, { v: 1, pick: ['razor', 'signal', 'shade'] }); delete run.news; delete run.menu; delete run.swap;
  run.items.push(R.make(run, 'tipjar', 3, 2), R.make(run, 'fork', 4, 2));
  R.unload(run);
  assert.equal(run.menu, 'core'); assert.ok(run.stash.some(i => i.id === 'tipjar')); assert.deepEqual(run.news, []); legal(run);
});

test('a run ends at five losses, pauses at ten wins and stops after round 18', () => {
  const lose = R.newRun('toast', 1);
  assert.deepEqual([1, 1, 1, 1, 1].map(x => R.resolve(lose, x)), ['next', 'next', 'next', 'next', 'lost']);
  const win = R.newRun('toast', 1);
  let phase; for (let i = 0; i < 10; i++) { phase = R.resolve(win, i % 2 ? 'draw' : 0); if (i < 9) R.nextRound(win); }
  assert.equal(phase, 'won');
  R.survive(win);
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
  const n = {}, N = 20000; for (let i = 0; i < N / 5; i++) { run.shop = []; R.rollShop(run); for (const o of run.shop) { const r = ITEMS[o.id].rarity; n[r] = (n[r] || 0) + 1; } }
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

// ---------------------------------------------------------------- gear that does something when it is bought, or when the hatch opens
const stockUp = (run, id) => { run.scrap = 50; run.shop[0] = { id, sale: false, held: false }; return R.buy(run, 0); };

test('a fortune cookie opens into a fortune, a snow cone splits in two', () => {
  const seen = new Set();
  for (let seed = 1; seed < 80; seed++) {
    const run = R.newRun('berry', seed), it = stockUp(run, 'cookie');
    assert.ok(ITEMS[it.id].tags.includes('fortune')); assert.equal(run.stash.length, 1); assert.equal(run.scrap, 44); seen.add(it.id);
    assert.deepEqual(run.news.at(-1), { id: 'cookie', got: [it.id] });
    stockUp(run, 'snowcone');
    assert.equal(run.stash.length, 3);
    for (const s of run.stash.slice(1)) assert.ok(ITEMS[s.id].tags.some(t => t === 'cold' || t === 'toxic') && ITEMS[s.id].cost >= 4 && ITEMS[s.id].cost <= 6, s.id);
  }
  assert.equal(seen.size, 9);
});

test('some tunings bring gear with them, or restock what you buy', () => {
  const tuned = id => { const run = R.newRun('toast', 4); run.round = 3; R.enterShop(run); run.scrap = 30; run.shop[0] = { id, sale: false, held: false }; const it = R.buy(run, 0); assert.equal(it.id, id); assert.equal(run.menu, null); return run; };
  assert.deepEqual(tuned('dumplingweek').stash.map(i => i.id), ['dumplingweek', 'dumplet']);
  assert.deepEqual(tuned('sharpening').stash.map(i => i.id), ['sharpening', 'whetstone']);
  const run = tuned('organdonor'); assert.equal(ITEMS[run.stash[1].id].tier, 1);
  const spot = findSpot(run.items, run.stash[0]); R.place(run, run.stash[0].uid, spot.x, spot.y, spot.r);
  let n = 0; for (let i = 0; i < 300; i++) { stockUp(run, 'whetstone'); if (run.shop[0]) { assert.ok(ITEMS[run.shop[0].id].tags.includes('fortune')); n++; } }
  assert.ok(n > 195 && n < 255, `${n} of 300`);
  const eater = bare('toast'); rack(eater, 'fplenty', 3, 2); stockUp(eater, 'peaches');
  assert.equal(ITEMS[eater.shop[0].id].type, 'food');
});

test('a devil egg hatches after two rounds on a rack, not in storage', () => {
  const run = bare('toast'), it = rack(run, 'devilegg', 3, 2), cold = give(run, 'devilegg');
  R.enterShop(run); assert.equal(it.id, 'devilegg');
  R.enterShop(run); assert.equal(it.id, 'cockatrice'); assert.ok(run.items.includes(it)); assert.equal(cold.id, 'devilegg');
  assert.ok(run.news.some(n => n.id === 'devilegg' && n.got[0] === 'cockatrice')); legal(run);
});

test('a gallstone gains value, loose scrap sells for its full price', () => {
  const run = bare('toast'), gus = rack(run, 'gus', 3, 2), plain = R.sellValue(gus);
  R.enterShop(run); R.enterShop(run); assert.equal(R.sellValue(gus), plain + 2);
  assert.equal(R.sellValue(R.make(run, 'loosescrap')), ITEMS.loosescrap.cost);
});

test('a crate with a cooler on it becomes a prize crate, and keeps the rest of its gear', () => {
  const run = bare('toast'), crate = run.items.find(i => i.id === 'crate'), box = rack(run, 'cooler', crate.x, crate.y), stone = rack(run, 'whetstone', crate.x, crate.y + 1);
  assert.deepEqual(R.fuse(run).map(m => m.id), ['prizecrate']);
  const prize = run.items.find(i => i.id === 'prizecrate');
  assert.deepEqual([prize.x, prize.y], [crate.x, crate.y]); assert.ok(!R.find(run, box.uid) && !R.find(run, crate.uid)); assert.ok(run.items.includes(stone)); legal(run);
  R.remove(run, stone.uid);
  const buds = () => { const n = run.stash.length; R.enterShop(run); return run.stash.slice(n).filter(i => ITEMS[i.id].tier === 1).length; };
  rack(run, 'truffle', crate.x, crate.y); assert.equal(buds(), 0);
  rack(run, 'truffle', crate.x + 1, crate.y); assert.equal(buds(), 1);
});

test('a contract sells fused gear for a fee, a haggler and fresh daily change the odds', () => {
  const run = bare('toast'); run.round = 9;
  const made = () => { let n = 0; for (let i = 0; i < 200; i++) { run.shop = []; R.rollShop(run); n += run.shop.filter(o => ITEMS[o.id].recipe && !ITEMS[o.id].shop).length; } return n; };
  assert.equal(made(), 0);
  const c = rack(run, 'contract', 3, 2); assert.ok(made() > 100);
  run.scrap = 0; R.enterShop(run); assert.equal(run.scrap, R.GOLD[8] - 2);
  R.remove(run, c.uid);
  rack(run, 'freshdaily', 4, 2);
  const sale = { fresh: [0, 0], other: [0, 0] };
  for (let i = 0; i < 3000; i++) { run.shop = []; R.rollShop(run); for (const o of run.shop) { const k = sale[ITEMS[o.id].tags.includes('fresh') ? 'fresh' : 'other']; k[0] += o.sale; k[1]++; } }
  assert.ok(Math.abs(sale.fresh[0] / sale.fresh[1] - .25) < .05, sale.fresh.join('/')); assert.ok(Math.abs(sale.other[0] / sale.other[1] - .1) < .02);
});

test('a broken tip jar leaves gear, a magnet digs deeper with a tuning', () => {
  const run = bare('toast'); rack(run, 'smashjar', 5, 2);
  let broke = 0;
  for (let i = 0; i < 60; i++) {
    const jar = rack(run, 'tipjar', 1, 2); run.stash = []; run.scrap = 0; R.enterShop(run);
    if (R.find(run, jar.uid)) { R.remove(run, jar.uid); continue; }
    broke++; assert.ok(run.stash.length > 0); assert.ok(Math.abs(run.stash.reduce((n, i) => n + ITEMS[i.id].cost, run.scrap) - R.GOLD[0] - 8 - 1) <= 1);
  }
  assert.ok(broke > 8 && broke < 30, `${broke} of 60`);
  const digger = bare('toast'); rack(digger, 'magnet', 1, 2); rack(digger, 'deepscrounge', 5, 2);
  for (let i = 0; i < 40; i++) { digger.stash = []; R.enterShop(digger); const c = ITEMS[digger.stash.at(-1).id].cost; assert.ok(c > 3 && c <= 6, `${c}`); }
});

test('ten wins earn a service star for the next run, and deep scrounge asks for a magnet', () => {
  const run = R.newRun('sushi', 5, 0, true); assert.deepEqual(run.stash.map(i => i.id), ['servicestar']);
  const seen = magnet => { const s = new Set(); for (let seed = 1; seed < 150; seed++) { const run = bare('toast', seed); run.round = 3; if (magnet) give(run, 'magnet'); R.enterShop(run); run.shop.forEach(o => s.add(o.id)); } return s; };
  assert.ok(!seen(false).has('deepscrounge')); assert.ok(seen(true).has('deepscrounge'));
});

test('plates come with the belt, and only with the belt', () => {
  const offers = (cls, belt) => { const ids = new Set(); for (let seed = 1; seed < 25; seed++) { const run = bare(cls, seed); if (belt) rack(run, 'kaiten', 2, 2); until(run, 9); for (let k = 0; k < 12; k++) { run.scrap = 50; R.reroll(run); run.shop.forEach(o => ids.add(o.id)); } } return [...ids].filter(id => ITEMS[id].type === 'plate').length; };
  assert.equal(offers('sushi', false), 0); assert.ok(offers('sushi', true) > 6);
  const run = bare('sushi'); stockUp(run, 'kaiten'); assert.deepEqual(run.stash.map(i => i.id).sort(), ['kaiten', 'kappa', 'tamago']);
});

test('one spirit is enough', () => {
  const run = bare('sushi'); assert.ok(stockUp(run, 'otter')); assert.equal(R.barred(run, ITEMS.koi), true); assert.equal(stockUp(run, 'koi'), null);
  until(run, 12); for (let k = 0; k < 200; k++) { run.scrap = 50; R.reroll(run); assert.ok(run.shop.every(o => !ITEMS[o.id].solo)); }
});

test('jubakos are racks from the hatch, never the starting rack', () => {
  const run = bare('sushi'); assert.equal(run.items.filter(isMain).length, 1); assert.ok(stockUp(run, 'jubakocare')); assert.equal(isMain(run.stash.at(-1)), false);
});

test('Quiet Focus is for two pilots', () => {
  const offered = cls => { for (let seed = 1; seed < 60; seed++) { const run = until(bare(cls, seed), 3); if (R.tunings(run).some(d => (d.id || d) === 'quietfocus')) return true; } return false; };
  assert.ok(offered('berry')); assert.ok(offered('toast')); assert.ok(!offered('sushi'));
});

test('the Barbecue Pit sells a spark each round, and an Emberline Patch now and then', () => {
  const run = bare('gecko'); run.round = 2; run.scrap = 0; R.enterShop(run);
  assert.deepEqual([run.stash.map(i => i.id), run.scrap], [['spark'], R.GOLD[1] - 1]);
  const other = bare('toast'); other.round = 2; rack(other, 'patchgecko', 1, 2); let got = 0;
  for (let i = 0; i < 100; i++) { other.stash = []; other.scrap = 0; R.enterShop(other); got += other.stash.length; assert.equal(other.scrap, R.GOLD[1] - other.stash.length); }
  assert.ok(got > 45 && got < 85, `${got} of 100`);
});

test('the Burnt Offering Tray burns what stands on it into something better', () => {
  let burnt = 0;
  for (let seed = 1; seed <= 30; seed++) {
    const run = R.newRun('gecko', seed, 1); run.items = run.items.filter(isBag); run.stash = []; run.round = 2;
    rack(run, 'spark', 4, 2); rack(run, 'pepper', 5, 2); const safe = rack(run, 'fork', 2, 2); // the fork stands on the crate beside it
    const paid = ITEMS.spark.cost + ITEMS.pepper.cost; R.enterShop(run);
    const it = run.stash.at(-1); assert.ok(R.find(run, safe.uid));
    if (!it) continue;
    burnt++; assert.ok(ITEMS[it.id].cost > paid && ITEMS[it.id].cost <= paid + 3, it.id); assert.ok(!run.items.some(i => i.id === 'spark' || i.id === 'pepper'));
  }
  assert.ok(burnt > 25, `${burnt} of 30`);
  const run = R.newRun('gecko', 3, 1); run.items = run.items.filter(isBag); run.round = 2;
  const keep = rack(run, 'spark', 4, 2), arm = rack(run, 'knife', 5, 2); keep.hold = true; R.enterShop(run);
  assert.ok(R.find(run, keep.uid) && R.find(run, arm.uid), 'what is held back or worn does not burn');
});

test('eggs come with the nest, and hatch a round sooner in it', () => {
  const seen = nest => { const ids = new Set(); for (let seed = 1; seed < 40; seed++) { const run = bare('gecko', seed); run.round = 9; if (nest) rack(run, 'cocknest', 3, 2); for (let k = 0; k < 20; k++) { run.shop = []; R.rollShop(run); run.shop.forEach(o => ids.add(o.id)); } } return ['centuryegg', 'teaegg', 'brineegg'].filter(id => ids.has(id)); };
  assert.deepEqual(seen(false), []); assert.equal(seen(true).length, 3);
  const rounds = nest => { const run = bare('gecko'); run.items.push({ uid: 900, id: 'crate', x: 1, y: 0, r: 0, gl: [] }, { uid: 901, id: 'crate', x: 3, y: 0, r: 0, gl: [] }, { uid: 902, id: 'crate', x: 5, y: 0, r: 0, gl: [] }); const egg = rack(run, 'teaegg', 1, 2); if (nest) rack(run, 'cocknest', 4, 1); let n = 0; while (egg.id === 'teaegg' && n < 9) { run.round++; R.enterShop(run); n++; } assert.equal(egg.id, 'teacock'); return n; };
  assert.deepEqual([rounds(false), rounds(true)], [2, 1]);
});

test('Trussing Cord comes back, a Goodwill Pack finds common gear', () => {
  const again = id => { let n = 0; for (let seed = 1; seed <= 200; seed++) { const run = bare('hare', seed); run.items = run.items.filter(i => !isMain(i)); if (id) run.items.push(R.make(run, id, 3, 2)); run.scrap = 9; run.shop = [{ id: 'cord', sale: false }]; R.buy(run, 0); n += run.shop[0]?.id === 'cord'; } return n; };
  assert.equal(again(), 0); const n = again('repaircase'); assert.ok(n > 120 && n < 160, `${n} of 200`);
  const run = bare('hare'); assert.equal(run.items.filter(isMain).length, 1);
  for (let seed = 1; seed <= 20; seed++) { const run = R.newRun('hare', seed, 0); run.stash = []; run.round = 2; run.scrap = 0; R.enterShop(run); assert.deepEqual([run.stash.length, ITEMS[run.stash[0].id].rarity, run.scrap], [1, 'c', R.GOLD[1] - 1]); }
});

test('a supply drop leaves gear worth ten scrap, sometimes with salvage', () => {
  let wrecks = 0;
  for (let seed = 1; seed <= 100; seed++) {
    const run = bare('hare', seed); run.stash = []; run.round = 6; run.scrap = 7; run.shop = [{ id: 'supplydrop', sale: false }]; const it = R.buy(run, 0);
    assert.ok(run.stash.includes(it) && it.id !== 'supplydrop'); assert.equal(run.stash.reduce((n, i) => n + ITEMS[i.id].cost, 0) + run.scrap, 10); wrecks += run.stash.some(i => R.isSalvage(i.id));
  }
  assert.ok(wrecks > 8 && wrecks < 35, `${wrecks} of 100`);
});

test('onion rings have a flavour, and pass it on', () => {
  const seen = new Set();
  for (let seed = 1; seed <= 60; seed++) { const run = bare('hare', seed), it = give(run, 'onionring'); assert.equal(it.fl.length, 1); seen.add(it.fl[0]); }
  assert.equal(seen.size, 6);
  const run = bare('hare'), a = rack(run, 'onionring', 3, 2), b = rack(run, 'onionring', 4, 2); a.fl = ['broth']; b.fl = ['spice'];
  assert.equal(R.fuse(run)[0].id, 'goldring'); const ring = run.items.find(i => i.id === 'goldring');
  assert.deepEqual(ring.fl.slice(0, 2), ['broth', 'spice']); assert.equal(new Set(ring.fl).size, 3); assert.deepEqual(R.buildOf(run).items.find(i => i.id === 'goldring').fl, ring.fl);
});

test('a Jar of Riches grows two glands and counts gear that has one', () => {
  const run = bare('hare'); run.stash = []; run.round = 2; run.scrap = 0; rack(run, 'richesjar', 4, 2); const fork = rack(run, 'fork', 3, 2); R.enterShop(run);
  assert.equal(run.stash.filter(i => ITEMS[i.id].tier === 1).length, 2); assert.equal(run.scrap, R.GOLD[1], 'one more, and one spent by the Goodwill Pack');
  const hull = () => new Fight(R.buildOf(run), R.buildOf(run), 1).sides[0].maxHp, plain = hull(); fork.gl.push('blood1'); assert.ok(hull() >= plain + 3);
});

test('every pilot has five cores of their own and racks that hold their gear', () => {
  for (const cls in CLASSES) { const c = CLASSES[cls]; assert.equal(new Set(c.cores).size, 5); for (const id of c.cores) assert.ok(ITEMS[id].core && ITEMS[id].cls === cls, id); c.packs.forEach((p, k) => legal(R.newRun(cls, 5, k))); }
});

test('an Order Rail brings a ticket, sells more of them, and there is only one', () => {
  const run = until(bare('boar', 4), 5); if (run.menu) R.reroll(run); run.scrap = 60; run.stash = [];
  const tickets = () => { let n = 0; for (let i = 0; i < 120; i++) { run.shop = []; R.rollShop(run); n += run.shop.filter(o => ITEMS[o.id].type === 'ticket').length; } return n; };
  assert.equal(tickets(), 0); run.shop = [{ id: 'orderrail', sale: false, held: false }]; const rail = R.buy(run, 0); assert.equal(ITEMS[run.shop[0].id].type, 'ticket');
  run.shop = [{ id: 'orderrail', sale: false, held: false }]; assert.equal(R.buy(run, 0), null); assert.ok(R.place(run, rail.uid, 4, 2, 0).ok); assert.ok(tickets() > 10);
});

test('a flask beside the Coven Kettle becomes a Double one, the kettle stays', () => {
  const run = bare('boar'); rack(run, 'covenkettle', 4, 2); rack(run, 'marinade', 6, 2); const made = R.fuse(run);
  assert.deepEqual(made.map(m => m.id), ['marinade2']); assert.ok(run.items.some(i => i.id === 'covenkettle') && !run.items.some(i => i.id === 'marinade'));
});

test('a Mushroom Cellar grows a kimchi for two toxic foods', () => {
  const run = bare('boar'); run.stash = []; run.round = 2; rack(run, 'mushcellar', 2, 2); rack(run, 'kimchi', 4, 2); R.enterShop(run); assert.equal(run.stash.length, 0);
  rack(run, 'kimchi', 5, 2); R.enterShop(run); assert.deepEqual(run.stash.map(i => i.id), ['kimchi']);
});

test('a Gear Drawer brings a Clock Gear, and nothing fuses until you sell one', () => {
  const run = bare('eel', 3); run.stash = []; assert.ok(run.items.some(i => i.id === 'geardrawer')); run.round = 2; R.enterShop(run); assert.deepEqual(run.stash.map(i => i.id), ['clockgear']);
  rack(run, 'saw', 3, 2); rack(run, 'coppercoil', 5, 2); R.nextRound(run); assert.equal(run.fused.length, 0); assert.ok(run.items.some(i => i.id === 'saw'));
  const scrap = run.scrap, gear = run.stash.find(i => i.id === 'clockgear'); assert.equal(R.sellValue(gear), 0); R.sell(run, gear.uid); assert.equal(run.scrap, scrap); assert.ok(run.items.some(i => i.id === 'chainsaw') && !run.items.some(i => i.id === 'coppercoil'));
});

test('a Stock Cube Block comes apart, and a Copper Coil leaves a Lemon Cell behind', () => {
  const run = bare('eel', 3); run.stash = []; run.menu = null; run.scrap = 60; run.shop = [{ id: 'coppercoil', sale: false, held: false }]; assert.equal(R.buy(run, 0).id, 'coppercoil'); assert.equal(run.shop[0].id, 'lemoncell');
  run.stash = []; run.shop = [{ id: 'cubeblock', sale: false, held: false }]; R.buy(run, 0); assert.deepEqual(run.stash.map(i => i.id).sort(), ['beefcube', 'fishcube', 'goldcube', 'vegcube']);
});

test('an offer knows the gear it would merge with, on the racks and in storage', () => {
  const run = bare('toast'), into = id => R.merges(run, id).map(m => [m.out, m.with.map(i => i.uid)]);
  assert.deepEqual(into('skillet'), []);
  const spare = give(run, 'buckler');
  assert.deepEqual(into('skillet'), [['boil', [spare.uid]]]); // gear in storage counts
  const worn = rack(run, 'buckler', 3, 2);
  assert.deepEqual(into('skillet'), [['boil', [worn.uid]]]); // but what hangs on the racks comes first
  worn.hold = spare.hold = true;
  assert.deepEqual(into('skillet'), []); // the pilot said no
  for (const r of RECIPES) { // every part is needed, and two of a kind need two
    const last = r.all.at(-1), stash = r.all.slice(0, -1).map((id, uid) => ({ id, uid })), found = own => R.merges({ items: [], stash: own }, last).find(m => m.out === r.out);
    assert.deepEqual(found(stash)?.with, stash, r.out);
    assert.equal(found(stash.slice(1)), undefined, r.out);
  }
});
