import test from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS } from '../src/data/items.js';
import { Fight, effectiveCooldown, nextMeltdown, MELTDOWN, BUFFS } from '../src/core/fight.js';
import { shape, findSpot } from '../src/core/grid.js';
import { GHOSTS } from '../src/data/ghosts.js';

const racks = () => [0, 2, 4, 6].flatMap((x, i) => [0, 2, 4].map((y, j) => ({ uid: 100 + i * 3 + j, id: 'crate', x, y, r: 0, gl: [] })));
const build = (ids, hp = 100) => {
  const items = racks();
  ids.forEach((id, i) => { const it = { uid: i + 1, id, x: 0, y: 0, r: 0, gl: [] }; Object.assign(it, findSpot(items, it)); items.push(it); });
  return { cls: 'toast', hp, items };
};
const run = (f, secs) => { const out = [...f.events]; f.events.length = 0; while (f.t < secs - 1e-9 && f.over === null) { f.step(); out.push(...f.events); f.events.length = 0; } return out; };

test('speed-ups divide, slow-downs multiply, both cap at ten times', () => {
  assert.equal(effectiveCooldown(2, 1, 0), 1);
  assert.equal(effectiveCooldown(2, 0, .5), 3);
  assert.equal(effectiveCooldown(2, .5, .5), 2);
  assert.equal(effectiveCooldown(2, 50, 0), .2);
  assert.equal(effectiveCooldown(2, 0, 50), 20);
});

test('meltdown starts at 17s, ramps by the known sequence and ignores armor', () => {
  const seq = [];
  for (let n = 0, i = 0; i < 14; i++) seq.push(n = nextMeltdown(n, 20));
  assert.deepEqual(seq, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18]);
  const f = new Fight(build([]), build([]), 3);
  f.sides[0].armor = 50;
  run(f, MELTDOWN + 3);
  assert.equal(f.sides[0].armor, 50);
  assert.ok(f.sides[0].hp < 100 && f.sides[0].hp === f.sides[1].hp);
});

test('an empty mirror match ends in a draw', () => assert.equal(new Fight(build([]), build([]), 1).finish(), 'draw'));

test('weapons spend charge, and an attack without enough is skipped', () => {
  const heavy = Object.values(ITEMS).filter(d => d.weapon && d.charge >= 2 && !d.core).sort((a, b) => b.charge / b.cd - a.charge / a.cd)[0];
  const f = new Fight(build([heavy.id, heavy.id, heavy.id], 9999), build([], 9999), 5), ev = run(f, 16);
  const swings = ev.filter(e => e.k === 'swing' && !e.extra).length;
  assert.ok(ev.some(e => e.k === 'empty'));
  assert.ok(swings * heavy.charge <= 5 + 16 + 1e-6, `${swings} swings of ${heavy.id}`);
});

test('armor soaks first, then hull', () => {
  const f = new Fight(build([]), build([]), 1), s = f.sides[0];
  s.armor = 6;
  f.hurt(s, 10, 'melee', f.sides[1].units[0]);
  assert.deepEqual([s.armor, s.hp], [0, 96]);
});

test('barbs and siphon are capped by the damage dealt', () => {
  const f = new Fight(build(['fork']), build([]), 4), [me, foe] = f.sides, fork = me.units.find(u => u.def.id === 'fork');
  me.hp = 50; me.st.leech = 99; foe.st.barbs = 99; fork.acc = 9;
  f.events.length = 0;
  f.attack(fork, 1);
  const dealt = 100 - foe.hp;
  assert.ok(dealt > 0 && me.hp === 50, `heals ${dealt}, takes ${dealt}`);
});

test('stun pauses cooldowns but not charge, and does not add up', () => {
  const f = new Fight(build(['fork'], 999), build([], 999), 4), s = f.sides[0], u = s.units.find(q => q.def.id === 'fork');
  s.charge = 0; s.stun = 1; const p = u.p;
  run(f, .5);
  assert.equal(u.p, p);
  assert.ok(s.charge > .4);
  const foeU = f.sides[1].units[0];
  f.act(foeU, ['stun', .2], null, 0);
  assert.ok(s.stun < .55);
});

test('rot and regrowth tick every two seconds', () => {
  const f = new Fight(build([]), build([]), 4), s = f.sides[0];
  s.st.rot = 3; s.armor = 9; run(f, 4);
  assert.equal(s.hp, 94);
  s.st.rot = 0; s.st.mend = 2; run(f, 6);
  assert.equal(s.hp, 96);
});

test('misses do no damage and accuracy follows Lock-On and Ashblind', () => {
  const f = new Fight(build(['fork']), build([]), 4), s = f.sides[0], u = s.units.find(q => q.def.id === 'fork');
  const base = f.accuracy(u);
  s.st.lock = 2; s.st.ash = 5;
  assert.ok(Math.abs(f.accuracy(u) - (base - .15)) < 1e-9);
  u.acc = -9; f.attack(u, 1);
  assert.equal(f.sides[1].hp, 100);
});

test('the same seed always gives the same battle', () => {
  const g = GHOSTS[9].map(([cls, , gear]) => ({ cls, hp: 150, items: gear.map(([id, x, y, r, ...gl], i) => ({ uid: i, id, x, y, r, gl })) }));
  const play = () => { const f = new Fight(g[3], g[20], 42); const ev = run(f, 90); return JSON.stringify([f.over, f.t, ev]); };
  assert.equal(play(), play());
});

test('gear can add hull, as a share and per star', () => {
  assert.equal(new Fight(build(['frame3', 'fork'], 100), build([], 100), 1).sides[0].maxHp, 112);
  const jar = [{ uid: 1, id: 'tipjar', x: 1, y: 0, r: 0, gl: [] }, { uid: 2, id: 'hardtack', x: 2, y: 0, r: 0, gl: [] }, { uid: 3, id: 'whetstone', x: 0, y: 0, r: 0, gl: [] }];
  const s = new Fight({ hp: 100, items: jar }, build([], 100), 1).sides[0];
  assert.equal(s.maxHp, 103); assert.equal(s.hp, 103);
});

test('every item runs in battle without breaking state', () => {
  for (const id of Object.keys(ITEMS)) {
    if (ITEMS[id].type === 'bag') continue;
    const f = new Fight(build([id, 'fork', 'peaches', 'whetstone'], 200), build(['fork', 'buckler', 'sprig'], 200), 8);
    f.finish(60);
    for (const s of f.sides) {
      assert.ok(Number.isInteger(s.hp) && s.hp <= s.maxHp, `${id} hull ${s.hp}`);
      assert.ok(Number.isFinite(s.armor) && s.armor >= 0, `${id} armor ${s.armor}`);
      assert.ok(s.charge >= -1e-6 && s.charge <= s.maxCharge + 1e-6, `${id} charge ${s.charge}`);
      BUFFS.forEach(b => assert.ok(Number.isInteger(s.st[b]) && s.st[b] >= 0, `${id} ${b} ${s.st[b]}`));
    }
  }
});

test('every gland works in weapons, in armor and loose', () => {
  const glands = Object.values(ITEMS).filter(d => d.gland);
  assert.equal(glands.length, 34); // five kinds in five sizes, and nine stones
  for (const g of glands) for (const host of ['fork', 'plating']) {
    const b = build([host, g.id], 200);
    if (ITEMS[host].sockets) b.items.find(i => i.id === host).gl = [g.id];
    assert.ok(Number.isInteger(((f) => { f.finish(60); return f.sides[0].hp; })(new Fight(b, build(['fork'], 200), 2))), g.id);
  }
});

test('recorded opponents are legal builds', async () => {
  const { test: check, isBag, isMain } = await import('../src/core/grid.js');
  assert.equal(GHOSTS.length, 18);
  for (const list of GHOSTS) {
    assert.ok(list.length >= 20);
    for (const [cls, , gear] of list) {
      const items = gear.map(([id, x, y, r, ...inside], uid) => ({ uid, id, x, y, r, gl: inside.filter(k => k[0] !== '~'), fl: inside.filter(k => k[0] === '~') }));
      for (const it of items) {
        const t = check(items.filter(o => o !== it), it);
        assert.ok(ITEMS[it.id] && t.ok, `${it.id} at ${it.x},${it.y}`);
        if (ITEMS[it.id].core || isMain(it)) assert.equal(ITEMS[it.id].cls, cls, `${cls} owns ${it.id}`); // patches bring in other pilots' gear, but not these
        assert.ok(it.gl.length <= ITEMS[it.id].sockets);
        assert.equal(it.fl.length, ITEMS[it.id].flavours || 0, `flavours of ${it.id}`);
      }
      assert.ok(items.some(isBag) && shape(items[0].id));
    }
  }
});

// ---------------------------------------------------------------- rules that came with the fused gear
/** A fight with items at given places: [id, x, y, r]. The rack is 8 wide and 6 high. */
const packed = (mine, theirs = [], hp = 500) => {
  const side = list => ({ cls: 'toast', hp, items: [...racks(), ...list.map(([id, x, y, r = 0], i) => ({ uid: i + 1, id, x, y, r, gl: [] }))] });
  const f = new Fight(side(mine), side(theirs), 11);
  f.of = (s, id) => f.sides[s].units.find(u => u.it.id === id);
  return f;
};

test('a weapon that attacks twice strikes twice for one charge', () => {
  const f = packed([['carvers', 0, 0]]), u = f.of(0, 'carvers'), before = f.sides[0].charge;
  f.events.length = 0; f.attack(u);
  assert.equal(f.events.filter(e => e.k === 'swing').length, 2);
  assert.ok(Math.abs(before - f.sides[0].charge - f.cost(u)) < 1e-9);
});

test('an effect on every fourth hit waits for the fourth hit', () => {
  const f = packed([['crackers', 0, 0]]), u = f.of(0, 'crackers');
  const spice = [];
  for (let i = 0; i < 8; i++) { f.weaponFx(u, 'hit', 0); spice.push(f.sides[0].st.spice); }
  assert.deepEqual(spice, [0, 0, 0, 1, 1, 1, 1, 2]);
});

test('damage gained in battle can be taken back, and never more than was gained', () => {
  const f = packed([['filleter', 0, 0]], [['fork', 0, 0]]), foe = f.of(1, 'fork'), start = foe.dmg;
  f.grow(foe, 2);
  for (const want of [1, 0, 0]) { f.weaponFx(f.of(0, 'filleter'), 'hit', 0); assert.equal(foe.dmg - start, want); }
  assert.equal(f.of(0, 'filleter').grown, 3);
});

test('the lance destroys armor for each empty rack slot ahead of it', () => {
  const shred = more => {
    const f = packed([['rotbore', 0, 0, 1], ...more]); f.sides[1].armor = 100;
    f.weaponFx(f.of(0, 'rotbore'), 'hit', 0);
    return 100 - f.sides[1].armor;
  };
  assert.equal(shred([]), 24);
  assert.equal(shred([['hardtack', 5, 0]]), 18);
  assert.equal(shred([['hardtack', 5, 0], ['chip', 4, 0], ['whetstone', 7, 0]]), 6);
});

test('hull turned into armor never costs the last point', () => {
  const f = packed([['bloodplate', 0, 0]], [], 100), s = f.sides[0], u = f.of(0, 'bloodplate');
  run(f, .1);
  assert.deepEqual([s.hp, s.armor, s.st.leech], [50, 100, 5]);
  s.hp = 6; s.armor = 0; f.run(u, u.fx.find(x => x.on === 'every'), null, 0);
  assert.deepEqual([s.hp, s.armor], [1, 9]);
  f.run(u, u.fx.find(x => x.on === 'every'), null, 0);
  assert.deepEqual([s.hp, s.armor], [1, 9]);
});

test('dumplings count what their neighbours do', () => {
  const act = (id, times, then) => {
    const f = packed([[id, 1, 1], ['fork', 0, 1]]), u = f.of(0, id), fork = f.of(0, 'fork');
    assert.ok(u.stars.includes(fork), `${id} touches the fork`);
    f.sides[0].hp = 200;
    for (let i = 0; i < times; i++) { f.notify(fork, 0); if (i < times - 1) assert.equal(f.sides[0].hp, 200, `${id} went off early`); }
    then(f.sides[0], fork, f);
  };
  act('mochi', 6, s => { assert.equal(s.hp, 235); assert.equal(Math.max(...BUFFS.map(b => s.st[b])), 2); });
  act('fondue', 5, s => { assert.deepEqual([s.maxHp, s.hp], [518, 218]); assert.equal(BUFFS.reduce((n, b) => n + s.st[b], 0), 2); });
  act('bloodling', 6, (s, _, f) => { assert.equal(s.hp, 210); assert.equal(f.sides[1].hp, 490); });
  act('ironling', 8, (s, fork) => { assert.equal(s.armor, 12); assert.equal(fork.grown, 2); });
});

test('more of the buff there is most of', () => {
  const f = packed([['mochi', 1, 1]]), s = f.sides[0];
  s.st.mend = 3; s.st.spice = 1; f.act(f.of(0, 'mochi'), ['top', 2], null, 0);
  assert.deepEqual([s.st.mend, s.st.spice], [5, 1]);
});

test('the tonic waits until both mechs are hurt, and works once', () => {
  const f = packed([['tonic', 0, 0]]), [a, b] = f.sides;
  a.hp = 300; run(f, .5); assert.equal(a.st.leech, 0);
  b.hp = 300; run(f, 1); assert.equal(a.st.leech, 3); assert.ok(f.of(0, 'tonic').used);
  run(f, 2); assert.equal(a.st.leech, 3);
});

test('gauntlets make a weapon heavier and slower, and turn its hits into armor', () => {
  const plain = packed([['fork', 1, 1]]).of(0, 'fork'), f = packed([['butchers', 0, 0], ['fork', 2, 0]]), u = f.of(0, 'fork');
  assert.ok(f.of(0, 'butchers').stars.includes(u));
  assert.ok(Math.abs(u.dmgPct - .2) < 1e-9); assert.ok(u.speed < plain.speed);
  f.near(u, 'starHit', 0);
  assert.equal(f.sides[0].armor, 7);
});

test('the boil heals when a flask beside it is used, more for each food', () => {
  const heal = more => {
    const f = packed([['boil', 1, 1], ['thermos', 0, 1], ...more]), s = f.sides[0]; s.hp = 100;
    f.near(f.of(0, 'thermos'), 'starUsed', 0);
    return s.hp - 100;
  };
  assert.equal(heal([]), 10);
  assert.equal(heal([['hardtack', 1, 0]]), 13);
});

// ---------------------------------------------------------------- rules that came with the gear for every pilot
const calm = f => { for (const s of f.sides) for (const u of s.units) u.cd = 0; f.sides.forEach(s => { s.gear = []; s.clocks = []; }); return f; };

test('effects that count: gained, spent, dealt, and reaching an amount once', () => {
  const f = calm(packed([['brothdrinker', 0, 0], ['brothcore', 2, 2], ['samovar', 4, 0], ['fshadows', 6, 2]])), [s, foe] = f.sides, u = f.of(0, 'samovar');
  s.hp = 300;
  f.gain(s, 'broth', 19, u); assert.equal(s.hp, 300);
  f.gain(s, 'broth', 21, u); assert.equal(s.hp, 320, 'twice 20 broth, twice 10 hull'); assert.equal(foe.hp, 480);
  f.pay(s, { broth: 34 }, u); assert.equal(f.count(s, 'buffs'), 6);
  f.pay(s, { broth: 1 }, u); assert.equal(f.count(s, 'buffs'), 25);
  for (const b of BUFFS) s.st[b] = 0;
  const hexed = f.count(foe, 'debuffs');
  f.hurt(foe, 24, 'effect', u); assert.equal(f.count(foe, 'debuffs'), hexed + 2, '20 stolen before, 24 now');
  s.st.lock = s.st.barbs = 7; s.st.broth = 6; run(f, .2); assert.equal(s.st.spice, 0);
  s.st.broth = 7; run(f, .4); assert.equal(s.st.spice, 5);
  s.st.spice = 0; run(f, .6); assert.equal(s.st.spice, 0, 'only once');
});

test('an effect that waits for its price fires as soon as it can, and rests after', () => {
  const f = calm(packed([['arccutter', 0, 0], ['crownroast', 2, 0]])), [s, foe] = f.sides;
  s.st.mend = 7; run(f, .1); assert.deepEqual([s.st.mend, foe.st.ash], [4, 8]);
  run(f, 3); assert.equal(s.st.mend, 4, 'still working'); assert.equal(foe.st.ash, 8);
  run(f, 6.2); assert.deepEqual([s.st.mend, foe.st.ash], [1, 8], 'worn off, and used again');
  run(f, 13); assert.equal(foe.st.ash, 0);
  s.st.broth = 20; run(f, 13.1); assert.equal(s.st.broth, 10); assert.ok(s.invuln > 2);
  run(f, 16); assert.equal(s.st.broth, 10, 'once per battle');
});

test('buffs can be doubled, protected and cancelled', () => {
  const f = calm(packed([['fork', 0, 0], ['crook', 1, 0]], [['pressurehelm', 0, 0], ['magpie', 2, 0]])), [s, foe] = f.sides, u = f.of(0, 'fork'), bird = f.of(1, 'magpie');
  u.twin = 1; foe.deny = 0; f.gain(s, 'spice', 2, u); assert.equal(s.st.spice, 4);
  foe.deny = 1; f.gain(s, 'spice', 2, u); assert.equal(s.st.spice, 4);
  assert.equal(s.keepChance, .5); s.keepChance = 0; s.keep = 1; s.st.lock = 3;
  f.act(bird, ['purge', 2, 'lock', true], null, 0); assert.deepEqual([s.st.lock, s.st.spice, s.keep], [2, 4, 0], 'one was protected, and only Lock-On is stripped');
  s.keepChance = 1; f.act(bird, ['pilfer', 3], null, 0); assert.equal(f.count(s, 'buffs'), 6);
});

test('debuffs can be reflected, resisted by chance or by kind, stick, and wear off', () => {
  const f = calm(packed([['devilegg', 0, 0], ['fork', 3, 0]], [['fork', 0, 0]])), [s, foe] = f.sides, mine = f.of(0, 'fork'), theirs = f.of(1, 'fork');
  assert.equal(s.reflect, 3);
  f.debuff(s, 'rot', 5, theirs); assert.deepEqual([s.st.rot, foe.st.rot, s.reflect], [2, 3, 0]);
  s.ward = { frost: 2 }; f.debuff(s, 'frost', 3, theirs); f.debuff(s, 'ash', 1, theirs); assert.deepEqual([s.st.frost, s.st.ash], [1, 1]);
  s.shrugLock = .1; s.st.lock = 10; f.debuff(s, 'rot', 9, theirs); assert.equal(s.st.rot, 2);
  foe.stick = 1; f.act(mine, ['cleanse', 5], null, 0); assert.equal(f.count(s, 'debuffs'), 4);
  foe.stick = 0; s.cleanseMore = 1; f.act(mine, ['cleanse', 1], null, 0); assert.equal(f.count(s, 'debuffs'), 2);
  f.debuff(foe, 'ash', 6, mine, 1); assert.equal(foe.st.ash, 6); run(f, 1.1); assert.equal(foe.st.ash, 0);
});

test('a can is thrown once, or as often as a caddy likes', () => {
  const throws = more => { const f = packed([['can', 2, 1], ...more], [], 9999); return run(f, 12).filter(e => e.k === 'swing').length; };
  assert.equal(throws([]), 1); assert.ok(throws([['caddy', 2, 2]]) >= 4);
  const f = calm(packed([['expired', 1, 1], ['fork', 1, 2], ['pepper', 5, 5]])), [, foe] = f.sides, u = f.of(0, 'expired');
  f.act(u, ['melt'], null, 0); f.act(u, ['melt'], null, 0);
  assert.equal(foe.melt, 2); assert.equal(foe.hp, 497); assert.ok(Math.abs(f.critChance(f.of(0, 'fork')) - .16) < 1e-9);
});

test('tags: neighbours are counted by tag, and a spoiled shell changes them', () => {
  const f = packed([['lens', 1, 1], ['pepper', 0, 0], ['roe', 1, 0], ['sprig', 2, 0], ['tonic', 0, 1], ['coolant', 2, 1], ['spore', 5, 5, 1]]), [s, foe] = f.sides;
  assert.deepEqual([s.st.broth, s.st.leech, s.st.sizzle, s.st.mend], [3, 1, 2, 4]); // the moss itself gives 2 more
  assert.equal(foe.st.frost, 5);
  const g = packed([['spoiledshell', 2, 1], ['sprig', 1, 1], ['peaches', 4, 1], ['pump', 2, 4]]), shell = g.of(0, 'spoiledshell');
  assert.equal(shell.stars.length, 2); assert.ok(g.of(0, 'sprig').as.tags.includes('spoiled') && !g.of(0, 'sprig').as.tags.includes('fresh'));
  assert.ok(Math.abs(g.sides[0].stick - .16) < 1e-9); assert.ok(ITEMS.sprig.tags.includes('fresh'));
});

test('stars and diamonds are separate slots', () => {
  const f = packed([['carvingstation', 1, 1], ['fork', 2, 0, 1], ['whetstone', 0, 2], ['peaches', 4, 2]]), u = f.of(0, 'carvingstation'); // the fork lies across the top
  assert.deepEqual([u.dias.map(o => o.def.id), u.stars.map(o => o.def.id)], [['fork'], ['whetstone', 'peaches']]);
  assert.equal(f.of(0, 'fork').dmg, 10); assert.ok(Math.abs(f.of(0, 'peaches').speed - .65) < 1e-9);
});

test('tempo: items are hurried, sped up for a while, and stirred only so often', () => {
  const f = calm(packed([['fhaste', 1, 2], ['fork', 1, 0], ['magpie', 4, 1], ['peaches', 6, 1]])), fork = f.of(0, 'fork'), can = f.of(0, 'peaches'), bird = f.of(0, 'magpie');
  assert.ok(Math.abs(f.speedOf(fork) - .7) < 1e-9); run(f, 2.1); assert.ok(Math.abs(f.speedOf(fork) - 1.4) < 1e-9);
  assert.ok(bird.stars.includes(can));
  const was = can.speed; for (let i = 0; i < 20; i++) f.act(bird, ['stir', 'any', { speed: .05 }, 10], null, 0);
  assert.ok(Math.abs(can.speed - was - .5) < 1e-9);
  can.cd = 5; f.hurry(can, f.speedOf(can) * can.jit / 2); assert.ok(Math.abs(can.p - .5) < 1e-9);
});

test('battle start effects can be repeated, and a second seating does so after twelve seconds', () => {
  const f = calm(packed([['second', 1, 1], ['sprig', 0, 1], ['kiln', 2, 1]])), [s] = f.sides;
  assert.deepEqual([s.st.mend, s.st.sizzle], [2, 3]); run(f, 12.2); assert.deepEqual([s.st.mend, s.st.sizzle], [4, 6]);
});

test('a flask works again beside a fortune, and an open bar pours any of them', () => {
  const f = calm(packed([['fflasks', 1, 2], ['thermos', 0, 0]])), [s] = f.sides;
  f.of(0, 'fflasks').fx[1].chance = 1; s.st.mend = 0; s.hp = 200; f.hurt(s, 1, 'direct', null); // below half
  assert.equal(s.hp, 213); run(f, 2.2); assert.equal(s.hp, 227);
  for (let i = 0; i < 60; i++) f.act(f.of(0, 'fflasks'), ['pour'], null, 0);
});

test('healing can hurt the opponent, raise the hull above full, or be stopped', () => {
  const f = calm(packed([['thing', 0, 0], ['fork', 3, 0]])), [s, foe] = f.sides, u = f.of(0, 'fork');
  s.hp = 400; for (let i = 0; i < 10; i++) f.heal(s, 1, u); assert.deepEqual([s.hp, foe.hp], [410, 498]);
  s.healHurt = 0; s.hp = 495; s.overheal = 1; f.heal(s, 20, u); assert.deepEqual([s.hp, s.maxHp], [515, 515]);
  f.act(f.of(0, 'fork'), ['sour', 1], null, 0); foe.hp = 100; f.heal(foe, 20, null); assert.equal(foe.hp, 100); run(f, 1.1); f.heal(foe, 20, null); assert.equal(foe.hp, 120);
});

test('shields, helmets and tunings change the damage that gets through', () => {
  const f = calm(packed([['fullkit', 4, 4], ['plating', 0, 0], ['colander', 2, 0], ['boots', 2, 1], ['cando', 5, 5], ['buckler', 5, 1], ['shielddrill', 5, 0]])), [s] = f.sides;
  assert.ok(Math.abs(s.tough - .12) < 1e-9); assert.ok(Math.abs(f.of(0, 'buckler').block - .3) < 1e-9);
  s.armor = 0; s.hp = 500; f.hurt(s, 100, 'effect', null); assert.equal(s.hp, 412);
  s.armor = 500; f.hurt(s, 100, 'effect', null); assert.equal(500 - s.armor, Math.round(100 * .88 * .9));
  f.act(f.of(0, 'plating'), ['truce', .25, 7], null, 0); assert.deepEqual(f.sides.map(q => q.guard), [.25, .25]);
  f.act(f.of(0, 'plating'), ['guard', .1, 9], null, 0); assert.equal(s.guard, .25, 'the stronger one stays');
  assert.equal(packed([['plating', 0, 0]]).sides[0].tough, 0); assert.equal(calm(packed([['graveyard', 0, 0]])).dusk, MELTDOWN - 6);
});

test('a neighbour can lend an item an effect of its own', () => {
  const f = calm(packed([['stalebread', 1, 1], ['hardtack', 0, 1], ['stockmaster', 5, 5], ['brothcore', 7, 0]])), [s, foe] = f.sides;
  f.activate(f.of(0, 'hardtack')); assert.equal(s.armor, 8); f.activate(f.of(0, 'hardtack')); assert.equal(foe.st.rot, 1, '16 armor, 1 rot');
  assert.equal(f.of(0, 'brothcore').fx.filter(x => x.on === 'spent').length, 2);
  assert.equal(ITEMS.hardtack.fx.length, 2, 'the item itself is unchanged');
});

test('a mop grows with every miss until it lands', () => {
  const f = calm(packed([['mop', 0, 0]], [['fork', 0, 0]])), mop = f.of(0, 'mop'), fork = f.of(1, 'fork');
  fork.acc = -9; f.attack(fork, 1); f.attack(fork, 1); assert.equal(mop.next, 4);
  mop.acc = 9; const before = f.sides[1].hp; f.attack(mop, 1); assert.ok(before - f.sides[1].hp >= 6); assert.equal(mop.next, 0);
});

test('gear that waits for an amount does nothing before it is there', () => {
  const f = calm(packed([['freezerfang', 0, 0], ['flashfry', 3, 0], ['consomme', 5, 0]])), [s, foe] = f.sides, hone = f.of(0, 'freezerfang').grown;
  run(f, .2); assert.equal(s.st.leech, 0); assert.equal(f.of(0, 'consomme').used, false); assert.equal(f.of(0, 'freezerfang').grown, hone);
  foe.st.frost = 19; run(f, f.t + .1); assert.equal(s.st.leech, 0);
  foe.st.frost = 20; run(f, f.t + .1); assert.equal(s.st.leech, 12);
  run(f, f.t + .5); assert.equal(s.st.leech, 12, 'once per battle');
});

test('a mech is cornered once, below half its hull, and only gear that cares about it makes it so', () => {
  const f = calm(packed([['splitter', 0, 0], ['scorchplate', 3, 0], ['scorchboots', 5, 0]])), [s, foe] = f.sides, axe = f.of(0, 'splitter');
  const slow = f.speedOf(axe), cost = f.cost(axe); s.armor = 0;
  f.hurt(s, 240, 'effect', null); assert.equal(f.cornered(s), false);
  f.hurt(s, 20, 'effect', null); assert.equal(f.cornered(s), true);
  assert.equal(s.armor, 70); assert.equal(s.st.spice, 1);
  assert.ok(f.speedOf(axe) < slow * .75); assert.ok(Math.abs(f.cost(axe) - cost / 2) < 1e-9);
  run(f, f.t + 5.9); assert.equal(f.cornered(s), true); run(f, f.t + .2); assert.equal(f.cornered(s), false);
  s.armor = 0; f.hurt(s, 50, 'effect', null); assert.equal(f.cornered(s), false, 'once per battle');
  f.hurt(foe, 300, 'effect', null); assert.equal(f.cornered(foe), false);
});

test('Second Wind starts it once more, the scorched set makes it longer', () => {
  const f = calm(packed([['secondwind', 4, 4], ['scorchedearth', 0, 5], ['scorchplate', 0, 0], ['scorchmitts', 2, 0], ['scorchboots', 2, 1]])), [s] = f.sides;
  assert.equal(s.rageLong, 3); s.armor = 0; s.hp = 249; f.hurt(s, 1, 'effect', null);
  run(f, 9.2); assert.equal(f.cornered(s), false); run(f, 9.8); assert.equal(f.cornered(s), true);
  run(f, 19); assert.equal(f.cornered(s), false); assert.equal(s.raged, 2);
  assert.equal(calm(packed([['scorchedearth', 0, 5], ['scorchplate', 0, 0]])).sides[0].rageLong, 0, 'needs the whole set');
});

test('the belt serves gold and red in turn and clears what the other colour follows', () => {
  const f = calm(packed([['kaiten', 1, 1], ['tamago', 1, 0], ['ikura', 2, 0], ['kappa', 3, 0], ['kappa', 0, 1]])), [s, foe] = f.sides, belt = f.of(0, 'kaiten'), serve = () => f.activate(belt);
  s.armor = 0; serve(); assert.equal(s.st.mend, 2); assert.equal(s.st.lock, 0);
  serve(); assert.equal(s.st.broth, 3); assert.equal(s.st.lock, 1, 'the gold plate is cleared'); assert.equal(f.of(0, 'tamago').gone, true);
  serve(); assert.equal(s.armor, 25); assert.equal(foe.st.rot, 2);
  serve(); assert.equal(s.st.broth, 6); assert.ok(s.guard > .3);
  serve(); serve(); assert.equal(s.st.broth, 12, 'the last plate goes round and round'); assert.equal(foe.st.rot, 2);
});

test('Belt Master brings all plates back', () => {
  const f = calm(packed([['beltmaster', 5, 5], ['kaiten', 1, 1], ['tamago', 1, 0], ['kappa', 3, 0]])), [s] = f.sides, belt = f.of(0, 'kaiten');
  f.activate(belt); assert.equal(s.st.mend, 4, 'the first plate counts twice'); f.activate(belt); assert.equal(s.st.broth, 3);
  f.activate(belt); assert.equal(s.st.mend, 6); assert.equal(f.of(0, 'tamago').gone, false);
});

test('a sachet runs out, and one is torn open at the last moment', () => {
  const f = calm(packed([['sachetstock', 0, 0], ['sachetice', 2, 0]])), [s, foe] = f.sides, bag = f.of(0, 'sachetstock');
  s.hp = 100; for (let i = 0; i < 8; i++) f.activate(bag); assert.equal(s.hp, 140); assert.equal(bag.gone, true);
  s.armor = 0; s.hp = 10; foe.st.frost = 10; f.hurt(s, 25, 'effect', null); assert.equal(s.hp, 10); assert.equal(s.armor, 5); assert.equal(foe.st.frost, 0);
  s.armor = 0; f.hurt(s, 25, 'effect', null); assert.ok(s.hp <= 0, 'only once');
  const g = calm(packed([['sachetstock', 0, 0]])), [q] = g.sides; q.hp = 100; q.st.rot = 2; g.activate(g.of(0, 'sachetstock')); assert.equal(q.hp, 100); assert.equal(q.st.rot, 1);
});

test('longbows feed on the weapon beside them', () => {
  const f = calm(packed([['nightshadebow', 0, 0], ['fourleafbow', 0, 3], ['fork', 2, 1]])), [, foe] = f.sides, bow = f.of(0, 'nightshadebow'), four = f.of(0, 'fourleafbow'), fork = f.of(0, 'fork');
  assert.ok(bow.stars.includes(fork));
  f.tally(f.sides[0], 'starDealt', 13, fork); assert.deepEqual(bow.load, { rot: 2 });
  bow.acc = 9; f.attack(bow); assert.equal(foe.st.rot, 2); assert.equal(bow.load, null);
  four.double = 1; four.acc = 9; f.events.length = 0; f.attack(four); assert.equal(f.events.filter(e => e.k === 'swing').length, 2);
  f.events.length = 0; f.attack(four); assert.equal(f.events.filter(e => e.k === 'swing').length, 1);
});

test('amounts can count several things, lost hull, own gear and how often', () => {
  const f = calm(packed([['roasthog', 0, 1], ['mirrorice', 6, 0], ['omakase', 5, 5], ['platedbrioche', 0, 4], ['mochicock', 3, 2]])), [s, foe] = f.sides, hog = f.of(0, 'roasthog');
  s.st.barbs = 10; s.st.spice = 3; assert.equal(f.val(hog.def.fx[0].do[0][1], s, hog), 13);
  s.hp = 400; assert.equal(f.val({ per: 'missing', x: .5 }, s, hog), 50);
  assert.equal(f.val({ per: 'own', of: 'cold', x: 2 }, s, hog), 2);
  const dog = f.of(0, 'platedbrioche'); s.armor = 0; f.activate(dog); f.activate(dog); assert.ok(s.armor >= 28);
  foe.st.barbs = 5; const top = s.st.barbs; f.act(f.of(0, 'mochicock'), ['envy', 2], null, 0); assert.equal(foe.st.barbs, 3); assert.equal(s.st.barbs, top + 2);
  s.hp = 3; f.act(hog, ['hurt', 8], null, 0); assert.equal(s.hp, 1, 'your own gear never takes you down');
});

test('conditions choose between two effects', () => {
  const f = calm(packed([['moth', 0, 0], ['mastersticks', 4, 0]])), [s, foe] = f.sides, moth = f.of(0, 'moth');
  foe.st.frost = 9; f.activate(moth); assert.equal(foe.st.frost, 10); assert.equal(s.st.spice, 0);
  f.activate(moth); assert.equal(foe.st.frost, 10); assert.equal(s.st.spice, 1);
  s.st.broth = 20; f.activate(f.of(0, 'mastersticks')); assert.equal(s.st.broth, 16); assert.equal(s.st.spice, 7);
});

test('jubakos work for what is packed inside', () => {
  const box = (id, y) => ({ uid: y + 1, id, x: 0, y, r: 0, gl: [] }), it = (uid, id, x, y) => ({ uid, id, x, y, r: 0, gl: [] });
  const side = { cls: 'sushi', hp: 100, items: [box('jubakothrift', 0), it(20, 'otter', 0, 1), box('jubakocare', 3), it(21, 'sprig', 0, 4), it(22, 'crate', 5, 0), it(23, 'sprig', 5, 0)] };
  const s = calm(new Fight(side, { cls: 'toast', hp: 100, items: racks() }, 4)).sides[0], u = uid => s.units.find(o => o.uid === uid);
  assert.ok(Math.abs(u(20).thrift - .25) < 1e-9); assert.ok(Math.abs(u(21).healPct - .2) < 1e-9);
  assert.equal(u(21).thrift, 0); assert.equal(u(23).healPct, 0); // each box only helps what lies in it
  assert.equal(s.maxHp, 105);
});

test('a mech can come back: once by the pilot light, or on its last Sizzle', () => {
  const f = calm(packed([['pilotlight', 0, 0]])), [s] = f.sides; assert.equal(s.hp, 150); s.armor = 0;
  f.hurt(s, 900, 'effect', null); assert.equal(s.hp, 350); assert.equal(s.st.sizzle, 6); assert.ok(s.invuln > 1); s.invuln = 0;
  f.hurt(s, 900, 'effect', null); assert.ok(s.hp <= 0, 'only once');
  const g = calm(packed([['ragingrotisserie', 0, 0]])), [q] = g.sides; q.armor = 0; q.st.sizzle = 12;
  g.hurt(q, 900, 'effect', null); assert.deepEqual([q.hp, q.st.sizzle, q.st.spice], [72, 0, 5]);
  const c = calm(packed([['rotisserie', 0, 0]])), [p] = c.sides; p.armor = 0; p.st.sizzle = 0; c.hurt(p, 900, 'effect', null); assert.ok(p.hp <= 0, 'no Sizzle, no way back');
  const two = calm(packed([['pilotlight', 0, 0], ['rotisserie', 2, 0]])), [t] = two.sides; t.armor = 0; t.st.sizzle = 10;
  two.hurt(t, 900, 'effect', null); assert.ok(t.hp === 350 || t.hp === 60); const left = t.hp; t.invuln = 0; two.hurt(t, 900, 'effect', null); assert.equal(t.hp, left === 60 ? 350 : 16 * 6, 'the second one waits its turn');
});

test('a hot drill turns a miss into a hit for Sizzle', () => {
  const f = calm(packed([['moltendrill', 0, 0]])), [s, foe] = f.sides, u = f.of(0, 'moltendrill'); u.acc = -9; foe.armor = 0;
  s.st.sizzle = 1; f.attack(u, 1); assert.equal(s.st.sizzle, 0); assert.ok(foe.hp <= 500 - 11);
  const was = foe.hp; f.attack(u, 1); assert.equal(foe.hp, was, 'nothing left to burn');
});

test('hits that are sure to crit are counted down', () => {
  const f = calm(packed([['embereye', 0, 0], ['fork', 2, 0], ['charcoalcock', 3, 0], ['knife', 5, 0]])), [s] = f.sides, fork = f.of(0, 'fork'), cock = f.of(0, 'charcoalcock');
  fork.acc = 9; fork.crit = -9; s.st.lock = 0; f.act(f.of(0, 'embereye'), ['ace', 3], null, 0); f.events.length = 0;
  for (let i = 0; i < 5; i++) f.attack(fork, 1);
  assert.equal(f.events.filter(e => e.k === 'hurt' && e.crit).length, 3);
  const was = cock.grown; f.gain(s, 'sizzle', 8, null); assert.equal(cock.grown, was + 2); assert.ok(cock.stars.filter(o => o.def.weapon).every(o => o.ace === 1));
});

test('hot gear counts as fresh beside a sunbaked carapace, and stays hot', () => {
  const f = packed([['suncarapace', 2, 0], ['pepper', 1, 1], ['sprig', 1, 2]]), hot = f.of(0, 'pepper'), shell = f.of(0, 'suncarapace');
  assert.ok(shell.stars.includes(hot)); assert.ok(hot.as.tags.includes('fresh') && hot.as.tags.includes('hot'));
  assert.equal(f.val({ per: 'stars', of: 'fresh', x: 1 }, f.sides[0], shell), 2);
});

test('gear counts the frost it inflicts, and the barbs of its neighbours', () => {
  const f = calm(packed([['freezerburn', 0, 0], ['hotcrust', 3, 2], ['urchin', 3, 1]])), [s, foe] = f.sides, core = f.of(0, 'freezerburn'), thorn = f.of(0, 'urchin');
  s.st.sizzle = 0; f.debuff(foe, 'frost', 10, thorn); assert.equal(s.st.sizzle, 2); f.debuff(foe, 'rot', 12, thorn); assert.equal(s.st.sizzle, 2);
  assert.ok(f.of(0, 'hotcrust').stars.includes(thorn));
  const g = calm(packed([['hotcrust', 3, 2], ['urchin', 3, 1]])), [q] = g.sides, own = g.of(0, 'urchin'); q.st.sizzle = 0; const done = g.of(0, 'hotcrust').fx.find(x => x.on === 'starGained'); done.n = 0;
  g.gain(q, 'barbs', 5, own); assert.equal(q.st.sizzle, 2); g.gain(q, 'lock', 5, own); g.gain(q, 'barbs', 5, null); assert.equal(q.st.sizzle, 2); assert.equal(core.used, false);
});

test('ice chips last longer beside cold gear', () => {
  const uses = more => { const f = calm(packed([['sachetchips', 2, 2], ...more])), bag = f.of(0, 'sachetchips'); let n = 0; while (!bag.gone && n < 20) { f.activate(bag); n++; } return n; };
  const alone = uses([]), cold = uses([['coolant', 2, 1], ['coolant', 3, 1], ['coolant', 2, 4], ['coolant', 3, 4]]);
  assert.equal(alone, 3); assert.ok(cold > alone && cold <= 7, `${cold}`);
});

test('a braided cord speeds up the item at its other end, five times at most', () => {
  const f = calm(packed([['braidcord', 1, 0], ['pepper', 0, 0], ['cocknest', 3, 0]])), [s] = f.sides, cord = f.of(0, 'braidcord'), far = f.of(0, 'cocknest'); s.st.sizzle = 0;
  assert.deepEqual([cord.stars[0].def.id, cord.dias[0]], ['pepper', far]);
  const was = f.speedOf(far, 2); for (let i = 0; i < 8; i++) { f.act(cord, ['rushEnd', .1, 6, 5], null, 0); s.rush = s.rush.filter(r => r.until > f.t); }
  assert.equal(s.rush.length, 5); assert.ok(Math.abs(was / f.speedOf(far, 2) - 1.5) < .01); assert.equal(f.speedOf(f.of(0, 'pepper'), 2), was);
});

test('a returning rib gets cheaper with every hit, down to nothing', () => {
  const f = calm(packed([['returnrib', 0, 0]])), u = f.of(0, 'returnrib'); u.acc = 9;
  assert.equal(f.cost(u), 1); for (let i = 0; i < 3; i++) f.attack(u, 1); assert.ok(Math.abs(f.cost(u) - .4) < 1e-9);
  for (let i = 0; i < 5; i++) f.attack(u, 1); assert.equal(f.cost(u), 0);
});

test('kitchen shears blind both sides for a while', () => {
  const f = calm(packed([['shears', 0, 0]])), [s, foe] = f.sides; s.st.mend = 3; f.step();
  assert.deepEqual([s.st.mend, s.st.ash, foe.st.ash], [0, 10, 10]); run(f, 5.3); assert.deepEqual([s.st.ash, foe.st.ash], [0, 0]);
});

test('a market scale pays for the lighter side, and twice in balance', () => {
  const pays = more => { const f = calm(packed([['marketscale', 3, 0], ...more])), [s] = f.sides, u = f.of(0, 'marketscale'); s.st.broth = s.st.mend = 0; f.act(u, ['tilt', ['broth', 4], ['mend', 3]], null, 0); return [s.st.broth, s.st.mend]; };
  assert.deepEqual(pays([]), [4, 3]); assert.deepEqual(pays([['fork', 0, 0]]), [0, 3]); assert.deepEqual(pays([['fork', 7, 0]]), [4, 0]); assert.deepEqual(pays([['fork', 0, 0], ['spark', 7, 0]]), [4, 3]);
});

test('Both Hands Full wants exactly two weapons on the mech', () => {
  const speed = arms => { const items = [{ uid: 90, id: 'goodwill', x: 0, y: 0, r: 0, gl: [] }, { uid: 91, id: 'crate', x: 4, y: 0, r: 0, gl: [] }, { uid: 92, id: 'bothhands', x: 4, y: 0, r: 0, gl: [] }, ...arms.map(([id, x, y], i) => ({ uid: i + 1, id, x, y, r: 0, gl: [] }))];
    return new Fight({ cls: 'hare', hp: 100, items }, { cls: 'hare', hp: 100, items: [] }, 1).sides[0].units.filter(u => u.def.weapon).map(u => u.speed); };
  assert.deepEqual(speed([['fork', 0, 0]]), [0]); assert.deepEqual(speed([['fork', 0, 0], ['fork', 1, 0]]), [.2, .2]); assert.deepEqual(speed([['fork', 0, 0], ['fork', 1, 0], ['fork', 5, 0]]), [.2, .2, 0], 'the one on the other rack does not count, and gets nothing');
});

test('an Old Snapper doubles what shields stop, and a long drill makes every hit hurt more', () => {
  const f = calm(packed([['snapper', 1, 1], ['buckler', 1, 2]], [['longdrill', 0, 0]])), [s] = f.sides; f.of(0, 'buckler').block = 9; s.guard = s.guardT = 0; s.armor = 0;
  assert.equal(f.hurt(s, 20, 'melee', f.of(1, 'longdrill')), 6, '20 less 14, and 5% more, rounded');
  assert.equal(f.hurt(s, 100, 'effect', f.of(1, 'longdrill')), 105);
});

test('onion rings give what they taste of, golden ones the first of it twice', () => {
  const st = (id, fl) => { const f = new Fight({ cls: 'hare', hp: 100, items: [{ uid: 9, id: 'crate', x: 0, y: 0, r: 0, gl: [] }, { uid: 1, id, x: 0, y: 0, r: 0, gl: [], fl }] }, { cls: 'hare', hp: 100, items: [] }, 1); return f.sides[0].st; };
  assert.equal(st('onionring', ['broth']).broth, 4); const g = st('goldring', ['mend', 'broth', 'spice']); assert.deepEqual([g.mend, g.broth, g.spice, g.lock], [6, 4, 3, 0]);
});

test('Sleight of Hand turns charge into buffs, a Quicksilver Aspic armor into damage', () => {
  const f = calm(packed([['sleight', 0, 0], ['aspic', 2, 0]])), [s, foe] = f.sides, sum = () => BUFFS.reduce((n, b) => n + s.st[b], 0), was = sum();
  f.act(f.of(0, 'sleight'), ['cash', 5, 2], null, 0); assert.deepEqual([sum() - was, s.charge], [10, 0]);
  s.armor = 60; foe.armor = 0; const hp = foe.hp; f.activate(f.of(0, 'aspic')); assert.equal(hp - foe.hp, 15);
});

test('greens and their dumpling aim first and heal after that', () => {
  const f = calm(packed([['greens', 0, 0], ['greensling', 2, 0], ['spark', 4, 0]])), [s] = f.sides, food = f.of(0, 'greens'); s.st.lock = 4; s.st.mend = 0;
  f.activate(food); assert.deepEqual([s.st.lock, s.st.mend], [6, 0]); f.activate(food); assert.deepEqual([s.st.lock, s.st.mend], [6, 2]);
});

// ---------------------------------------------------------------- the Truffle Boar: tickets, rot and doubled flasks
/** A rail and its tickets in a line: each points right to the next, the fourth and later run down the edge. */
const LINE = [[2, 0, 1], [4, 0, 1], [6, 0, 2], [6, 2, 2], [6, 4, 3]];
const railed = (ids, more = [], theirs = []) => { const f = calm(packed([['orderrail', 0, 0], ...ids.map((id, i) => [id, ...LINE[i]]), ...more], theirs)); f.rail = f.of(0, 'orderrail'); return f; };

test('the rail points to the first ticket and each ticket to the next', () => {
  const f = railed(['ttable', 'tsteak', 'trush', 'twellington'], [['tsambuca', 0, 3]]); // the last one stands apart
  assert.deepEqual(f.rail.queue.map(u => u.def.id), ['ttable', 'tsteak', 'trush', 'twellington']);
  const two = packed([['orderrail', 0, 0], ['orderrail', 0, 2], ['ttable', 2, 0, 1]]); two.finish(5); assert.deepEqual(two.sides[0].units.filter(u => u.def.rail).map(u => u.queue.length), [1, 0], 'a second rail does nothing');
  const g = calm(packed([['orderrail', 0, 0], ['ttable', 2, 1], ['fork', 2, 3]])); assert.deepEqual(g.of(0, 'orderrail').queue, [], 'below the star is not on it');
});

test('tickets are served once each, and look at what came before them', () => {
  const f = railed(['ttable', 'tsteak', 'ttable', 'twellington']), [s, foe] = f.sides, act = () => { f.act(f.rail, ['call'], null, 0); return s.st; };
  s.hp = 400; s.st.mend = s.st.lock = s.st.barbs = 0; const was = foe.hp;
  assert.equal(act().mend, 2, 'none is an even number'); assert.equal(foe.hp, was - 7); assert.equal(s.hp, 407);
  assert.deepEqual([act().lock, s.st.barbs, s.ace], [2, 3, 1], 'one is odd');
  assert.equal(act().mend, 4); s.armor = 0; act(); assert.equal(s.armor, 12 + 3 * 6); assert.ok(f.rail.gone && f.rail.queue.every(t => t.gone));
  const hp = foe.hp; act(); assert.equal(foe.hp, hp, 'nothing is served twice');
  assert.equal(Math.round(f.hurt(s, 100, 'effect', foe.units[0])), 90, 'a Beef Wellington takes the edge off');
});

test('the rail runs by itself, faster after a Rush Order, and the fifth ticket can count twice', () => {
  const time = ids => { const f = packed([['orderrail', 0, 0], ...ids.map((id, i) => [id, ...LINE[i]])]), r = f.of(0, 'orderrail'); while (!r.gone) f.step(); return f.t; };
  assert.ok(time(['ttable', 'ttable', 'ttable', 'ttable']) > 4.6); assert.ok(time(['trush', 'ttable', 'ttable', 'ttable']) < 4.2);
  const five = more => { const f = railed(['ttable', 'ttable', 'ttable', 'ttable', 'tsambuca'], more), foe = f.sides[1]; for (let i = 0; i < 4; i++) f.call(f.rail); const hp = foe.hp; f.sides[0].st.mend = 0; f.call(f.rail); return [hp - foe.hp, f.sides[0].st.mend]; };
  assert.deepEqual(five([]), [28, 0]); assert.deepEqual(five([['headpass', 0, 5]]), [28 + 30, 3]); // the second time with its own 8% on top
});

test('a Sent Back takes buffs only when no ticket is on the rail twice, a Surprise calms crits for each pair', () => {
  const took = ids => { const f = railed(ids), [s, foe] = f.sides; foe.st.spice = 9; f.call(f.rail); return [s.reflect, foe.st.spice]; };
  assert.deepEqual(took(['tsentback', 'ttable']), [3, 6]); assert.deepEqual(took(['tsentback', 'ttable', 'ttable']), [3, 9]);
  const f = railed(['ttable', 'ttable', 'tsurprise'], [], [['fork', 0, 0]]), [s] = f.sides; for (let i = 0; i < 3; i++) f.call(f.rail);
  assert.equal(s.calm, 1); const fork = f.of(1, 'fork'); fork.acc = fork.crit = 5; f.events.length = 0; f.attack(fork); f.attack(fork); assert.deepEqual(f.events.filter(e => e.k === 'hurt' && e.uid === fork.uid && e.type === 'melee').map(e => !!e.crit), [false, true]);
});

test('a Harvest Sickle doubles the Rot of its neighbours, a War Sickle eats it', () => {
  const f = calm(packed([['sickle', 1, 1], ['deathcap', 3, 2], ['warsickle', 5, 3]])), [s, foe] = f.sides, war = f.of(0, 'warsickle'); foe.st.rot = 0;
  f.activate(f.of(0, 'deathcap')); assert.equal(foe.st.rot, f.of(0, 'deathcap').ripe === 2 ? 9 : 6); assert.ok(Math.abs(foe.healing - .9) < 1e-9);
  foe.st.rot = 7; war.acc = 5; s.st.spice = 0; f.attack(war); assert.deepEqual([foe.st.rot, s.st.spice], [2, 1]); f.attack(war); assert.deepEqual([foe.st.rot, s.st.spice], [2, 1], 'less than 5 stays');
});

test('hex flasks count debuffs and neighbours, the double one works on both sides', () => {
  const hit = id => { const f = calm(packed([[id, 1, 1], ['spark', 3, 1], ['spark', 1, 0]])), [s, foe] = f.sides, u = f.of(0, id); foe.st.rot = 10; foe.st.ash = 10; foe.hp = 260; f.hurt(foe, 20, 'direct', null); return [u.stars.length, 240 - foe.hp, u.used]; };
  const [n, dealt, used] = hit('hexflask'); assert.ok(n > 0 && used); assert.equal(dealt, Math.round(20 * n * .4)); assert.equal(hit('hexflask2')[1], Math.round(20 * n * .8));
  const f = calm(packed([['hexflask2', 1, 1], ['spark', 3, 1]])), [s, foe] = f.sides; foe.st.rot = 20; s.hp = 130; f.hurt(s, 10, 'direct', null); assert.equal(500 - foe.hp, 16);
});

test('a Grinning Jar shares debuffs without passing them back and forth', () => {
  const f = calm(packed([['grinjar', 0, 0]], [['grinjar', 0, 0], ['messrat', 2, 0]])), [s, foe] = f.sides, rat = f.of(1, 'messrat'); s.share = foe.share = 1;
  f.debuff(s, 'rot', 5, rat); assert.deepEqual([s.st.rot, foe.st.rot], [5, 5]);
});

test('a Ladle of Ill Health turns healing on the opponent for a while', () => {
  const f = calm(packed([['illladle', 0, 0]])), [s, foe] = f.sides, u = f.of(0, 'illladle'); u.acc = 5; s.hp = 100; s.st.broth = 4;
  f.heal(s, 10, null); assert.equal(foe.hp, 500); f.act(u, ['mirror', 2], null, 0); f.heal(s, 10, null); assert.equal(foe.hp, 490); f.t += 3; f.heal(s, 10, null); assert.equal(foe.hp, 490);
});

test('toads count every buff their neighbours give and spend', () => {
  const f = calm(packed([['toad', 1, 1], ['paste', 2, 1], ['badluck', 0, 1]])), [s] = f.sides; s.hp = 100; s.st.broth = 0;
  for (let i = 0; i < 10; i++) f.activate(f.of(0, 'paste')); assert.equal(s.hp, 118); s.st.lock = 10; s.st.mend = 0; const u = f.of(0, 'badluck');
  for (let i = 0; i < 10; i++) f.pay(s, { lock: 1 }, u); assert.deepEqual([s.st.lock, s.st.mend], [2, 1]);
});

test('what triggers in a Cellar Vault can rot, and a Rooting Crate feeds its weapons', () => {
  const rack = id => { const f = new Fight({ cls: 'boar', hp: 500, items: [{ uid: 1, id, x: 0, y: 0, r: 0, gl: [] }, { uid: 2, id: 'fork', x: 0, y: 0, r: 0, gl: [] }] }, { cls: 'boar', hp: 500, items: [] }, 3); return [f, f.sides[0].units[0], f.sides[0].units[1]]; };
  const [f, , fork] = rack('cellarvault'); for (let i = 0; i < 200; i++) f.notify(fork, 0); assert.ok(Math.abs(f.sides[1].st.rot - 80) < 24, String(f.sides[1].st.rot));
  const [g, crate, fed] = rack('rootcrate'); for (let i = 0; i < 15; i++) g.activate(crate); assert.ok(Math.abs(fed.dmgPct - .8) < 1e-9 && Math.abs(fed.save - .5) < 1e-9);
});

// ---------------------------------------------------------------- arcs
const wired = (items, foe) => { const f = calm(packed(items, foe)); for (const s of f.sides) s.arcs = s.arcs.slice(); return f; };
const near = (a, b, why) => assert.ok(Math.abs(a - b) < 1e-9, `${why || ''} ${a} is not ${b}`);

test('an arc walks one cell every two seconds and is stronger the further it has come', () => {
  const f = new Fight({ ...build([]), items: [...racks(), ...[['lemoncell', 0, 1, 1], ['fork', 1, 1], ['fusewire', 4, 1]].map(([id, x, y, r = 0], i) => ({ uid: i + 1, id, x, y, r, gl: [] }))] }, build([], 9999), 3), [s] = f.sides, fork = s.units.find(u => u.def.id === 'fork'), wire = s.units.find(u => u.def.id === 'fusewire');
  const base = fork.speed - .1; assert.equal(fork.lit, 1); assert.equal(s.st.sizzle, 0);
  run(f, 2.2); assert.equal(fork.lit, 0); near(fork.speed, base, 'the fork is one cell wide');
  run(f, 6.2); assert.equal(wire.lit, 1); near(wire.speed, .25); assert.equal(s.st.sizzle, 3);
  run(f, 8.2); assert.equal(s.arcs.length, 0); assert.equal(wire.lit, 0); near(wire.speed, 0);
});

test('gear under several cells of a path keeps the arc and is met once', () => {
  const f = new Fight({ ...build([]), items: [...racks(), ...[['lemoncell', 0, 1, 1], ['buckler', 1, 1], ['coppercoil', 3, 1]].map(([id, x, y, r = 0], i) => ({ uid: i + 1, id, x, y, r, gl: [] }))] }, build([], 9999), 3), [s, foe] = f.sides, pot = s.units.find(u => u.def.id === 'buckler');
  foe.st.spice = 5; near(pot.speed, .1); run(f, 2.2); near(pot.speed, .15); assert.equal(pot.lit, 1); assert.equal(foe.st.spice, 5);
  run(f, 4.2); near(pot.speed, 0); assert.equal(pot.lit, 0); assert.deepEqual([foe.st.spice, s.st.spice], [3, 2]);
});

test('a Charging Dock sends the arcs of what stands on it once more, and faster', () => {
  const f = new Fight({ cls: 'eel', hp: 500, items: [{ uid: 1, id: 'chargingdock', x: 0, y: 4, r: 0, gl: [] }, { uid: 2, id: 'lemoncell', x: 0, y: 4, r: 0, gl: [] }] }, { cls: 'toast', hp: 500, items: [] }, 3), [s] = f.sides;
  run(f, 4.9); assert.equal(s.arcs.length, 1); run(f, 5.1); assert.deepEqual(s.arcs.map(a => +a.secs.toFixed(2)), [2, 1.33]); run(f, 11); assert.equal(s.arcs.length, 0);
});

test('a Citrine Crystal gives broth for every item an arc comes to, more for Brew, and spends it on damage', () => {
  const f = wired([['citrine', 3, 3], ['spark', 3, 2], ['mop', 4, 1], ['spark', 1, 3]]), [s] = f.sides, u = f.of(0, 'citrine'), bolt = u.fx.find(x => x.use), all = u.fx; assert.equal(s.arcs.length, 4, 'sent at the start'); s.arcs = []; s.st.broth = 0;
  u.fx = all.filter(x => x !== bolt); f.activate(u); assert.equal(s.arcs.length, 4); const brew = ITEMS.mop.tags.includes('brew') ? 3 : 2; assert.equal(s.st.broth, 2 + (shape('mop').cells.some(c => 4 + c.x === 4 && 1 + c.y === 3) ? brew : 0));
  f.t += 2; for (const a of [...s.arcs]) f.move(a); assert.equal(s.st.broth, 4 + (shape('mop').cells.some(c => 4 + c.x === 4 && 1 + c.y === 3) ? brew : 0)); assert.equal(u.lit, 0);
  const foe = f.sides[1], had = foe.hp + (foe.armor || 0); s.arcs = []; s.st.broth = 4; u.fx = [bolt]; f.activate(u); assert.equal(s.st.broth, 0); assert.ok(foe.hp + (foe.armor || 0) < had);
});

test('gear that works under current stops when the arc has left', () => {
  const f = wired([['floodlight', 2, 3], ['fork', 2, 0]]), lamp = f.of(0, 'floodlight'), fork = f.of(0, 'fork'), was = fork.speed; assert.ok(lamp.stars.includes(fork));
  f.charged(lamp); near(fork.speed, was + .45); f.charged(lamp); near(fork.speed, was + .45, 'two arcs at once'); f.darken(lamp); near(fork.speed, was + .45); f.darken(lamp); near(fork.speed, was);
  const g = wired([['chainsaw', 0, 0]]), [s, foe] = g.sides, saw = g.of(0, 'chainsaw'), gnaw = lit => { foe.st.spice = 40; s.st.spice = 0; saw.lit = lit; for (const f of saw.fx) if (f.on === 'hit') g.run(saw, f, null, 1); return [foe.st.spice, s.st.spice]; };
  assert.deepEqual(gnaw(0), [38, 0]); assert.deepEqual(gnaw(1), [38, 2]);
});

test('an Arc Tower stores arcs for four seconds, then moves each item once', () => {
  const f = wired([['arctower', 2, 1], ['peashooter', 0, 0], ['peaches', 3, 1]]), t = f.of(0, 'arctower'), at = t.fx.find(x => x.on === 'at'); assert.deepEqual(t.stars.map(u => u.def.id), ['peaches']);
  f.sides[0].gear = f.sides[0].units.filter(u => !['crate'].includes(u.def.id)); for (const u of f.sides[0].units) u.cd = u.def.cd;
  for (let i = 0; i < 3; i++) f.charged(t); assert.deepEqual([t.kept, f.of(0, 'peaches').p], [3, 0]);
  f.run(t, at, null, 0); assert.ok(f.of(0, 'peaches').p > 0); assert.equal(t.hit.size, 2); f.charged(t); assert.equal(t.hit.size, 2);
});

test('a second stock cube moves the same item far less', () => {
  const f = wired([['vegcube', 0, 1], ['vegcube', 1, 1], ['peaches', 0, 0, 1]]), p = f.of(0, 'peaches'), [a, b] = f.sides[0].units.filter(u => u.def.id === 'vegcube');
  assert.ok(a.stars.includes(p) && b.stars.includes(p)); p.cd = 5;
  f.run(a, a.fx.find(x => x.on === 'at'), null, 0); near(p.p, .75); p.p = 0; f.run(b, b.fx.find(x => x.on === 'at'), null, 0); near(p.p, .15);
});

test('a Juicer Suit runs on healing and armor, Free Energy pays part of it back', () => {
  const f = wired([['juicersuit', 0, 0]]), [s] = f.sides; assert.equal(f.sides[0].regen <= 0, true); s.charge = 0; s.hp = 100; f.heal(s, 20, null); assert.ok(Math.abs(s.charge - 2) < 1e-9, String(s.charge));
  const t = s.charge; f.sides[1].charge = 0; f.step(); assert.ok(s.charge <= t + 1e-9);
  const g = new Fight({ ...build(['freeenergy']) }, build([]), 3), [q] = g.sides, u = q.units.find(x => x.def.id === 'freeenergy'); assert.ok(Math.abs(q.maxCharge - q.charge - 2) < 1e-9);
  q.st.lock = 10; g.pay(q, { lock: 10 }, u); q.charge = 5; g.pay(q, { charge: 3 }, u); assert.ok(Math.abs(q.charge - 2) < 1e-9); g.act(u, ['recoup', .3], null, 0); assert.equal(q.st.lock, 3); assert.ok(Math.abs(q.charge - 2.9) < 1e-6);
});

test('an arc makes a Scrounger Bot quick again and a Stink Bomb go off sooner', () => {
  const f = wired([['scrounger', 0, 0], ['stinkbomb', 3, 0]]), u = f.of(0, 'scrounger'), bomb = f.of(0, 'stinkbomb'), at = bomb.fx.find(x => x.on === 'at'), due = at.due; for (let i = 0; i < 4; i++) f.activate(u); near(u.tired, 2); f.charged(u); assert.equal(u.tired, 0);
  f.charged(bomb); near(at.due, due - 1.5);
});

test('a Thunder Cockatrice puts what is in front of it under current for two seconds', () => {
  const f = wired([['thundercock', 0, 1], ['fork', 3, 1], ['fusewire', 5, 1]]), u = f.of(0, 'thundercock'), fork = f.of(0, 'fork'), was = fork.speed, n = shape('fork').cells.length; f.sides[0].st.sizzle = 0;
  for (let i = 0; i < 2; i++) f.activate(u); assert.equal(fork.lit, 0); f.activate(u); assert.equal(fork.lit, 1); assert.ok(fork.speed >= was + .2 && fork.speed <= was + .2 * n + 1e-9); assert.equal(f.sides[0].st.sizzle, 3);
  f.t += 2.01; for (const l of f.later.filter(l => l.at <= f.t)) l.go(); assert.equal(fork.lit, 0); near(fork.speed, was);
});

test('every item of the Citrus Eel gets through a battle, alone and in a crowd', () => {
  const ids = Object.values(ITEMS).filter(d => (d.cls === 'eel' || d.also === 'eel') && d.type !== 'bag').map(d => d.id);
  for (const id of ids) for (const seed of [1, 2]) { const f = new Fight(build([id, 'lemoncell', 'fork', 'peaches', 'fusewire'], 60), build(['peashooter', 'buckler'], 60), seed); f.finish(60); for (const s of f.sides) { assert.ok(Number.isFinite(s.hp) && Number.isFinite(s.charge), id); for (const b of BUFFS) assert.ok(Number.isInteger(s.st[b]) && s.st[b] >= 0, `${id} ${b} ${s.st[b]}`); for (const u of s.units) assert.ok(u.lit >= 0, id); } }
});
