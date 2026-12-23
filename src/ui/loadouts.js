// Both packs of a battle side by side, as they were packed: on a mat each, with the hoses between the gear, and the item card for
// whatever is pointed at. A slot is as large on one mat as on the other.
import { isBag, relations, shape } from '../core/grid.js';
import { ITEMS } from '../data/items.js';
import { slotFor, used } from '../mech/framing.js';
import { boxOf, card, h, hideTip, showTip, tastes } from './dom.js';
import { itemImg, socketSpot, tiled } from './art.js';
import { outline, wires } from './links.js';

const MAT = { w: 360, h: 350, cell: 60 }; // the room for a pack, in stage units, and the largest slot
const RIM = 12; // the mat shows round the pack

function mat(name, items, part, C, still) {
  const rel = relations(items), els = new Map(), hoses = h('div.layer');
  const board = h('div.mini', { role: 'img', 'aria-label': `${name}: ${items.filter(it => !isBag(it)).map(it => ITEMS[it.id].name).join(', ') || 'no gear'}`, style: `height:${MAT.h + 2 * RIM}px` });
  const pack = h('div.packed', { style: `width:${part.w * C}px;height:${part.h * C}px` });
  const focus = it => { hoses.replaceChildren(wires(rel, C, { it, still: still || !it, gear: items })); outline(board, els, rel, it); };
  for (const bags of [true, false]) for (const it of items) if (isBag(it) === bags) {
    const s = shape(it.id, it.r), el = h(`div.it${bags ? '' : '.gear'}`, { style: `left:${(it.x - part.x0) * C}px;top:${(it.y - part.y0) * C}px;width:${s.w * C}px;height:${s.h * C}px` }, ...tiled(it.id, it.r, C),
      it.gl?.length > 0 && h('div.gems', { style: socketSpot(it.id, it.r, C) }, ...it.gl.map(g => h('i', itemImg(g, 0, C * .3)))), it.fl && tastes(it, C));
    el.onpointerenter = () => { focus(it); showTip(card(it, { brief: true }), boxOf(board.closest('.loadouts'))); }; // beside both packs, so that they can be compared
    el.onpointerleave = () => { focus(null); hideTip(); };
    els.set(it.uid, el);
    pack.append(el);
  }
  hoses.style.cssText = `left:${-part.x0 * C}px;top:${-part.y0 * C}px`; // hoses are drawn for the whole grid
  focus(null);
  pack.append(hoses);
  board.append(pack);
  return board;
}

/** sides: for each side a name, a second line and its items. */
export function loadouts(sides, still) {
  const parts = sides.map(s => used(s.items)), C = slotFor(parts, MAT);
  return h('div.loadouts', ...sides.map((s, i) => h('figure', mat(s.name, s.items, parts[i], C, still), h('figcaption', h('b', s.name), h('span', s.sub)))));
}
