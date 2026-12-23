import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { ITEMS } from '../src/data/items.js';
import { DRONES, ESCORT, escort } from '../src/mech/roster.js';
import { PACKS, build } from '../src/mech/packs.js';

const file = id => new URL(`../assets/mechs/gear/${id}.glb`, import.meta.url);
const pack = (...ids) => ids.map((id, i) => ({ uid: i + 1, id }));
const names = list => list.map(i => i.id);
// The Citrus Eel's critters have no approved design yet. Take each one off this list when its drone is made.
const WAITING = ['potatodumpling', 'sparkling', 'clockmoth', 'scrounger', 'thundercock', 'autochef'];
const critters = Object.keys(ITEMS).filter(id => ITEMS[id].type === 'critter' && !WAITING.includes(id));
/** The effects that an item's rules name, however deep. */
const deeds = v => Array.isArray(v) ? [...(typeof v[0] === 'string' ? [v[0]] : []), ...v.flatMap(deeds)] : v && typeof v === 'object' ? Object.values(v).flatMap(deeds) : [];
/** The names of the moving parts in a model file. */
const parts = id => { const b = readFileSync(file(id)); assert.equal(b.toString('latin1', 0, 4), 'glTF', id); return JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))).nodes.map(n => n.name); };

test('every spirit and critter is a drone with a model of its own, and nothing else is', () => {
  assert.deepEqual(Object.keys(DRONES).sort(), [...critters].sort());
  for (const id of critters) assert.ok(existsSync(file(id)), `${id} has no model file`);
});

test('a drone shows a blow exactly when its item deals one, and always shows something', () => {
  for (const id of critters) {
    const does = deeds(ITEMS[id].fx), hurts = does.includes('dmg') || does.includes('steal');
    assert.equal(!!DRONES[id].hit, hurts, `${id}: ${does}`);
    assert.ok(DRONES[id].hit || DRONES[id].aid, `${id} does nothing that can be seen`);
  }
});

test('every model has the parts that its moves need', () => {
  for (const id of critters) {
    const has = parts(id), D = DRONES[id], any = r => has.some(n => r.test(n));
    assert.ok(has.includes('eye') || has.includes('muzzle'), `${id} has nothing to act from`);
    if (['run', 'walk', 'crawl', 'hop'].includes(D.gait)) assert.ok(any(/^(leg|thigh)/), `${id} has no legs`);
    if (['flap', 'buzz'].includes(D.gait)) assert.ok(has.includes('wingL') && has.includes('wingR'), `${id} has no wings`);
    if (!D.low) assert.ok(any(/^fire\d/), `${id} flies without thrusters`);
    if (D.hit === 'flame') assert.ok(has.includes('muzzle'), `${id} has no nozzle`);
    for (const n of has) if (/^(wing|leg|thigh|shin|foot|arm).*L$/.test(n)) assert.ok(has.includes(n.slice(0, -1) + 'R'), `${id}: ${n} has no partner`);
  }
});

test('a mech brings at most three drones: spirits first, then the rarest', () => {
  assert.deepEqual(names(escort(pack('butter', 'drill'))), []);
  assert.deepEqual(names(escort(pack('dumplet', 'messrat', 'cockatrice', 'crow', 'otter'))), ['otter', 'cockatrice', 'crow']);
  assert.deepEqual(names(escort(pack('ratking', 'heron', 'platedrye', 'koi', 'otter'))), ['heron', 'koi', 'otter']);
  for (const k in PACKS) {
    const { items } = build(k), out = escort(items);
    assert.equal(out.length, Math.min(ESCORT, items.filter(i => critters.includes(i.id)).length), k);
  }
});
