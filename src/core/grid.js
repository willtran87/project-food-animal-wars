// Footprints, rotation, placement rules and star links. Pure functions, no DOM.
import { ITEMS, RECIPES, matches } from '../data/items.js';
import { LIMIT, carried, placeOf } from './arms.js';

export const COLS = 9, ROWS = 7;

const shapeCache = new Map();
/** Cells and star slots of an item at rotation r (clockwise quarter turns), relative to the cells' top-left. */
export function shape(id, r = 0) {
  const key = id + r;
  if (shapeCache.has(key)) return shapeCache.get(key);
  let pts = [];
  ITEMS[id].map.forEach((row, y) => [...row].forEach((c, x) => c !== '.' && pts.push({ x, y, c })));
  for (let i = 0; i < r; i++) pts = pts.map(p => ({ x: -p.y, y: p.x, c: p.c }));
  const cells = pts.filter(p => p.c === '#');
  const mx = Math.min(...cells.map(p => p.x)), my = Math.min(...cells.map(p => p.y));
  pts.forEach(p => { p.x -= mx; p.y -= my; });
  const out = {
    cells, stars: pts.filter(p => p.c !== '#'),
    w: Math.max(...cells.map(p => p.x)) + 1, h: Math.max(...cells.map(p => p.y)) + 1,
  };
  shapeCache.set(key, out);
  return out;
}

const k = (x, y) => y * 64 + x;
export const cellsOf = it => shape(it.id, it.r).cells.map(c => ({ x: it.x + c.x, y: it.y + c.y }));
export const isBag = it => ITEMS[it.id].type === 'bag';

/** Map of cell -> item for bags or for gear. */
export function occupancy(items, bags) {
  const m = new Map();
  for (const it of items) if (isBag(it) === bags) for (const c of cellsOf(it)) m.set(k(c.x, c.y), it);
  return m;
}

export function inBounds(it) {
  return cellsOf(it).every(c => c.x >= 0 && c.y >= 0 && c.x < COLS && c.y < ROWS);
}

/** The rack a run starts with. Every pilot has their own, and only one. */
export const isStart = def => def.type === 'bag' && !!def.cls && !def.shop;
export const isMain = it => isStart(ITEMS[it.id]);
/** Weapons and shields that touch the starting rack: the mech wears these, and shows them in battle. */
export function worn(items) {
  const rack = items.find(isMain);
  return rack ? inside(items, rack).filter(it => placeOf(it.id)) : [];
}

/**
 * Can `it` sit at its x/y/r? Returns {ok, hits:[overlapped items], unsupported, full}.
 * full: it would touch the starting rack, but the mech has no hand or no place on its back left for it, even without the overlapped items.
 */
export function test(items, it) {
  const others = items.filter(o => o.uid !== it.uid);
  if (!inBounds(it)) return { ok: false, hits: [], unsupported: true, full: false };
  const occ = occupancy(others, isBag(it));
  const hits = [...new Set(cellsOf(it).map(c => occ.get(k(c.x, c.y))).filter(Boolean))];
  let unsupported = false;
  if (!isBag(it)) {
    const bags = occupancy(others, true);
    unsupported = cellsOf(it).some(c => !bags.has(k(c.x, c.y)));
  }
  const on = placeOf(it.id) ? worn([...others.filter(o => !hits.includes(o)), it]) : [], full = on.includes(it) && carried(on, placeOf(it.id)).length > LIMIT;
  return { ok: !hits.length && !unsupported && !full, hits, unsupported, full };
}

/** Gear no longer standing on bags after a rack moved. */
export function floating(items) {
  const bags = occupancy(items, true);
  return items.filter(it => !isBag(it) && cellsOf(it).some(c => !bags.has(k(c.x, c.y))));
}

/** Gear sitting entirely inside one bag. */
export function contents(items, bag) {
  const set = new Set(cellsOf(bag).map(c => k(c.x, c.y)));
  return items.filter(it => !isBag(it) && cellsOf(it).every(c => set.has(k(c.x, c.y))));
}
/** Gear with at least one cell on this bag (the rule for "items inside"). */
export function inside(items, bag) {
  const set = new Set(cellsOf(bag).map(c => k(c.x, c.y)));
  return items.filter(it => !isBag(it) && cellsOf(it).some(c => set.has(k(c.x, c.y))));
}

/** Some gear looks for neighbours with a gland in them. */
const GRAFTS = new Set(Object.values(ITEMS).filter(d => d.fx.some(f => f.of === 'grafted')).map(d => d.id));
/** What gear counts as when a neighbour changes its tags: Map of uid -> definition. Empty in most packs. */
export function identities(items) {
  const out = new Map();
  if (items.some(i => GRAFTS.has(i.id))) for (const it of items) if (it.gl?.length) out.set(it.uid, { ...ITEMS[it.id], tags: [...ITEMS[it.id].tags, 'grafted'] });
  for (const it of items) for (const f of ITEMS[it.id].fx) if (f.retag || f.also) for (const { item } of starLinks(items, it, out)) if (item && matches(ITEMS[item.id], f.of)) {
    const d = out.get(item.uid) || ITEMS[item.id];
    out.set(item.uid, { ...d, tags: f.also ? [...d.tags, f.also] : [...d.tags.filter(t => t !== f.of), f.retag] });
  }
  return out;
}

/** Which item sits on each star or diamond slot. An item fills at most one star and one diamond of another item. free: a rack slot with nothing in it. lit: this star does something. */
export function starLinks(items, it, as = identities(items)) {
  const occ = occupancy(items, false), racks = occupancy(items, true), room = wantsRoom(it);
  const taken = { '*': new Set(), '+': new Set() };
  return shape(it.id, it.r).stars.map(s => {
    const x = it.x + s.x, y = it.y + s.y, hit = occ.get(k(x, y)), seen = taken[s.c];
    const fresh = hit && hit.uid !== it.uid && !seen.has(hit.uid) && starWants(it, as.get(hit.uid) || ITEMS[hit.id], s.c);
    if (fresh) seen.add(hit.uid);
    const free = !hit && racks.has(k(x, y));
    return { x, y, c: s.c, item: fresh ? hit : null, free, lit: fresh || (free && room) };
  });
}

const amounts = f => (f.do || []).flat().filter(v => v?.per);
/** Is it better off with empty rack slots under its stars? */
const wantsRoom = it => ITEMS[it.id].fx.some(f => amounts(f).some(v => v.per === 'free'));
/** Does this item's star do anything for a neighbour of that kind? */
export function starWants(it, def, c = '*') {
  return ITEMS[it.id].fx.some(f => {
    if (c === '+' && f.do?.some(([act]) => act === 'rushEnd')) return def.type !== 'bag';
    if ([f.at, f.aura, f.per].includes('+') !== (c === '+')) return false;
    if (f.shop?.melt) return def.type !== 'bag';
    if (f.lend) return !!f.star && def.id === f.lend;
    if (f.do?.some(([act, x]) => STAR_ACTS[act] && matches(def, STAR_ACTS[act](x)))) return true;
    if (amounts(f).some(v => (v.per === 'stars' || (v.per === 'free' && v.of)) && matches(def, v.of))) return true;
    if (!(f.retag || f.also || f.aura === c || f.per === c || (f.on?.startsWith('star') && f.on !== 'start'))) return false;
    return matches(def, f.of) && !(f.other && def.id === it.id);
  });
}
/** Actions that reach for the neighbours, and which ones they want. */
const STAR_ACTS = { poke: x => x, pokeAll: x => x, stir: x => x, hone: () => 'weapon', aceStars: () => 'weapon', hurryStars: () => 'any', rushStars: () => 'any', restart: () => 'opener', serve: () => 'plate' };

/** How many cell edges two items share. */
export function edges(a, b) {
  const set = new Set(cellsOf(a).map(c => k(c.x, c.y)));
  return cellsOf(b).reduce((n, c) => n + set.has(k(c.x + 1, c.y)) + set.has(k(c.x - 1, c.y)) + set.has(k(c.x, c.y + 1)) + set.has(k(c.x, c.y - 1)), 0);
}
export const adjacent = (a, b) => edges(a, b) > 0;

/** Gear touches a rack by standing on it. */
const touching = (a, b) => isBag(a) === isBag(b) ? adjacent(a, b) : inside([a, b], isBag(a) ? a : b).length > 0;
const RACK_PARTS = new Set(RECIPES.flatMap(r => r.all).filter(id => ITEMS[id].type === 'bag'));

/** All fusions that would happen with the current layout: [{out, parts:[items], kept:[items]}]. Kept items only have to touch. */
export function fusions(items) {
  const used = new Set(), out = [];
  const gear = items.filter(it => !it.hold && (!isBag(it) || RACK_PARTS.has(it.id)));
  for (const rec of RECIPES) {
    for (const first of gear) {
      if (first.id !== rec.parts[0] || used.has(first.uid)) continue;
      const set = [first];
      for (const need of rec.all.slice(1)) {
        const hit = gear.find(o => o.id === need && !used.has(o.uid) && !set.includes(o) && set.some(p => touching(p, o)));
        if (hit) set.push(hit);
      }
      if (set.length === rec.all.length) {
        set.forEach(p => used.add(p.uid));
        out.push({ out: rec.out, parts: set.slice(0, rec.parts.length), kept: set.slice(rec.parts.length) });
      }
    }
  }
  return out;
}

/** First free spot for an item, trying every rotation. Weapons and shields go on the mech if they can. */
export function findSpot(items, it, rotations = [it.r ?? 0, 0, 1, 2, 3]) {
  const rack = placeOf(it.id) && items.find(isMain);
  for (const near of rack ? [true, false] : [false]) for (const r of new Set(rotations)) for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) {
    const t = { ...it, x, y, r };
    if ((!near || inside([t], rack).length) && test(items, t).ok) return { x, y, r };
  }
  return null;
}
