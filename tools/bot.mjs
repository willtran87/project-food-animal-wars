// A drafting bot that plays by the real shop rules and judges purchases by simulating fights.
import { ITEMS, RECIPES } from '../src/data/items.js';
import { COLS, ROWS, shape, cellsOf, isBag, isMain, fusions, starWants } from '../src/core/grid.js';
import { LIMIT, placeOf } from '../src/core/arms.js';
import { Fight, rng } from '../src/core/fight.js';
import * as R from '../src/core/run.js';

/** What shop gear is worth to a bot in round 1, on top of what it does in a fight. It fades to nothing by round 12. */
const EARNS = { tipjar: .12, magnet: .12, punchcard: .08, mealpass: .08, cooler: .12, coupons: .1, overtime: .12, rackdeal: .06, tasting: .05, patchtoast: .05, patchberry: .05, patchsushi: .05, patchgecko: .05, patchhare: .05, patchboar: .05, patcheel: .05, clockgear: .04, scrounger: .06, orderrail: .16, mushcellar: .03, covenkettle: .05, richesjar: .14, marketscale: .05, fleetpass: .05,
  straytag: .05, contract: .02, freshdaily: .03, deepscrounge: .08, dumplingweek: .06, organdonor: .06, haggler: .04, smashjar: .03, whisperer: .02, kaiten: .16, luckyjar: .1, booksoup: .02 }; // a belt is nothing without the plates it brings to the hatch
/** What opens into something else, or grows up later. A fight can't show that. */
const OPENS = { cookie: .1, snowcone: .13, devilegg: .08, centuryegg: .1, teaegg: .1, brineegg: .1, supplydrop: .15 };
/** Pots and sealed rations need a plan. The bots have none. */
const NEVER = new Set(['slop', 'stew', 'sealed']);

const K = (x, y) => y * 16 + x;
/** Does it do anything with an arc? */
const alive = {}, takesArc = id => alive[id] ??= !!ITEMS[id].cd || ITEMS[id].fx.some(f => f.on === 'caught' || f.lit !== undefined);
const ways = new Map(), reached = s => { let w = ways.get(s); if (!w) ways.set(s, w = [...s.arcs.flat(), ...s.zone]); return w; };

/** What two kinds of gear have to do with each other never changes, and laying out asks for it thousands of times. */
const pairs = f => { const m = new Map(); return (a, b) => { let row = m.get(a); if (!row) m.set(a, row = new Map()); let v = row.get(b); if (v === undefined) row.set(b, v = f(a, b)); return v; }; };
const feeds = pairs((a, b) => starWants({ id: a }, ITEMS[b]));
const mixes = pairs((a, b) => RECIPES.filter(rec => rec.all.includes(a) && rec.all.includes(b) && (a !== b || rec.all[0] === rec.all[1])).length);

/** Lay gear out on the given racks, maximising star links. Returns {placed, left, score}. */
export function arrange(bags, gear, rand, tries = 5) {
  const floor = new Set(bags.flatMap(b => cellsOf(b).map(c => K(c.x, c.y))));
  const rack = bags.find(isMain), main = new Set(rack ? cellsOf(rack).map(c => K(c.x, c.y)) : []);
  const size = it => shape(it.id).cells.length, railed = gear.some(g => ITEMS[g.id].rail);
  let best = null;
  for (let t = 0; t < tries; t++) {
    const occ = new Map(), placed = [], left = [], used = { hands: 0, back: 0 };
    let score = 0, tail = null; // the last ticket on the rail
    const first = it => ITEMS[it.id].rail ? 2 : ITEMS[it.id].type === 'ticket' && railed ? 1 : 0; // a chain needs room, so it goes down before the rest
    const order = [...gear].sort((a, b) => first(b) - first(a) || size(b) + ITEMS[b.id].cost * .15 - size(a) - ITEMS[a.id].cost * .15 + (rand() - .5) * 3);
    for (const it of order) {
      const spot = placeOf(it.id), takes = takesArc(it.id);
      let top = null;
      for (let r = 0; r < 4; r++) {
        const s = shape(it.id, r);
        if (r > 1 && s.w === s.h && !s.stars.length && !reached(s).length && s.cells.length === s.w * s.h) break;
        for (let y = 0; y + s.h <= ROWS; y++) for (let x = 0; x + s.w <= COLS; x++) {
          if (!s.cells.every(c => floor.has(K(x + c.x, y + c.y)) && !occ.has(K(x + c.x, y + c.y)))) continue;
          const on = spot && s.cells.some(c => main.has(K(x + c.x, y + c.y)));
          if (on && used[spot] >= LIMIT) continue;
          let v = rand() * .3 + (on ? .8 : 0); // a mech should show what it fights with
          const mine = new Set(), link = ITEMS[it.id].link;
          if (link) {
            const next = s.stars[0], n = K(x + next.x, y + next.y);
            if (floor.has(n) && !occ.has(n)) v += .6; // room for the ticket after it
            if (tail && s.cells.some(c => x + c.x === tail.x && y + c.y === tail.y)) v += 3;
          } else if (tail && s.cells.some(c => x + c.x === tail.x && y + c.y === tail.y)) v -= .3;
          for (const st of link ? [] : s.stars) {
            const o = occ.get(K(x + st.x, y + st.y));
            if (o && !mine.has(o) && feeds(it.id, o.id)) { mine.add(o); v += 1; }
          }
          const met = new Set();
          for (const c of reached(s)) { const o = occ.get(K(x + c.x, y + c.y)); if (o && !met.has(o) && takesArc(o.id)) { met.add(o); v += .7; } }
          const cells = new Set(s.cells.map(c => K(x + c.x, y + c.y)));
          for (const o of placed) {
            if (takes && reached(shape(o.id, o.r)).some(q => cells.has(K(o.x + q.x, o.y + q.y)))) v += .7;
            if (!ITEMS[o.id].link && feeds(o.id, it.id) && shape(o.id, o.r).stars.some(q => cells.has(K(o.x + q.x, o.y + q.y)))) v += 1;
            const mix = mixes(o.id, it.id);
            if (mix && cellsOf(o).some(c => cells.has(K(c.x + 1, c.y)) || cells.has(K(c.x - 1, c.y)) || cells.has(K(c.x, c.y + 1)) || cells.has(K(c.x, c.y - 1)))) v += 1.5 * mix;
          }
          // hug walls and neighbours so free space stays in one piece
          for (const c of s.cells) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            const n = K(x + c.x + dx, y + c.y + dy);
            if (!cells.has(n) && (!floor.has(n) || occ.has(n))) v += .07;
          }
          if (!top || v > top.v) top = { v, x, y, r, on, link };
        }
      }
      if (!top) { left.push(it); continue; }
      const p = { ...it, x: top.x, y: top.y, r: top.r };
      placed.push(p);
      if (top.on) used[spot]++;
      if (top.link && (ITEMS[it.id].rail || (tail && cellsOf(p).some(c => c.x === tail.x && c.y === tail.y)))) { const q = shape(p.id, p.r).stars[0]; tail = { x: p.x + q.x, y: p.y + q.y }; }
      score += top.v;
      for (const c of cellsOf(p)) occ.set(K(c.x, c.y), p);
    }
    score -= left.reduce((n, i) => n + ITEMS[i.id].cost, 0);
    if (!best || score > best.score) best = { placed, left, score };
  }
  return best;
}

function spotForBag(bags, bag) {
  const occ = new Set(bags.flatMap(b => cellsOf(b).map(c => K(c.x, c.y))));
  let best = null;
  for (let r = 0; r < 2; r++) {
    const s = shape(bag.id, r);
    for (let y = 0; y + s.h <= ROWS; y++) for (let x = 0; x + s.w <= COLS; x++) {
      if (s.cells.some(c => occ.has(K(x + c.x, y + c.y)))) continue;
      let v = 0;
      for (const c of s.cells) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (occ.has(K(x + c.x + dx, y + c.y + dy))) v++;
      if (!best || v > best.v) best = { v, x, y, r };
    }
  }
  return best;
}

export class Bot {
  constructor(cls, seed) {
    this.rand = rng(seed * 7919 + 17);
    this.run = R.newRun(cls, seed, [0, 0, 0, 1, 1, 1, 2][Math.floor(this.rand() * 7)]);
    this.taste = {};
    this.bold = .6 + this.rand() * .8;
  }
  like(id) { return this.taste[id] ??= (this.rand() - .5) * .16; }
  split() {
    const all = this.run.items.concat(this.run.stash);
    return [this.run.items.filter(isBag), all.filter(i => !isBag(i))];
  }
  earns(id) { return (EARNS[id] || 0) * Math.max(0, 12 - this.run.round) / 11 + (OPENS[id] || 0); }
  build(items) { return { cls: this.run.cls, hp: R.HEALTH[this.run.round - 1], round: this.run.round, items }; }

  /** Mean hull margin against the panel, -1..1. */
  judge(items, panel) {
    const b = this.build(items);
    let n = 0;
    panel.forEach((p, i) => {
      const f = new Fight(b, { ...p, hp: b.hp }, this.run.round * 97 + i);
      const w = f.finish(60);
      const [me, foe] = f.sides;
      n += Math.max(0, me.hp) / me.maxHp - Math.max(0, foe.hp) / foe.maxHp + (w === 0 ? .5 : w === 1 ? -.5 : 0);
    });
    return n / panel.length / 1.5;
  }

  apply(bags, layout) {
    this.run.items = [...bags, ...layout.placed];
    this.run.stash = layout.left;
  }

  shop(panel) {
    const run = this.run;
    if (run.menu) this.refit(panel);
    for (let guard = 0; guard < 26; guard++) {
      let [bags, gear] = this.split();
      const now = arrange(bags, gear, this.rand);
      this.apply(bags, now);
      const base = this.judge(run.items, panel);
      const cells = bags.reduce((n, b) => n + shape(b.id).cells.length, 0);
      const free = cells - now.placed.reduce((n, i) => n + shape(i.id).cells.length, 0);
      const owned = new Set(gear.map(g => g.id));
      let best = null;
      run.shop.forEach((o, i) => {
        if (!o || R.priceOf(o) > run.scrap) return;
        if (ITEMS[o.id].solo && gear.some(g => ITEMS[g.id].solo === ITEMS[o.id].solo)) return;
        const d = ITEMS[o.id], it = { uid: 9e6, id: o.id, x: 0, y: 0, r: 0, gl: [], ...(d.flavours && { fl: ['mend'] }) };
        let v;
        if (d.type === 'bag') {
          const n = shape(o.id).cells.length;
          if (cells + n > 58) return;
          v = (free < 3 ? .2 : free < 6 ? .08 : -.05) * Math.min(1, n / 4) + this.like(o.id) * .3;
        } else {
          const next = arrange(bags, [...gear, it], this.rand, 3);
          if (next.left.some(l => l.uid === 9e6)) return;
          v = NEVER.has(o.id) ? -1 : this.judge([...bags, ...next.placed], panel) - base + this.like(o.id) + this.earns(o.id);
          for (const rec of RECIPES) if (rec.all.includes(o.id) && rec.all.some(p => p !== o.id && owned.has(p))) v += .06;
          if (d.type === 'ticket' && !gear.some(g => ITEMS[g.id].rail)) return; // nothing would call it
          if (next.left.length > now.left.length) v -= .1;
        }
        v += o.sale ? .04 : 0;
        if (v > .012 * R.priceOf(o) * this.bold && (!best || v > best.v)) best = { v, i, bag: d.type === 'bag' };
      });
      if (best) {
        const it = R.buy(run, best.i);
        if (best.bag) {
          const s = spotForBag(bags, it);
          if (s) { run.stash = run.stash.filter(x => x !== it); run.items.push(Object.assign(it, { x: s.x, y: s.y, r: s.r })); } else R.sell(run, it.uid);
        }
        continue;
      }
      // swap out leftovers, then dig for something better
      if (now.left.length) { const junk = now.left.find(l => !ITEMS[l.id].core); if (junk) { R.sell(run, junk.uid); continue; } }
      if (run.scrap >= R.rerollCost(run) + 3) { R.reroll(run); continue; }
      break;
    }
    this.implant(panel);
    // final layout: keep the best of several arrangements by actual fighting strength
    const [bags, gear] = this.split();
    let top = null;
    for (let i = 0; i < 4; i++) {
      const a = arrange(bags, gear, this.rand, 4), v = this.judge([...bags, ...a.placed], panel) - a.left.length * .05;
      if (!top || v > top.v) top = { v, a };
    }
    this.apply(bags, top.a);
    if (R.manual(run)) { // wind the clock when something is ready
      const ready = fusions(run.items), used = new Set(ready.flatMap(f => f.parts.map(p => p.uid))), key = [...run.stash, ...run.items].find(i => R.winds(i.id) && !used.has(i.uid));
      if (ready.length && key) R.sell(run, key.uid);
    }
    // weak pieces give way when the racks are full
    if (run.round > 4 && this.rand() < .5) {
      const worst = run.items.filter(i => !isBag(i) && !ITEMS[i.id].core)
        .map(i => ({ i, v: this.judge(run.items.filter(o => o !== i), panel) - top.v - this.earns(i.id) })).sort((a, b) => b.v - a.v)[0];
      if (worst && worst.v > .02) R.sell(run, worst.i.uid);
    }
  }

  /** Rounds 3, 8 and 10: take the tuning or core that helps most, or skip. */
  refit(panel) {
    const run = this.run, [bags, gear] = this.split(), base = this.judge(run.items, panel);
    const rated = run.shop.map((o, i) => {
      const it = { uid: 9e6, id: o.id, x: 0, y: 0, r: 0, gl: [] }, next = arrange(bags, [...gear, it], this.rand, 3);
      return { i, price: R.priceOf(o), v: o.id === 'envelope' ? .03 : this.judge([...bags, ...next.placed], panel) - base + this.like(o.id) + this.earns(o.id) };
    }).filter(o => o.price <= run.scrap).sort((a, b) => b.v - a.v)[0];
    if (rated && (run.menu === 'core' || rated.v > .02)) R.buy(run, rated.i); else R.reroll(run);
  }

  /** Glands go where they help most: in a socket, or loose. */
  implant(panel) {
    const run = this.run;
    for (let g; (g = run.stash.concat(run.items).find(i => ITEMS[i.id].gland && !i.seen));) {
      g.seen = true;
      const hosts = run.items.filter(i => R.freeSockets(i) > 0).sort((a, b) => ITEMS[b.id].cost - ITEMS[a.id].cost).slice(0, 4), rest = run.items.filter(i => i !== g);
      const best = hosts.map(h => ({ h, v: this.judge(rest.map(i => i === h ? { ...h, gl: [...h.gl, g.id] } : i), panel) })).sort((a, b) => b.v - a.v)[0];
      if (best && best.v >= this.judge(run.items, panel)) R.socket(run, g.uid, best.h.uid);
    }
    for (const i of run.items.concat(run.stash)) delete i.seen;
  }

  snapshot() { return this.build(this.run.items.map(({ uid, id, x, y, r, gl, fl }) => ({ uid, id, x, y, r, gl: [...gl], ...(fl && { fl }) }))); }
  advance() { R.nextRound(this.run); }
}
