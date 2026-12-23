// The title screen: a paper theatre. The pictures are sheets of cut card from tools/blender/paper_title.py, stacked in title.css.
// What moves, moves like stop motion: everything takes its next place together, ten times a second.
import { CLASSES, ITEMS } from '../data/items.js';
import { FRAME } from '../data/poses.js';
import { shape } from '../core/grid.js';
import { describe, list } from '../core/text.js';
import { h, rich, stage, modal } from './dom.js';
import { itemImg, tiled, PilotView } from './art.js';
import { openManual, openSettings } from './panels.js';
import { sfx } from './sound.js';

const NAME = 'Harvest Friends', LETTERS = [229, 327, 424, 516, 605, 686, 775, 896, 981, 1053, 1113, 1197, 1288, 1376]; // the middle of each letter
const LAYERS = ['rays', 'sun', 'clouds', 'cloud1', 'cloud2', 'far', 'mid', 'near', 'floor', 'ribbon', 'drape-l', 'drape-r', 'panel', 'valance'];
const PAPER = ['puff', 'tag', 'tag-on', 'foot', 'go', 'stub', 'bill', 'page', 'slip', 'slip-on'];
const BEAT = 100, FLOOR = 648, ROOM = [92, 1508]; // milliseconds between two pictures; where the pilots stand, and how much of the stage is theirs

const kept = new Map(); // the sheets themselves: a picture that is already unpacked goes on stage, a second copy would be unpacked again
const picture = name => Object.assign(new Image(), { src: `assets/title/${name}.webp`, alt: '', draggable: false });
/** A sheet to put on stage. Each has one place, so it is made once; a second one of the same name is a copy. */
function layer(name, cls = '') {
  const el = kept.get(name) || picture(name);
  kept.delete(name);
  el.className = `sheet p-${name} ${cls}`;
  el.style.cssText = '';
  return el;
}

/** Everything is loaded before the curtain opens. A missing picture leaves a gap, not a dead game. */
export const loadTitle = () => Promise.all([document.fonts.load('20px Scissor'), ...[...LAYERS, ...PAPER, ...new Set(NAME.toLowerCase().replace(' ', ''))].map(n => {
  const name = n.length > 1 ? n : `letter-${n}`, el = picture(name);
  if (!PAPER.includes(n)) kept.set(name, el);
  return el.decode();
})]).catch(e => console.warn('The title screen is missing a picture.', e));

// ------------------------------------------------------------------ pilots
const canvas = n => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; return [c, g]; };
const cuts = new Map(); // finished cut-outs, kept for the next time the title is shown
let bench; // three canvases to work on, shared by all cut-outs

/** A pose of a pilot, cut out of cream card with a margin, with the thickness of the card and its shadow. */
function cutout(view, pose) {
  const key = `${view.skin}|${pose}`;
  if (cuts.has(key)) return cuts.get(key);
  const n = FRAME * 2, [[print, p], [card, c], [flat, f]] = bench ||= [canvas(n), canvas(n), canvas(n)], [out, o] = canvas(n);
  const dye = (from, colour) => {
    f.globalCompositeOperation = 'copy';
    f.drawImage(from, 0, 0);
    f.globalCompositeOperation = 'source-in';
    f.fillStyle = colour;
    f.fillRect(0, 0, n, n);
  };
  view.draw(pose);
  p.globalCompositeOperation = 'copy';
  p.drawImage(view.el, 0, 0, n, n);
  dye(print, '#f6ecd0');
  c.clearRect(0, 0, n, n);
  for (let i = 0; i < 16; i++) c.drawImage(flat, 8 * Math.cos(i * Math.PI / 8), 8 * Math.sin(i * Math.PI / 8)); // the margin
  dye(card, '#8d7a55');
  Object.assign(o, { shadowColor: '#0a1416a0', shadowOffsetX: 9, shadowOffsetY: 10, shadowBlur: 9 });
  o.drawImage(flat, 2, 3); // the cut edge
  o.shadowColor = 'transparent';
  o.drawImage(card, 0, 0);
  o.drawImage(print, 0, 0);
  cuts.set(key, out);
  return out;
}

/** The part of a frame that a pilot fills, in frame pixels. */
function extent(view) {
  const [, g] = canvas(FRAME);
  view.draw('idle0');
  g.drawImage(view.el, 0, 0, FRAME, FRAME);
  const d = g.getImageData(0, 0, FRAME, FRAME).data;
  let x0 = FRAME, x1 = 0, y1 = 0;
  for (let y = 0; y < FRAME; y++) for (let x = 0; x < FRAME; x++) if (d[(y * FRAME + x) * 4 + 3] > 99) { x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y1 = y + 1; }
  return { x0, x1, y1 };
}

class Puppet {
  constructor(id) {
    this.id = id;
    this.view = new PilotView(id);
    [this.el, this.g] = canvas(FRAME * 2);
    this.box = extent(this.view);
    this.phase = Math.random() * 4;
    for (let i = 3; i >= 0; i--) this.show(`idle${i}`); // all made now, before anything moves
  }
  show(pose) {
    if (pose === this.pose) return;
    this.pose = pose;
    const pic = cutout(this.view, pose), n = this.el.width;
    this.g.clearRect(0, 0, n, n);
    this.g.drawImage(pic, 0, 0);
  }
  act() { this.since = 0; }
  /** One beat: idle, or two beats of drawing back, two of striking and two of coming to rest. */
  step(t) {
    if (this.since != null && this.since < 6) return this.show(['wind', 'wind', 'strike', 'strike', 'follow', 'follow'][this.since++]);
    this.show(`idle${Math.floor(t / .22 + this.phase) % 4}`);
  }
}

// ------------------------------------------------------------------ starting packs
/** A starting pack as it will lie on the bench, small enough for its card. */
function spread(pack) {
  const at = pack.map(([id, x, y, r]) => { const s = shape(id, r); return { id, x, y, r, w: s.w, h: s.h }; }), x0 = Math.min(...at.map(p => p.x)), y0 = Math.min(...at.map(p => p.y));
  const w = Math.max(...at.map(p => p.x + p.w)) - x0, ht = Math.max(...at.map(p => p.y + p.h)) - y0, C = Math.min(47, Math.floor(296 / w));
  return h('div.spread', h('div', { style: `width:${w * C}px;height:${ht * C}px` }, ...at.map((p, i) => h(`div${i ? '' : '.main-rack'}`, { style: `left:${(p.x - x0) * C}px;top:${(p.y - y0) * C}px;width:${p.w * C}px;height:${p.h * C}px` },
    ...pack.length < 2 ? [itemImg(p.id, p.r, C)] : tiled(p.id, p.r, C)))));
}

let opened = false; // the curtain opens once, not on every way back to the title

export class Title {
  /** saved: the run that can be continued, if there is one. */
  constructor(app, saved) { this.app = app; this.saved = saved; }

  mount() {
    const { app, saved } = this, still = app.settings.still;
    this.pups = Object.keys(CLASSES).map(id => new Puppet(id));
    this.letters = [...NAME.toLowerCase().replace(' ', '')].map((c, i) => {
      const el = layer(`letter-${c}`, 'p-letter');
      el.style.cssText = `left:${LETTERS[i] - 80}px;--i:${i}`;
      return el;
    });
    this.puffs = [[438, 306], [1166, 338]].flatMap(([x, y], k) => [0, 1, 2].map(i => ({ el: layer('puff'), x, y, at: i / 3 + k * .17, way: k ? 1 : -1 })));
    this.deep = [['rays', -3, -2], ['sun', -3, -2], ['clouds', -5, -3], ['far', -15, -4], ['cloud1', -13, -4], ['cloud2', -13, -4], ['mid', -10, -3], ['near', -6, -1], ['drape-l', 9, 0], ['drape-r', 9, 0], ['valance', 6, 2]]
      .map(([name, x, y]) => ({ el: layer(name), x, y }));
    const sheets = Object.fromEntries(this.deep.map(d => [d.el.classList[1].slice(2), d.el]));
    Object.assign(this, { rays: sheets.rays, clouds: [sheets.cloud1, sheets.cloud2], ribbon: layer('ribbon') });

    this.bill = h('div.playbill', { 'aria-hidden': 'true' });
    this.el = h(`div.screen.title${still ? '.still' : opened ? '' : '.opening'}`,
      h('div.scene', { 'aria-hidden': 'true' }, sheets.rays, sheets.sun, sheets.clouds, ...this.puffs.map(p => p.el), sheets.far, ...this.clouds, sheets.mid, sheets.near, h('i.p-dusk')),
      layer('floor'),
      sheets['drape-l'], sheets['drape-r'],
      h('h1', { 'aria-label': 'Harvest Friends: The Food Wars' }, ...this.letters, this.ribbon), // the sign is wider than the opening, so it hangs in front of the curtain
      h('div.cast', ...this.cast()),
      layer('panel', 'left'), layer('panel', 'right'), sheets.valance,
      this.bill,
      h('div.tickets',
        saved ? h('button.cut-ticket', { onclick: () => { sfx('click'); app.resume(saved); } }, h('b', 'Continue'), h('span', `${CLASSES[saved.cls].name}, round ${saved.round}`))
          : h('p.lead', h('b', 'Pick a pilot'), 'Pack your racks, fuse your gear, and let the frame do the fighting.'),
        h('button.cut-stub', { onclick: () => openManual() }, 'Field manual'), h('button.cut-stub', { onclick: () => openSettings(app) }, 'Settings')));
    this.choose(this.pups.find(p => p.id === saved?.cls) || this.pups[0]);
    stage().append(this.el);
    if (this.el.classList.contains('opening')) {
      const start = performance.now();
      let last = start, calm = 0;
      const wait = now => { // the first pictures can take the graphics card a moment: the curtain stays shut until they flow, at most 3 seconds
        calm = now - last < 40 ? calm + 1 : 0;
        last = now;
        if (calm < 4 && now - start < 3000) return requestAnimationFrame(wait);
        this.el.classList.add('raised');
        setTimeout(() => this.el.classList.remove('opening', 'raised'), 2600);
      };
      requestAnimationFrame(wait);
    }
    opened = true;

    this.eye = { x: 0, y: 0 }; this.aim = { x: 0, y: 0 };
    this.look = e => { this.aim = { x: Math.max(-1, Math.min(1, e.clientX / innerWidth * 2 - 1)), y: Math.max(-1, Math.min(1, e.clientY / innerHeight * 2 - 1)) }; };
    addEventListener('pointermove', this.look);
    let beat = -1;
    const loop = now => {
      if (!this.el.isConnected) return;
      requestAnimationFrame(loop);
      const quiet = app.settings.still;
      this.el.classList.toggle('still', quiet);
      if (quiet) { if (beat !== -2) this.rest(); beat = -2; return; }
      this.lean();
      if (Math.floor(now / BEAT) !== beat) this.step((beat = Math.floor(now / BEAT)) * BEAT / 1000);
    };
    requestAnimationFrame(loop);
  }

  /** The pilots side by side with equal gaps, smaller once they no longer fit. */
  cast() {
    const wide = this.pups.reduce((n, p) => n + p.box.x1 - p.box.x0, 0), room = ROOM[1] - ROOM[0], n = this.pups.length;
    const k = Math.min(320 / FRAME, (room - 10 * (n - 1)) / wide), gap = (room - wide * k) / (n - 1);
    let x = ROOM[0];
    return this.pups.map((p, i) => {
      const w = (p.box.x1 - p.box.x0) * k, mid = Math.max(ROOM[0] + 90, Math.min(ROOM[1] - 90, x + w / 2)), [food, animal] = CLASSES[p.id].name.split(' ');
      p.el.style.cssText = `width:${FRAME * k}px;left:${x - p.box.x0 * k - mid + 120}px;top:${FLOOR - 390 - p.box.y1 * k}px`;
      x += w + gap;
      const meet = () => { if (this.star !== p) { this.choose(p); p.act(); } };
      return p.btn = h('button.puppet', { style: `left:${mid - 120}px;--far:${Math.abs(i - (n - 1) / 2)}`, 'aria-label': `${CLASSES[p.id].name}. ${CLASSES[p.id].blurb}`,
        onpointerenter: meet, onfocus: meet, onclick: () => { sfx('click'); this.start(p.id); } },
      h('i.base'), p.el, h('span.nametag', h('small', food), animal));
    });
  }

  /** Put a pilot on the bill. */
  choose(p) {
    this.star = p;
    this.pups.forEach(q => q.btn.classList.toggle('on', q === p));
    const c = CLASSES[p.id];
    this.bill.replaceChildren(h('div', h('h2', c.name), h('p', c.blurb)), h('div.starts', h('h3', `${c.packs.length} starting packs`), h('div', ...c.packs.map(([[id]]) => itemImg(id, 0, 23)))));
  }

  /** The scenery leans away from the pointer, the near sheets against the far ones. */
  lean() {
    const { eye, aim } = this;
    if (Math.abs(aim.x - eye.x) + Math.abs(aim.y - eye.y) < .002) return;
    eye.x += (aim.x - eye.x) * .07; eye.y += (aim.y - eye.y) * .07;
    for (const d of this.deep) d.el.style.translate = `${(eye.x * d.x).toFixed(2)}px ${(eye.y * d.y).toFixed(2)}px`;
  }

  step(t) {
    this.pups.forEach(p => p.step(t));
    this.letters.forEach((el, i) => { el.style.rotate = `${(1.1 * Math.sin(t * 1.15 + i * 1.9) + .5 * Math.sin(t * 2.3 + i)).toFixed(2)}deg`; });
    this.ribbon.style.rotate = `${(.5 * Math.sin(t * .9)).toFixed(2)}deg`;
    this.clouds.forEach((el, i) => { el.style.rotate = `${(2.2 * Math.sin(t * .8 + i * 2)).toFixed(2)}deg`; });
    this.rays.style.rotate = `${(t * 2.4 % 360).toFixed(2)}deg`;
    for (const p of this.puffs) {
      const k = (t * .16 + p.at) % 1, size = Math.min(1, k * 4, (1 - k) * 5) * (.55 + k * .6);
      p.el.style.transform = `translate(${p.x - 45 + p.way * k * 46 + 6 * Math.sin(k * 9)}px, ${p.y - 45 - k * 150}px) scale(${size.toFixed(2)}) rotate(${Math.round(k * 60) * p.way}deg)`;
    }
  }
  /** Reduce motion: everything hangs straight. */
  rest() {
    this.pups.forEach(p => p.show('idle0'));
    for (const el of [...this.letters, this.ribbon, ...this.clouds, this.rays]) el.style.rotate = '';
    for (const d of this.deep) d.el.style.translate = '';
    this.puffs.forEach(p => { p.el.style.transform = `translate(${p.x - 45 + p.way * p.at * 46}px, ${p.y - 45 - p.at * 150}px) scale(${.55 + p.at * .6})`; });
  }

  start(cls) {
    const { app, saved } = this, seed = parseInt(new URLSearchParams(location.search).get('seed'), 16) || undefined;
    const going = saved && ['shop', 'fight', 'next'].includes(saved.phase);
    const shut = modal(h('div.choose', h('h2', `${CLASSES[cls].name}: choose a starting pack`),
      h('p', going ? `This replaces your saved ${CLASSES[saved.cls].name} run in round ${saved.round}.` : 'The rack with the gold outline is what your mech wears its weapons from. It stays with you for the whole run.'),
      h('div.duo.trio', ...CLASSES[cls].packs.map((pack, k) => h('button.core', { onclick: () => { sfx('click'); shut(); app.begin(cls, seed, k); } }, spread(pack), h('h3', ITEMS[pack[0][0]].name),
        h('div.text', ...pack.length < 2 ? [h('p', 'One of the other two starting racks, more racks around it and gear, all by chance. Everything lands ready to fight.')] : [
          ...describe(pack[0][0]).slice(2).map(([, t]) => h('p', ...rich(t))),
          h('p', h('b', 'Comes with '), list([...pack.slice(1).filter(([id]) => ITEMS[id].type !== 'bag').map(([id]) => ITEMS[id].name), pack.filter(([id]) => id === 'crate').length === 2 ? 'two crates' : 'a crate']))])))),
      going && h('div.acts', h('button.cut-stub', { onclick: () => shut() }, 'Keep my run'))), { wide: true });
  }
  unmount() {
    removeEventListener('pointermove', this.look);
    this.el.remove();
    for (const el of this.el.querySelectorAll('.sheet:not(.p-puff)')) kept.set(el.classList[1].slice(2), el);
  }
}
