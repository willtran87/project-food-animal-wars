import { ITEMS, CLASSES, RARITY, RECIPES } from '../data/items.js';
import { describe, describeSocket, tagsOf, STATUS, TYPES, PLACES } from '../core/text.js';
import { placeOf } from '../core/arms.js';
import { keeps, sellValue, winds } from '../core/run.js';
import { itemImg, tiled, socketSpot } from './art.js';
import { drawn } from './arcs.js';
import { shape } from '../core/grid.js';

/** Waits until the browser has painted what was just put up: two quick frames in a row, or `most` milliseconds. */
export const settled = (most = 500) => new Promise(done => { const start = performance.now(); let last = start, calm = 0; const look = now => { calm = now - last < 34 ? calm + 1 : 0; last = now; calm > 1 || now - start > most ? done() : requestAnimationFrame(look); }; requestAnimationFrame(look); });

/** h('button.big', {onclick}, 'text', child...) */
export function h(sel, props, ...kids) {
  const [tag, ...cls] = sel.split('.');
  const el = document.createElement(tag || 'div');
  if (cls.length) el.className = cls.join(' ');
  if (props && (typeof props !== 'object' || props instanceof Node || Array.isArray(props))) { kids.unshift(props); props = null; }
  for (const [k, v] of Object.entries(props || {})) {
    if (k.startsWith('aria-') && v != null) { el.setAttribute(k, String(v)); continue; }
    if (v == null || v === false) continue;
    if (k === 'style') el.style.cssText = v;
    else if (k.startsWith('on')) el[k] = v;
    else if (k === 'data') Object.assign(el.dataset, v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kids.flat().filter(k => k != null && k !== false));
  return el;
}

export const icon = (name, cls = '') => h(`i.ic.ic-${name}${cls ? '.' + cls : ''}`, { 'aria-hidden': 'true' });

/** Turn "gain 2 {spice}" into text with status icons. */
export function rich(text) {
  return text.split(/(\{\w+\})/).filter(Boolean).map(part => {
    const m = part.match(/^\{(\w+)\}$/);
    if (!m) return part;
    if (m[1] === 'star' || m[1] === 'dia') return icon(m[1]);
    return h(`span.kw.kw-${m[1]}`, icon(m[1]), STATUS[m[1]][0]);
  });
}

export const stage = () => document.getElementById('stage');
let scale = 1;
/** The stage is as large as fits, in the middle of the window. index.html does the same before this is here. */
export function fit() {
  scale = Math.min(innerWidth / 1600, innerHeight / 900);
  const s = stage(), { x, y } = margin();
  s.style.transform = `scale(${scale})`;
  s.style.left = `${x * scale}px`;
  s.style.top = `${y * scale}px`;
  s.style.setProperty('--ox', `${x}px`); s.style.setProperty('--oy', `${y}px`);
  s.classList.toggle('snug', x < 1 && y < 1);
}
/** What is left of the window on each side of the stage, in stage units. */
export const margin = () => ({ x: (innerWidth / scale - 1600) / 2, y: (innerHeight / scale - 900) / 2 });
/** Pointer position in stage units. */
export function at(e) {
  const b = stage().getBoundingClientRect();
  return { x: (e.clientX - b.left) / scale, y: (e.clientY - b.top) / scale };
}
export function boxOf(el) {
  const b = el.getBoundingClientRect(), s = stage().getBoundingClientRect();
  return { x: (b.left - s.left) / scale, y: (b.top - s.top) / scale, w: b.width / scale, h: b.height / scale };
}

// ---------------------------------------------------------------- item card
/** The flavours of a ring, in its bottom corner. */
export const tastes = (it, cell) => h('div.gems.tastes', { style: socketSpot(it.id, it.r, cell) }, ...it.fl.map(k => icon(k)));
const names = ids => [...new Set(ids)].map(id => ITEMS[id].name + (ids.filter(i => i === id).length > 1 ? ` ×${ids.filter(i => i === id).length}` : '')).join(' and ');
export function card(it, opt = {}) {
  const d = ITEMS[it.id];
  const stat = (name, label, value) => h('div.stat', icon(name), h('b', String(value)), h('span', label));
  const seen = new Set();
  const lines = describe(it.id, it).map(([where, text]) => {
    for (const m of text.matchAll(/\{(\w+)\}/g)) if (STATUS[m[1]] && !['hull', 'charge', 'armor'].includes(m[1])) seen.add(m[1]);
    return h('p', where && h('em', where + ': '), ...rich(text));
  });
  const from = RECIPES.find(r => r.out === it.id), egg = !opt.brief && d.fx.find(f => f.hatches)?.hatches, left = egg && egg.after - (it.age || 0);
  return h(`div.card.r-${d.rarity}`,
    h('header', h('h3', d.name), h('div.kind', `${RARITY[d.rarity].name} ${TYPES[d.type].toLowerCase()}${placeOf(it.id) ? `, ${PLACES[placeOf(it.id)]}` : ''}`), d.cls && h('div.kind', `${CLASSES[d.cls].name}${CLASSES[d.also] ? ` and ${CLASSES[d.also].name}` : ''} gear`),
      tagsOf(d).length > 0 && h('div.kinds', ...tagsOf(d).map(t => h('span', t)))),
    !opt.brief && portrait(it.id),
    d.weapon && h('div.stats',
      stat('damage', 'damage', `${d.dmg[0]}–${d.dmg[1]}`), stat('charge', 'charge', d.charge || 'free'),
      stat('lock', 'accuracy', `${Math.round(d.acc * 100)}%`), stat('time', 'cooldown', `${d.cd}s`)),
    h('div.fx', ...lines),
    d.sockets > 0 && h('div.sockets', ...Array.from({ length: d.sockets }, (_, i) => {
      const g = it.gl?.[i];
      return g ? h('div.sock', itemImg(g, 0, 26), h('span', ...describeSocket(it.id, g).flatMap(rich))) : h('div.sock.empty', h('i'), h('span', 'Empty socket'));
    })),
    opt.ties,
    seen.size > 0 && h('dl', ...[...seen].flatMap(k => [h('dt', ...rich(`{${k}}`)), h('dd', STATUS[k][1])])),
    !opt.brief && from && !d.gland && h('div.uses', icon('fuse'), h('span', `Made from ${names(from.parts)}${from.keep.length ? `, next to ${names(from.keep)}` : ''}`)),
    !opt.brief && recipesWith(it.id, opt.have),
    egg && h('div.note', `Hatches ${left > 1 ? `in ${left} drills` : 'after this battle'} if it stays racked.`),
    opt.note && h('div.note', opt.note),
    !keeps(it) && !opt.brief && h('footer', icon('scrap'), winds(it.id) ? 'Sells for nothing, but fuses what is ready' : `Sells for ${sellValue(it)}`));
}

/** What an item can become, and what it still needs. Parts you own come first and are marked. */
function recipesWith(id, have = []) {
  const all = RECIPES.filter(r => r.all.includes(id)).map(r => {
    const left = [...have], needs = [...r.all];
    needs.splice(needs.indexOf(id), 1);
    if (left.includes(id)) left.splice(left.indexOf(id), 1);
    const parts = needs.map(p => { const own = left.includes(p); if (own) left.splice(left.indexOf(p), 1); return { p, own }; });
    return { r, parts, missing: parts.filter(x => !x.own).length };
  }).sort((a, b) => a.missing - b.missing);
  return all.length > 0 && h('div.uses', icon('fuse'), h('ul', ...all.slice(0, 5).map(({ r, parts }) =>
    h(`li${parts.length && parts.every(x => x.own) ? '.ready' : ''}`, 'With ', ...parts.flatMap(({ p, own }, i) => [i ? ' and ' : null, h(own ? 'b' : 'span', ITEMS[p].name)]), `: ${ITEMS[r.out].name}${r.keep.includes(id) ? ', and this stays' : ''}`)),
    all.length > 5 && h('li', `and ${all.length - 5} more in the field manual`)));
}

/** Large picture for a card: the item on the slots it takes, with its fork and spoon slots around it. Long weapons lie on their side. */
function portrait(id) {
  const size = r => { // with its stars and arcs
    const s = shape(id, r), at = [...s.cells, ...s.stars, ...s.zone, ...s.arcs.flat()], x = Math.min(...at.map(c => c.x)), y = Math.min(...at.map(c => c.y));
    return { s, x, y, w: Math.max(...at.map(c => c.x)) + 1 - x, h: Math.max(...at.map(c => c.y)) + 1 - y };
  };
  const up = size(0), turn = ITEMS[id].weapon && up.h > up.w ? 1 : 0, { s, x, y, w, h: ht } = turn ? size(1) : up;
  const cell = Math.floor(Math.min(80, 280 / w, 156 / ht));
  return h('div.shot', h('div.fit', { style: `width:${w * cell}px;height:${ht * cell}px` },
    ...s.stars.map(c => h('i', { style: `left:${(c.x - x) * cell}px;top:${(c.y - y) * cell}px;width:${cell}px;height:${cell}px` }, icon(c.c === '+' ? 'dia' : 'star'))),
    (s.arcs.length || s.zone.length) > 0 && drawn(id, turn, -x, -y, w, ht, cell),
    h('div.own', { style: `left:${-x * cell}px;top:${-y * cell}px` }, ...tiled(id, turn, cell))));
}

let tip = null;
export function showTip(content, anchor) {
  hideTip();
  tip = h('div.tip', content);
  stage().append(tip);
  const w = tip.offsetWidth, ht = tip.offsetHeight;
  let x = anchor.x + anchor.w + 14, y = anchor.y + anchor.h / 2 - ht / 2;
  if (x + w > 1590) x = anchor.x - w - 14;
  if (x < 10) x = Math.max(10, Math.min(1590 - w, anchor.x + anchor.w / 2 - w / 2));
  tip.style.left = `${x}px`;
  tip.style.top = `${Math.max(10, Math.min(890 - ht, y))}px`;
}
export function hideTip() { tip?.remove(); tip = null; }

/** Attach a tooltip builder to an element. */
export function hint(el, build) {
  el.addEventListener('pointerenter', () => showTip(build(), boxOf(el)));
  el.addEventListener('pointerleave', hideTip);
  el.addEventListener('focus', () => el.matches(':focus-visible') && showTip(build(), boxOf(el)));
  el.addEventListener('blur', hideTip);
  return el;
}
export const note = (title, text) => h('div.card.plain', h('header', h('h3', title)), h('div.fx', h('p', ...rich(text))));

export function modal(content, { close = true, wide = false } = {}) {
  const shut = () => { back.remove(); removeEventListener('keydown', key); };
  const leave = () => { // closed by hand: a sheet of paper swings up again
    if (!content.matches('.paper') || stage().classList.contains('calm')) return shut();
    removeEventListener('keydown', key);
    back.inert = true; back.classList.add('going');
    setTimeout(shut, 280);
  };
  const key = e => { if (e.key === 'Escape' && close) { e.stopPropagation(); leave(); } };
  const back = h('div.veil', { onpointerdown: e => { if (e.target === back && close) leave(); } },
    h(`section.modal${wide ? '.wide' : ''}`, { role: 'dialog', 'aria-modal': 'true' }, close && h('button.x', { onclick: leave, 'aria-label': 'Close' }, '×'), content));
  addEventListener('keydown', key);
  hideTip();
  stage().append(back);
  back.querySelector('button:not(.x), .x')?.focus({ preventScroll: true });
  return Object.assign(shut, { leave });
}

export function toast(text, tone = '') {
  const el = h(`div.toast${tone ? '.' + tone : ''}`, { role: 'status' }, ...rich(text));
  let rack = document.querySelector('.toasts');
  if (!rack) stage().append(rack = h('div.toasts'));
  rack.append(el);
  setTimeout(() => el.remove(), 3200);
}
