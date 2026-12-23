// Deterministic real-time auto-battle. No DOM. The UI steps the same Fight the tests and balance tools run.
import { ITEMS, matches } from '../data/items.js';
import { starLinks, identities, inside, isBag } from './grid.js';

export const BUFFS = ['spice', 'sizzle', 'lock', 'broth', 'mend', 'barbs', 'leech'];
export const DEBUFFS = ['ash', 'frost', 'rot'];
export const DT = .05;
export const MELTDOWN = 17;
/** Frost at which a pilot counts as chilled through. */
export const CHILLED = 10;
/** What an aura or a neighbour can raise on an item. */
const STATS = ['dmg', 'dmgPct', 'speed', 'acc', 'crit', 'critDmg', 'save', 'luck', 'twin', 'repeat', 'sap', 'armorPct', 'healPct', 'last', 'block', 'plate', 'reuse'];
const FLASKS = Object.values(ITEMS).filter(d => d.type === 'flask');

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

/** Is this item one of those? Something beside it may have changed its tags. */
const is = (u, of) => matches(u.as, of);
/** A test that an effect passes only one time in a battle. */
const once = test => (f, u) => !f.done && test(f, u) && (f.done = true);
/** The items on its stars, or on its diamonds. */
const beside = (u, f) => [f.at, f.aura, f.per].includes('+') ? u.dias : u.stars;

/** What gear can give its pilot, apart from hull, charge and healing. Chances and shares, 0 unless something raises them. */
const SELF = ['keepChance', 'refund', 'shrug', 'shrugLock', 'reflectChance', 'deny', 'stick', 'cleanseMore', 'healHurt', 'overheal', 'bulkPct', 'regenPer',
  'barbsRanged', 'weaponSlow', 'tough', 'plated', 'chill', 'openHex', 'soon'];

class Unit {
  constructor(it, side) {
    this.uid = it.uid; this.it = it; this.def = ITEMS[it.id]; this.side = side;
    this.as = this.def; // what its neighbours take it for
    this.fx = this.def.fx.map(f => ({ ...f, n: 0 }));
    for (const g of it.gl || []) for (const f of glandFx(this.def, g)) this.fx.push({ ...f, n: 0, gland: g });
    for (const s of STATS) this[s] = 0;
    this.grown = 0; this.free = 0; // damage gained in battle, and empty rack slots under its stars
    this.now = 0; this.next = 0; this.through = 0; this.dealt = 0; // extra damage for this attack, and for the next that hits; armor ignored; the last hit
    this.dyn = [];
    this.stars = []; this.dias = []; this.used = false; this.gone = false; this.inBag = [];
    this.cd = this.def.cd && (this.def.weapon || this.fx.some(f => f.on === 'every' && !f.cd)) ? this.def.cd : 0;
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
    this.keep = 0; this.reflect = 0; this.ward = {}; this.sour = 0; this.melt = 0; this.bank = 0;
    for (const k of SELF) this[k] = 0;
    this.units = build.items.map(it => new Unit(it, this));
    this.by = new Map(this.units.map(u => [u.uid, u]));
    this.link(build.items);
    const more = 1 + this.bulkPct;
    this.hp = this.maxHp = Math.round((build.hp + this.plusHull * more) * (1 + this.hull * more));
    this.charge = this.maxCharge;
    this.gear = this.units.filter(u => u.cd);
    this.clocks = this.units.flatMap(u => u.fx.filter(f => f.on === 'every' && f.cd).map(f => Object.assign(f, { p: 0, u })));
    this.with = {};
    for (const u of this.units) for (const f of u.fx) if (f.on) (this.with[f.on] ||= []).push([u, f]);
  }

  link(items) {
    const boost = (u, m) => {
      for (const s of STATS) if (m[s]) u[s] += m[s];
      if (m.hull) this.plusHull += m.hull;
      for (const s of ['dmgPer', 'speedPer', 'critPer']) if (m[s]) u.dyn.push([s.slice(0, -3), m[s], m.cap]);
    };
    const own = self => { for (const key in self) this[key] += self[key]; };
    const as = identities(items);
    for (const u of this.units) {
      const links = isBag(u.it) ? [] : starLinks(items, u.it, as), on = dia => links.filter(l => l.item && (l.c === '+') === dia).map(l => this.by.get(l.item.uid));
      u.as = as.get(u.uid) || u.def;
      u.stars = on(false); u.dias = on(true);
      u.free = links.filter(l => l.free).length;
      u.held = isBag(u.it) ? inside(items, u.it).map(i => this.by.get(i.uid)) : [];
      u.held.forEach(h => h.inBag.push(u));
    }
    for (const u of this.units) for (const f of [...u.fx]) if (f.lend) for (const o of f.star ? u.stars : this.units) if (o.def.id === f.lend) o.fx.push({ ...f.add, n: 0 });
    for (const u of this.units) for (const f of u.fx) {
      if (f.aura) (f.aura === 'in' ? u.held : f.aura === 'all' ? this.units : beside(u, f)).filter(s => is(s, f.of)).forEach(s => boost(s, f));
      if (f.per) {
        let list = beside(u, f).filter(s => is(s, f.of) && !(f.other && s.def.id === u.def.id));
        if (f.distinct) list = list.filter((s, i) => list.findIndex(o => o.def.id === s.def.id) === i);
        list.forEach(() => { boost(u, f); own(f.self); });
      } else if (f.self && (!f.kit || f.kit.every(t => this.units.filter(o => o.def.type === t).length === 1))) own(f.self);
      if (f.boost) boost(u, f.boost);
    }
  }
}

export class Fight {
  constructor(a, b, seed = 1) {
    this.rand = rng(seed);
    this.t = 0; this.tick = 0; this.events = []; this.over = null; this.night = false;
    this.later = []; // things that happen after some seconds
    this.sides = [new Side(a, 0), new Side(b, 1)];
    this.dusk = MELTDOWN - Math.max(...this.sides.map(s => s.soon));
    this.drag = this.sides[0].weaponSlow + this.sides[1].weaponSlow;
    for (const s of this.sides) {
      for (const u of s.gear) u.jit = this.jitter();
      for (const [, f] of s.with.at || []) f.due = Array.isArray(f.t) ? f.t[0] + this.rand() * (f.t[1] - f.t[0]) : f.t;
    }
    const first = this.rand() < .5 ? 0 : 1;
    this.opening = true;
    for (const i of [first, 1 - first]) this.fire(this.sides[i], 'start');
    this.opening = false;
  }

  jitter() { return .93 + this.rand() * .14; }
  foe(s) { return this.sides[1 - s.idx]; }
  emit(k, side, u, extra) { this.events.push({ t: this.t, k, side: side.idx, by: u?.side.idx, uid: u?.uid, id: u?.def.id, ...extra }); }
  pick(arr) { return arr[Math.floor(this.rand() * arr.length)]; }
  /** A plain number, [from, to] for a random one, or an amount that grows with something. */
  val(v, s, u) {
    if (typeof v !== 'object') return v;
    if (Array.isArray(v)) return v[0] + Math.floor(this.rand() * (v[1] - v[0] + 1));
    return Math.min(v.max ?? Infinity, Math.round((v.base || 0) + this.count(s, v.per, u, v.of) * v.x));
  }
  /** How much there is of a stack ('foe:frost' for the opponent's), or of buffs, debuffs, stars, free star slots, damage just dealt, meltdown damage. */
  count(s, k, u, of) {
    if (k in s.st) return s.st[k];
    switch (k) {
      case 'buffs': return BUFFS.reduce((n, b) => n + s.st[b], 0);
      case 'debuffs': return DEBUFFS.reduce((n, b) => n + s.st[b], 0);
      case 'stars': return u.stars.filter(o => is(o, of)).length;
      case 'free': return u.free + (of ? u.stars.filter(o => is(o, of)).length : 0);
      case 'dealt': return u.dealt;
      case 'melt': return s.melt;
      default: return this.count(this.foe(s), k.slice(4), u, of);
    }
  }

  speedOf(u, cd = u.def.cd) {
    const s = u.side;
    let faster = u.speed + s.st.sizzle * .02 + this.dyn(u, 'speed');
    for (const r of s.rush) if (!r.uids || r.uids.has(u.uid)) faster += r.v;
    return effectiveCooldown(cd, faster, s.st.frost * .02 + (u.def.weapon ? this.drag : 0));
  }
  dyn(u, stat) {
    let n = 0;
    for (const [k, per, cap] of u.dyn) if (k === stat) for (const key in per) n += Math.min(cap ?? Infinity, this.count(u.side, key, u) * per[key]);
    return n;
  }
  /** Move an item some seconds closer to triggering. */
  hurry(u, secs) { if (u.cd && !u.gone) u.p += secs / (this.speedOf(u) * u.jit); }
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

  /** Can this side pay that? 'any' is whatever buff it has. */
  has(s, use) {
    for (const k in use) if ((k === 'any' ? this.count(s, 'buffs') : s.st[k]) < use[k]) return false;
    return true;
  }
  pay(s, use, u) {
    for (const k in use) for (const [b, n] of k === 'any' ? [[this.pick(BUFFS.filter(b => s.st[b])), use[k]]] : [[k, use[k]]]) {
      this.setStack(s, b, -n, u);
      let back = 0;
      if (s.refund) for (let i = 0; i < n; i++) if (this.rand() < s.refund) back++;
      if (back) this.setStack(s, b, back, null);
      this.tally(s, 'spent', n, b);
    }
  }
  run(u, f, src, depth) {
    const s = u.side;
    if ((f.once && f.done) || (f.consume && u.used) || this.t < f.rest) return false;
    if ((f.above && s.hp <= s.maxHp * f.above) || (f.under && s.hp > s.maxHp * f.under)) return false;
    if (f.chance && this.rand() >= f.chance * (1 + u.luck)) return false;
    if (f.use) { if (!this.has(s, f.use)) return false; this.pay(s, f.use, u); }
    f.done = true;
    if (f.wait) f.rest = this.t + f.wait * (1 + u.last);
    if (f.consume) {
      u.used = true;
      this.emit('use', s, u);
      for (const b of u.inBag) for (const bf of b.fx) if (bf.on === 'inUsed' && is(u, bf.of)) this.run(b, bf, null, depth);
      this.near(u, 'starUsed', depth);
    }
    for (const a of f.do || []) this.act(u, a, src, depth);
    return true;
  }

  act(u, [k, x, y, z], src, depth) {
    const s = u.side, foe = this.foe(s), long = 1 + u.last;
    switch (k) {
      case 'gain': return this.gain(s, x, this.val(y, s, u), u);
      case 'suffer': return this.debuff(s, x, y, u);
      case 'inflict': return this.debuff(foe, x, this.val(y, s, u), u, z && z * long);
      case 'hex': return this.debuff(foe, this.pick(DEBUFFS), x, u);
      case 'random': for (let i = 0; i < x; i++) this.gain(s, this.pick(BUFFS), 1, u); return;
      case 'top': { const most = Math.max(...BUFFS.map(b => s.st[b])); return this.gain(s, this.pick(BUFFS.filter(b => s.st[b] === most)), x, u); }
      case 'least': { const few = Math.min(...x.map(b => s.st[b])); return this.gain(s, this.pick(x.filter(b => s.st[b] === few)), y, u); }
      case 'oneOf': for (const a of this.pick(x)) this.act(u, a, src, depth); return;
      case 'armor': return this.addArmor(s, this.val(x, s, u), u);
      case 'heal': return this.heal(s, this.val(x, s, u), u);
      case 'bulk': { const n = Math.round(this.val(x, s, u) * (1 + s.bulkPct)); if (n) { s.maxHp += n; s.hp += n; this.emit('heal', s, u, { n }); } return; }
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
      case 'stun': foe.stun = Math.max(foe.stun, x * long * (1 - foe.stunResist)); return this.emit('stun', foe, u, { n: x });
      case 'grow': return this.grow(u, x);
      case 'hone': for (const o of u.stars) if (o.def.weapon) this.grow(o, x); return;
      case 'dull': for (const o of foe.units) if (o.grown > 0) this.grow(o, -Math.min(x, o.grown)); return;
      case 'haste': u.speed += x; return;
      case 'now': u.now += x; u.through = Math.max(u.through, y || 0); return;
      case 'next': u.next += x; return;
      case 'melt': foe.melt = nextMeltdown(foe.melt, this.t); return this.hurt(foe, foe.melt, 'direct', u, { tag: 'melt' });
      case 'resist': if (y) s.ward[y] = (s.ward[y] || 0) + x; else s.resist += x; return;
      case 'reflect': s.reflect += x; return;
      case 'protect': s.keep += x; return;
      case 'invuln': s.invuln = Math.max(s.invuln, x * long); return this.emit('invuln', s, u, { n: x });
      case 'guard': return this.shield(s, x, y * long);
      case 'truce': for (const q of this.sides) this.shield(q, x, y * long); return;
      case 'sour': foe.sour = Math.max(foe.sour, this.t + x * long); return;
      case 'rushIn': case 'rushStars': s.rush.push({ v: x, until: this.t + y * long, uids: new Set((k === 'rushIn' ? u.held : u.stars).map(h => h.uid)) }); return this.emit('rush', s, u);
      case 'stir': // the same item raises its neighbours only so many times
        if ((u.stirs = (u.stirs || 0) + 1) <= z) for (const o of u.stars) if (is(o, x)) for (const stat in y) o[stat] += y[stat];
        return;
      case 'hurry': { const slow = s.gear.filter(o => o !== u && !o.gone).sort((a, b) => this.speedOf(b) - this.speedOf(a))[0]; if (slow) this.hurry(slow, x); return; }
      case 'hurryStars': for (const o of u.stars) this.hurry(o, x); return;
      case 'nudge': for (const [l, f] of s.with.star || []) if (is(l, x)) this.tick1(l, f, null, 1); return;
      case 'cleanse': {
        const more = s.cleanseMore && this.rand() < s.cleanseMore * (1 + u.luck) ? 1 : 0;
        for (let i = 0, n = this.val(x, s, u) + more; i < n; i++) {
          const have = DEBUFFS.filter(d => s.st[d] > 0);
          if (!have.length) return;
          if (foe.stick && this.rand() < foe.stick) { this.emit('stuck', s, u); continue; }
          this.setStack(s, this.pick(have), -1, u);
          if (y) this.heal(s, y, u);
        }
        return;
      }
      case 'purge': case 'pilfer': // y: the buff to look for first, or the only one
        for (let i = 0; i < x; i++) {
          let have = BUFFS.filter(d => foe.st[d] > 0);
          if (z) have = have.filter(d => d === y);
          if (!have.length) return;
          const b = y && have.includes(y) ? y : this.pick(have);
          if (this.strip(foe, b, u) && k === 'pilfer') this.gain(s, b, 1, u);
        }
        return;
      case 'again': return depth < 2 && this.attack(u, depth + 1);
      case 'echo': return src?.def.weapon && depth < 2 && this.attack(src, depth + 1);
      case 'poke': { const c = u.stars.filter(o => o.cd && !o.gone && is(o, x)); return c.length && depth < 2 && this.activate(this.pick(c), depth + 1); }
      case 'pokeAll': if (depth < 2) for (const o of u.stars) if (o.cd && is(o, x)) this.activate(o, depth + 1); return;
      case 'restart': { // battle start effects of its neighbours once more; x: only of one of them
        const list = u.stars.filter(o => o.fx.some(f => f.on === 'start'));
        for (const o of x && list.length ? [this.pick(list)] : list) { this.emit('act', s, o); for (const f of o.fx) if (f.on === 'start') this.run(o, f, null, 1); }
        return;
      }
      case 'pour': { const d = this.pick(FLASKS); for (const a of d.fx[0].do) this.act(u, a, null, 1); return; }
      case 'repour': // the flask that was just used works again later
        if (src) this.later.push({ at: this.t + x, go: () => { this.emit('act', s, src); for (const f of src.fx) if (f.consume) { for (const a of f.do) this.act(src, a, null, 1); break; } } });
        return;
      default: throw new Error('Unknown action ' + k);
    }
  }

  // ---------------------------------------------------------------- state changes
  grow(u, n) { u.dmg += n; u.grown += n; this.emit('grow', u.side, u, { n }); }
  /** Less damage for a while. A weaker shield never replaces a stronger one that is still up. */
  shield(s, share, secs) {
    if (s.guardT > 0 && s.guard > share) return;
    s.guardT = s.guard === share ? Math.max(s.guardT, secs) : secs;
    s.guard = share;
  }
  /** A side earns buffs. The item may double them, the opponent's gear may cancel them. */
  gain(s, k, n, u) {
    if (n <= 0) return;
    const deny = this.foe(s).deny;
    if (deny && this.rand() < deny) return this.emit('denied', s, u, { s: k, n });
    if (u?.twin && this.rand() < u.twin * (1 + u.luck)) n *= 2;
    this.setStack(s, k, n, u);
    this.tally(s, 'gained', n, k);
  }
  /** The opponent takes one buff away, unless it is protected. */
  strip(s, k, u) {
    if (s.keep > 0 || (s.keepChance && this.rand() < s.keepChance)) {
      if (s.keep > 0) s.keep--;
      this.emit('kept', s, u, { s: k });
      return false;
    }
    this.setStack(s, k, -1, u);
    return true;
  }
  setStack(s, k, n, u) {
    const before = s.st[k];
    s.st[k] = Math.max(0, before + n);
    if (s.st[k] !== before) this.emit('stack', s, u, { s: k, n: s.st[k] - before });
  }
  /** secs: the stacks go away again after that long. */
  debuff(s, k, n, u, secs) {
    const foreign = u && u.side !== s, times = (n, p) => { let c = 0; if (p) for (let i = 0; i < n; i++) if (this.rand() < p) c++; return c; };
    if (foreign) {
      if (this.opening) n += u.side.openHex;
      const luck = times(n, s.reflectChance), back = luck + Math.min(s.reflect, n - luck);
      if (back) {
        s.reflect -= back - luck; n -= back;
        this.emit('reflect', s, u, { s: k, n: back });
        this.debuff(this.foe(s), k, back, null, secs);
      }
    }
    let block = times(n, s.shrug + s.shrugLock * s.st.lock);
    const ward = Math.min(s.ward[k] || 0, n - block);
    if (ward) { s.ward[k] -= ward; block += ward; }
    const plain = Math.min(s.resist, n - block);
    s.resist -= plain; block += plain;
    if (block) this.emit('resist', s, u, { s: k, n: block });
    if (n <= block) return;
    this.setStack(s, k, n - block, u);
    if (secs) this.later.push({ at: this.t + secs, go: () => this.setStack(s, k, block - n, null) });
  }
  addArmor(s, n, u) {
    n = Math.round(n * (1 + u.armorPct));
    if (n <= 0) return;
    s.armor += n; u.stat.armor += n;
    this.emit('armor', s, u, { n });
    this.tally(s, 'armored', n);
    this.tally(s, 'starArmor', n, u);
  }
  heal(s, n, u) {
    if (s.sour > this.t) return;
    const want = Math.round(n * (s.healing + (u ? u.healPct : 0)));
    if (s.overheal && want > s.maxHp - s.hp) s.maxHp = s.hp + want;
    const real = Math.min(s.maxHp - s.hp, want);
    if (real <= 0) return;
    s.hp += real; if (u) u.stat.healed += real;
    this.emit('heal', s, u, { n: real });
    this.tally(s, 'healed', real);
    if (s.healHurt) {
      s.bank += real * s.healHurt;
      const n = Math.floor(s.bank + 1e-9);
      if (n) { s.bank -= n; this.hurt(this.foe(s), n, 'effect', u, { tag: 'mend' }); }
    }
  }
  /** Add to the effects that wait for a certain amount. about: the buff, or the item that gave it. */
  tally(s, on, n, about) {
    for (const [u, f] of s.with[on] || []) {
      if (f.busy || u.used || (f.once && f.done)) continue;
      if (typeof about === 'string' ? f.of !== about : about && !(u.stars.includes(about) && is(about, f.of))) continue;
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
          if ((f.by && f.by !== type) || (f.chance && this.rand() >= f.chance * (1 + su.luck) + (f.prevent ? su.block : 0))) continue;
          if (f.prevent) {
            const stop = Math.min(n, f.prevent);
            n -= stop; su.stat.prevented += stop;
            this.emit('prevent', s, su, { n: stop });
          }
          for (const a of f.do || []) this.act(su, a, null, 1);
        }
      }
      if (type === 'effect' && u?.side.chill && s.st.frost >= CHILLED) n *= 1 + u.side.chill;
      if (s.guardT > 0) n *= 1 - s.guard;
      if (s.tough) n *= 1 - s.tough;
      if (s.plated && s.armor > 0) n *= 1 - s.plated;
      n = Math.round(n);
    }
    const soak = type === 'direct' ? 0 : Math.min(s.armor, Math.round(n * (1 - (opt.pierce || 0))));
    s.armor -= soak;
    s.hp -= n - soak;
    if (u && u.side !== s) u.stat.dealt += n;
    this.emit('hurt', s, u, { n: n - soak, soak, type, crit: opt.crit, tag: opt.tag });
    if (u && u.side !== s) {
      if (u.plate) this.addArmor(u.side, Math.round(n * u.plate), u);
      if (type === 'effect') this.tally(u.side, 'dealt', n);
    }
    if (s.hp > 0) this.fire(s, 'below', once(f => s.hp < s.maxHp * f.pct));
    return n;
  }

  // ---------------------------------------------------------------- activations
  activate(u, depth = 0) {
    if (u.def.weapon) return this.attack(u, depth);
    let ran = false;
    for (const f of u.fx) if (f.on === 'every' && !f.cd) ran = this.run(u, f, null, depth) || ran;
    if (!ran) return;
    u.stat.acts++;
    this.emit('act', u.side, u);
    this.notify(u, depth);
  }

  notify(u, depth) {
    if (depth) return; // extra activations never feed further chains
    for (const [l, f] of u.side.with.star || []) if (beside(l, f).includes(u) && is(u, f.of)) this.tick1(l, f, u, depth);
  }
  /** One step closer for an effect that counts its neighbours. */
  tick1(l, f, src, depth) {
    if (++f.n >= f.nth) { f.n = 0; if (this.run(l, f, src, depth)) this.emit('act', l.side, l); }
  }
  /** Tell the items that have u on a star what it did. */
  near(u, on, depth) {
    for (const [l, f] of u.side.with[on] || []) if (!l.used && l.stars.includes(u) && is(u, f.of)) this.run(l, f, u, depth);
  }

  attack(u, depth = 0) {
    const s = u.side, foe = this.foe(s), d = u.def;
    if (u.gone) return;
    if (!depth) {
      const c = this.cost(u);
      if (s.charge + 1e-6 < c) { this.emit('empty', s, u); this.fire(s, 'empty'); return; }
      s.charge -= c;
    }
    u.stat.acts++;
    const melee = d.type === 'melee';
    u.now = u.through = 0;
    this.emit('swing', s, u, { melee, extra: depth > 0 });
    this.weaponFx(u, 'attack', depth);
    if (this.rand() >= this.accuracy(u)) {
      this.emit('miss', s, u);
      this.weaponFx(u, 'miss', depth);
      this.fire(foe, 'foeMiss');
    } else {
      const crit = this.rand() < this.critChance(u);
      let n = d.dmg[0] + Math.floor(this.rand() * (d.dmg[1] - d.dmg[0] + 1)) + s.st.spice + u.dmg + this.dyn(u, 'dmg') + u.now + u.next;
      u.next = 0;
      n *= 1 + u.dmgPct;
      if (crit) n *= 2 + u.critDmg;
      const dealt = u.dealt = this.hurt(foe, Math.max(1, Math.round(n)), d.type, u, { pierce: Math.max(d.pierce || 0, u.through), crit });
      if (dealt > 0) {
        const drain = (melee ? Math.min(s.st.leech, dealt) : 0) + dealt * u.sap;
        if (drain) this.heal(s, drain, u);
        if (foe.st.barbs && (melee || foe.barbsRanged)) this.hurt(s, Math.min(foe.st.barbs, dealt), 'effect', null, { tag: 'barbs' });
        this.weaponFx(u, 'hit', depth);
        if (u.repeat && this.rand() < u.repeat * (1 + u.luck)) this.weaponFx(u, 'hit', depth);
        this.near(u, 'starHit', depth);
      }
      if (crit && dealt > 0) this.weaponFx(u, 'crit', depth);
    }
    this.notify(u, depth);
    if (d.twice && !depth && this.over === null) this.attack(u, 1);
    if (d.throw && !u.reuse) { u.gone = true; this.emit('use', s, u); }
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
      s.charge = Math.min(s.maxCharge, s.charge + (s.regen + (s.regenPer && s.regenPer * this.count(s, 'buffs'))) * DT);
      s.invuln = Math.max(0, s.invuln - DT);
      s.guardT = Math.max(0, s.guardT - DT);
      if (s.rush.length) s.rush = s.rush.filter(r => r.until > this.t);
      if (s.stun > 0) { s.stun -= DT; continue; }
      for (const u of s.gear) {
        if (u.gone) continue;
        u.p += DT / (this.speedOf(u) * u.jit);
        if (u.p >= 1) { u.p = 0; u.jit = this.jitter(); this.activate(u); }
      }
      for (const f of s.clocks) {
        f.p += DT / this.speedOf(f.u, f.cd);
        if (f.p >= 1) { f.p = 0; if (this.run(f.u, f, null, 0)) this.emit('act', s, f.u); }
      }
    }
    if (this.later.length) {
      const due = this.later.filter(l => l.at <= this.t);
      if (due.length) { this.later = this.later.filter(l => l.at > this.t); for (const l of due) l.go(); }
    }
    for (const s of this.sides) {
      this.fire(s, 'at', once(f => this.t >= f.due));
      if (s.with.reach) this.fire(s, 'reach', once((f, u) => (f.all ? this.has(s, f.all) : this.count(s, f.of, u) >= f.min)));
      if (s.with.ready) this.fire(s, 'ready', f => !(f.once && f.done) && this.has(s, f.use));
    }
    for (const s of this.sides) this.fire(s, 'both', f => this.sides.every(q => q.hp > 0 && q.hp < q.maxHp * f.pct));
    if (this.tick % Math.round(2 / DT) === 0) for (const s of this.sides) {
      if (s.st.rot) this.hurt(s, s.st.rot, 'direct', null, { tag: 'rot' });
      if (s.st.mend && s.hp > 0) this.heal(s, s.st.mend, null);
    }
    if (!this.night && this.t >= this.dusk) {
      this.night = true;
      this.events.push({ t: this.t, k: 'meltdown', side: 0 });
      for (const s of this.sides) this.fire(s, 'meltdown');
    }
    if (this.night && this.tick % Math.round(1 / DT) === 0) {
      for (const s of this.sides) { s.melt = nextMeltdown(s.melt, this.t); this.hurt(s, s.melt, 'direct', null, { tag: 'melt' }); }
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
