// Deterministic real-time auto-battle. No DOM. The UI steps the same Fight the tests and balance tools run.
import { ITEMS, matches } from '../data/items.js';
import { starLinks, inside, isBag } from './grid.js';

export const BUFFS = ['spice', 'sizzle', 'lock', 'broth', 'mend', 'barbs', 'leech'];
export const DEBUFFS = ['ash', 'frost', 'rot'];
export const DT = .05;
export const MELTDOWN = 17;
const WORN = ['armor', 'shield', 'helmet', 'gloves', 'boots'];

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Speed-ups and slow-downs are additive; whichever is larger decides divide or multiply. */
export function effectiveCooldown(cd, faster, slower) {
  const net = faster - slower;
  return net >= 0 ? cd / Math.min(1 + net, 10) : cd * Math.min(1 - net, 10);
}

/** Next meltdown hit: previous + floor(previous / 10) + 1, or / 5 after a minute. */
export const nextMeltdown = (prev, t) => prev + Math.floor(prev / (t >= 60 ? 5 : 10)) + 1;

export const glandFx = (hostDef, gland) => {
  const slot = ITEMS[gland].slot;
  return hostDef.weapon ? slot.weapon : slot.armor;
};

class Unit {
  constructor(it, side) {
    this.uid = it.uid; this.it = it; this.def = ITEMS[it.id]; this.side = side;
    this.fx = this.def.fx.map(f => ({ ...f, n: 0 }));
    for (const g of it.gl || []) for (const f of glandFx(this.def, g)) this.fx.push({ ...f, n: 0, gland: g });
    this.dmg = 0; this.speed = 0; this.acc = 0; this.crit = 0; this.critDmg = 0; this.save = 0; this.dmgPct = 0;
    this.grown = 0; this.free = 0; // damage gained in battle, and empty rack slots under its stars
    this.dyn = [];
    this.stars = []; this.used = false; this.inBag = [];
    this.cd = this.def.cd && (this.def.weapon || this.fx.some(f => f.on === 'every')) ? this.def.cd : 0;
    this.p = 0; this.jit = 1;
    this.stat = { dealt: 0, healed: 0, armor: 0, acts: 0, prevented: 0 };
  }
}

class Side {
  constructor(build, idx) {
    this.idx = idx; this.build = build;
    this.hp = this.maxHp = build.hp;
    this.armor = 0; this.st = {}; [...BUFFS, ...DEBUFFS].forEach(s => { this.st[s] = 0; });
    this.maxCharge = 5; this.regen = 1; this.healing = 1; this.stunResist = 0; this.overAim = 0; this.hull = 0; this.plusHull = 0;
    this.stun = 0; this.invuln = 0; this.guard = 0; this.guardT = 0; this.resist = 0; this.rush = [];
    this.units = build.items.map(it => new Unit(it, this));
    this.by = new Map(this.units.map(u => [u.uid, u]));
    this.link(build.items);
    this.hp = this.maxHp = Math.round((build.hp + this.plusHull) * (1 + this.hull));
    this.charge = this.maxCharge;
    this.gear = this.units.filter(u => u.cd);
    this.with = {};
    for (const u of this.units) for (const f of u.fx) if (f.on) (this.with[f.on] ||= []).push([u, f]);
  }

  link(items) {
    const boost = (u, m) => {
      for (const s of ['dmg', 'dmgPct', 'speed', 'acc', 'crit', 'critDmg', 'save']) if (m[s]) u[s] += m[s];
      if (m.hull) this.plusHull += m.hull;
      for (const s of ['dmgPer', 'speedPer', 'critPer']) if (m[s]) u.dyn.push([s.slice(0, -3), m[s], m.cap]);
    };
    for (const u of this.units) {
      const links = isBag(u.it) ? [] : starLinks(items, u.it);
      u.stars = links.filter(l => l.item).map(l => this.by.get(l.item.uid));
      u.free = links.filter(l => l.free).length;
      const held = isBag(u.it) ? inside(items, u.it).map(i => this.by.get(i.uid)) : [];
      held.forEach(h => h.inBag.push(u));
      u.held = held;
      for (const f of u.fx) {
        if (f.aura === '*') u.stars.filter(s => matches(s.def, f.of)).forEach(s => boost(s, f));
        if (f.aura === 'in') held.filter(s => matches(s.def, f.of)).forEach(s => boost(s, f));
        if (f.aura === 'all') this.units.filter(s => matches(s.def, f.of)).forEach(s => boost(s, f));
        if (f.per === '*') u.stars.filter(s => matches(s.def, f.of) && !(f.other && s.def.id === u.def.id)).forEach(() => boost(u, f));
        if (f.boost) boost(u, f.boost);
        if (f.self) for (const [key, v] of Object.entries(f.self)) this[key] += v;
      }
    }
  }
}

export class Fight {
  constructor(a, b, seed = 1) {
    this.rand = rng(seed);
    this.t = 0; this.tick = 0; this.events = []; this.over = null; this.melt = 0; this.night = false;
    this.sides = [new Side(a, 0), new Side(b, 1)];
    for (const s of this.sides) for (const u of s.gear) u.jit = this.jitter();
    const first = this.rand() < .5 ? 0 : 1;
    for (const i of [first, 1 - first]) this.fire(this.sides[i], 'start');
  }

  jitter() { return .93 + this.rand() * .14; }
  foe(s) { return this.sides[1 - s.idx]; }
  emit(k, side, u, extra) { this.events.push({ t: this.t, k, side: side.idx, by: u?.side.idx, uid: u?.uid, id: u?.def.id, ...extra }); }
  pick(arr) { return arr[Math.floor(this.rand() * arr.length)]; }
  /** A plain number, [from, to] for a random one, or an amount that grows with something. */
  val(v, s, u) {
    if (typeof v !== 'object') return v;
    if (Array.isArray(v)) return v[0] + Math.floor(this.rand() * (v[1] - v[0] + 1));
    const n = v.per === 'foeFrost' ? this.foe(s).st.frost : v.per === 'free' ? u.free : v.per === 'stars' ? u.stars.filter(o => matches(o.def, v.of)).length : s.st[v.per];
    return Math.min(v.max ?? Infinity, Math.round((v.base || 0) + n * v.x));
  }

  speedOf(u) {
    const s = u.side;
    let faster = u.speed + s.st.sizzle * .02 + this.dyn(u, 'speed');
    for (const r of s.rush) if (!r.uids || r.uids.has(u.uid)) faster += r.v;
    return effectiveCooldown(u.def.cd, faster, s.st.frost * .02);
  }
  dyn(u, stat) {
    let n = 0;
    for (const [k, per, cap] of u.dyn) if (k === stat) for (const key in per) n += Math.min(cap ?? Infinity, u.side.st[key] * per[key]);
    return n;
  }
  accuracy(u) { return u.def.acc + u.acc + .05 * (u.side.st.lock - u.side.st.ash); }
  critChance(u) {
    return Math.min(1, u.crit + this.dyn(u, 'crit') + (u.side.overAim ? Math.max(0, this.accuracy(u) - 1) : 0));
  }
  cost(u) { return Math.max(0, u.def.charge * (1 - u.save)); }

  // ---------------------------------------------------------------- triggers
  fire(s, on, test) {
    for (const [u, f] of s.with[on] || []) {
      if (u.used || (test && !test(f, u))) continue;
      this.run(u, f, null, 0);
    }
  }

  run(u, f, src, depth) {
    if (f.chance && this.rand() >= f.chance) return false;
    const s = u.side;
    if (f.use) {
      for (const k in f.use) if (s.st[k] < f.use[k]) return false;
      for (const k in f.use) this.setStack(s, k, -f.use[k], u);
    }
    if (f.consume) {
      if (u.used) return false;
      u.used = true;
      this.emit('use', s, u);
      for (const b of u.inBag) for (const bf of b.fx) if (bf.on === 'inUsed' && matches(u.def, bf.of)) this.run(b, bf, null, depth);
      this.near(u, 'starUsed', depth);
    }
    for (const a of f.do || []) this.act(u, a, src, depth);
    return true;
  }

  act(u, [k, x, y], src, depth) {
    const s = u.side, foe = this.foe(s);
    switch (k) {
      case 'gain': return this.setStack(s, x, this.val(y, s, u), u);
      case 'suffer': return this.debuff(s, x, y, u);
      case 'inflict': return this.debuff(foe, x, this.val(y, s, u), u);
      case 'hex': return this.debuff(foe, this.pick(DEBUFFS), x, u);
      case 'random': for (let i = 0; i < x; i++) this.setStack(s, this.pick(BUFFS), 1, u); return;
      case 'top': { const most = Math.max(...BUFFS.map(b => s.st[b])); return this.setStack(s, this.pick(BUFFS.filter(b => s.st[b] === most)), x, u); }
      case 'armor': return this.addArmor(s, this.val(x, s, u), u);
      case 'heal': return this.heal(s, this.val(x, s, u), u);
      case 'bulk': s.maxHp += x; s.hp += x; return this.emit('heal', s, u, { n: x });
      case 'convert': { // never the last point of hull
        const n = Math.min(x, s.hp - 1);
        if (n > 0) { this.hurt(s, n, 'direct', u); this.addArmor(s, Math.round(n * y / x), u); }
        return;
      }
      case 'steal': { this.hurt(foe, x, 'effect', u); return this.heal(s, x, u); }
      case 'dmg': return this.hurt(foe, this.val(x, s, u), 'effect', u);
      case 'hurt': return this.hurt(s, x, 'direct', u);
      case 'charge': s.charge = Math.min(s.maxCharge, s.charge + x); return this.emit('charge', s, u, { n: x });
      case 'drain': foe.charge = Math.max(0, foe.charge - x); return this.emit('drain', foe, u, { n: x });
      case 'shred': { const n = Math.min(foe.armor, this.val(x, s, u)); foe.armor -= n; if (n) this.emit('shred', foe, u, { n }); return; }
      case 'stun': foe.stun = Math.max(foe.stun, x * (1 - foe.stunResist)); return this.emit('stun', foe, u, { n: x });
      case 'grow': return this.grow(u, x);
      case 'hone': for (const o of u.stars) if (o.def.weapon) this.grow(o, x); return;
      case 'dull': for (const o of foe.units) if (o.grown > 0) this.grow(o, -Math.min(x, o.grown)); return;
      case 'haste': u.speed += x; return;
      case 'resist': s.resist += x; return;
      case 'invuln': s.invuln = Math.max(s.invuln, x); return this.emit('invuln', s, u, { n: x });
      case 'guard': s.guard = x; s.guardT = y; return;
      case 'rushIn': s.rush.push({ v: x, until: this.t + y, uids: new Set(u.held.map(h => h.uid)) }); return this.emit('rush', s, u);
      case 'cleanse': {
        for (let i = 0; i < x; i++) {
          const have = DEBUFFS.filter(d => s.st[d] > 0);
          if (!have.length) return;
          this.setStack(s, this.pick(have), -1, u);
          if (y) this.heal(s, y, u);
        }
        return;
      }
      case 'purge': case 'pilfer':
        for (let i = 0; i < x; i++) {
          const have = BUFFS.filter(d => foe.st[d] > 0);
          if (!have.length) return;
          const b = this.pick(have);
          this.setStack(foe, b, -1, u);
          if (k === 'pilfer') this.setStack(s, b, 1, u);
        }
        return;
      case 'again': return depth < 2 && this.attack(u, depth + 1);
      case 'echo': return src?.def.weapon && depth < 2 && this.attack(src, depth + 1);
      case 'poke': { const c = u.stars.filter(o => o.cd && matches(o.def, x)); return c.length && depth < 2 && this.activate(this.pick(c), depth + 1); }
      case 'pokeAll': if (depth < 2) for (const o of u.stars) if (o.cd && matches(o.def, x)) this.activate(o, depth + 1); return;
      default: throw new Error('Unknown action ' + k);
    }
  }

  // ---------------------------------------------------------------- state changes
  grow(u, n) { u.dmg += n; u.grown += n; this.emit('grow', u.side, u, { n }); }
  setStack(s, k, n, u) {
    const before = s.st[k];
    s.st[k] = Math.max(0, before + n);
    if (s.st[k] !== before) this.emit('stack', s, u, { s: k, n: s.st[k] - before });
  }
  debuff(s, k, n, u) {
    const block = Math.min(s.resist, n);
    s.resist -= block;
    if (block) this.emit('resist', s, u, { s: k, n: block });
    if (n > block) this.setStack(s, k, n - block, u);
  }
  addArmor(s, n, u) {
    if (n <= 0) return;
    s.armor += n; u.stat.armor += n;
    this.emit('armor', s, u, { n });
    this.tally(s, 'armored', n);
  }
  heal(s, n, u) {
    const real = Math.min(s.maxHp - s.hp, Math.round(n * s.healing));
    if (real <= 0) return;
    s.hp += real; if (u) u.stat.healed += real;
    this.emit('heal', s, u, { n: real });
    this.tally(s, 'healed', real);
  }
  tally(s, on, n) {
    for (const [u, f] of s.with[on] || []) {
      if (f.busy) continue;
      f.n += n; f.busy = true;
      while (f.n >= f.nth) { f.n -= f.nth; this.run(u, f, null, 1); }
      f.busy = false;
    }
  }

  hurt(s, raw, type, u, opt = {}) {
    if (raw <= 0 || this.over !== null) return 0;
    let n = raw;
    if (type !== 'direct') {
      if (s.invuln > 0) { this.emit('immune', s, u); return 0; }
      if (type !== 'effect') {
        for (const [su, f] of s.with.struck || []) {
          if (n <= 0) break;
          if ((f.by && f.by !== type) || (f.chance && this.rand() >= f.chance)) continue;
          if (f.prevent) {
            const stop = Math.min(n, f.prevent);
            n -= stop; su.stat.prevented += stop;
            this.emit('prevent', s, su, { n: stop });
          }
          for (const a of f.do || []) this.act(su, a, null, 1);
        }
      }
      if (s.guardT > 0) n *= 1 - s.guard;
      n = Math.round(n);
    }
    const soak = type === 'direct' ? 0 : Math.min(s.armor, Math.round(n * (1 - (opt.pierce || 0))));
    s.armor -= soak;
    s.hp -= n - soak;
    if (u && u.side !== s) u.stat.dealt += n;
    this.emit('hurt', s, u, { n: n - soak, soak, type, crit: opt.crit, tag: opt.tag });
    if (s.hp > 0) this.fire(s, 'below', f => {
      if (f.done || s.hp >= s.maxHp * f.pct) return false;
      f.done = true;
      return true;
    });
    return n;
  }

  // ---------------------------------------------------------------- activations
  activate(u, depth = 0) {
    if (u.def.weapon) return this.attack(u, depth);
    let ran = false;
    for (const f of u.fx) if (f.on === 'every') ran = this.run(u, f, null, depth) || ran;
    if (!ran) return;
    u.stat.acts++;
    this.emit('act', u.side, u);
    this.notify(u, depth);
  }

  notify(u, depth) {
    if (depth) return; // extra activations never feed further chains
    for (const [l, f] of u.side.with.star || []) {
      if (!l.stars.includes(u) || !matches(u.def, f.of)) continue;
      if (++f.n >= f.nth) { f.n = 0; if (this.run(l, f, u, depth)) this.emit('act', l.side, l); }
    }
  }
  /** Tell the items that have u on a star what it did. */
  near(u, on, depth) {
    for (const [l, f] of u.side.with[on] || []) if (!l.used && l.stars.includes(u) && matches(u.def, f.of)) this.run(l, f, u, depth);
  }

  attack(u, depth = 0) {
    const s = u.side, foe = this.foe(s), d = u.def;
    if (!depth) {
      const c = this.cost(u);
      if (s.charge + 1e-6 < c) { this.emit('empty', s, u); this.fire(s, 'empty'); return; }
      s.charge -= c;
    }
    u.stat.acts++;
    const melee = d.type === 'melee';
    this.emit('swing', s, u, { melee, extra: depth > 0 });
    this.weaponFx(u, 'attack', depth);
    if (this.rand() >= this.accuracy(u)) {
      this.emit('miss', s, u);
      this.weaponFx(u, 'miss', depth);
    } else {
      const crit = this.rand() < this.critChance(u);
      let n = d.dmg[0] + Math.floor(this.rand() * (d.dmg[1] - d.dmg[0] + 1)) + s.st.spice + u.dmg + this.dyn(u, 'dmg');
      n *= 1 + u.dmgPct;
      if (crit) n *= 2 + u.critDmg;
      const dealt = this.hurt(foe, Math.max(1, Math.round(n)), d.type, u, { pierce: d.pierce, crit });
      if (melee && dealt > 0) {
        if (s.st.leech) this.heal(s, Math.min(s.st.leech, dealt), u);
        if (foe.st.barbs) this.hurt(s, Math.min(foe.st.barbs, dealt), 'effect', null, { tag: 'barbs' });
      }
      if (dealt > 0) { this.weaponFx(u, 'hit', depth); this.near(u, 'starHit', depth); }
      if (crit && dealt > 0) this.weaponFx(u, 'crit', depth);
    }
    this.notify(u, depth);
    if (d.twice && !depth && this.over === null) this.attack(u, 1);
  }
  weaponFx(u, on, depth) {
    for (const f of u.fx) {
      if (f.on !== on || (f.nth && ++f.n < f.nth)) continue;
      f.n = 0; this.run(u, f, null, depth);
    }
  }

  // ---------------------------------------------------------------- clock
  step() {
    if (this.over !== null) return;
    this.tick++;
    this.t = this.tick * DT;
    const order = this.rand() < .5 ? [0, 1] : [1, 0];
    for (const i of order) {
      const s = this.sides[i];
      s.charge = Math.min(s.maxCharge, s.charge + s.regen * DT);
      s.invuln = Math.max(0, s.invuln - DT);
      s.guardT = Math.max(0, s.guardT - DT);
      if (s.rush.length) s.rush = s.rush.filter(r => r.until > this.t);
      if (s.stun > 0) { s.stun -= DT; continue; }
      for (const u of s.gear) {
        u.p += DT / (this.speedOf(u) * u.jit);
        if (u.p >= 1) { u.p = 0; u.jit = this.jitter(); this.activate(u); }
      }
    }
    for (const s of this.sides) this.fire(s, 'at', f => {
      if (f.done || this.t < f.t) return false;
      f.done = true;
      return true;
    });
    for (const s of this.sides) this.fire(s, 'both', f => this.sides.every(q => q.hp > 0 && q.hp < q.maxHp * f.pct));
    if (this.tick % Math.round(2 / DT) === 0) for (const s of this.sides) {
      if (s.st.rot) this.hurt(s, s.st.rot, 'direct', null, { tag: 'rot' });
      if (s.st.mend && s.hp > 0) this.heal(s, s.st.mend, null);
    }
    if (!this.night && this.t >= MELTDOWN) {
      this.night = true;
      this.events.push({ t: this.t, k: 'meltdown', side: 0 });
      for (const s of this.sides) this.fire(s, 'meltdown');
    }
    if (this.night && this.tick % Math.round(1 / DT) === 0) {
      this.melt = nextMeltdown(this.melt, this.t);
      for (const s of this.sides) this.hurt(s, this.melt, 'direct', null, { tag: 'melt' });
    }
    const dead = this.sides.map(s => s.hp <= 0);
    if (dead[0] || dead[1]) {
      this.over = dead[0] && dead[1] ? 'draw' : dead[0] ? 1 : 0;
      this.events.push({ t: this.t, k: 'over', side: 0, winner: this.over });
    }
  }

  finish(limit = 180) {
    while (this.over === null && this.t < limit) { this.step(); this.events.length = 0; }
    return this.over ?? 'draw';
  }
}
