import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS, RECIPES } from '../src/data/items.js';
import { TYPES, describe } from '../src/core/text.js';
import { at, findItems, findRecipes, fold, plain, says, words } from '../src/core/search.js';

const all = Object.keys(ITEMS), names = q => findItems(all, q).name.map(f => ITEMS[f.id].name);

test('every item is found first by its own name, typed in any way', () => {
  for (const d of Object.values(ITEMS)) assert.equal(names(d.name.toUpperCase())[0], d.name);
  assert.ok(names('flambe').includes('Flambé Skillet') && names('consomme').length >= 2);
  assert.deepEqual(names('skillet flam'), names('flam skillet'));
});

test('the search takes no word for another one that only contains it', () => {
  assert.equal(at('a shot', 'hot'), -1);
  assert.equal(at('red hot', 'hot'), 4);
  assert.equal(at('flamesaber', 'saber', true), 5);
  const { kind } = findItems(all, 'hot');
  assert.ok(kind.length > 5 && kind.every(f => ITEMS[f.id].tags.includes('hot')));
  assert.equal(fold('Flambé’s').length, 'Flambé’s'.length);
  assert.deepEqual(words('  Hot,  hot melee '), ['hot', 'melee']);
});

test('kinds and effects are found too, each item once, with the line that says it', () => {
  const { name, kind, text } = findItems(all, 'legendary melee');
  assert.equal(name.length, 0);
  assert.ok(text.every(f => !kind.includes(f)));
  assert.deepEqual(kind.map(f => f.id).sort(), all.filter(id => ITEMS[id].rarity === 'l' && ITEMS[id].type === 'melee').sort());
  const heal = findItems(all, 'heal'), ids = Object.values(heal).flat().map(f => f.id);
  assert.ok(heal.text.length > 10); assert.equal(new Set(ids).size, ids.length);
  for (const { id, line } of heal.text) { assert.ok(says(line.join(' '), ['heal']), id); assert.ok(describe(id, { id, gl: [] }).some(l => l[1] === line[1])); }
  const icons = findItems(all, 'siphon').text; // a word that is only drawn as an icon in the data
  assert.ok(icons.some(f => /\{leech\}/.test(f.line[1]) && /Siphon/.test(plain(f.line[1]))));
  for (const t of Object.values(TYPES)) assert.ok(Object.values(findItems(all, t)).flat().length, t);
  assert.deepEqual(findItems(all, ' '), { name: [], kind: [], text: [] });
  assert.equal(Object.values(findItems(all, 'xyzzy')).flat().length, 0);
});

test('a recipe is found by what it makes and by its parts, what it makes first', () => {
  const list = findRecipes(RECIPES, 'skillet'), makes = list.map(r => ITEMS[r.out].name.includes('Skillet'));
  assert.ok(makes[0] && list.length > makes.filter(Boolean).length);
  assert.deepEqual(makes, [...makes].sort((a, b) => b - a));
  assert.ok(list.every(r => [r.out, ...r.parts, ...r.keep].some(id => ITEMS[id].name.includes('Skillet'))));
});
