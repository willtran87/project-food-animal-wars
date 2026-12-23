// Run rules: economy, shop odds, buying, selling, fusing, rounds. Pure state in, state changed in place.
import { ITEMS, CLASSES, FLAVOURS, RECIPES, matches } from '../data/items.js';
import { test, findSpot, fusions, cellsOf, isBag, isMain, floating, contents, inside, worn, starLinks, edges, ROWS, COLS, shape } from './grid.js';
import { placeOf, surplus } from './arms.js';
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
export const LIVES = 5, WINS = 10, ROUNDS = 18, SLOTS = 5, CORE_ROUND = 8, TUNE_ROUNDS = [3, 10];
export const SALE = .1;
/** Chance that the shop opens with a piece of salvage, by round; the last repeats. Only patches turn up before SALVAGE_FROM. */
export const SALVAGE = [.3, .2, .2, .07], SALVAGE_FROM = 4;
/** Chance of salvage in a supply drop. */
const WRECKED = .2;
const RARITIES = 'crelg', VERSION = 2;

/** A frame core and the starting rack stay with the pilot. */
export const keeps = it => !!ITEMS[it.id].core || isMain(it);
const value = it => ITEMS[it.id].cost + (it.worth || 0) + (it.gl || []).reduce((n, g) => n + ITEMS[g].cost, 0);
/** Selling it fuses everything that can be, and brings nothing else. */
export const winds = id => ITEMS[id].fx.some(f => f.winds);
export const sellValue = it => winds(it.id) ? 0 : Math.ceil(ITEMS[it.id].cost / (ITEMS[it.id].resale ? 1 : 2)) + (it.worth || 0) + (it.gl || []).reduce((n, g) => n + Math.ceil(ITEMS[g].cost / 2), 0);
export const priceOf = offer => offer.sale ? Math.ceil(ITEMS[offer.id].cost / 2) : ITEMS[offer.id].cost;
export const rerollCost = run => run.menu ? 0 : run.rerolls < 4 ? 1 : 2;
export const isSalvage = id => !!ITEMS[id].shop && ITEMS[id].rarity === 'u';

/** Advance the run's saved random stream so a reloaded run continues identically. */
function draw(run) {
  const r = rng(run.rs);
  const v = r();
  run.rs = (run.rs * 1664525 + 1013904223) >>> 0;
  return v;
}
const oneOf = (run, list) => list[Math.floor(draw(run) * list.length)];

export function make(run, id, x = 0, y = 0, r = 0) {
  const it = { uid: ++run.uid, id, x, y, r, gl: [] };
  if (ITEMS[id].flavours) it.fl = season(run, id, []);
  return it;
}
/** The flavours of a new ring: those it is given, and others by chance until it has enough. */
function season(run, id, from) {
  const fl = [...new Set(from)], rest = Object.keys(FLAVOURS).filter(k => !fl.includes(k));
  while (fl.length < ITEMS[id].flavours) fl.push(rest.splice(Math.floor(draw(run) * rest.length), 1)[0]);
  return fl;
}

/** pack: which of the pilot's starting packs to take. star: a reward for ten wins in the run before. */
export function newRun(cls, seed = (Math.random() * 2 ** 32) >>> 0, pack = 0, star = false) {
  const run = {
    v: VERSION, cls, seed, rs: seed || 1, uid: 0, round: 1, wins: 0, lives: LIVES, scrap: 0, rerolls: 0,
    items: [], stash: [], shop: [], phase: 'shop', history: [], survival: false, menu: null, swap: null, news: [],
  };
  run.items = CLASSES[cls].packs[pack].map(p => make(run, ...p));
  if (run.items.some(i => ITEMS[i.id].fx.some(f => f.drop))) scramble(run);
  if (star) run.stash.push(make(run, 'servicestar'));
  enterShop(run);
  return run;
}

/** The mystery drop: one of the pilot's starting racks, other racks around it and gear, all by chance. */
function scramble(run) {
  const { packs } = CLASSES[run.cls], stock = new Set([run.cls]), main = packs[Math.floor(draw(run) * (packs.length - 1))][0];
  run.items = [make(run, ...main)];
  const racks = GOODS.filter(d => d.type === 'bag' && d.cost <= 7 && sold(d, stock)), rarity = 'cr', gear = GOODS.filter(d => gift(d) && rarity.includes(d.rarity) && sold(d, stock));
  for (let left = 8; left > 1 || run.items.reduce((n, i) => n + shape(i.id).cells.length, 0) < 10;) { // a small starting rack gets one more beside it
    const it = make(run, oneOf(run, racks.filter(d => d.cost <= left || d.cost < 4)).id), at = beside(run, it);
    left -= ITEMS[it.id].cost;
    if (at) run.items.push(Object.assign(it, at));
  }
  const held = d => d.weapon && !d.throw && findSpot(run.items.filter(isMain), { uid: 0, id: d.id, x: 0, y: 0, r: 0, gl: [] });
  for (let left = 9; left > 0;) { // the first piece is always a weapon, in the starting rack so the mech holds it
    const armed = run.items.some(i => ITEMS[i.id].weapon), it = make(run, oneOf(run, gear.filter(d => d.cost <= Math.max(left, 2) && (armed || held(d)))).id);
    const at = findSpot(armed ? run.items : run.items.filter(isMain), it);
    left -= ITEMS[it.id].cost;
    if (at) run.items.push(Object.assign(it, at)); else run.stash.push(it);
  }
}
/** The free place for a rack that touches the most other racks. */
function beside(run, it) {
  let best = null;
  for (const r of [0, 1]) for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) {
    if (!test(run.items, { ...it, x, y, r }).ok) continue;
    const n = run.items.reduce((n, o) => n + (isBag(o) ? edges({ ...it, x, y, r }, o) : 0), 0);
    if (!best || n > best.n) best = { n, at: { x, y, r } };
  }
  return best?.at;
}

// ---------------------------------------------------------------- what the shop offers
/** What the shop does this round, with everything the racked gear adds to it. */
export function perks(run) {
  const p = {
    sale: SALE, salvage: SALVAGE[Math.min(run.round, SALVAGE.length) - 1], limit: 1, lift: 0, swap: 0, swapUp: 0, racks: 0, rackSale: 0, dig: 0, forged: 0, refill: 0, donor: 0, dumplets: 0, eggs: 0, sooner: 0, cord: 0, crystals: 0,
    saleOf: {}, stock: new Set([run.cls]),
  };
  let own = true;
  for (const it of run.items) for (const f of ITEMS[it.id].fx) {
    for (const k in f.hatch) if (k !== 'saleOf') p[k] += f.hatch[k];
    for (const of in f.hatch?.saleOf) p.saleOf[of] = (p.saleOf[of] || 0) + f.hatch.saleOf[of];
    if (f.stock === 'none') own = false;
    else if (f.stock === 'all') Object.keys(CLASSES).forEach(c => p.stock.add(c));
    else if (f.stock) p.stock.add(f.stock);
  }
  if (!own) p.stock.delete(run.cls);
  return p;
}

const sold = (d, stock) => (!d.egg || stock.has('egg')) && (!d.cls || d.type === 'plate' || d.type === 'ticket' || stock.has(d.cls) || stock.has(d.also) || (d.type === 'critter' && stock.has('critters'))) && (d.type !== 'gland' || d.plain || stock.has('gland')) && (!['plate', 'ticket'].includes(d.type) || stock.has(d.type));
/** Chance that this is half price. */
const saleFor = (d, p) => Object.entries(p.saleOf).reduce((n, [of, v]) => n + (matches(d, of) ? v : 0), p.sale + (d.type === 'bag' ? p.rackSale : 0));
/** Can be handed out by other gear. Racks can't, and neither can what is opened when you pay for it. */
const gift = d => d.type !== 'bag' && !d.fx.some(f => f.buy && !f.buy.shelf);
const GOODS = Object.values(ITEMS).filter(d => d.shop && d.rarity !== 'u');
const FORGED = Object.values(ITEMS).filter(d => d.recipe && !d.shop && d.type !== 'gland');
/** What can come out of a fire or a melting pot. */
const MAKES = Object.values(ITEMS).filter(d => (d.shop || d.recipe) && d.rarity !== 'u' && d.type !== 'gland');
const FORTUNES = Object.values(ITEMS).filter(d => d.tags.includes('fortune'));
const oddsNow = (run, k) => ODDS[k][Math.min(run.round, 12) - 1];

function rollOffer(run, p, lifted, only) {
  let roll = draw(run) * 100, rarity = 'c';
  for (const k of RARITIES) { const n = oddsNow(run, k); if (roll < n) { rarity = k; break; } roll -= n; }
  if (lifted) rarity = RARITIES[Math.min(RARITIES.indexOf(rarity) + 1, 4)];
  const goods = p.forged ? GOODS.concat(FORGED) : GOODS;
  const may = d => sold(d, p.stock) && !barred(run, d);
  let list = goods.filter(d => d.rarity === rarity && may(d));
  if (only) list = goods.filter(d => d.type === only && oddsNow(run, d.rarity) && may(d));
  else if (p.racks && draw(run) < p.racks) list = GOODS.filter(d => d.type === 'bag' && oddsNow(run, d.rarity) && may(d));
  else if (p.dumplets && draw(run) < p.dumplets) list = [ITEMS.dumplet];
  else if (p.crystals && draw(run) < p.crystals) list = [ITEMS.citrine];
  else if (p.eggs && draw(run) < p.eggs) list = GOODS.filter(d => matches(d, 'egg') && may(d));
  return offer(run, oneOf(run, list), p);
}
/** Of some kinds of gear you can own only one: is this one too many? */
export const barred = (run, d) => !!d.solo && [...run.items, ...run.stash].some(i => ITEMS[i.id].solo === d.solo);
const offer = (run, d, p) => ({ id: d.id, sale: draw(run) < saleFor(d, p), held: false });

/** The salvage you have, or that waits for you. */
const salvaged = run => [...run.items, ...run.stash, ...run.shop.filter(o => o?.held)].filter(i => isSalvage(i.id)).map(i => i.id);
/** The salvage that can turn up now. */
const wrecks = (run, have) => Object.values(ITEMS).filter(o => isSalvage(o.id) && !have.includes(o.id) && o.patch !== run.cls && (o.patch || run.round >= SALVAGE_FROM));
/** Salvage is offered only when the shop opens, and you can own one piece at a time. */
function rollSalvage(run, p, open) {
  const have = salvaged(run);
  for (let chance = p.salvage; chance > 0 && have.length < p.limit && open.length; chance--) {
    if (draw(run) >= chance) continue;
    const d = oneOf(run, wrecks(run, have));
    if (!d) return;
    have.push(d.id);
    run.shop[open.splice(Math.floor(draw(run) * open.length), 1)[0]] = { id: d.id, sale: draw(run) < p.sale, held: false };
  }
}

/** The pilot in the hatch asks for one of your items, and gives one of the same value or 1 scrap more. */
function rollSwap(run, p) {
  run.swap = null;
  if (draw(run) >= p.swap) return;
  const it = oneOf(run, [...run.items, ...run.stash].filter(i => !isBag(i) && !keeps(i) && ITEMS[i.id].rarity !== 'u'));
  if (!it) return;
  const d = oneOf(run, GOODS.filter(d => gift(d) && d.id !== it.id && sold(d, p.stock) && !barred(run, d) && d.cost - ITEMS[it.id].cost >= 0 && d.cost - ITEMS[it.id].cost <= 1 + p.swapUp));
  if (d) run.swap = { uid: it.uid, id: d.id };
}

export function rollShop(run, entering = false) {
  const p = perks(run), open = [];
  run.shop = Array.from({ length: SLOTS }, (_, i) => run.shop[i]?.held ? run.shop[i] : (open.push(i), null));
  const lifted = new Set([...open].sort(() => draw(run) - .5).slice(0, p.lift));
  for (const i of open) run.shop[i] = rollOffer(run, p, lifted.has(i));
  if (entering) rollSalvage(run, p, open);
  rollSwap(run, p);
}

/** Rounds 3 and 10 open with tunings, round 8 with frame cores. Buy one or skip; then the usual offers come. */
function openMenu(run, kind) {
  const have = new Set([...run.items, ...run.stash].map(i => i.id)), offers = [];
  if (kind === 'core') offers.push(...CLASSES[run.cls].cores);
  else {
    const list = tunings(run).filter(d => !have.has(d.id));
    offers.push(...list.filter(d => d.always).map(d => d.id));
    const rest = list.filter(d => !d.always);
    while (offers.length < SLOTS && rest.length) offers.push(rest.splice(Math.floor(draw(run) * rest.length), 1)[0].id);
  }
  run.menu = kind;
  run.wait = Array.from({ length: SLOTS }, (_, i) => run.shop[i]?.held ? run.shop[i] : null);
  run.shop = offers.map(id => ({ id, sale: draw(run) < SALE, held: false }));
}
export const tunings = run => Object.values(ITEMS).filter(d => d.rounds?.includes(run.round) && (!d.cls || d.cls === run.cls || d.also === run.cls) && (!d.needs || find(run, null, d.needs)));
function closeMenu(run) {
  run.menu = null;
  run.shop = run.wait;
  delete run.wait;
  rollShop(run, true);
}

// ---------------------------------------------------------------- entering the shop
/** Random gear worth `total` in all. What is left over comes back as scrap. */
function parcel(run, total, list) {
  const out = [];
  while (total > 1) {
    const fit = list.filter(d => d.cost <= total), big = fit.filter(d => d.cost >= total * .4);
    if (!fit.length) break;
    const d = oneOf(run, big.length ? big : fit);
    total -= d.cost;
    out.push(make(run, d.id));
  }
  run.scrap += total;
  return out;
}
/** The same, straight to storage. */
function worth(run, total, list) {
  const out = parcel(run, total, list);
  run.stash.push(...out);
  return out;
}

/** Turn the gear on a pot's stars, and the pot itself if it melts too, into different gear. Gear with fusing turned off stays. */
function melt(run, pot, all) {
  if (pot.hold) return [];
  const gone = starLinks(run.items, pot).map(l => l.item).filter(i => i && !i.hold && !keeps(i) && ITEMS[i.id].type !== 'tuning');
  if (!gone.length && !all) return [];
  if (all) gone.push(pot);
  const p = perks(run), ids = new Set(gone.map(i => i.id)), total = gone.reduce((n, i) => n + value(i), all ? 1 : 0);
  gone.forEach(i => remove(run, i.uid));
  return worth(run, total, MAKES.filter(d => gift(d) && !d.solo && !ids.has(d.id) && sold(d, p.stock)));
}

/** Burn the gear that stands wholly on a rack into one item worth up to `up` scrap more. What the mech wears stays, and so does gear with fusing turned off. */
function burn(run, rack, up) {
  const fuel = contents(run.items, rack).filter(i => !i.hold && !keeps(i) && !placeOf(i.id) && ITEMS[i.id].type !== 'tuning'), total = fuel.reduce((n, i) => n + value(i), 0);
  const p = perks(run), list = MAKES.filter(d => gift(d) && !barred(run, d) && sold(d, p.stock) && d.cost > total && d.cost <= total + up);
  if (!fuel.length || !list.length) return [];
  fuel.forEach(i => remove(run, i.uid));
  const it = make(run, oneOf(run, list).id);
  run.stash.push(it);
  return [it];
}

/** A gland of the smallest size. */
const bud = run => make(run, oneOf(run, Object.values(ITEMS).filter(d => d.tier === 1)).id);

/** Pay out the round's scrap, then let the racked gear do its work. run.news tells the interface what happened. */
export function enterShop(run) {
  if (run.menu) { run.shop = run.wait; run.menu = null; delete run.wait; } // you fought without choosing: that counts as a skip
  run.phase = 'shop';
  run.rerolls = 0;
  run.swap = null;
  run.news = [];
  const pay = GOLD[run.round - 1], jobs = run.items.flatMap(it => ITEMS[it.id].fx.filter(f => f.shop).map(f => ({ it, ...f.shop })));
  if (!jobs.some(j => j.pack)) run.scrap += pay;
  for (const { it, scrap, gland, find: upTo, melt: pot, pack, prize, fee, age, smash, make: id, price, chance, burn: up, sprout, gift: gifts } of jobs) {
    if (!run.items.includes(it)) continue; // melted by a pot, or broken
    let got = [];
    const goods = GOODS.filter(d => gift(d) && sold(d, perks(run).stock) && !barred(run, d));
    if (scrap) run.scrap += scrap;
    const buds = gland || (prize && inside(run.items, it).filter(i => 'gu'.includes(ITEMS[i.id].rarity)).length >= prize ? 1 : 0);
    if (buds) run.stash.push(...got = Array.from({ length: buds }, () => bud(run)));
    if (upTo) run.stash.push(...got = [make(run, oneOf(run, goods.filter(d => d.cost <= upTo + perks(run).dig && d.cost > perks(run).dig)).id)]);
    if (fee) run.scrap = Math.max(0, run.scrap - fee);
    if (age) it.worth = (it.worth || 0) + age;
    if (smash) for (const jar of run.items.filter(i => i.id === 'tipjar' && !i.hold)) if (draw(run) < smash) { remove(run, jar.uid); got.push(...worth(run, 8, goods)); }
    if (id && run.round > 1 && run.scrap >= price && (!chance || draw(run) < chance)) { run.scrap -= price; run.stash.push(...got = [make(run, id === 'common' ? oneOf(run, goods.filter(d => d.rarity === 'c')).id : id)]); }
    if (gifts && run.round > 1) run.stash.push(...got = [make(run, oneOf(run, gifts))]);
    if (up && run.round > 1) got = burn(run, it, up);
    if (sprout && run.items.filter(i => matches(ITEMS[i.id], sprout.of)).length >= sprout.n) run.stash.push(...got = [make(run, sprout.id)]);
    if (pack) got = worth(run, Math.round(pay * pack), goods);
    if (pot) got = melt(run, it, pot === 'all');
    if (scrap || got.length) run.news.push({ id: it.id, scrap, got: got.map(i => i.id) });
  }
  for (const it of run.items) { // eggs
    const egg = ITEMS[it.id].fx.find(f => f.hatches)?.hatches;
    if (!egg || (it.age = (it.age || 0) + 1) < egg.after - perks(run).sooner) continue;
    run.news.push({ id: it.id, got: [egg.into] });
    it.id = egg.into;
    delete it.age;
  }
  settle(run);
  const kind = TUNE_ROUNDS.includes(run.round) ? 'tuning' : run.round === CORE_ROUND && ![...run.items, ...run.stash].some(i => ITEMS[i.id].core) ? 'core' : null;
  kind ? openMenu(run, kind) : rollShop(run, true);
}

/** Restock the shop. On tunings or cores this skips them, for free. */
export function reroll(run) {
  if (run.menu) { closeMenu(run); return true; }
  const c = rerollCost(run);
  if (run.scrap < c) return false;
  run.scrap -= c; run.rerolls++;
  rollShop(run);
  return true;
}

/** Gear out of a supply drop, now and then with a piece of salvage in it. */
function unpack(run, total, p) {
  const have = salvaged(run), wreck = have.length < p.limit && draw(run) < WRECKED && oneOf(run, wrecks(run, have).filter(d => d.cost <= total));
  return [...(wreck ? [make(run, wreck.id)] : []), ...parcel(run, total - (wreck ? wreck.cost : 0), GOODS.filter(d => gift(d) && !d.solo && sold(d, p.stock)))];
}

/** Buy slot i. The new item goes to the stash; the caller may then place it. Some gear opens, splits or brings something: see run.news. */
export function buy(run, i) {
  const o = run.shop[i];
  if (!o || run.scrap < priceOf(o) || barred(run, ITEMS[o.id])) return null;
  const d = ITEMS[o.id], p = perks(run), { open, split, from, to, into, get, gland, crate, shelf } = d.fx.find(f => f.buy)?.buy || {};
  run.scrap -= priceOf(o);
  run.shop[i] = null;
  let got = [o.id];
  if (o.id === 'envelope') got = [oneOf(run, tunings(run).filter(d => !d.always && !find(run, null, d.id))).id];
  if (open) got = [oneOf(run, FORTUNES).id];
  if (split) got = [0, 1].map(() => oneOf(run, GOODS.filter(g => split.some(t => g.tags.includes(t)) && g.cost >= from && g.cost <= to && sold(g, p.stock))).id);
  if (into) got = into;
  const its = crate ? unpack(run, crate, p) : got.map(id => make(run, id)), extra = [...[get || []].flat().map(id => make(run, id)), ...(gland ? [bud(run)] : [])];
  run.stash.push(...its, ...extra);
  const news = [...(its[0].id === o.id ? [] : its), ...extra];
  if (news.length) run.news.push({ id: o.id, got: news.map(n => n.id) });
  if (run.menu) closeMenu(run);
  else if (shelf) run.shop[i] = offer(run, ITEMS[shelf], p);
  else if (d.rail) run.shop[i] = offer(run, oneOf(run, GOODS.filter(t => t.type === 'ticket' && oddsNow(run, t.rarity))), p);
  else if (d.id === 'cord' && p.cord && draw(run) < p.cord) run.shop[i] = offer(run, d, p);
  else if (d.type === 'food' && p.refill) run.shop[i] = rollOffer(run, p, false, 'food');
  else if (d.type === 'gadget' && p.donor && draw(run) < p.donor) run.shop[i] = offer(run, oneOf(run, FORTUNES), p);
  return its[0];
}

export function sell(run, uid) {
  const it = find(run, uid);
  if (!it || keeps(it)) return 0;
  const n = sellValue(it);
  remove(run, uid);
  run.scrap += n;
  if (winds(it.id)) run.fused = fuse(run);
  settle(run);
  return n;
}

/** Accept the swap offer. The new item takes the old one's place if it fits there. Returns it. */
export function swap(run) {
  const { swap: s } = run, old = s && find(run, s.uid);
  if (!old) return null;
  const racked = run.items.includes(old), it = make(run, s.id, old.x, old.y);
  remove(run, old.uid);
  run.stash.push(...old.gl.map(g => make(run, g)));
  const r = racked ? [0, 1, 2, 3].find(r => test(run.items, { ...it, r }).ok) : undefined;
  if (r === undefined) run.stash.push(it); else { it.r = r; run.items.push(it); }
  if (winds(old.id)) run.fused = fuse(run);
  return it;
}

export const find = (run, uid, id) => [...run.items, ...run.stash].find(i => i.uid === uid || i.id === id);
export function remove(run, uid) {
  run.items = run.items.filter(i => i.uid !== uid);
  run.stash = run.stash.filter(i => i.uid !== uid);
  if (run.swap?.uid === uid) run.swap = null;
}

// ---------------------------------------------------------------- racks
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
 * Nothing happens if a weapon or shield would touch the starting rack when the mech has no place left for it. Returns {ok, bumped}.
 */
export function place(run, uid, x, y, r) {
  const it = find(run, uid);
  const next = { ...it, x, y, r };
  const rest = run.items.filter(i => i.uid !== uid);
  if (isBag(it)) {
    if (test(rest, next).hits.length || test(rest, next).unsupported) return { ok: false, bumped: [] };
    const placed = run.items.includes(it), same = placed && it.r === r;
    const riders = same ? contents(run.items, it) : [];
    lift(run, uid);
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
  if (t.unsupported || t.full) return { ok: false, bumped: [] };
  lift(run, uid);
  Object.assign(it, { x, y, r });
  run.items = run.items.filter(i => !t.hits.includes(i));
  run.stash.push(...t.hits);
  run.items.push(it);
  return { ok: true, bumped: t.hits };
}
/** Take an item from where it is, to put it somewhere else. */
function lift(run, uid) {
  run.items = run.items.filter(i => i.uid !== uid);
  run.stash = run.stash.filter(i => i.uid !== uid);
}

export function stow(run, uid) {
  const it = find(run, uid);
  lift(run, uid);
  run.stash.push(it);
  settle(run);
}
/** Everything but the racks goes to storage. */
export function stowAll(run) {
  run.stash.push(...run.items.filter(i => !isBag(i)));
  run.items = run.items.filter(isBag);
}

/** Where everything lies, to come back to. Only good while you own the same gear with the same glands. */
export const layout = run => ({ of: owned(run), at: run.items.map(({ uid, x, y, r }) => ({ uid, x, y, r })) });
const owned = run => [...run.items, ...run.stash].map(i => i.uid + i.gl.join()).sort().join(' ');
export function restore(run, was) {
  if (was.of !== owned(run)) return false;
  const all = [...run.items, ...run.stash];
  run.items = was.at.map(p => Object.assign(all.find(i => i.uid === p.uid), p));
  run.stash = all.filter(i => !run.items.includes(i));
  return true;
}

/** Bring a run saved by an earlier version up to date: some gear has a new shape since. Returns the gear that had to come off the starting rack. */
export function unload(run) {
  if ((run.v || 1) < 2) {
    run.items.filter(i => i.id === 'tipjar').forEach(i => stow(run, i.uid)); // it has grown since
    Object.assign(run, { v: VERSION, menu: null, swap: null, news: [] });
    if (run.pick) openMenu(run, 'core');
    delete run.pick;
  }
  const used = new Set(), over = run.items.filter(it => {
    if (isBag(it)) return false;
    const at = cellsOf(it).map(c => `${c.x},${c.y}`), hit = at.some(c => used.has(c));
    if (!hit) at.forEach(c => used.add(c));
    return hit;
  });
  over.forEach(it => stow(run, it.uid));
  settle(run);
  for (const it of over) { const s = findSpot(run.items, it); if (s) place(run, it.uid, s.x, s.y, s.r); }
  const off = surplus(worn(run.items));
  off.forEach(it => stow(run, it.uid));
  for (const it of off) { const s = findSpot(run.items, it); if (s) place(run, it.uid, s.x, s.y, s.r); }
  return off;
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

/** Every recipe that one more item would complete, with the gear you own that goes into it, wherever it lies: [{out, with: [items]}]. Gear on the racks comes first; gear that must not fuse stays out. */
export function merges(run, id) {
  const own = [...run.items, ...run.stash].filter(i => !i.hold);
  return RECIPES.filter(r => r.all.includes(id)).flatMap(r => {
    const need = [...r.all], found = [];
    need.splice(need.indexOf(id), 1);
    for (const k of need) { const it = own.find(i => i.id === k && !found.includes(i)); if (it) found.push(it); }
    return found.length === need.length ? [{ out: r.out, with: found }] : [];
  });
}
/** Gear waits until you sell a Clock Gear before it fuses. */
export const manual = run => run.items.some(i => ITEMS[i.id].fx.some(f => f.manual));
/** Merge every touching recipe. Runs when the shop opens after a battle, unless the pilot wants to choose the moment. */
export function fuse(run) {
  const made = [];
  for (let guard = 0; guard < 10; guard++) {
    const f = fusions(run.items)[0];
    if (!f) break;
    const glands = f.parts.flatMap(p => p.gl);
    const spot = f.parts[0];
    f.parts.forEach(p => remove(run, p.uid));
    const it = make(run, f.out, spot.x, spot.y, spot.r), taste = f.parts.flatMap(p => p.fl || []);
    if (it.fl && taste.length) it.fl = season(run, it.id, taste);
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

// ---------------------------------------------------------------- rounds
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

/** One spare core comes back, after round 7 and when you go on past ten wins. */
const mend = run => { if (run.lives < LIVES) run.lives++; };
export function survive(run) { run.survival = true; mend(run); }

export function nextRound(run) {
  run.round++;
  if (run.round === CORE_ROUND) mend(run);
  run.fused = manual(run) ? [] : fuse(run);
  enterShop(run);
}
