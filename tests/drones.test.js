import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { ITEMS } from '../src/data/items.js';
import { DRONES, ESCORT, escort } from '../src/mech/roster.js';
import { PACKS, build } from '../src/mech/packs.js';

const file = id => new URL(`../assets/mechs/gear/${id}.glb`, import.meta.url);
const pack = (...ids) => ids.map((id, i) => ({ uid: i + 1, id }));
const names = list => list.map(i => i.id);
const critters = Object.keys(ITEMS).filter(id => ITEMS[id].type === 'critter');
const source = name => readFileSync(new URL(`../src/mech/${name}.js`, import.meta.url), 'utf8');
/** The keys of a table in a file that needs the 3D library and so cannot be loaded here. */
const table = (file, name) => { const s = source(file), a = s.indexOf(`export const ${name} = {`); assert.ok(a >= 0, name); return [...s.slice(a, s.indexOf('\n};', a)).matchAll(/^ {2}(\w+)(?:\(|:)/gm)].map(m => m[1]); };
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
    if (D.gait === 'roll') assert.ok(any(/^wheel/), `${id} has no wheels`);
    if (['flap', 'buzz'].includes(D.gait)) assert.ok(has.includes('wingL') && has.includes('wingR'), `${id} has no wings`);
    if (!D.low) assert.ok(any(/^fire\d/), `${id} flies without thrusters`);
    if (D.hit === 'flame') assert.ok(has.includes('muzzle'), `${id} has no nozzle`);
    for (const n of has) if (/^(wing|leg|thigh|shin|foot|arm).*L$/.test(n)) assert.ok(has.includes(n.slice(0, -1) + 'R'), `${id}: ${n} has no partner`);
  }
});

test('every drone has a role to play, a weapon to play it with, and moves that exist', () => {
  const hits = table('moves', 'HITS'), aids = table('moves', 'AIDS'), arms = table('moves', 'ARMS'), roles = table('tactics', 'BOOK');
  for (const id of critters) {
    const D = DRONES[id], has = parts(id);
    if (D.hit) assert.ok(hits.includes(D.hit), `${id}: ${D.hit}`);
    if (D.aid) assert.ok(aids.includes(D.aid), `${id}: ${D.aid}`);
    assert.ok(arms.includes(D.arm), `${id}: ${D.arm}`);
    assert.ok(roles.includes(D.role), `${id} has no role`);
    assert.ok(has.some(n => n.startsWith('gun')) && has.includes('barrel1'), `${id} has no gun`);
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
