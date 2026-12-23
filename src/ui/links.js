// How the screens show that one piece of gear changes another: a feed hose with a fork or a spoon on its end, the way an arc takes,
// outlines around the gear at both ends, and a list on the item card. What is linked comes from relations() in core/grid.js.
import { cellsOf, shape } from '../core/grid.js';
import { ITEMS } from '../data/items.js';
import { line } from '../core/text.js';
import { itemImg, svg } from './art.js';
import { current } from './arcs.js';
import { h, rich } from './dom.js';

const TOOL = { '*': 'star', '+': 'dia' }; // a fork for the usual slots, a spoon for the second kind

/** From the owner's nearest cell to the slot: both ends in pixels, the unit vector between them, and its angle. */
function reach(owner, x, y, C) {
  const from = cellsOf(owner).reduce((a, c) => (Math.hypot(c.x - x, c.y - y) < Math.hypot(a.x - x, a.y - y) ? c : a));
  const dx = x - from.x, dy = y - from.y, len = Math.hypot(dx, dy) || 1;
  return { px: (from.x + .5) * C, py: (from.y + .5) * C, qx: (x + .5) * C, qy: (y + .5) * C, ux: dx / len, uy: dy / len, len: len * C, turn: Math.atan2(dy, dx) * 180 / Math.PI + 45 }; // the picture points up and to the right
}
/** How far to turn a fork so that it points away from its owner. */
export const facing = (owner, x, y) => reach(owner, x, y, 1).turn;

/** One hose per marked slot in use. it: the gear in focus, whose hoses come forward and run in the direction of the benefit. isNew: hoses that were just made, `since` milliseconds ago. still: no motion.
 *  gear: the items whose arcs to draw as well. */
export function wires(rel, C, { it, isNew = () => false, since = 0, still, gear = [] } = {}) {
  const both = r => rel.some(o => TOOL[o.via] && o.owner === r.other && o.other === r.owner); // each feeds the other: two hoses, side by side
  const el = svg('svg', { class: `wires${still ? ' still' : ''}`, 'aria-hidden': 'true' }, ...gear.filter(o => shape(o.id, o.r).arcs.length || shape(o.id, o.r).zone.length).map(o => {
    const hot = it && (o.uid === it.uid || rel.some(r => r.via === 'arc' && r.owner.uid === o.uid && r.other.uid === it.uid));
    return current(o, C, hot ? 'hot' : it ? 'cold' : 'rest');
  }), ...rel.filter(r => TOOL[r.via]).map(r => {
    const hot = it && touches(r, it), w = reach(r.owner, r.x, r.y, C), aside = both(r) ? C * (hot ? .2 : .15) : 0, size = C * (hot ? .56 : .42);
    const a = C * (hot ? .06 : .28), b = w.len - C * (hot ? .4 : .5), at = d => [w.px + w.ux * d - w.uy * aside, w.py + w.uy * d + w.ux * aside], [ax, ay] = at(a), [bx, by] = at(b);
    const sag = w.len > C * 1.2 ? w.len * .1 : 0, d = `M${ax} ${ay}Q${(ax + bx) / 2 - w.uy * sag} ${(ay + by) / 2 + w.ux * sag} ${bx} ${by}`, [fx, fy] = at(b + size * .56);
    const kind = `wire ${TOOL[r.via]}${hot ? ' hot' : it ? ' cold' : ''}${isNew(r) ? ' new' : ''}${r.from === r.owner ? '' : ' back'}`;
    return svg('g', { class: kind, 'data-a': r.owner.uid, 'data-b': r.other.uid },
      svg('path', { class: 'shell', d, 'stroke-width': C * (hot ? .17 : .12) }), svg('path', { class: 'hose', d, 'stroke-width': C * (hot ? .1 : .065) }),
      hot ? svg('path', { class: 'flow', d, 'stroke-width': C * .05 }) : '', svg('circle', { class: 'plug', cx: ax, cy: ay, r: C * (hot ? .1 : .065) }),
      svg('g', { class: 'tool', style: `transform-origin:${bx}px ${by}px` }, svg('image', { href: `assets/mechs/pack/icon-${TOOL[r.via]}.webp`, x: fx - size / 2, y: fy - size / 2, width: size, height: size, transform: `rotate(${w.turn} ${fx} ${fy})` })));
  }));
  if (!still) el.querySelectorAll('.new').forEach(w => gulp(w, since));
  return el;
}

/** A lump runs through a hose, towards the gear that gains. `since`: how many milliseconds ago it started. Returns how long it takes. */
export const GULP = 620;
export function gulp(wire, since = 0) {
  const hose = wire.querySelector('.hose'), back = wire.classList.contains('back'), w = +hose.getAttribute('stroke-width');
  if (since >= GULP) return;
  for (const [cls, k] of [['shell', 3.1], ['hose', 2.3]]) { // the hose bulges, outline first
    const lump = svg('path', { class: cls, d: hose.getAttribute('d'), pathLength: 100, 'stroke-dasharray': '1 300', 'stroke-width': w * k });
    wire.querySelector('.tool').before(lump);
    const a = lump.animate([{ strokeDashoffset: back ? -104 : 4 }, { strokeDashoffset: back ? 4 : -104 }], { duration: GULP, easing: 'ease-in-out', fill: 'both' });
    a.currentTime = since; a.onfinish = () => lump.remove();
  }
}

export const nameOf = r => `${r.owner.uid} ${r.other.uid} ${r.via}`;
export const touches = (r, it) => r.owner.uid === it.uid || r.other.uid === it.uid;
/** Lights the hoses of gear that just acted. */
export function pulse(board, uid, ms) {
  for (const w of board.querySelectorAll(`.wire[data-a="${uid}"], .wire[data-b="${uid}"]`)) w.animate([{ filter: 'none' }, { filter: 'brightness(1.9) drop-shadow(0 0 4px #ffcb3d)', offset: .3 }, { filter: 'none' }], ms);
}

/** Marks what the gear in focus feeds, and what feeds it. el: uid -> element. Everything else on the racks steps back. */
export function outline(board, el, rel, it) {
  board.classList.remove('linking');
  for (const e of el.values()) e.classList.remove('focus', 'feeds', 'feeder');
  const mine = it ? rel.filter(r => touches(r, it)) : [];
  if (!mine.length) return;
  board.classList.add('linking');
  el.get(it.uid)?.classList.add('focus');
  for (const r of mine) if (r.from.uid === it.uid) el.get(r.to.uid)?.classList.add('feeds'); else el.get(r.from.uid)?.classList.add('feeder');
}

const SHOWN = 4;
const small = id => { const s = shape(id, 0); return itemImg(id, 0, Math.min(24, 34 / Math.max(s.w, s.h))); };
/** For the item card: what this gear feeds, and what feeds it with the effect behind that. */
export function ties(rel, it) {
  const group = (title, cls, list, side) => {
    const seen = new Map();
    for (const r of list) {
      const o = r[side], row = seen.get(o.id) || { o, uids: new Set(), why: [] };
      row.uids.add(o.uid);
      if (side === 'from' && r.owner === o && !row.why.length) row.why = r.fx.map(f => line(f, ITEMS[o.id]));
      seen.set(o.id, row);
    }
    const all = [...seen.values()];
    return all.length > 0 && h(`section.${cls}`, h('h4', title), ...all.slice(0, SHOWN).map(({ o, uids, why }) => h('div', h('i', small(o.id)), h('p', h('b', `${ITEMS[o.id].name}${uids.size > 1 ? ` ×${uids.size}` : ''}`), ...why.map(t => h('span', ...rich(t)))))),
      all.length > SHOWN && h('p.more', `and ${all.length - SHOWN} more`));
  };
  const out = [group('Feeds', 'feeds', rel.filter(r => r.from.uid === it.uid), 'to'), group('Fed by', 'feeder', rel.filter(r => r.to.uid === it.uid), 'from')].filter(Boolean);
  return out.length > 0 && h('div.ties', ...out);
}
