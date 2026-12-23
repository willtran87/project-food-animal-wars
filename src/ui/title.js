// The title screen: the pilots as paper puppets on the stage of theatre.js.
import { CLASSES, ITEMS } from '../data/items.js';
import { FRAME } from '../data/poses.js';
import { shape } from '../core/grid.js';
import { describe, list } from '../core/text.js';
import { h, rich, modal } from './dom.js';
import { itemImg, SKINS, tiled } from './art.js';
import { openManual, openSettings } from './panels.js';
import { sfx } from './sound.js';
import { Show, Puppet, layer, unpack } from './theatre.js';

const NAME = 'Harvest Friends', LETTERS = [229, 327, 424, 516, 605, 686, 775, 896, 981, 1053, 1113, 1197, 1288, 1376]; // the middle of each letter
const LAYERS = ['rays', 'sun', 'clouds', 'cloud1', 'cloud2', 'far', 'mid', 'near', 'floor', 'ribbon', 'drape-l', 'drape-r', 'panel', 'valance'];
const PAPER = ['puff', 'tag', 'tag-on', 'foot', 'go', 'stub', 'bill', 'page', 'slip', 'slip-on'];
const FLOOR = 648, ROOM = [92, 1508]; // where the pilots stand, and how much of the stage is theirs

/** Everything is loaded before the curtain opens. A missing picture leaves a gap, not a dead game. */
export const loadTitle = () => Promise.all([document.fonts.load('20px Scissor'), unpack([...LAYERS, ...new Set(NAME.toLowerCase().replace(' ', ''))].map(n => n.length > 1 ? n : `letter-${n}`), PAPER)])
  .catch(e => console.warn('The title screen is missing a picture.', e));

// ------------------------------------------------------------------ starting packs
/** A starting pack as it will lie on the bench, small enough for its card. */
function spread(pack) {
  const at = pack.map(([id, x, y, r]) => { const s = shape(id, r); return { id, x, y, r, w: s.w, h: s.h }; }), x0 = Math.min(...at.map(p => p.x)), y0 = Math.min(...at.map(p => p.y));
  const w = Math.max(...at.map(p => p.x + p.w)) - x0, ht = Math.max(...at.map(p => p.y + p.h)) - y0, C = Math.min(47, Math.floor(296 / w));
  return h('div.spread', h('div', { style: `width:${w * C}px;height:${ht * C}px` }, ...at.map((p, i) => h(`div${i ? '' : '.main-rack'}`, { style: `left:${(p.x - x0) * C}px;top:${(p.y - y0) * C}px;width:${p.w * C}px;height:${p.h * C}px` },
    ...pack.length < 2 ? [itemImg(p.id, p.r, C)] : tiled(p.id, p.r, C)))));
}

let opened = false; // the curtain opens once, not on every way back to the title

export class Title extends Show {
  /** saved: the run that can be continued, if there is one. */
  constructor(app, saved) { super(app); this.saved = saved; }

  mount() {
    const { app, saved } = this, still = app.settings.still;
    this.pups = Object.keys(CLASSES).filter(id => SKINS[id]).map(id => new Puppet(id)); // a pilot without pictures can't go on stage yet
    this.letters = [...NAME.toLowerCase().replace(' ', '')].map((c, i) => {
      const el = layer(`letter-${c}`, 'p-letter');
      el.style.cssText = `left:${LETTERS[i] - 80}px;--i:${i}`;
      return el;
    });
    this.ribbon = layer('ribbon');
    const scene = this.harbour(), { sheets } = this;

    this.bill = h('div.playbill', { 'aria-hidden': 'true' });
    const el = h(`div.screen.theatre.title${still ? '.still' : opened ? '' : '.opening'}`,
      scene,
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
    this.raise(el, 2600);
    opened = true;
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

  step(t) {
    this.pups.forEach(p => p.step(t));
    this.swing(this.letters, t);
    this.ribbon.style.rotate = `${(.5 * Math.sin(t * .9)).toFixed(2)}deg`;
    this.drift(t);
  }
  rest() {
    this.pups.forEach(p => p.show('idle0'));
    for (const el of [...this.letters, this.ribbon]) el.style.rotate = '';
    this.calm();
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
}
