// Deterministic real-time auto-battle. No DOM. The UI steps the same Fight the tests and balance tools run.
import { ITEMS, matches, flavourFx } from '../data/items.js';
import { starLinks, identities, inside, isBag, worn, cellsOf, chain, shape } from './grid.js';

export const BUFFS = ['spice', 'sizzle', 'lock', 'broth', 'mend', 'barbs', 'leech'];
export const DEBUFFS = ['ash', 'frost', 'rot'];
export const DT = .05;
export const MELTDOWN = 17;
/** Frost at which a pilot counts as chilled through. */
export const CHILLED = 10;
/** What an aura or a neighbour can raise on an item. */
const STATS = ['dmg', 'dmgPct', 'speed', 'acc', 'crit', 'critDmg', 'save', 'luck', 'twin', 'repeat', 'sap', 'armorPct', 'healPct', 'last', 'block', 'plate', 'reuse', 'twinHex', 'thrift', 'extra', 'stop', 'ripe'];
/** Cornered: the first time a mech drops below half its hull, for this many seconds. */
export const CORNER = 6;
/** Gear that cares about it. */
const EDGY = new Set(Object.values(ITEMS).filter(d => /"rage/.test(JSON.stringify([d.fx, d.slot]))).map(d => d.id));
/** What a ticket can ask of its place on the rail. */
const TURN = { first: u => !u.at, even: u => u.at % 2 === 0, odd: u => u.at % 2 === 1, unique: u => new Set(u.queue.map(t => t.def.id)).size === u.queue.length };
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
const spotKey = (x, y) => y * 64 + x;
/** The items on its stars, or on its diamonds. */
const beside = (u, f) => [f.at, f.aura, f.per].includes('+') ? u.dias : u.stars;

/** What gear can give its pilot, apart from hull, charge and healing. Chances and shares, 0 unless something raises them. */
const SELF = ['keepChance', 'refund', 'shrug', 'shrugLock', 'reflectChance', 'deny', 'stick', 'cleanseMore', 'healHurt', 'overheal', 'bulkPct', 'regenPer',
  'barbsRanged', 'weaponSlow', 'tough', 'plated', 'chill', 'openHex', 'soon',
  'rageLong', 'rageTough', 'secondWind', 'beltLoop', 'beltFirst', 'wounded', 'expose', 'share', 'stickRot', 'rotCrit', 'fifth', 'spare', 'calmChance'];

class Unit {
  constructor(it, side) {
    this.uid = it.uid; this.it = it; this.def = ITEMS[it.id]; this.side = side;
    this.as = this.def; // what its neighbours take it for
    this.fx = this.def.fx.map(f => ({ ...f, n: 0 }));
    for (const g of it.gl || []) for (const f of glandFx(this.def, g)) this.fx.push({ ...f, n: 0, gland: g });
    if (it.fl) this.fx.push({ ...flavourFx(it.fl), n: 0 });
    for (const s of STATS) this[s] = 0;
    this.grown = 0; this.free = 0; // damage gained in battle, and empty rack slots under its stars
    this.now = 0; this.next = 0; this.through = 0; this.dealt = 0; // extra damage for this attack, and for the next that hits; armor ignored; the last hit
    this.dyn = [];
    this.stars = []; this.dias = []; this.used = false; this.gone = false; this.inBag = [];
    this.cd = this.def.cd && (this.def.weapon || this.fx.some(f => f.on === 'every' && !f.cd)) ? this.def.cd : 0;
    this.p = 0; this.jit = 1;
    this.ace = 0; this.sure = false; // hits that will crit; this attack cannot miss any more
    this.lit = 0; this.live = []; this.tired = 0; // arcs on it now; what it does for others while there are any; seconds its cooldown has grown by
    this.uses = 0; this.served = 0; this.double = 0; this.load = null; // times used, times served from a belt; for the next attack: fire twice, debuffs to add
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
    this.rage = 0; this.raged = 0; this.keen = []; // cornered until then, and how often; extra crit chance for a while
    this.edgy = build.items.some(it => EDGY.has(it.id) || it.gl?.some(g => EDGY.has(g)));
    this.ace = 0; // hits that will crit, whichever weapon lands them
    this.thick = 0; this.sear = 0; this.calm = 0; // less damage from items, more with them, and crits that will not happen
    this.mirror = 0; this.thirst = 0; this.thirstT = 0; // until then healing hits the opponent too; until then weapons steal that share
    this.arcs = []; this.paid = {}; this.burnt = 0; // arcs on their way; buffs and charge spent
    this.keep = 0; this.reflect = 0; this.ward = {}; this.sour = 0; this.melt = 0; this.bank = 0;
    for (const k of SELF) this[k] = 0;
    this.units = build.items.map(it => new Unit(it, this));
    this.by = new Map(this.units.map(u => [u.uid, u]));
    this.link(build.items);
    const more = 1 + this.bulkPct;
    this.hp = this.maxHp = Math.round((build.hp + this.plusHull * more) * (1 + this.hull * more));
    if (this.wounded) this.hp = Math.round(this.maxHp * (1 - this.wounded));
    this.charge = this.maxCharge; this.maxCharge += this.spare;
    this.gear = this.units.filter(u => u.cd);
    this.clocks = this.units.flatMap(u => u.fx.filter(f => f.on === 'every' && f.cd).map(f => Object.assign(f, { p: 0, u })));
    this.with = {};
    for (const u of this.units) for (const f of u.fx) if (f.on) (this.with[f.on] ||= []).push([u, f]);
  }

  /** The gear on a cell. */
  under(x, y) {
    if (!this.floor) { this.floor = new Map(); for (const u of this.units) if (!isBag(u.it)) for (const c of cellsOf(u.it)) this.floor.set(spotKey(c.x, c.y), u); }
    return this.floor.get(spotKey(x, y));
  }

  link(items) {
    const boost = (u, m) => {
      for (const s of STATS) if (m[s]) u[s] += m[s];
      if (m.hull) this.plusHull += m.hull;
      for (const s of ['dmgPer', 'speedPer', 'critPer', 'healPer', 'savePer']) if (m[s]) u.dyn.push([s.slice(0, -3), m[s], m.cap]);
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
      if (f.aura) {
        const on = (f.aura === 'in' ? u.held : f.aura === 'all' ? this.units : f.aura === 'worn' ? worn(items).map(i => this.by.get(i.uid)) : beside(u, f)).filter(s => is(s, f.of));
        if (f.lit) u.live.push([f, on]);
        else if (!f.exactly || on.length === f.exactly) on.forEach(s => boost(s, f));
      }
      if (f.per) {
        let list = beside(u, f).filter(s => is(s, f.of) && !(f.other && s.def.id === u.def.id));
        if (f.distinct) list = list.filter((s, i) => list.findIndex(o => o.def.id === s.def.id) === i);
        list.forEach(() => { boost(u, f); own(f.self); });
      } else if (f.self && (!f.kit || f.kit.every(t => this.units.filter(o => o.def.type === t).length === 1)) && (!f.set || f.set.every(id => this.units.some(o => o.def.id === id)))) own(f.self);
      if (f.boost) boost(u, f.boost);
      if (f.plus) for (const s of u.stars.filter(s => is(s, f.of))) for (const o of u.stars) if (is(o, f.plus.of)) boost(s, f.plus);
    }
    for (const [k, rail] of this.units.filter(u => u.def.rail).entries()) {
      rail.queue = k ? [] : chain(items, as).map(i => this.by.get(i.uid)); // only one rail works
      rail.queue.forEach((t, i) => { t.at = i; t.queue = rail.queue; });
      if (!rail.queue.length) rail.cd = 0;
    }
  }
}

export class Fight {
  constructor(a, b, seed = 1) {
    this.rand = rng(seed);
    this.t = 0; this.tick = 0; this.events = []; this.over = null; this.night = false;
    this.later = []; this.sent = 0; // things that happen after some seconds; how many arcs there have been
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
    const more = typeof v.per === 'object' ? Object.keys(v.per).reduce((n, k) => n + this.count(s, k, u) * v.per[k], 0) : this.count(s, v.per, u, v.of) * v.x;
    return Math.min(v.max ?? Infinity, Math.round(this.val(v.base || 0, s, u) + more));
  }
  /** How much there is of a stack ('foe:frost' for the opponent's), or of buffs, debuffs, stars, free star slots, damage just dealt, meltdown damage, lost hull, or times it triggered.
      rage: 1 while cornered. first: 1 until it was served. before: tickets served before this one, pairs: how many of them came twice. hexed: debuffs on the opponent, for each star. held: what stands on this rack. grown: damage it gained in this battle. */
  count(s, k, u, of) {
    if (k in s.st) return s.st[k];
    if (k === 'charge') return s.charge;
    switch (k) {
      case 'buffs': return BUFFS.reduce((n, b) => n + s.st[b], 0);
      case 'debuffs': return DEBUFFS.reduce((n, b) => n + s.st[b], 0);
      case 'stars': return u.stars.filter(o => is(o, of)).length;
      case 'free': return u.free + (of ? u.stars.filter(o => is(o, of)).length : 0);
      case 'dealt': return u.dealt;
      case 'held': return u.held.filter(o => is(o, of)).length;
      case 'grown': return u.grown;
      case 'melt': return s.melt;
      case 'armor': return s.armor;
      case 'own': return s.units.filter(o => is(o, of)).length;
      case 'missing': return s.maxHp - s.hp;
      case 'acts': return u.stat.acts;
      case 'rage': return this.cornered(s) ? 1 : 0;
      case 'first': return u.served ? 0 : 1;
      case 'before': return u.at;
      case 'pairs': { const n = {}; u.queue.slice(0, u.at).forEach(t => { n[t.def.id] = (n[t.def.id] || 0) + 1; }); return Object.values(n).reduce((a, b) => a + Math.floor(b / 2), 0); }
      case 'hexed': return this.count(this.foe(s), 'debuffs') * u.stars.length;
      default: return this.count(this.foe(s), k.slice(4), u, of);
    }
  }

  speedOf(u, cd = u.def.cd + u.tired) {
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
    const keen = u.side.keen.reduce((n, k) => n + (k.until > this.t ? k.v : 0), 0);
    return Math.min(1, keen + u.crit + this.dyn(u, 'crit') + (u.side.overAim ? Math.max(0, this.accuracy(u) - 1) : 0));
  }
  cost(u) { return Math.max(0, u.def.charge * (1 - u.save - this.dyn(u, 'save'))); }
  cornered(s) { return s.rage > this.t; }
  corner(s) {
    const long = CORNER + s.rageLong;
    s.raged++; s.rage = this.t + long;
    this.emit('rage', s, null, { n: long });
    this.fire(s, 'rage');
    if (s.secondWind && s.raged === 1) this.later.push({ at: s.rage + .5, go: () => { if (s.hp > 0) this.corner(s); } });
  }

  // ---------------------------------------------------------------- triggers
  fire(s, on, test) {
    for (const [u, f] of s.with[on] || []) {
      if (u.used || (test && !test(f, u))) continue;
      this.run(u, f, null, 0);
    }
  }

  /** Can this side pay that? 'any' is whatever buff it has. */
  has(s, use) {
    for (const k in use) if ((k === 'any' ? this.count(s, 'buffs') : k === 'charge' ? s.charge + 1e-6 : s.st[k]) < use[k]) return false;
    return true;
  }
  pay(s, use, u) {
    if (use.charge) this.burn(s, use.charge);
    for (const k in use) if (k !== 'charge') for (const [b, n] of k === 'any' ? [[this.pick(BUFFS.filter(b => s.st[b])), use[k]]] : [[k, use[k]]]) {
      this.setStack(s, b, -n, u);
      s.paid[b] = (s.paid[b] || 0) + n;
      let back = 0;
      if (s.refund + u.thrift) for (let i = 0; i < n; i++) if (this.rand() < s.refund + u.thrift) back++;
      if (back) this.setStack(s, b, back, null);
      this.tally(s, 'spent', n, b);
      this.tally(s, 'starSpent', n, u);
    }
  }
  burn(s, n) { s.charge -= n; s.burnt += n; }
  run(u, f, src, depth) {
    const s = u.side;
    if (f.lit !== undefined && f.lit !== u.lit > 0) return false;
    if ((f.once && f.done) || (f.most && f.times >= f.most) || (f.consume && u.used) || this.t < f.rest) return false;
    if ((f.above && s.hp <= s.maxHp * f.above) || (f.under && s.hp > s.maxHp * f.under)) return false;
    if (f.rage && !this.cornered(s)) return false;
    if (f.if && !TURN[f.if](u)) return false;
    if ((f.with && this.count(s, f.with[0], u) < f.with[1]) || (f.lack && this.count(s, f.lack[0], u) >= f.lack[1])) return false;
    if (f.chance && this.rand() >= f.chance * (1 + u.luck)) return false;
    if (f.chancePer && this.rand() >= Object.keys(f.chancePer).reduce((n, k) => n + f.chancePer[k] * this.count(s, k, u), 0) * (1 + u.luck)) return false;
    if (f.use) { if (!this.has(s, f.use)) return false; this.pay(s, f.use, u); }
    f.done = true;
    if (f.most) f.times = (f.times || 0) + 1;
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
      case 'gain': { // z: only for that long
        const n = this.val(y, s, u);
        if (z) this.later.push({ at: this.t + z * long, go: () => this.setStack(s, x, -n, null) });
        return this.gain(s, x, n, u);
      }
      case 'each': for (const b of BUFFS) this.gain(s, b, x, u); return;
      case 'suffer': return this.debuff(s, x, y, u, z && z * long);
      case 'inflict': return this.debuff(foe, x, this.val(y, s, u), u, z && z * long);
      case 'hex': return this.debuff(foe, this.pick(DEBUFFS), x, u);
      case 'random': for (let i = 0; i < x; i++) this.gain(s, this.pick(BUFFS), 1, u); return;
      case 'curse': { const n = {}; for (let i = 0; i < x; i++) { const d = this.pick(DEBUFFS); n[d] = (n[d] || 0) + 1; } for (const d in n) this.debuff(foe, d, n[d], u); return; }
      case 'worst': { const few = Math.min(...DEBUFFS.map(d => foe.st[d])); return this.debuff(foe, this.pick(DEBUFFS.filter(d => foe.st[d] === few)), x, u); }
      case 'wither': return this.setStack(foe, x, -y, u);
      case 'stripEach': for (const b of BUFFS) for (let i = 0; i < x && foe.st[b]; i++) this.strip(foe, b, u); return;
      case 'call': return this.call(u);
      case 'hasteRail': src.speed += x; return;
      case 'thicken': s.thick += x; return;
      case 'sear': s.sear += x; return;
      case 'calm': s.calm += this.val(x, s, u); return;
      case 'mirror': s.mirror = Math.max(s.mirror, this.t + x * long); return;
      case 'thirst': s.thirst = x; s.thirstT = Math.max(s.thirstT, this.t + y * long); return;
      case 'sharp': u.crit += x; return;
      case 'top': { const most = Math.max(...BUFFS.map(b => s.st[b])); return this.gain(s, this.pick(BUFFS.filter(b => s.st[b] === most)), x, u); }
      case 'least': { const few = Math.min(...x.map(b => s.st[b])), b = this.pick(x.filter(b => s.st[b] === few)); return this.gain(s, b, typeof y === 'object' ? y[b] : y, u); }
      case 'oneOf': for (let i = 0; i < (y || 1); i++) for (const a of this.pick(x)) this.act(u, a, src, depth); return;
      case 'rage': if (this.cornered(s)) for (const a of x) this.act(u, a, src, depth); return;
      case 'armor': return this.addArmor(s, this.val(x, s, u), u);
      case 'heal': return this.heal(s, this.val(x, s, u), u);
      case 'bulk': { const n = Math.round(this.val(x, s, u) * (1 + s.bulkPct)); if (n) { s.maxHp += n; s.hp += n; this.emit('heal', s, u, { n }); } return; }
      case 'convert': { // never the last point of hull
        const n = Math.min(x, s.hp - 1);
        if (n > 0) { this.hurt(s, n, 'direct', u); this.addArmor(s, Math.round(n * y / x), u); }
        return;
      }
      case 'steal': { this.hurt(foe, x, 'effect', u); return this.heal(s, x, u); }
      case 'dmg': return this.hurt(foe, this.val(x, s, u), 'effect', u, { pierce: y });
      case 'hurt': return this.hurt(s, Math.min(x, s.hp - 1), 'direct', u); // never the last point
      case 'regen': s.regen += x; return;
      case 'cash': { const n = Math.min(x, Math.floor(s.charge)); this.burn(s, n); for (let i = 0; i < n * y; i++) this.gain(s, this.pick(BUFFS), 1, u); return; }
      case 'tilt': { // x for the lighter side on the left, y on the right, both in balance
        const mid = o => { const c = cellsOf(o.it); return c.reduce((n, p) => n + p.x, 0) / c.length; }, at = mid(u);
        u.lean ??= Math.sign(s.units.filter(o => !isBag(o.it) && o !== u).reduce((n, o) => n + Math.sign(mid(o) - at), 0));
        if (u.lean >= 0) this.gain(s, x[0], x[1], u);
        if (u.lean <= 0) this.gain(s, y[0], y[1], u);
        return;
      }
      case 'charge': s.charge = Math.min(s.maxCharge, s.charge + x); return this.emit('charge', s, u, { n: x });
      case 'drain': foe.charge = Math.max(0, foe.charge - x); return this.emit('drain', foe, u, { n: x });
      case 'shred': { const n = Math.min(foe.armor, this.val(x, s, u)); foe.armor -= n; if (n) this.emit('shred', foe, u, { n }); return; }
      case 'stun': foe.stun = Math.max(foe.stun, x * long * (1 - foe.stunResist)); return this.emit('stun', foe, u, { n: x });
      case 'grow': if (!y || u.grown < y) this.grow(u, x); return;
      case 'double': u.double = 1; return;
      case 'load': (u.load ||= {})[x] = (u.load[x] || 0) + y; return;
      case 'keen': s.keen = s.keen.filter(k => k.until > this.t); s.keen.push({ v: x, until: this.t + y * long }); return;
      case 'hone': for (const o of u.stars) if (o.def.weapon) this.grow(o, x); return;
      case 'dull': for (const o of foe.units) if (o.grown > 0) this.grow(o, -Math.min(x, o.grown)); return;
      case 'haste': u.speed += x; return;
      case 'now': u.now += x; u.through = Math.max(u.through, y || 0); return;
      case 'next': u.next += x; return;
      case 'sure': u.sure = true; return;
      case 'thrifty': u.save += x; return;
      case 'ace': s.ace += x; return;
      case 'aceStars': for (const o of u.stars) if (o.def.weapon) o.ace = Math.max(o.ace, x); return;
      case 'revive': s.hp = Math.min(s.maxHp, Math.max(1, typeof x === 'number' ? Math.round(s.maxHp * x) : this.val(x, s, u))); return this.emit('revive', s, u, { n: s.hp });
      case 'burnAll': if (s.st[x]) this.pay(s, { [x]: s.st[x] }, u); return;
      case 'melt': foe.melt = nextMeltdown(foe.melt, this.t); return this.hurt(foe, foe.melt, 'direct', u, { tag: 'melt' });
      case 'resist': if (y) s.ward[y] = (s.ward[y] || 0) + x; else s.resist += x; return;
      case 'reflect': s.reflect += x; return;
      case 'protect': s.keep += x; return;
      case 'invuln': s.invuln = Math.max(s.invuln, x * long); return this.emit('invuln', s, u, { n: x });
      case 'guard': return this.shield(s, x, y === 'rage' ? s.rage - this.t : y * long);
      case 'truce': for (const q of this.sides) this.shield(q, x, y * long); return;
      case 'sour': foe.sour = Math.max(foe.sour, this.t + x * long); return;
      case 'rushIn': case 'rushStars': s.rush.push({ v: x, until: y === 'rage' ? s.rage : this.t + y * long, uids: new Set((k === 'rushIn' ? u.held : u.stars).map(h => h.uid)) }); return this.emit('rush', s, u);
      case 'stir': // the same item raises its neighbours only so many times
        if ((u.stirs = (u.stirs || 0) + 1) <= z) for (const o of u.stars) if (is(o, x)) for (const stat in y) o[stat] += y[stat];
        return;
      case 'stirIn': if ((u.stirs = (u.stirs || 0) + 1) <= z) for (const o of u.held) if (is(o, x)) for (const stat in y) o[stat] += y[stat]; return;
      case 'stirAll': for (const o of s.units) if (is(o, x)) for (const stat in y) o[stat] += y[stat]; return;
      case 'hurryAll': for (const o of s.gear) this.hurry(o, x); return;
      case 'serve': return this.serve(u);
      case 'rushEnd': { // only so many at a time: the oldest gives way
        const mine = s.rush.filter(r => r.by === u);
        if (mine.length >= z) mine[0].until = 0;
        if (u.dias.length) s.rush.push({ v: x, until: this.t + y * long, by: u, uids: new Set(u.dias.map(h => h.uid)) });
        return;
      }
      case 'rushBelt': s.rush.push({ v: x, until: this.t + y * long, uids: new Set([src.uid]) }); return this.emit('rush', s, src);
      case 'maxCharge': s.maxCharge += x; return;
      case 'tonic': s.healing += x; return;
      case 'cloy': foe.healing = Math.max(0, foe.healing - x); return;
      case 'clear': if (foe.st[x]) this.setStack(foe, x, -foe.st[x], u); return;
      case 'envy': { // the buff you have most of
        const most = Math.max(...BUFFS.map(b => s.st[b])), b = this.pick(BUFFS.filter(b => s.st[b] === most));
        for (let i = 0; i < x && foe.st[b]; i++) this.strip(foe, b, u);
        return this.gain(s, b, x, u);
      }
      case 'hurry': { const slow = s.gear.filter(o => o !== u && !o.gone).sort((a, b) => this.speedOf(b) - this.speedOf(a))[0]; if (slow) this.hurry(slow, x); return; }
      case 'hurryQuiet': { const quiet = s.gear.filter(o => !o.gone && !is(o, 'loud')); if (quiet.length) this.hurry(this.pick(quiet), x); return; }
      case 'hurryStars': for (const o of u.stars) this.hurry(o, x); return;
      case 'nudge': for (const [l, f] of s.with.star || []) if (is(l, x)) this.tick1(l, f, null, 1); return;
      case 'arc': return this.send(u, x, y);
      case 'resend': for (const h of u.held) for (const f of h.fx) for (const a of f.do || []) if (a[0] === 'arc') this.send(h, a[1], a[2], x); return;
      case 'flash': return this.flash(u, x, y);
      case 'store': u.kept = (u.kept || 0) + 1; if (u.open) this.bolts(u, x); return;
      case 'unleash': u.open = true; return this.bolts(u, x);
      case 'sooner': for (const f of u.fx) if (f.on === 'at' && !f.done) f.due -= x; return;
      case 'push': case 'pushPart': // a neighbour that something else already pushed takes far less from this
        for (const o of u.stars) {
          const n = o.pusher && o.pusher !== u ? x * .2 : x;
          o.pusher = u;
          if (k === 'push') this.hurry(o, n + (o.def.weapon ? 0 : (y || 0))); else if (o.cd && !o.gone) o.p += n;
        }
        return;
      case 'stirEnd': if ((u.stirred = (u.stirred || 0) + 1) <= z) for (const o of u.dias) if (is(o, x)) for (const stat in y) o[stat] += y[stat]; return;
      case 'gnaw': { // a share of all the opponent's buffs. y: keep them
        const want = this.count(foe, 'buffs') * x, n = Math.floor(want) + (this.rand() < want % 1 ? 1 : 0);
        return n > 0 && this.act(u, [y ? 'pilfer' : 'purge', n], src, depth);
      }
      case 'tire': u.tired += x; return;
      case 'rest': u.tired = 0; return;
      case 'spin': { const [b, n] = this.pick(x), twice = u.spun === b; u.spun = b; return this.gain(s, b, n * (twice ? 2 : 1), u); }
      case 'daze': s.stun = Math.max(s.stun, x * (1 - s.stunResist)); return this.emit('stun', s, u, { n: x });
      case 'recoup': { // a share of what was spent since the last time
        for (const b in s.paid) { const want = s.paid[b] * x, n = Math.floor(want) + (this.rand() < want % 1 ? 1 : 0); if (n) this.setStack(s, b, n, u); }
        if (s.burnt) this.act(u, ['charge', Math.round(s.burnt * x * 10) / 10], src, depth);
        s.paid = {}; s.burnt = 0;
        return;
      }
      case 'cleanse': {
        const more = s.cleanseMore && this.rand() < s.cleanseMore * (1 + u.luck) ? 1 : 0;
        for (let i = 0, n = this.val(x, s, u) + more; i < n; i++) {
          const have = DEBUFFS.filter(d => s.st[d] > 0 && (!z || d === z));
          if (!have.length) return;
          const d = this.pick(have);
          if ((foe.stick && this.rand() < foe.stick) || (d === 'rot' && foe.stickRot && this.rand() < foe.stickRot * foe.st.lock)) { this.emit('stuck', s, u); continue; }
          this.setStack(s, d, -1, u);
          if (y) this.heal(s, y, u);
        }
        return;
      }
      case 'purge': case 'pilfer': // y: the buff to look for first, or the only one
        for (let i = 0, n = this.val(x, s, u); i < n; i++) {
          let have = BUFFS.filter(d => foe.st[d] > 0);
          if (z) have = have.filter(d => d === y);
          if (!have.length) return;
          const b = y && have.includes(y) ? y : this.pick(have);
          if (this.strip(foe, b, u) && k === 'pilfer') this.gain(s, b, 1, u);
        }
        return;
      case 'again': return depth < 2 && this.attack(u, depth + 1);
      case 'redo': return depth < 2 && this.activate(u, depth + 1);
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

  // ---------------------------------------------------------------- arcs
  /** Sends one arc along each of an item's paths. gives: what the gear under it gets, as {stat: [on the first cell, more for each further one]}. of: only that gear. every: seconds on each cell. reach: [buff, n, tag, m], what each item gives when an arc comes to it, and m of it with that tag. */
  send(u, gives = {}, { of, every = 2, reach } = {}, fast = 1) {
    shape(u.it.id, u.it.r).arcs.forEach((path, way) => {
      const arc = { i: ++this.sent, u, way, gives, of, reach, at: -1, secs: every / fast, on: null, cells: path.map(c => ({ x: u.it.x + c.x, y: u.it.y + c.y })) };
      u.side.arcs.push(arc);
      this.move(arc);
    });
  }
  /** An arc jumps to its next cell, or fades after the last. */
  move(arc) {
    const { u, gives, cells } = arc, s = u.side, was = arc.on, c = cells[++arc.at], on = (c && s.under(c.x, c.y)) || null;
    const lend = way => { if (arc.on && is(arc.on, arc.of)) for (const k in gives) arc.on[k] += way * (gives[k][0] + gives[k][1] * arc.now); };
    lend(-1);
    arc.now = arc.at; arc.on = on; arc.due = this.t + arc.secs;
    lend(1);
    this.emit('arc', s, u, { arc: arc.i, way: arc.way, n: arc.at, x: c?.x, y: c?.y, secs: arc.secs, to: on?.uid });
    if (!c) s.arcs = s.arcs.filter(a => a !== arc);
    if (on === was) return;
    if (was) this.darken(was);
    if (!on) return;
    if (arc.reach) { const [b, n, tag, more] = arc.reach; this.gain(s, b, tag && is(on, tag) ? more : n, u); }
    this.charged(on);
  }
  /** An item comes under current. */
  charged(o) {
    if (!o.lit++) this.glow(o, 1);
    for (const f of o.fx) if (f.on === 'caught') this.run(o, f, null, 1);
  }
  darken(o) { if (!--o.lit) this.glow(o, -1); }
  /** Switches what an item does for others under current. */
  glow(o, way) { for (const [f, on] of o.live) for (const s of on) for (const k of STATS) if (f[k]) s[k] += way * f[k]; }
  /** Puts everything in an item's zone under current for some seconds. speed: for each cell of it in there. */
  flash(u, secs, speed) {
    const hit = new Map();
    for (const c of shape(u.it.id, u.it.r).zone) { const o = u.side.under(u.it.x + c.x, u.it.y + c.y); if (o) hit.set(o, (hit.get(o) || 0) + 1); }
    this.emit('flash', u.side, u, { secs });
    for (const [o, n] of hit) {
      o.speed += speed * n;
      this.charged(o);
      this.later.push({ at: this.t + secs, go: () => { o.speed -= speed * n; this.darken(o); } });
    }
  }
  /** Every arc a tower has kept moves one item closer to triggering, each item only once, its neighbours first. */
  bolts(u, secs) {
    const hit = u.hit ||= new Set();
    for (; u.kept > 0; u.kept--) {
      const free = u.side.gear.filter(o => !o.gone && o !== u && !hit.has(o)), near = free.filter(o => u.stars.includes(o));
      if (!free.length) return;
      const o = this.pick(near.length ? near : free);
      hit.add(o); this.hurry(o, secs);
      this.emit('bolt', u.side, u, { to: o.uid });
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
    if (u) this.tally(s, 'starGained', n, u, k);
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
      if (k === 'rot') n = Math.round(n * (1 + u.ripe));
      if (u.twinHex && this.rand() < u.twinHex * (1 + u.luck)) n *= 2;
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
    if (foreign) this.tally(u.side, 'inflicted', n - block, k);
    if (u && s.share) { const m = times(n - block, s.share); if (m) this.debuff(this.foe(s), k, m, null, secs); }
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
    const want = Math.round(n * (s.healing + (u ? u.healPct + this.dyn(u, 'heal') : 0)));
    if (s.overheal && want > s.maxHp - s.hp) s.maxHp = s.hp + want;
    const real = Math.min(s.maxHp - s.hp, want);
    if (real <= 0) return;
    s.hp += real; if (u) u.stat.healed += real;
    this.emit('heal', s, u, { n: real });
    this.tally(s, 'healed', real);
    const also = s.healHurt + (s.mirror > this.t ? 1 : 0);
    if (also) {
      s.bank += real * also;
      const n = Math.floor(s.bank + 1e-9);
      if (n) { s.bank -= n; this.hurt(this.foe(s), n, 'effect', u, { tag: 'mend' }); }
    }
  }
  /** Add to the effects that wait for a certain amount. about: the buff, or the item that gave it. what: the buff that item gave. */
  tally(s, on, n, about, what) {
    for (const [u, f] of s.with[on] || []) {
      if (f.busy || u.used || (f.once && f.done) || (what && f.what && f.what !== what)) continue;
      if (typeof about === 'string' ? f.of !== about && f.of !== 'buffs' : about && !(u.stars.includes(about) && is(about, f.of))) continue;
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
            const stop = Math.min(n, f.prevent * (1 + su.stop));
            n -= stop; su.stat.prevented += stop;
            this.emit('prevent', s, su, { n: stop });
          }
          for (const a of f.do || []) this.act(su, a, null, 1);
          if (f.prevent) this.near(su, 'starBlock', 1);
        }
      }
      if (type === 'effect' && u?.side.chill && s.st.frost >= CHILLED) n *= 1 + u.side.chill;
      if (type === 'effect' && u) n *= (1 + u.side.sear) * Math.max(.2, 1 - s.thick);
      if (this.foe(s).expose) n *= 1 + this.foe(s).expose;
      if (s.guardT > 0) n *= 1 - s.guard;
      if (s.tough) n *= 1 - s.tough;
      if (s.plated && s.armor > 0) n *= 1 - s.plated;
      if (s.rageTough && this.cornered(s)) n *= 1 - s.rageTough;
      n = Math.round(n);
      if (s.with.fall && n - Math.min(s.armor, Math.round(n * (1 - (opt.pierce || 0)))) >= s.hp) this.fire(s, 'fall', once(() => true));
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
    if (s.hp > 0) this.fire(this.foe(s), 'foeBelow', once(f => s.hp < s.maxHp * f.pct));
    if (s.edgy && !s.raged && s.hp > 0 && s.hp < s.maxHp / 2) this.corner(s);
    if (s.hp <= 0) for (const [du, f] of s.with.down || []) if (s.hp <= 0 && !du.gone) this.run(du, f, null, 1); // one comeback at a time
    return n;
  }

  // ---------------------------------------------------------------- activations
  activate(u, depth = 0) {
    if (u.gone) return;
    if (u.def.weapon) return this.attack(u, depth);
    let ran = false;
    for (const f of u.fx) if (f.on === 'every' && !f.cd && (!f.nth || !(++f.n % f.nth))) ran = this.run(u, f, null, depth) || ran;
    if (!ran) return;
    u.stat.acts++;
    this.emit('act', u.side, u);
    if (u.def.uses && ++u.uses >= u.def.uses + u.extra) { u.gone = true; this.emit('use', u.side, u); }
    this.notify(u, depth);
  }

  /** A belt serves the plates that touch it, gold and red in turn, each colour from the top left on. A plate is cleared when the next has the other colour. */
  serve(belt) {
    const s = belt.side, plates = belt.plates ||= belt.stars.filter(o => o.def.dish).sort((a, b) => a.it.y - b.it.y || a.it.x - b.it.x);
    let left = plates.filter(o => !o.gone);
    if (!left.length) return;
    if (left.length === 1 && s.beltLoop && plates.length > 1) { // all over again
      for (const o of plates) if (o.gone) { o.gone = false; this.emit('fresh', s, o); }
      left = plates;
    }
    const last = belt.before, want = last?.def.dish === 'gold' ? 'red' : 'gold', turn = left.filter(o => o.def.dish === want);
    const next = (turn.length ? turn : left).reduce((a, b) => b.served < a.served ? b : a);
    if (last && !last.gone && last.def.dish !== next.def.dish) {
      last.gone = true;
      this.emit('use', s, last);
      for (const a of last.def.cleared) this.act(last, a, belt, 1);
    }
    this.emit('act', s, next);
    for (let i = s.beltFirst && !last ? 2 : 1; i > 0; i--) for (const a of next.def.served) this.act(next, a, belt, 1);
    next.served++; next.stat.acts++;
    for (const o of plates) if (!o.gone && o.def.host?.dish === next.def.dish) for (const a of o.def.host.do) this.act(o, a, belt, 1);
    belt.before = next;
    this.notify(next, 0);
  }

  /** The rail serves the next ticket. Each is served once in a battle. */
  call(rail) {
    const s = rail.side, i = rail.served++, t = rail.queue[i];
    if (!t) return;
    for (let k = s.fifth && i === 4 ? 2 : 1; k > 0; k--) {
      this.emit('act', s, t); t.stat.acts++;
      for (const f of t.fx) if (f.on === 'served') this.run(t, f, rail, 1);
    }
    t.gone = true;
    this.emit('use', s, t);
    this.fire(s, 'ticket');
    this.notify(t, 0);
    if (rail.served === rail.queue.length) { rail.gone = true; this.emit('use', s, rail); }
  }

  notify(u, depth) {
    if (depth) return; // extra activations never feed further chains
    for (const b of u.inBag) for (const f of b.fx) if (f.on === 'inAct' && is(u, f.of)) this.run(b, f, u, 1);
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
      this.burn(s, c);
    }
    u.stat.acts++;
    const melee = d.type === 'melee', twice = !depth && (d.twice || u.double);
    if (!depth) u.double = 0;
    u.now = u.through = 0; u.sure = false;
    this.emit('swing', s, u, { melee, extra: depth > 0 });
    this.weaponFx(u, 'attack', depth);
    let hit = this.rand() < this.accuracy(u);
    if (!hit) { this.weaponFx(u, 'slip', depth); hit = u.sure; }
    if (!hit) {
      this.emit('miss', s, u);
      this.weaponFx(u, 'miss', depth);
      this.fire(foe, 'foeMiss');
    } else {
      let crit = this.rand() < this.critChance(u) || (u.ace > 0 && u.ace-- > 0) || (s.ace > 0 && s.ace-- > 0);
      if (crit && (foe.calm > 0 || (foe.calmChance && this.rand() < foe.calmChance))) { if (foe.calm > 0) foe.calm--; crit = false; this.emit('resist', foe, u, { n: 1 }); }
      let n = d.dmg[0] + Math.floor(this.rand() * (d.dmg[1] - d.dmg[0] + 1)) + s.st.spice + u.dmg + this.dyn(u, 'dmg') + u.now + u.next;
      u.next = 0;
      n *= 1 + u.dmgPct;
      if (crit) n *= 2 + u.critDmg;
      const dealt = u.dealt = this.hurt(foe, Math.max(1, Math.round(n)), d.type, u, { pierce: Math.max(d.pierce || 0, u.through), crit });
      if (dealt > 0) {
        const drain = (melee ? Math.min(s.st.leech, dealt) : 0) + dealt * (u.sap + (s.thirstT > this.t ? s.thirst : 0));
        if (drain) this.heal(s, drain, u);
        if (foe.st.barbs && (melee || foe.barbsRanged)) this.hurt(s, Math.min(foe.st.barbs, dealt), 'effect', null, { tag: 'barbs' });
        if (u.load) { const load = u.load; u.load = null; for (const k in load) this.debuff(foe, k, load[k], u); }
        this.weaponFx(u, 'hit', depth);
        if (u.repeat && this.rand() < u.repeat * (1 + u.luck)) this.weaponFx(u, 'hit', depth);
        this.near(u, 'starHit', depth);
        this.tally(s, 'starDealt', dealt, u);
      }
      if (crit && dealt > 0) { this.weaponFx(u, 'crit', depth); this.near(u, 'starCrit', depth); }
    }
    this.notify(u, depth);
    if (twice && this.over === null) this.attack(u, 1);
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
    for (const s of this.sides) if (s.arcs.length) for (const arc of [...s.arcs]) if (arc.due <= this.t + 1e-9) this.move(arc);
    for (const s of this.sides) {
      this.fire(s, 'at', once(f => this.t >= f.due));
      if (s.with.reach) this.fire(s, 'reach', once((f, u) => (f.all ? this.has(s, f.all) : this.count(s, f.of, u) >= f.min)));
      if (s.with.ready) this.fire(s, 'ready', f => !(f.once && f.done) && this.has(s, f.use));
    }
    for (const s of this.sides) this.fire(s, 'both', f => this.sides.every(q => q.hp > 0 && q.hp < q.maxHp * f.pct));
    if (this.tick % Math.round(2 / DT) === 0) for (const s of this.sides) {
      const q = this.foe(s), crit = s.st.rot && q.rotCrit && this.rand() < q.rotCrit * q.st.lock;
      if (s.st.rot) this.hurt(s, s.st.rot * (crit ? 2 : 1), 'direct', null, { tag: 'rot', crit });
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
