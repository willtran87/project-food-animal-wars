// Pictures of items, icons and pilots. Items and icons are smooth renders that match the 3D mechs, each in a file of its own.
// Pilots are pixel art, enlarged with hard edges; the browser then scales them smoothly, so pixels stay even at any window size.
import { ICONS } from '../data/atlas.js';
import { FRAME, POSES, BENCH } from '../data/poses.js';
import { ITEMS } from '../data/items.js';
import { shape } from '../core/grid.js';

const img = {};

const load = (key, src) => new Promise((ok, no) => {
  const i = new Image();
  i.onload = () => { img[key] = i; ok(); };
  i.onerror = () => no(new Error(`Could not load ${src}`));
  i.src = src;
});

export const SKINS = {
  toast: ['toast', 'butterback', 'cinder'], berry: ['berry', 'bramble'], sushi: ['sushi', 'maki'], gecko: ['gecko'], hare: ['hare'], boar: ['boar'], eel: ['eel'],
};

const both = list => Promise.all(list), sheets = names => names.map(s => load(s, `assets/pilots/${s}.webp`));
export const loadPilot = id => sheets([id])[0];
/** The icons, and the pilots you can choose. watch: waits for a list of promises, see Curtain.watch(). */
export async function loadArt(watch = both) {
  document.head.append(Object.assign(document.createElement('style'), { textContent: ICONS.map(name => `.ic-${name}{background-image:url(assets/mechs/pack/icon-${name}.webp)}`).join('\n') }));
  await watch(sheets(Object.keys(SKINS)));
}
let foes;
/** The other looks, which only opponents have. Nobody has to wait for them before the first battle. Without its picture an opponent looks like the pilot. */
export const loadFoes = () => foes ||= both(Object.entries(SKINS).flatMap(([id, looks]) => looks.filter(s => s !== id).map(s => sheets([s])[0].catch(() => { img[s] = img[id]; }))));

/** The picture of an item at a rotation. Each rotation was lit separately in Blender. */
export const itemUrl = (id, r = 0) => `assets/mechs/pack/${id}-${r}.webp`;

export function itemImg(id, r, cell) {
  const s = shape(id, r), el = new Image();
  el.src = itemUrl(id, r);
  el.draggable = false;
  el.alt = '';
  el.style.cssText = `width:${s.w * cell}px;height:${s.h * cell}px`;
  return el;
}

export const svg = (tag, at = {}, ...kids) => {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const k in at) el.setAttribute(k, at[k]);
  el.append(...kids);
  return el;
};

/** The outline of a footprint as one path, pulled in by some pixels and with round corners. */
export function outline(id, r, cell, inset, round) {
  const own = new Set(shape(id, r).cells.map(c => `${c.x},${c.y}`)), has = (x, y) => own.has(`${x},${y}`), next = new Map();
  const edge = (x, y, dx, dy) => { const k = `${x},${y}`; next.set(k, [...(next.get(k) || []), [dx, dy]]); };
  for (const { x, y } of shape(id, r).cells) { // clockwise around every cell; edges between two cells of the item are left out
    if (!has(x, y - 1)) edge(x, y, 1, 0);
    if (!has(x + 1, y)) edge(x + 1, y, 0, 1);
    if (!has(x, y + 1)) edge(x + 1, y + 1, -1, 0);
    if (!has(x - 1, y)) edge(x, y + 1, 0, -1);
  }
  let out = '';
  while (next.size) {
    const from = next.keys().next().value, pts = [];
    let [x, y] = from.split(',').map(Number), was = null, first = null;
    do {
      const k = `${x},${y}`, ways = next.get(k);
      const d = ways.length > 1 && was ? ways.splice(ways.findIndex(w => w[0] === -was[1] && w[1] === was[0]), 1)[0] : ways.pop();
      if (!ways.length) next.delete(k);
      if (was && (was[0] !== d[0] || was[1] !== d[1])) pts.push([x, y, was, d]);
      first ||= d; was = d;
      x += d[0]; y += d[1];
    } while (`${x},${y}` !== from);
    if (was[0] !== first[0] || was[1] !== first[1]) pts.push([x, y, was, first]);
    pts.forEach(([px, py, a, b], i) => { // a comes in, b goes out; the item lies to the right of both
      const cx = px * cell + (-a[1] - b[1]) * inset, cy = py * cell + (a[0] + b[0]) * inset;
      out += `${i ? 'L' : 'M'}${cx - a[0] * round} ${cy - a[1] * round}Q${cx} ${cy} ${cx + b[0] * round} ${cy + b[1] * round}`;
    });
    out += 'Z';
  }
  return out;
}

/** The tile an item lies on: exactly its slots, with a rim in the colour of its rarity. A rack shows its slots as holes instead. */
function tile(id, r, cell, taken) {
  const s = shape(id, r), w = s.w * cell, ht = s.h * cell, k = cell / 68, own = new Set(s.cells.map(c => `${c.x},${c.y}`));
  const el = svg('svg', { class: `tile${ITEMS[id].type === 'bag' ? ' rack' : ` r-${ITEMS[id].rarity}`}`, width: w, height: ht, viewBox: `0 0 ${w} ${ht}`, 'aria-hidden': 'true' });
  if (ITEMS[id].type === 'bag') {
    el.append(svg('path', { class: 'body', d: outline(id, r, cell, 0, 2) }),
      ...s.cells.map(c => svg('rect', { class: `hole${taken?.(c) ? '' : ' free'}`, x: c.x * cell + 6 * k, y: c.y * cell + 6 * k, width: cell - 12 * k, height: cell - 12 * k, rx: 6 * k })));
    return el;
  }
  const seams = s.cells.flatMap(({ x, y }) => [own.has(`${x + 1},${y}`) && `M${(x + 1) * cell} ${y * cell + 11 * k}v${cell - 22 * k}`, own.has(`${x},${y + 1}`) && `M${x * cell + 11 * k} ${(y + 1) * cell}h${cell - 22 * k}`]).filter(Boolean).join('');
  el.append(svg('path', { class: 'body', d: outline(id, r, cell, 2.5 * k, 8 * k), 'stroke-width': 3 * k }), ...seams ? [svg('path', { class: 'seam', d: seams, 'stroke-width': 1.5 * k })] : [],
    svg('path', { class: 'rim', d: outline(id, r, cell, 5 * k, 6 * k), 'stroke-width': 2.5 * k }));
  return el;
}

/** An item with its tile, bottom to top: gear lies on its tile, the holes of a rack lie on the rack. */
export function tiled(id, r, cell, taken) {
  const both = [tile(id, r, cell, taken), itemImg(id, r, cell)];
  return ITEMS[id].type === 'bag' ? both.reverse() : both;
}

/** Where the sockets of an item go: along the bottom of its lowest slots, never beside the item. */
export function socketSpot(id, r, cell) {
  const s = shape(id, r), low = s.cells.filter(c => c.y === s.h - 1), x = Math.min(...low.map(c => c.x));
  let n = 1;
  while (low.some(c => c.x === x + n)) n++;
  return `left:${x * cell}px;width:${n * cell}px`;
}

/** Animated pilot on its own canvas. */
export class PilotView {
  constructor(skin, facing = 0, size = FRAME * 2) {
    this.skin = skin; this.facing = facing; this.t = Math.random() * 3; this.act = null; this.dead = false;
    this.el = document.createElement('canvas');
    this.el.width = this.el.height = FRAME * 3;
    this.el.className = 'pilot';
    this.el.style.width = this.el.style.height = size + 'px';
    this.g = this.el.getContext('2d');
    this.last = '';
    this.draw('idle0');
  }
  /** Gets the pictures for the shop: looking around, blinking, cheering, sleeping. */
  settle() { load(`${this.skin}-bench`, `assets/pilots/${this.skin}-bench.webp`).then(() => { this.moods = img[`${this.skin}-bench`]; }, () => {}); this.wink = 2; this.look = null; this.asleep = false; return this; }
  play(act, len) {
    if (this.dead) return;
    if (this.act?.name === 'attack' && act === 'hurt' && this.act.t < this.act.len * .6) return;
    this.act = { name: act, t: 0, len };
  }
  tick(dt, still) {
    this.t += dt;
    let pose = still ? 'idle0' : 'idle' + [0, 1, 2, 3][Math.floor(this.t / .22) % 4];
    if (this.dead) pose = 'down';
    else if (this.act) {
      const k = (this.act.t += dt) / this.act.len;
      if (k >= 1) this.act = null;
      else if (this.act.name === 'cheer') pose = 'cheer' + (k < .12 ? 0 : 1 - Math.floor(k * this.act.len * 5) % 2);
      else if (this.act.name === 'wince') pose = 'wince';
      else pose = this.act.name === 'hurt' ? 'hurt' : k < .28 ? 'wind' : k < .66 ? 'strike' : 'follow';
    } else if (this.moods && !still) {
      const slow = n => Math.floor(this.t / n) % 2;
      if (this.asleep) pose = 'sleep' + slow(1.3);
      else if (this.look) pose = this.look + slow(.45);
      if ((this.wink -= dt) < 0 && !this.asleep) { if (pose === 'idle0') pose = 'blink'; if (this.wink < -.13) this.wink = 1.6 + Math.random() * 4; }
    }
    this.draw(pose);
  }
  draw(pose) {
    if (pose === this.last) return;
    this.last = pose;
    const g = this.g, n = this.el.width;
    g.imageSmoothingEnabled = false;
    g.clearRect(0, 0, n, n);
    const mood = BENCH.indexOf(pose);
    if (mood >= 0 && this.moods) g.drawImage(this.moods, mood * FRAME, 0, FRAME, FRAME, 0, 0, n, n);
    else g.drawImage(img[this.skin], Math.max(0, POSES.indexOf(pose)) * FRAME, this.facing * FRAME, FRAME, FRAME, 0, 0, n, n);
  }
}
