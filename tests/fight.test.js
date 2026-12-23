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
  assert.equal(glands.length, 12);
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
      const items = gear.map(([id, x, y, r, ...gl], uid) => ({ uid, id, x, y, r, gl }));
      for (const it of items) {
        const t = check(items.filter(o => o !== it), it);
        assert.ok(ITEMS[it.id] && t.ok, `${it.id} at ${it.x},${it.y}`);
        if (ITEMS[it.id].core || isMain(it)) assert.equal(ITEMS[it.id].cls, cls, `${cls} owns ${it.id}`); // patches bring in other pilots' gear, but not these
        assert.ok(it.gl.length <= ITEMS[it.id].sockets);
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
