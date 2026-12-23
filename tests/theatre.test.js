import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';

const read = f => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
const missing = names => [...new Set(names)].filter(n => !existsSync(new URL(`../assets/title/${n}.webp`, import.meta.url)));
const letters = text => [...text.toLowerCase()].filter(c => c !== ' ').map(c => `letter-${c}`);

test('every letter of the signs on the title and end screens is cut', () => {
  const name = read('src/ui/title.js').match(/const NAME = '([^']+)'/)[1];
  const signs = [...read('src/ui/finale.js').match(/const SIGN = \{(.+)\}/)[1].matchAll(/'([^']+)'/g)].map(m => m[1]);
  assert.equal(signs.length, 3);
  assert.deepEqual(missing([name, ...signs].flatMap(letters)), []);
});

test('every sheet of the paper theatre has its picture', () => {
  const code = ['src/ui/title.js', 'src/ui/finale.js', 'src/ui/theatre.js'].map(read).join('\n');
  const named = [...code.matchAll(/\blayer\('([a-z0-9-]+)'/g)].map(m => m[1]);
  const listed = [...code.matchAll(/const (?:LAYERS|PAPER) = \[(.+)\]/g)].flatMap(m => [...m[1].matchAll(/'([^']+)'/g)].map(x => x[1]));
  const styled = [...read('theatre.css').matchAll(/assets\/title\/([a-z0-9-]+)\.webp/g)].map(m => m[1]);
  assert.ok(named.length > 4 && listed.length > 20 && styled.length > 5);
  assert.deepEqual(missing([...named, ...listed, ...styled, 'ration', 'pack', 'rose', 'carrots', 'posy']), []);
});
