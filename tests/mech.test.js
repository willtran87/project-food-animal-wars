import test from 'node:test';
import assert from 'node:assert/strict';
import { mounts, foretell, MODELS } from '../src/mech/loadout.js';
import { MOVES, WEAPONS } from '../src/mech/weapons.js';
import { GHOSTS } from '../src/data/ghosts.js';
import { ICONS } from '../src/data/atlas.js';
import { existsSync } from 'node:fs';
import { PACKS, build } from '../src/mech/packs.js';
import { FRAMES } from '../src/mech/frames.js';
import { ITEMS } from '../src/data/items.js';
import { test as check, floating, fusions } from '../src/core/grid.js';
import { Fight } from '../src/core/fight.js';

const pack = (...ids) => ids.map((id, i) => ({ uid: i + 1, id, x: 0, y: 0, r: 0 }));
const ids = m => Object.fromEntries(Object.entries(m.slots).filter(([, v]) => v).map(([k, v]) => [k, v.id]));

test('the mech wears only what is packed', () => {
  assert.deepEqual(ids(mounts(pack('butter', 'whetstone'))), {});
  assert.deepEqual(ids(mounts(pack('cannon', 'buckler'))), { shoulderR: 'cannon', shield: 'buckler' });
  assert.deepEqual(ids(mounts(pack('drill', 'baguette'))), { handR: 'drill', handL: 'baguette' });
});

test('a shield keeps the left hand, and a lone gun clears the swinging arm', () => {
  const m = mounts(pack('baguette', 'gatling', 'buckler', 'drill'));
  assert.deepEqual(ids(m), { handR: 'drill', shoulderL: 'gatling', shield: 'buckler' });
  assert.equal(m.of.get(1), 'handR'); // the smaller club takes turns with the drill
  assert.deepEqual(m.racks.handR.map(i => i.id), ['drill', 'baguette']);
});

test('weapons without a free mount take turns on the least busy one', () => {
  const m = mounts(pack('gatling', 'gatling', 'gatling', 'mortar'));
  assert.deepEqual([...m.of.values()].sort(), ['shoulderL', 'shoulderL', 'shoulderR', 'shoulderR']);
  assert.equal(new Set(Object.values(m.slots).filter(Boolean).map(i => i.uid)).size, 2);
  const busy = mounts(pack('gatling', 'siege', 'cannon')); // the gatling fires all the time, so the cannon waits for the siege gun
  assert.equal(busy.of.get(3), busy.of.get(2));
});

test('every weapon in the game has a model, a mount and a way to use it', () => {
  for (const id in ITEMS) if (ITEMS[id].weapon) {
    const w = WEAPONS[id], hand = MODELS[id] !== 'shoulder';
    assert.ok(MODELS[id], `${id} has no mount`); assert.equal(w?.tip.length, 4, `${id} has no business end`);
    assert.ok(existsSync(new URL(`../assets/mechs/gear/${id}.glb`, import.meta.url)), `${id} has no model file`);
    if (ITEMS[id].type === 'melee') assert.ok(hand && MOVES[w.move] && w.gap > 5, `${id} cannot be swung`);
    else assert.ok(!w.move && !!w.held === hand, `${id} cannot be aimed`);
  }
  for (const id in WEAPONS) assert.ok(ITEMS[id]?.weapon, `${id} is no weapon`);
});

test('every item has a picture for each quarter turn, and every icon has one', () => {
  const there = f => assert.ok(existsSync(new URL(`../assets/mechs/pack/${f}.webp`, import.meta.url)), f);
  for (const id in ITEMS) for (let r = 0; r < 4; r++) there(`${id}-${r}`);
  ICONS.forEach(name => there(`icon-${name}`));
});

test('every recorded opponent can be dressed, with each weapon on a mount', () => {
  for (const round of GHOSTS) for (const [, , gear] of round) {
    const items = gear.map(([id], i) => ({ uid: i + 1, id })), m = mounts(items);
    for (const it of items) if (ITEMS[it.id].weapon) assert.match(m.of.get(it.uid), /^(hand|shoulder)[LR]$/, it.id);
    for (const slot in m.racks) assert.equal(m.racks[slot][0], m.slots[slot]);
  }
});

test('the thorn blade goes on the left arm, unless a shield is there', () => {
  assert.deepEqual(ids(mounts(pack('blaster', 'bramble'))), { handR: 'blaster', handL: 'bramble' });
  assert.deepEqual(ids(mounts(pack('bramble', 'buckler'))), { handR: 'bramble', shield: 'buckler' });
});

test('the cryo cannon goes on the left arm, and on the right one behind a shield', () => {
  assert.deepEqual(ids(mounts(pack('swordfish', 'cryo'))), { handR: 'swordfish', handL: 'cryo' });
  assert.deepEqual(ids(mounts(pack('cryo', 'buckler'))), { handR: 'cryo', shield: 'buckler' });
  assert.deepEqual(ids(mounts(pack('cannon', 'cryo'))), { shoulderR: 'cannon', handL: 'cryo' });
});

test('every mech has four test packs, and hands that can hold things', () => {
  for (const f in FRAMES) assert.equal(Object.values(PACKS).filter(p => p.frame === f).length, 4, f);
  for (const f in FRAMES) assert.ok(FRAMES[f].grip.length === 3 && FRAMES[f].wrist.length === 3, f);
});

test('a shield can stop shots as well as blows', () => {
  for (const id of ['buckler', 'urchinshield']) {
    let stopped = 0;
    for (let seed = 1; seed <= 12; seed++) {
      const f = new Fight({ cls: 'toast', hp: 60, items: pack('cannon') }, { cls: 'toast', hp: 60, items: pack(id) }, seed);
      while (f.over === null) { f.step(); for (const e of f.events.splice(0)) if (e.k === 'prevent') stopped++; }
    }
    assert.ok(stopped > 0, `${id} never stopped a cannon`);
  }
});

test('the test packs are legal, use modelled weapons, and finish', () => {
  for (const k in PACKS) {
    const b = build(k);
    for (const it of b.items) assert.ok(!ITEMS[it.id].cls || ITEMS[it.id].cls === PACKS[k].frame, `${k}: ${it.id} belongs to another mech`);
    for (const it of b.items) assert.ok(check(b.items, it).ok, `${k}: ${it.id} does not fit`);
    assert.equal(floating(b.items).length, 0);
    assert.equal(fusions(b.items).length, 0);
    for (const it of b.items) if (ITEMS[it.id].weapon) assert.ok(MODELS[it.id], `${k}: ${it.id} has no model`);
    for (const o in PACKS) { const f = new Fight(b, build(o), 5); f.finish(); assert.notEqual(f.over, null, `${k} vs ${o} never ends`); }
  }
});

test('a worn shield shows exactly the damage that is stopped', () => {
  let blocked = 0, own = 0;
  for (const k in PACKS) for (const o in PACKS) for (let seed = 1; seed <= 6; seed++) {
    const f = new Fight(build(k), build(o), seed), worn = [k, o].map(p => mounts(build(p).items).slots.shield?.uid);
    const events = [];
    while (f.over === null) { f.step(); const e = f.events.splice(0); foretell(e, worn); events.push(...e); }
    for (const e of events) {
      if (e.k === 'prevent' && e.uid === worn[e.side]) assert.ok(e.block, 'a block by the shield is not shown');
      if (e.k !== 'hurt') continue;
      if (e.block) { assert.notEqual(worn[e.side], undefined); assert.ok(e.soak + e.stop > 0); blocked++; own += e.stop > 0; }
      else if (!e.tag && worn[e.side] !== undefined && e.type !== 'effect' && e.type !== 'direct') assert.equal(e.soak, 0, `${k} vs ${o}: armor stopped a blow behind the shield's back`);
    }
    for (const e of events) if (e.k === 'swing' && e.miss) assert.ok(!e.block);
  }
  assert.ok(blocked > 50 && own > 5, `${blocked} blows on shields, ${own} by their own block`);
});
