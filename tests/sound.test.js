import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { ITEMS } from '../src/data/items.js';
import { NAMED, deed, heft, voice } from '../src/mech/voices.js';

const root = new URL('../src/', import.meta.url), read = f => readFileSync(new URL(f, root), 'utf8');
const source = read('ui/sound.js'), table = name => [...source.match(new RegExp(`const ${name} = \\{([\\s\\S]*?)\\n\\};`))[1].matchAll(/^ {2}(\w+): /gm)].map(m => m[1]);
const ARMS = table('ARMS'), FX = table('FX');

test('every weapon has a sound of its kind', () => {
  const weapons = Object.values(ITEMS).filter(d => d.weapon);
  assert.ok(weapons.length > 80);
  for (const d of weapons) assert.ok(ARMS.includes(voice(d.id, d.type === 'melee')), d.id);
  assert.deepEqual(NAMED.filter(id => !ITEMS[id]?.weapon), [], 'names in voices.js that are no weapons');
  assert.equal(new Set(NAMED).size, NAMED.length);
  assert.deepEqual([heft(.2), heft(4), heft(9)], [0, 1, 1]);
});

test('what is no weapon has a small sound of its kind', () => {
  for (const d of Object.values(ITEMS)) assert.equal(d.weapon ? deed(d) : ARMS.includes(deed(d)), d.weapon ? null : true, d.id);
  assert.deepEqual(['hardtack', 'thermos', 'whetstone', 'mother', 'plating'].map(id => deed(ITEMS[id])), ['munch', 'sip', 'whirr', 'peep', 'clank']);
});

test('every sound that the game asks for exists', () => {
  const files = readdirSync(root, { recursive: true }).filter(f => f.endsWith('.js')).map(f => f.replaceAll('\\', '/'));
  const asked = files.flatMap(f => [...read(f).matchAll(/\bsfx\(([^()]*?'[^)]*?)\)/g)].flatMap(m => [...m[1].matchAll(/(?<!== )'(\w+)'/g)].map(n => [n[1], f])));
  assert.ok(asked.length > 40);
  assert.deepEqual(asked.filter(([name]) => ![...ARMS, ...FX].includes(name) ), []);
  assert.deepEqual(ARMS.filter(n => FX.includes(n)), [], 'one name, two sounds');
  const levels = [...source.match(/const LEVEL = \{([\s\S]*?)\};/)[1].matchAll(/(\w+): [\d.]+/g)].map(m => m[1]);
  assert.ok(levels.length > 20); assert.deepEqual(levels.filter(n => !FX.includes(n)), [], 'a level for nothing');
});
