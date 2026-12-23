// Arcs: the ways they take over the racks, and the sparks that run along them in battle.
import { COLS, ROWS, cellsOf, shape } from '../core/grid.js';
import { svg } from './art.js';

/** The ways of an item's arcs across the board, each from the item's own cell to the last one that is still on the board. free: there is no board. */
function ways(it, free) {
  const own = cellsOf(it), on = c => free || (c.x >= 0 && c.y >= 0 && c.x < COLS && c.y < ROWS);
  return shape(it.id, it.r).arcs.map(way => {
    const all = way.map(c => ({ x: it.x + c.x, y: it.y + c.y })), from = own.find(c => Math.max(Math.abs(c.x - all[0].x), Math.abs(c.y - all[0].y)) === 1);
    const off = all.findIndex(c => !on(c));
    return [from, ...off < 0 ? all : all.slice(0, off)];
  });
}
/** A bolt through the middle of some cells. It zigzags, but always the same way. */
function bolt(cells, C, wild = .13) {
  let d = '', n = 0;
  cells.forEach((c, i) => {
    const x = (c.x + .5) * C, y = (c.y + .5) * C, p = cells[i - 1];
    if (p) for (const k of [.22, .4, .6, .78]) { const o = (n++ % 2 ? 1 : -1) * C * wild * (.55 + .45 * Math.sin(n * 12.9 + c.x * 7.1 + c.y * 3.7)); d += `L${((p.x + .5) * C + (c.x - p.x) * C * k - (c.y - p.y) * o).toFixed(1)} ${((p.y + .5) * C + (c.y - p.y) * C * k + (c.x - p.x) * o).toFixed(1)}`; }
    d += `${i ? 'L' : 'M'}${x} ${y}`;
  });
  return d;
}
/** What one item puts under current: the ways of its arcs, with a light on each cell that grows as the arc does, and the cells of its zone. */
export function current(it, C, kind, free) {
  const s = shape(it.id, it.r), hot = kind === 'hot';
  return svg('g', { class: `current ${kind}` },
    ...s.zone.map(c => svg('rect', { class: 'zone', x: (it.x + c.x) * C + C * .06, y: (it.y + c.y) * C + C * .06, width: C * .88, height: C * .88, rx: C * .14 })),
    ...ways(it, free).filter(w => w.length > 1).flatMap(w => [
      svg('path', { class: 'shade', d: bolt(w, C), 'stroke-width': C * (hot ? .13 : .085) }), svg('path', { class: 'bolt', d: bolt(w, C), 'stroke-width': C * (hot ? .06 : .035) }),
      ...w.slice(1).map((c, i) => svg('circle', { class: 'node', cx: (c.x + .5) * C, cy: (c.y + .5) * C, r: C * (hot ? .06 + .017 * i : .05), style: `--i:${i}` }))]));
}

/** The same for an item card, where the item stands by itself: x and y are where its first cell is. */
export const drawn = (id, r, x, y, w, h, C) => svg('svg', { class: 'wires still', width: w * C, height: h * C, 'aria-hidden': 'true' }, current({ id, r, x, y }, C, 'hot', true));

/** The head of an arc: rays that never hold still. */
export function spark() {
  const rays = Array.from({ length: 6 }, (_, i) => { const a = i * 1.047, at = (r, b) => `${(r * Math.cos(a + b)).toFixed(1)} ${(r * Math.sin(a + b)).toFixed(1)}`, k = 1 + .35 * Math.sin(i * 5); return `M0 0L${at(6, .5)}L${at(10 * k, -.25)}L${at(17 * k, .12)}`; }).join('');
  return svg('svg', { class: 'spark', viewBox: '-24 -24 48 48', 'aria-hidden': 'true' }, svg('g', {}, svg('path', { class: 'shade', d: rays }), svg('path', { class: 'bolt', d: rays }), svg('circle', { r: 5 })));
}
/** A bolt from the middle of one item to the middle of another. */
export function strike(a, b, C) {
  const mid = it => { const s = shape(it.id, it.r); return { x: it.x + s.w / 2 - .5, y: it.y + s.h / 2 - .5 }; }, d = bolt([mid(a), mid(b)], C, .2);
  return svg('svg', { class: 'wires strike', 'aria-hidden': 'true' }, svg('g', { class: 'current hot' }, svg('path', { class: 'shade', d, 'stroke-width': C * .15 }), svg('path', { class: 'bolt', d, 'stroke-width': C * .07 })));
}
