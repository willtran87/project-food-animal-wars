// Run rules: economy, shop odds, buying, selling, fusing, rounds. Pure state in, state changed in place.
import { ITEMS, CLASSES } from '../data/items.js';
import { test, findSpot, fusions, isBag, floating, contents } from './grid.js';
import { rng } from './fight.js';

export const GOLD = [13, 13, 15, 10, 11, 11, 12, 22, 13, 18, 14, 14, 15, 15, 16, 16, 16, 16];
export const HEALTH = [25, 35, 45, 55, 70, 85, 100, 115, 130, 150, 170, 190, 210, 230, 260, 290, 320, 350];
export const ODDS = { // percent by round, last column repeats
  c: [90, 84, 75, 64, 45, 29, 20, 20, 20, 20, 20, 20],
  r: [10, 15, 20, 25, 35, 40, 35, 30, 28, 25, 23, 20],
  e: [0, 1, 5, 10, 15, 20, 25, 25, 25, 25, 23, 20],
  l: [0, 0, 0, 1, 5, 10, 15, 15, 15, 15, 17, 20],
  g: [0, 0, 0, 0, 0, 1, 5, 10, 12, 15, 17, 20],
};
export const LIVES = 5, WINS = 10, ROUNDS = 18, SLOTS = 5, CORE_ROUND = 8;
export const SALE = .1, UNIQUE = .02, UNIQUE_FROM = 4;

export const sellValue = it => Math.ceil(ITEMS[it.id].cost / 2) + (it.gl || []).reduce((n, g) => n + Math.ceil(ITEMS[g].cost / 2), 0);
export const priceOf = offer => offer.sale ? Math.ceil(ITEMS[offer.id].cost / 2) : ITEMS[offer.id].cost;
export const rerollCost = run => run.rerolls < 4 ? 1 : 2;

/** Advance the run's saved random stream so a reloaded run continues identically. */
function draw(run) {
  const r = rng(run.rs);
  const v = r();
  run.rs = (run.rs * 1664525 + 1013904223) >>> 0;
  return v;
}

export const make = (run, id, x = 0, y = 0, r = 0) => ({ uid: ++run.uid, id, x, y, r, gl: [] });

export function newRun(cls, seed = (Math.random() * 2 ** 32) >>> 0) {
  const run = {
    v: 1, cls, seed, rs: seed || 1, uid: 0, round: 1, wins: 0, lives: LIVES, scrap: 0, rerolls: 0,
    items: [], stash: [], shop: [], phase: 'shop', history: [], survival: false, pick: null,
  };
  run.items.push(make(run, CLASSES[cls].bag, 3, 2), make(run, 'crate', 1, 2), make(run, 'crate', 6, 2));
  enterShop(run);
  if (!run.shop.some(o => ITEMS[o.id].weapon)) { // the first hatch always offers something to fight with
    const guns = pool(cls, 'c').filter(id => ITEMS[id].weapon);
    run.shop[0] = { id: guns[Math.floor(draw(run) * guns.length)], sale: false, held: false };
  }
  return run;
}

const pools = {};
function pool(cls, rarity) {
  return pools[cls + rarity] ||= Object.values(ITEMS).filter(d => d.shop && d.rarity === rarity && (!d.cls || d.cls === cls)).map(d => d.id);
}

export function rollOffer(run, entering) {
  const i = Math.min(run.round, 12) - 1;
  let roll = draw(run) * 100, rarity = 'c';
  for (const k of 'crelg') { if (roll < ODDS[k][i]) { rarity = k; break; } roll -= ODDS[k][i]; }
  if (entering && run.round >= UNIQUE_FROM && draw(run) < UNIQUE) rarity = 'u';
  const list = pool(run.cls, rarity);
  return { id: list[Math.floor(draw(run) * list.length)], sale: draw(run) < SALE, held: false };
}

export function rollShop(run, entering = false) {
  run.shop = Array.from({ length: SLOTS }, (_, i) => run.shop[i]?.held ? run.shop[i] : rollOffer(run, entering));
}

export function enterShop(run) {
  run.phase = 'shop';
  run.rerolls = 0;
  run.scrap += GOLD[run.round - 1];
  for (const it of run.items) for (const f of ITEMS[it.id].fx) if (f.shop) run.scrap += f.shop.scrap;
  rollShop(run, true);
  if (run.round === CORE_ROUND && !run.items.concat(run.stash).some(i => ITEMS[i.id].core)) run.pick = CLASSES[run.cls].cores;
}

export function reroll(run) {
  const c = rerollCost(run);
  if (run.scrap < c) return false;
  run.scrap -= c; run.rerolls++;
  rollShop(run);
  return true;
}

/** Buy slot i. The new item goes to the stash; the caller may then place it. */
export function buy(run, i) {
  const o = run.shop[i];
  if (!o || run.scrap < priceOf(o)) return null;
  run.scrap -= priceOf(o);
  run.shop[i] = null;
  const it = make(run, o.id);
  run.stash.push(it);
  return it;
}

export function sell(run, uid) {
  const it = find(run, uid);
  if (!it || ITEMS[it.id].core) return 0;
  const n = sellValue(it);
  remove(run, uid);
  run.scrap += n;
  settle(run);
  return n;
}

export const find = (run, uid) => run.items.find(i => i.uid === uid) || run.stash.find(i => i.uid === uid);
export function remove(run, uid) {
  run.items = run.items.filter(i => i.uid !== uid);
  run.stash = run.stash.filter(i => i.uid !== uid);
}

/** Put gear that lost its rack into the stash. Returns what fell. */
export function settle(run) {
  const fell = floating(run.items);
  if (fell.length) {
    run.items = run.items.filter(i => !fell.includes(i));
    run.stash.push(...fell);
  }
  return fell;
}

/**
 * Drop an item on the grid. Overlapped gear is bumped to the stash; a rack carries what sits fully inside it.
 * Returns {ok, bumped}.
 */
export function place(run, uid, x, y, r) {
  const it = find(run, uid);
  const next = { ...it, x, y, r };
  const rest = run.items.filter(i => i.uid !== uid);
  if (isBag(it)) {
    if (test(rest, next).hits.length || test(rest, next).unsupported) return { ok: false, bumped: [] };
    const placed = run.items.includes(it), same = placed && it.r === r;
    const riders = same ? contents(run.items, it) : [];
    remove(run, uid);
    const dx = x - it.x, dy = y - it.y;
    Object.assign(it, { x, y, r });
    riders.forEach(g => { g.x += dx; g.y += dy; });
    run.items.push(it);
    // a carried item may land on gear that straddles its new home: the rider wins
    const bumped = [];
    for (const g of riders) for (const h of test(run.items, g).hits) if (!riders.includes(h)) bumped.push(h);
    run.items = run.items.filter(i => !bumped.includes(i));
    run.stash.push(...bumped);
    return { ok: true, bumped: bumped.concat(settle(run)) };
  }
  const t = test(rest, next);
  if (t.unsupported) return { ok: false, bumped: [] };
  remove(run, uid);
  Object.assign(it, { x, y, r });
  run.items = run.items.filter(i => !t.hits.includes(i));
  run.stash.push(...t.hits);
  run.items.push(it);
  return { ok: true, bumped: t.hits };
}

export function stow(run, uid) {
  const it = find(run, uid);
  remove(run, uid);
  run.stash.push(it);
  settle(run);
}

export const freeSockets = it => ITEMS[it.id].sockets - (it.gl || []).length;
export function socket(run, glandUid, hostUid) {
  const g = find(run, glandUid), host = find(run, hostUid);
  if (!g || !host || g === host || ITEMS[g.id].type !== 'gland' || freeSockets(host) < 1) return false;
  remove(run, glandUid);
  host.gl.push(g.id);
  return true;
}
export function eject(run, uid) {
  const it = find(run, uid);
  const id = it?.gl.pop();
  if (id) run.stash.push(make(run, id));
  return !!id;
}

/** Merge every touching recipe. Runs when the shop opens after a battle. */
export function fuse(run) {
  const made = [];
  for (let guard = 0; guard < 10; guard++) {
    const f = fusions(run.items)[0];
    if (!f) break;
    const glands = f.parts.flatMap(p => p.gl);
    const spot = f.parts[0];
    f.parts.forEach(p => remove(run, p.uid));
    const it = make(run, f.out, spot.x, spot.y, spot.r);
    while (glands.length && it.gl.length < ITEMS[it.id].sockets) it.gl.push(glands.shift());
    glands.forEach(id => run.stash.push(make(run, id)));
    let at = test(run.items, it).ok ? it : null;
    if (!at) for (const p of f.parts) {
      for (let r = 0; r < 4 && !at; r++) if (test(run.items, { ...it, x: p.x, y: p.y, r }).ok) at = { x: p.x, y: p.y, r };
    }
    at ||= findSpot(run.items, it);
    if (at) { Object.assign(it, { x: at.x, y: at.y, r: at.r }); run.items.push(it); } else run.stash.push(it);
    made.push({ id: it.id, uid: it.uid, from: f.parts.map(p => p.id) });
  }
  return made;
}

export function takeCore(run, id) {
  if (!run.pick?.includes(id)) return null;
  const it = make(run, id);
  run.stash.push(it);
  run.pick = null;
  return it;
}

export const buildOf = run => ({ cls: run.cls, hp: HEALTH[run.round - 1], round: run.round, items: run.items.map(i => ({ ...i, gl: [...i.gl] })) });

/** Apply a battle result. A draw counts as a win. Returns 'shop' | 'won' | 'lost' | 'done'. */
export function resolve(run, result) {
  const win = result !== 1;
  run.history.push({ round: run.round, win });
  if (win) run.wins++; else run.lives--;
  if (run.lives <= 0) run.phase = 'lost';
  else if (run.round >= ROUNDS) run.phase = 'done';
  else if (run.wins >= WINS && !run.survival) run.phase = 'won';
  else run.phase = 'next';
  return run.phase;
}

export function nextRound(run) {
  run.round++;
  run.fused = fuse(run);
  enterShop(run);
}
