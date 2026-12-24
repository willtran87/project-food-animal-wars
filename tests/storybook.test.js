import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { S, E, END, PAGES, TEXT, SIZE, OLD, GLOW, BULBS, FULL, DYING, LAST, SHUT, FALL, BULB, BANG, lights, dies, pageAt, says } from '../src/ui/book/kit.js';
import { CUTS, SAWN, FED, DAYS, DAY, night, LESSON, FOUND, BRAINY, ROWS, TOP, NAMED, wakes, GEAR, SEA, FOLDS, CALLED, DOORS, SHOTS } from '../src/ui/book/pages.js';
import { CUES, Sounds, score } from '../src/ui/book/sound.js';
import { STILLS, CLOSED } from '../src/ui/storybook.js';

const read = f => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');

test('every sheet of the storybook has its picture, and every picture is used', () => {
  const there = readdirSync(new URL('../assets/book/', import.meta.url)).map(f => f.replace('.webp', ''));
  assert.deepEqual(Object.keys(SIZE).filter(n => !there.includes(n)), []);
  assert.deepEqual(there.filter(n => !SIZE[n]), []);
  assert.deepEqual(Object.keys(OLD).filter(n => !existsSync(new URL(`../assets/title/${n}.webp`, import.meta.url))), []);
  const named = [...read('src/ui/book/pages.js').matchAll(/\b(?:cut|stand|behind|lamps|lies)\('([\w-]+)'/g)].map(m => m[1]);
  assert.ok(named.length > 40);
  assert.deepEqual(named.filter(n => !SIZE[n] && !OLD[n] && !['v', 'w'].includes(n)), []);
});

test('the pages of the storybook follow each other, and each has time for its text', () => {
  assert.equal(S.length, PAGES + 1); assert.equal(TEXT.length, PAGES); assert.equal(E[PAGES], END);
  for (let n = 1; n <= PAGES; n++) {
    assert.ok(S[n] < E[n] && (n === 1 || S[n] >= E[n - 1]));
    assert.equal(pageAt(S[n]), n); assert.equal(pageAt(E[n] - 1), n);
    assert.equal(TEXT[n - 1][0], n);
    assert.ok(pageAt(STILLS[n - 1]) === n && STILLS[n - 1] >= says(n), `the still of page ${n} does not show the whole text`);
    assert.ok(E[n] - says(n) >= 30, `the whole sentence of page ${n} stands for ${(E[n] - says(n)) / 10} seconds`);
  }
  assert.ok(END <= 960, 'nobody wants to wait longer than that');
});

test('what happens on a page of the storybook happens while it is open', () => {
  const inside = (n, ...beats) => beats.forEach(b => assert.ok(b >= S[n] && b < E[n], `beat ${b} is not on page ${n}`));
  inside(1, ...CUTS.flatMap(([a, , c]) => [a, a + SAWN, c]), FED);
  inside(2, ...DAYS.flatMap(d => d.slice(0, 4)));
  DAYS.flatMap(d => d.slice(0, 4)).reduce((a, b) => { assert.ok(b > a, 'the days overlap'); return b; });
  DAYS.forEach(([, dark, back, day]) => { assert.ok(night(back - 1) > .9, 'it is not dark'); assert.ok(night(day) < .01, 'it is not light'); assert.ok(dark < back); });
  DAYS.forEach(([knife, ...rest], n) => { assert.equal(knife, DAYS[0][0] + n * DAY); assert.deepEqual(rest.slice(0, 3).map(b => b - knife), DAYS[0].slice(1, 4).map(b => b - DAYS[0][0])); assert.equal(rest[4], DAYS[0][5], 'no day is faster than another'); });
  assert.equal(DAY, 24); assert.equal((FULL - DAYS[0][0]) % 6, 0, 'the knife misses the beat');
  inside(3, GLOW, BULBS, FULL);
  inside(4, ...ROWS.flatMap((_, r) => [0, 1, 2, 3, 4, 5, 6, 7].map(c => wakes(r, c))));
  inside(4, S[4] + TOP, S[4] + NAMED);
  inside(5, ...LESSON.flat(), GEAR, SEA, FOUND, S[5] + BRAINY);
  assert.ok(TEXT[4][2].split(' ')[5] === 'think.' && S[5] + BRAINY > says(5, 5) && S[5] + BRAINY < says(5, 6), 'it is called Brains when the book says that it could think');
  inside(6, BANG, S[6] + CALLED, ...Object.values(FOLDS).map(t => S[6] + t), ...DOORS.map(t => S[6] + t + 3));
  inside(7, ...SHOTS, DYING, LAST, SHUT);
  assert.ok(SHUT - LAST >= 10, 'it stays dark for a moment before the curtain falls');
  for (let i = 0; i < BULB; i++) assert.ok(lights(i) <= FULL && dies(i) >= DYING && dies(i) <= LAST);
  assert.deepEqual(Array.from({ length: BULB }, (_, i) => i).filter(i => dies(i) === LAST), [16]); // one last bulb, in the middle
});

test('the curtain of the title begins where the one of the book ends', () => {
  assert.ok(FALL >= 15 && SHUT + FALL < END, 'it falls slowly, and is down before the title comes');
  const css = read('theatre.css'), dim = +read('src/ui/storybook.js').match(/const house = b => `brightness\(\$\{key\(b, \[LAST - 9, 1\], \[LAST, ([\d.]+)\]\)/)[1];
  assert.ok(Math.abs(1 - dim - +css.match(/@keyframes dark \{ from \{ opacity: ([\d.]+)/)[1]) < .001, 'the light jumps');
  const [wide, tall] = OLD.panel, webp = readFileSync(new URL('../assets/title/panel.webp', import.meta.url)), at = webp.indexOf('VP8X') + 12, ratio = (webp.readUIntLE(at + 3, 3) + 1) / (webp.readUIntLE(at, 3) + 1); // without a height of its own the sheet keeps its shape
  for (const name of ['gather', 'gather-right']) assert.ok(Math.abs(+css.match(new RegExp(`@keyframes ${name} \\{ from \\{ transform: [^;]*scale\\(1, ([\\d.]+)\\)`))[1] - tall / (wide * ratio)) < .002, 'its hem jumps');
});

test('the ground of a page never lies on top of the leaf that is turning', () => {
  assert.doesNotMatch(read('src/ui/book/pages.js'), /cut\('ground'/, 'use p.ground(), which waits until the leaf has come to rest');
  assert.match(read('src/ui/book/kit.js'), /ground\(\) \{[^\n]*cut\('ground'[^\n]*show\(el, b >= this\.S\)/);
});

test('every noise and note of the storybook can be played', () => {
  for (const [at, name] of CUES) { assert.ok(at >= 0 && at <= END, `${name} at ${at}`); assert.equal(typeof Sounds.prototype[name], 'function', name); }
  const notes = score();
  notes.forEach(([t, how, note, vol, long], i) => {
    assert.ok([t, note, vol, long].every(Number.isFinite) && vol > 0 && long > 0);
    assert.equal(typeof Sounds.prototype[how], 'function', how);
    if (i) assert.ok(t >= notes[i - 1][0]);
  });
  assert.ok(notes[0][0] > 2 && notes[0][0] < 4, 'it begins as the book opens');
  assert.ok(Math.abs(notes.at(-1)[0] - LAST / 10) < .01, 'the last note comes with the last bulb');
  assert.equal((S[6] - FULL) % 24, 0, 'the march starts with page 6, on the first beat of a bar');
  const gaps = notes.slice(1).map((n, i) => n[0] - notes[i][0]).filter((g, i) => notes[i][0] < E[6] / 10);
  assert.ok(Math.max(...gaps.slice(0, -1)) < 2.2, 'the music stops too early');
});

test('the sheet of the storybook touches nothing outside the book', () => {
  const rules = [...read('storybook.css').replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{}]+)\{/g)].map(m => m[1].trim()).filter(s => !s.startsWith('@'));
  assert.ok(rules.length > 30);
  assert.deepEqual(rules.filter(s => !s.startsWith('.book')), []);
  // and the sheets of the game have no plans for what is in it
  const used = new Set(['src/ui/storybook.js', 'src/ui/book/kit.js', 'src/ui/book/pages.js'].map(read).join('').matchAll(/h\([`']\w+((?:\.\w+)+)/g).flatMap(m => m[1].slice(1).split('.')));
  assert.ok(used.has('popup') && used.has('telling'));
  const others = ['styles.css', 'mech-battle.css', 'theatre.css', 'shop.css'].map(read).join('').replace(/\/\*[\s\S]*?\*\//g, '');
  assert.deepEqual([...used].filter(c => new RegExp(`(^|[},])\\s*\\.${c}(?![\\w-])\\s*[{,:]`, 'm').test(others)), []);
});

test('the script that cuts the storybook has no two things of one name', () => {
  const names = [...read('tools/blender/paper_book.py').matchAll(/^def (\w+)\(/gm)].map(m => m[1]);
  assert.ok(names.length > 50);
  assert.deepEqual(names.filter((n, i) => names.indexOf(n) !== i), []);
});

test('the closed book waits only for sheets that there are, and for far fewer than all of them', () => {
  assert.deepEqual(CLOSED.filter(n => !SIZE[n] && !OLD[n]), []);
  assert.ok(CLOSED.length < Object.keys(SIZE).length / 4);
});
