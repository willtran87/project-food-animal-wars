// What an offer in the shop would merge with. The offer wears a green paper burst with a picture of what comes out, the gear it needs has a
// pin in the same green, and butcher's twine runs between the two while one of them is pointed at.
import { ITEMS } from '../data/items.js';
import { shape } from '../core/grid.js';
import { boxOf, h } from './dom.js';
import { itemImg } from './art.js';

const PIN = 34, WINDOW = 46, ACROSS = 66; // pixels: across is for long things, which lie aslant
const NS = 'http://www.w3.org/2000/svg';
const and = list => list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0];

/** In words: "Merges with your Galley Mop into a Broth Ladle". */
export const tell = merges => `Merges with your ${and(merges.map(m => `${and(m.with.map(i => ITEMS[i.id].name))} into ${ITEMS[m.out].name}`))}`;

/** The burst on an offer. merges: what R.merges() found. */
export function burst(merges) {
  const s = shape(merges[0].out), long = Math.max(s.w, s.h) > 2 * Math.min(s.w, s.h) - .5, room = long ? ACROSS : WINDOW;
  return h('div.match', { role: 'img', 'aria-label': tell(merges) }, h(`span${long ? '.long' : ''}`, itemImg(merges[0].out, 0, Math.min(34, room / s.w, room / s.h))), h('b', merges.length > 1 ? `${merges.length} merges` : 'Merges'));
}

/** The pin on gear that an offer needs, in the last of its topmost slots, where nothing lies over it. */
export function pin(it, cell) {
  const top = shape(it.id, it.r).cells.filter(c => c.y === 0), size = Math.min(PIN, cell * .62);
  return h('i.pair', { style: `left:${(Math.max(...top.map(c => c.x)) + 1) * cell - size - 1}px;top:1px;width:${size}px;height:${size}px` });
}

/** Twine between pairs of elements on the stage. hang() puts it where they are now; it hangs through a little. */
export function twine(pairs) {
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('class', 'twine');
  const cords = pairs.map(() => ['shade', 'cord', 'twist'].map(name => {
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('class', name);
    if (name !== 'twist') p.setAttribute('pathLength', 1);
    svg.append(p);
    return p;
  }));
  /** hand: where an offer is while it is carried. */
  const hang = hand => pairs.forEach((pair, i) => {
    const [a, b] = pair.map(boxOf).map((q, end) => !end && hand ? hand : { x: q.x + q.w / 2, y: q.y + q.h / 2 }), sag = 26 + Math.hypot(a.x - b.x, a.y - b.y) * .09, n = Math.round;
    for (const p of cords[i]) p.setAttribute('d', `M${n(a.x)} ${n(a.y)}Q${n((a.x + b.x) / 2)} ${n((a.y + b.y) / 2 + sag)} ${n(b.x)} ${n(b.y)}`);
  });
  hang();
  return { el: svg, hang };
}
