import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { Troupe } from '../src/ui/dance.js';
import { ITEMS, CLASSES, RARITY } from '../src/data/items.js';
import { describe } from '../src/core/text.js';
import { WINS } from '../src/core/run.js';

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
  const styled = [...`${read('theatre.css')}${read('shop.css')}`.matchAll(/assets\/title\/([a-z0-9-]+)\.webp/g)].map(m => m[1]);
  assert.ok(named.length > 4 && listed.length > 20 && styled.length > 5);
  assert.deepEqual(missing([...named, ...listed, ...styled, 'ration', 'pack', 'rose', 'carrots', 'posy']), []);
});

test('the shop can write every name on its shelves in cut letters', () => {
  const cut = new Set(read('tools/cutfont.py').match(/^CUTS = \{[\s\S]+?^\}/m)[0].matchAll(/^ {4}['"](.)['"]: /gm).map(m => m[1]));
  for (const m of read('tools/cutfont.py').matchAll(/^CUTS\['(.)'\]/gm)) cut.add(m[1]);
  assert.ok(cut.size > 45, `only ${cut.size} letters found`); // small letters are the capitals, smaller
  const names = [...Object.values(ITEMS), ...Object.values(CLASSES)].map(d => d.name).join('').replaceAll('\'', '’') + '0123456789/%×Held'; // both apostrophes share one shape
  assert.deepEqual([...new Set(names)].filter(c => c !== ' ' && !cut.has(c) && !cut.has(c.toUpperCase())), []);
});

test('no item says twice that something lasts until it ends', () => {
  for (const id in ITEMS) for (const [, text] of describe(id)) assert.ok(text.split('until it ends').length < 3, `${id}: ${text}`);
  assert.ok(describe('shellrack').some(([, t]) => t === 'When Cornered: items inside trigger 40% faster and take 25% less damage until it ends.'));
});

test('messages look the same whatever stands before them on the stage', () => {
  // the strip that holds them stays when the screen changes, so after the first battle the shop came after it, and `.bench ~ .toasts` no longer fitted
  const rules = ['styles.css', 'theatre.css', 'shop.css', 'mech-battle.css'].flatMap(f => read(f).match(/^[^\n{]*\.toasts?\b[^\n{]*(?=\{)/gm) || []);
  assert.ok(rules.length >= 4);
  assert.deepEqual(rules.filter(r => /[~+]/.test(r)), []);
  assert.match(read('shop.css').match(/^\.toast \{.*$/m)[0], /; color: #/); // or it takes the colour of the screen: cream on cream
});

test('no sheet takes a name for itself that an earlier one uses inside something', () => {
  // `.won` for a flag once also shrank `.result.won`, the window after a won battle
  const parts = s => { let deep = 0; return [...s].reduce((r, c) => { deep += (c === '(') - (c === ')'); if (c === ',' && !deep) r.push(''); else r[r.length - 1] += c; return r; }, ['']).map(x => x.trim()); };
  const sheets = [...read('index.html').matchAll(/rel="stylesheet" href="([\w-]+\.css)"/g)].map(m => ({ file: m[1], rules: [...read(m[1]).replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{}]+)\{/g)].map(m => m[1].trim()).filter(s => !s.startsWith('@')).flatMap(parts) }));
  const alone = rules => new Set(rules.map(s => s.match(/^\.([\w-]+)(?:::?[\w-]+)?$/)?.[1]).filter(Boolean));
  assert.ok(sheets.length > 3);
  sheets.forEach(({ file, rules }, i) => {
    const before = sheets.slice(0, i).flatMap(s => s.rules), known = alone(before);
    for (const name of alone(rules)) if (!known.has(name)) assert.deepEqual(before.filter(s => new RegExp(`\\.${name}(?![\\w-])`).test(s)), [], `.${name} in ${file}`);
  });
});

test('every rarity has a card of its own colour behind its offers', () => {
  const cards = read('src/ui/room.js').match(/export const BACKING = \{(.+)\}/)[1].matchAll(/(\w): '(#[0-9a-f]{6})'/g), colours = Object.fromEntries([...cards].map(m => [m[1], m[2]]));
  assert.deepEqual(Object.keys(colours).sort(), Object.keys(RARITY).sort());
  const far = (a, b) => Math.hypot(...[1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16) - parseInt(b.slice(i, i + 2), 16)));
  for (const a in colours) for (const b in colours) if (a < b) assert.ok(far(colours[a], colours[b]) > 55, `${a} and ${b} look alike`);
});

test('the script that cuts the sheets has no two things of one name', () => {
  const names = [...read('tools/blender/paper_title.py').matchAll(/^def (\w+)\(/gm)].map(m => m[1]);
  assert.ok(names.length > 50);
  assert.deepEqual(names.filter((n, i) => names.indexOf(n) !== i), []);
});

test('flags and thoughts lie where their pictures were cut', () => {
  const py = read('tools/blender/paper_title.py'), js = read('src/ui/shop.js'), number = (s, name) => +s.match(new RegExp(`\\b${name} = (\\d+)`))?.[1];
  const [, sag, flags] = py.match(/^SAG, FLAGS = (\d+), (\d+)/m), wide = py.match(/^def flag_at\(i, w=(\d+)\)/m)[1];
  assert.deepEqual([number(js, 'SAG'), number(js, 'FLAGS'), number(js, 'WIDE')], [+sag, +flags, +wide]);
  assert.equal(+flags, WINS);
  assert.equal(read('src/ui/standee.js').match(/const MOODS = \[(.+)\]/)[1].split(',').length, number(py, 'MOODS'));
});

test('the pilots dance each in their own time', () => {
  let seed = 7;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const ids = ['toast', 'berry', 'sushi', 'gecko', 'hare', 'boar', 'eel', 'somebody new'], troupe = new Troupe(ids, random), film = Array.from({ length: 3000 }, () => troupe.step()); // five minutes
  const turns = film.slice(1).map((now, n) => now.filter((m, i) => m.way !== film[n][i].way).length);
  assert.ok(Math.max(...turns) <= 1, 'two of them turn on the same step');
  ids.forEach((id, i) => {
    const left = film.filter(f => f[i].way < 0).length / film.length, turned = film.filter((f, n) => n && f[i].way !== film[n - 1][i].way).length;
    assert.ok(left > .15 && left < .85, `${id} faces left ${Math.round(left * 100)}% of the time`);
    assert.ok(turned > 40, `${id} turns only ${turned} times`);
    assert.ok(film.every(f => Math.abs(f[i].x) < 20 && f[i].y <= 0 && f[i].y > -50 && Math.abs(f[i].turn) < 7), `${id} leaves its place`);
  });
  const still = film.filter(f => new Set(f.map(m => Math.round(m.clock * 2) % 4)).size === 1).length;
  assert.ok(still < film.length * .02, 'they bounce together');
});

test('the first curtain is there before any code, with everything its script moves', () => {
  const page = read('index.html'), css = read('curtain.css'), boot = page.match(/<div id="boot"[\s\S]+?<\/div>/)[0];
  for (const part of ['c-floor', 'c-half', 'c-half right', 'c-pilot', 'c-gloom', 'c-fringe', 'c-sign']) assert.ok(boot.includes(`class="${part}"`), part);
  for (const used of read('src/ui/curtain.js').matchAll(/querySelector\('([^']+)'\)/g)) assert.ok(boot.includes(used[1][0] === '.' ? `class="${used[1].slice(1)}"` : `<${used[1]}`), used[1]);
  for (const [, file] of [...css.matchAll(/url\(([^)]+)\)/g), ...page.matchAll(/rel="preload"[^>]+href="([^"]+)"/g)]) assert.ok(existsSync(new URL(`../${file}`, import.meta.url)), file);
  assert.ok(page.indexOf('<div id="boot"') < page.indexOf('src/main.js'));
});

test('the sign of the first curtain turns into the one that opens the book without a jump', () => {
  const curtain = read('curtain.css'), book = read('storybook.css'), place = rule => ['left', 'top', 'width', 'height', 'rotate'].map(k => rule.match(new RegExp(`(?:^|[ ;{])${k}: ([^;]+);`))?.[1]);
  const rule = (css, name) => css.match(new RegExp(`^${name.replaceAll('.', '\\.')} \\{.*$`, 'm'))[0];
  const [a, b] = [place(rule(curtain, '.c-sign')), place(rule(book, '.book .hanger'))];
  assert.ok(a.every(Boolean)); assert.deepEqual(a, b);
  const size = name => { const f = readFileSync(new URL(`../assets/title/${name}.webp`, import.meta.url)), at = f.indexOf('VP8X') + 12; return [f.readUIntLE(at, 3), f.readUIntLE(at + 3, 3)]; };
  assert.deepEqual(size('restock'), size('opener'), 'front and back have one shape');
});

test('the left half of the curtain lies on top everywhere, so the seam stays where it is', () => {
  const boot = read('index.html'), book = read('src/ui/storybook.js');
  assert.ok(boot.indexOf('c-half right') < boot.indexOf('class="c-half"'));
  for (const file of ['title', 'finale']) assert.match(read(`src/ui/${file}.js`), /layer\('panel', 'right'\), layer\('panel', 'left'\)/, file);
  assert.match(book, /const curtain = \[1, -1\]/); assert.match(book, /flipped\(cut\('panel', 750, -30\)\), cut\('panel', -10, -30\)/);
});

test('every pilot and every look of an opponent has its picture', () => {
  const looks = [...read('src/ui/art.js').match(/export const SKINS = \{([\s\S]+?)\};/)[1].matchAll(/'(\w+)'/g)].map(m => m[1]);
  assert.ok(looks.length > 10);
  for (const name of looks) for (const end of ['', '-bench']) assert.ok(existsSync(new URL(`../assets/pilots/${name}${end}.webp`, import.meta.url)), name + end);
});

test('what a merge is shown with is on its sheet of paper', () => {
  assert.deepEqual(missing(['merge', 'merge-pin']), []);
});

test('the shop finds every picture it unpacks while the curtain is shut', () => {
  const [, list] = read('src/ui/shop.js').match(/const PICTURES = (\[.+\]);/), names = new Function(`return ${list}`)();
  assert.ok(names.length > 20);
  for (const name of names) assert.ok(existsSync(new URL(`../assets/${name}.webp`, import.meta.url)), name);
});

test('the arena waits while a screen is being changed, and goes on afterwards', async () => {
  const { hold, turn } = await import('../src/mech/gate.js');
  await turn(); // nothing is in the way
  const free = hold(); let went = false;
  const next = turn().then(() => { went = true; });
  await new Promise(setImmediate);
  assert.equal(went, false);
  const again = hold(); // a second change before the first is over
  free();
  await new Promise(setImmediate);
  assert.equal(went, false);
  again();
  await next;
  assert.equal(went, true);
});

test('no screen is left by a hard cut', () => {
  const main = read('src/main.js');
  for (const file of ['finale', 'panels', 'title', 'bench', 'report']) for (const [call, name] of read(`src/ui/${file}.js`).matchAll(/\bapp\.(\w+)\(/g)) {
    assert.ok(new RegExp(`^  (async )?${name}\\(`, 'm').test(main), `${call}) in ${file}.js is not in main.js`);
    assert.ok(!['title', 'go'].includes(name), `${call}) in ${file}.js skips the curtain`);
  }
});

test('paper dialogs keep still with "Reduce motion"', () => {
  const css = read('theatre.css'), moving = css.indexOf('animation: swing-in'), calm = css.indexOf('.calm .veil, .calm .modal:has(.paper) { animation: none; }');
  assert.ok(moving > 0 && calm > moving);
  assert.match(read('src/main.js'), /classList\.toggle\('calm', this\.settings\.still\)/);
});
