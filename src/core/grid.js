// Footprints, rotation, placement rules and star links. Pure functions, no DOM.
import { ITEMS, RECIPES, matches } from '../data/items.js';
import { LIMIT, carried, placeOf } from './arms.js';

export const COLS = 9, ROWS = 7;

const shapeCache = new Map();
const COMPASS = { n: [0, -1], ne: [1, -1], e: [1, 0], se: [1, 1], s: [0, 1], sw: [-1, 1], w: [-1, 0], nw: [-1, -1] };
/** The cells an arc walks, in order. '1,2:n ne' starts from the item's cell at column 1, row 2 of its map. */
function trace(path) {
  let [x, y] = path.split(':')[0].split(',').map(Number);
  return path.split(':')[1].split(' ').map(d => ({ x: x += COMPASS[d][0], y: y += COMPASS[d][1] }));
}
/** Cells and star slots of an item at rotation r (clockwise quarter turns), relative to the cells' top-left. arcs: the way each of its arcs goes. zone: cells it can put under current. */
export function shape(id, r = 0) {
  const key = id + r;
  if (shapeCache.has(key)) return shapeCache.get(key);
  let pts = [], arcs = (ITEMS[id].arcs || []).map(trace);
  ITEMS[id].map.forEach((row, y) => [...row].forEach((c, x) => c !== '.' && pts.push({ x, y, c })));
  const turn = p => ({ x: -p.y, y: p.x, c: p.c });
  for (let i = 0; i < r; i++) { pts = pts.map(turn); arcs = arcs.map(a => a.map(turn)); }
  const cells = pts.filter(p => p.c === '#');
  const mx = Math.min(...cells.map(p => p.x)), my = Math.min(...cells.map(p => p.y));
  for (const p of [...pts, ...arcs.flat()]) { p.x -= mx; p.y -= my; }
  const out = {
    cells, stars: pts.filter(p => '*+'.includes(p.c)), arcs, zone: pts.filter(p => p.c === '~'),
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

/** The gear on the way of an item's arcs and in its zone, each with the first cell where it is met: [{item, x, y}]. */
export function onPath(items, it, occ = occupancy(items, false)) {
  const s = shape(it.id, it.r), out = [];
  for (const c of [...s.arcs.flat(), ...s.zone]) {
    const x = it.x + c.x, y = it.y + c.y, item = x >= 0 && x < COLS && occ.get(k(x, y));
    if (item && item.uid !== it.uid && !out.some(o => o.item === item)) out.push({ item, x, y });
  }
  return out;
}

/** The order in which the tickets are served: the rail points to the first with its star, and each ticket to the next. */
export function chain(items, as = identities(items)) {
  const out = [];
  for (let at = items.find(i => ITEMS[i.id].rail); at;) {
    const next = starLinks(items, at, as).find(l => l.item && !out.includes(l.item))?.item;
    if (next) out.push(next);
    at = next;
  }
  return out;
}

const amounts = f => (f.do || []).flat().filter(v => v?.per);
/** Is it better off with empty rack slots under its stars? */
const wantsRoom = it => ITEMS[it.id].fx.some(f => amounts(f).some(v => v.per === 'free'));
/** Does this item's star do anything for a neighbour of that kind? */
export function starWants(it, def, c = '*') {
  if (ITEMS[it.id].link && c === '*') return def.type === 'ticket';
  return ITEMS[it.id].fx.some(f => reaches(it, f, def, c));
}
/** Does this one effect look at that kind of neighbour on a marked slot? */
function reaches(it, f, def, c) {
  if (c === '+' && f.do?.some(([act]) => DIA_ACTS.includes(act))) return def.type !== 'bag';
  if ([f.at, f.aura, f.per].includes('+') !== (c === '+')) return false;
  if (f.shop?.melt) return def.type !== 'bag';
  if (f.lend) return !!f.star && def.id === f.lend;
  if (acts(f, def, STAR_ACTS)) return true;
  if (amounts(f).some(v => (v.per === 'stars' || v.per === 'hexed' || (v.per === 'free' && v.of)) && matches(def, v.of))) return true;
  if (f.plus && matches(def, f.plus.of)) return true;
  if (!(f.retag || f.also || f.aura === c || f.per === c || (f.on?.startsWith('star') && f.on !== 'start'))) return false;
  return matches(def, f.of) && !(f.other && def.id === it.id);
}
const acts = (f, def, table) => !!f.do?.some(([act, x]) => table[act] && matches(def, table[act](x)));
/** Actions that reach for the neighbours, and which ones they want. */
const STAR_ACTS = { poke: x => x, pokeAll: x => x, stir: x => x, hone: () => 'weapon', aceStars: () => 'weapon', hurryStars: () => 'any', rushStars: () => 'any', restart: () => 'opener', serve: () => 'plate', push: () => 'any', pushPart: () => 'any', unleash: () => 'any' };
const DIA_ACTS = ['rushEnd', 'stirEnd'];
/** The same for a rack and what stands on it. */
const RACK_ACTS = { rushIn: () => 'any', stirIn: x => x };

/** Every case of one piece of gear changing another. The good of it goes from `from` to `to`; `owner` is the one whose effect it is.
 *  via: '*' or '+' for a marked slot (x, y), 'arc' for gear in the way of its arcs, 'in' for gear on a rack, 'all' for an effect that reaches everywhere. fx: the effects behind it. */
export function relations(items) {
  const as = identities(items), kind = i => as.get(i.uid) || ITEMS[i.id], gear = items.filter(i => !isBag(i)), out = [];
  const add = (owner, other, via, fx, gives, spot) => out.push({ owner, other, from: gives ? owner : other, to: gives ? other : owner, via, fx, ...spot });
  for (const it of items) {
    const { fx, link } = ITEMS[it.id], others = gear.filter(o => o !== it);
    if (isBag(it)) for (const o of inside(items, it)) {
      const gives = fx.filter(f => (f.aura === 'in' && matches(kind(o), f.of)) || acts(f, kind(o), RACK_ACTS)), takes = fx.filter(f => f.on === 'inAct' && matches(kind(o), f.of));
      if (gives.length || takes.length) add(it, o, 'in', gives.length ? gives : takes, gives.length > 0);
    } else for (const l of starLinks(items, it, as)) if (l.item) {
      const def = kind(l.item), on = fx.filter(f => reaches(it, f, def, l.c)), gives = f => f.retag || f.also || f.lend || f.shop || (f.aura === l.c && matches(def, f.of)) || acts(f, def, STAR_ACTS) || f.do?.some(([act]) => DIA_ACTS.includes(act));
      add(it, l.item, l.c, on, (link && l.c === '*') || on.some(gives), { x: l.x, y: l.y });
    }
    const sends = fx.filter(f => f.do?.some(([act]) => act === 'arc' || act === 'flash'));
    if (sends.length) for (const { item, x, y } of onPath(items, it)) add(it, item, 'arc', sends, true, { x, y });
    const wide = fx.filter(f => f.aura === 'all' || f.aura === 'worn' || (f.lend && !f.star)), held = wide.some(f => f.aura === 'worn') && worn(items);
    if (wide.length) for (const o of others) {
      const on = wide.filter(f => f.lend ? kind(o).id === f.lend : matches(kind(o), f.of) && (f.aura === 'all' || held.includes(o)));
      if (on.length) add(it, o, 'all', on, true);
    }
  }
  return out;
}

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
