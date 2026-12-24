// The title screen: the pilots as paper puppets on the stage of theatre.js.
import { CLASSES, ITEMS } from '../data/items.js';
import { FRAME } from '../data/poses.js';
import { shape } from '../core/grid.js';
import { describe, list } from '../core/text.js';
import { h, rich, modal, boxOf } from './dom.js';
import { itemImg, SKINS, tiled } from './art.js';
import { openManual, openSettings } from './panels.js';
import { sfx } from './sound.js';
import { settled } from './curtain.js';
import { hold } from '../mech/gate.js';
import { Troupe } from './dance.js';
import { playMusic, stopMusic } from './music.js';
import { Crowd, Show, Puppet, layer, outline, unpackEach, wings } from './theatre.js';

const NAME = 'Harvest Friends', LETTERS = [229, 327, 424, 516, 605, 686, 775, 896, 981, 1053, 1113, 1197, 1288, 1376]; // the middle of each letter
const LAYERS = ['rays', 'sun', 'clouds', 'cloud1', 'cloud2', 'far', 'mid', 'near', 'floor', 'ribbon', 'drape-l', 'drape-r', 'panel', 'valance'];
const PAPER = ['puff', 'tag', 'tag-on', 'foot', 'go', 'stub', 'stub-go', 'bill', 'page', 'slip', 'slip-on', 'flame', 'curl', 'gas', 'flake', 'wave', 'note', 'drop', 'bolt', 'burst', 'zeppelin', 'gull'];
const FLOOR = 648, ROOM = [92, 1508]; // where the pilots stand, and how much of the stage is theirs

/** Everything is loaded before the curtain opens. A missing picture leaves a gap, not a dead game. */
export const loadTitle = (watch = list => Promise.all(list)) => watch([document.fonts.load('20px Scissor'), ...unpackEach([...LAYERS, ...new Set(NAME.toLowerCase().replace(' ', ''))].map(n => n.length > 1 ? n : `letter-${n}`), PAPER)])
  .catch(e => console.warn('The title screen is missing a picture.', e));

// ------------------------------------------------------------------ starting packs
/** A starting pack as it will lie on the bench, small enough for its card. */
function spread(pack) {
  const at = pack.map(([id, x, y, r]) => { const s = shape(id, r); return { id, x, y, r, w: s.w, h: s.h }; }), x0 = Math.min(...at.map(p => p.x)), y0 = Math.min(...at.map(p => p.y));
  const w = Math.max(...at.map(p => p.x + p.w)) - x0, ht = Math.max(...at.map(p => p.y + p.h)) - y0, C = Math.min(47, Math.floor(296 / w));
  return h('div.spread', h('div', { style: `width:${w * C}px;height:${ht * C}px` }, ...at.map((p, i) => h(`div${i ? '' : '.main-rack'}`, { style: `left:${(p.x - x0) * C}px;top:${(p.y - y0) * C}px;width:${p.w * C}px;height:${p.h * C}px` },
    ...pack.length < 2 ? [itemImg(p.id, p.r, C)] : tiled(p.id, p.r, C)))));
}

export const players = () => Object.keys(CLASSES).filter(id => SKINS[id]); // a pilot without pictures can't go on stage yet
/** Where they stand: side by side with equal gaps, smaller once they no longer fit. x: the middle of each, k: the size of a pixel of its picture. */
function places() {
  const boxes = players().map(id => outline(id)), n = boxes.length, wide = boxes.reduce((sum, b) => sum + b.x1 - b.x0, 0), room = ROOM[1] - ROOM[0];
  const k = Math.min(320 / FRAME, (room - 10 * (n - 1)) / wide), gap = (room - wide * k) / (n - 1);
  let x = ROOM[0];
  return boxes.map(b => { const w = (b.x1 - b.x0) * k; x += w + gap; return { x: x - gap - w / 2, y: FLOOR, k }; });
}
/** The place of one of them, for walk(). */
export const seat = id => places()[players().indexOf(id)];

let opened = false; // the curtain opens once, not on every way back to the title

export class Title extends Show {
  /** saved: the run that can be continued, if there is one. melt: after the storybook, how long its last picture takes to melt away. Then the curtain opens slowly, out of the dark, and the music comes from far away. guest: a pilot who is still on the way here. */
  constructor(app, saved, melt = 0, guest = null) { super(app); this.saved = saved; this.melt = melt; this.guest = guest; }

  mount() {
    const { app, saved, melt } = this, still = app.settings.still, shut = melt || !opened, long = melt ? 5600 : 2600;
    this.pups = players().map(id => new Puppet(id));
    this.troupe = new Troupe(this.pups.map(p => p.id));
    this.letters = [...NAME.toLowerCase().replace(' ', '')].map((c, i) => {
      const el = layer(`letter-${c}`, 'p-letter');
      el.style.cssText = `left:${LETTERS[i] - 80}px;--i:${i}`;
      return el;
    });
    this.ribbon = layer('ribbon');
    const scene = this.harbour(), { sheets } = this;

    this.beams = [h('i.p-beam'), h('i.p-beam.right')];
    this.pool = h('i.p-pool.day');
    this.bill = h('div.playbill', { 'aria-hidden': 'true' });
    const cast = this.cast(), spot = this.pups.map(p => parseFloat(p.btn.style.left) + 120);
    this.crowd = new Crowd(spot.slice(1).map((x, i) => (x + spot[i]) / 2));
    const el = h(`div.screen.theatre.title${still ? '.still' : shut ? '.opening' : ''}${melt ? '.gently' : ''}`,
      scene, this.crowd.el,
      layer('floor'),
      sheets['drape-l'], sheets['drape-r'],
      ...this.beams,
      h('h1', { 'aria-label': 'Harvest Friends: Food Wars' }, ...this.letters, this.ribbon), // the sign is wider than the opening, so it hangs in front of the curtain
      this.pool,
      h('div.cast', ...cast),
      layer('panel', 'right'), layer('panel', 'left'), wings(), this.pelmet(), sheets.valance, this.lamps,
      this.bill,
      h('div.tickets',
        saved ? h('button.cut-ticket', { onclick: () => { sfx('click'); app.resume(saved); } }, h('b', 'Continue'), h('span', `${CLASSES[saved.cls].name}, drill ${saved.round}`))
          : h('p.lead', h('b', 'Now enrolling'), 'Pick a pilot, pack your racks, and let the frame do the fighting.'),
        h('button.cut-stub', { onclick: () => openManual(this.star?.id, false) }, 'Field manual'), h('button.cut-stub', { onclick: () => openSettings(app) }, 'Settings')),
      melt ? h('i.p-dark') : null);
    this.choose(this.pups.find(p => p.id === (this.guest || saved?.cls)) || this.pups[0]);
    if (this.guest) this.star.stick.style.visibility = 'hidden';
    const wait = () => new Promise(done => setTimeout(done, melt));
    this.raise(el, long, melt ? settled(3000).then(wait) : wait()); // after the book has melted, which starts when this screen is drawn
    setTimeout(() => this.pups.forEach(p => p.warmUp().catch(() => {})), shut ? long + 1000 : 300); // without those pictures they dance facing right
    this.warm(this.star.id, shut ? long + 500 : 500);
    opened = true;
    playMusic('title', { slowly: melt ? 6 : 2 });
  }
  raised() { if (this.melt) for (const a of this.el.getAnimations({ subtree: true })) a.playbackRate = .5; }
  unmount() { clearTimeout(this.early); stopMusic(); super.unmount(); }
  /** Gets the shop and then the mechs ready for this pilot, after so many milliseconds. */
  warm(cls, ms) { clearTimeout(this.early); this.early = setTimeout(() => this.app.dress(cls).then(() => { if (this.app.screen === this) this.app.rehearse(cls); }), ms); }
  /** The one who was on the way steps into its place. */
  arrived() {
    const i = this.pups.findIndex(p => p.id === this.guest), p = this.pups[i];
    if (!p) return;
    p.stick.style.visibility = ''; p.act(); this.troupe.strike(i); sfx('land');
  }
  /** A pilot steps off the stage to walk to the shop. Where it stood, and its outline. */
  release(cls) {
    const p = this.pups.find(q => q.id === cls), b = p && boxOf(p.btn);
    if (!p) return null;
    p.stick.style.visibility = 'hidden';
    const { k, left, top } = p.at, { x0, x1, y1 } = p.box;
    return { box: p.box, x: b.x + left + (x0 + x1) / 2 * k, y: b.y + top + y1 * k, k };
  }

  /** The pilots in their places, each a button. */
  cast() {
    const at = places(), n = this.pups.length;
    return this.pups.map((p, i) => {
      const { x, k } = at[i], mid = Math.max(ROOM[0] + 90, Math.min(ROOM[1] - 90, x)), [food, animal] = CLASSES[p.id].name.split(' ');
      const stick = p.dress(FRAME * k, x - (p.box.x0 + p.box.x1) / 2 * k - mid + 120, FLOOR - 390 - p.box.y1 * k);
      const meet = () => { if (this.star !== p) { this.choose(p); p.act(); this.troupe.strike(i); sfx('flip'); } };
      return p.btn = h('button.puppet', { style: `left:${mid - 120}px;--far:${Math.abs(i - (n - 1) / 2)}`, 'aria-label': `${CLASSES[p.id].name}. ${CLASSES[p.id].blurb}`,
        onpointerenter: meet, onfocus: meet, onclick: () => { sfx('pilot', p.id); p.act(); this.start(p.id); } },
      h('i.base'), stick, h('span.nametag', h('small', food), animal));
    });
  }

  /** The two lamps turn to the chosen pilot. */
  follow(now) {
    const to = parseFloat(this.star.btn.style.left) + 120;
    this.lit = now || this.lit == null ? to : Math.abs(to - this.lit) < 2 ? to : this.lit + (to - this.lit) * .45;
    this.beams.forEach((el, i) => { const x = i ? 1290 : 310, d = this.lit - x; el.style.transform = `rotate(${(-Math.atan2(d, 590) * 180 / Math.PI).toFixed(2)}deg) scaleY(${(Math.hypot(d, 590) / 590).toFixed(3)})`; });
    this.pool.style.transform = `translateX(${(this.lit - 800).toFixed(1)}px)`;
  }

  /** Put a pilot on the bill. */
  choose(p) {
    this.star = p;
    this.pups.forEach(q => q.btn.classList.toggle('on', q === p));
    const c = CLASSES[p.id];
    this.sheet ??= ['page', 'slip', 'slip-on', 'stub-go'].map(n => Object.assign(new Image(), { src: `assets/title/${n}.webp` }));
    for (const el of this.sheet) el.decode().catch(() => {}); // or the page would swing in without its paper for a moment
    this.packs = c.packs.flat().map(([id, , , r]) => { const el = itemImg(id, r, 1); el.decode().catch(() => {}); return el; }); // for the dialog that a click opens
    this.bill.replaceChildren(h('div', h('h2', c.name), h('p', c.blurb)), h('div.starts', h('h3', `${c.packs.length} starting packs`), h('div', ...c.packs.map(([[id]]) => h('span', itemImg(id, 0, 64 / Math.max(shape(id).w, shape(id).h)))))));
    if (this.el && !this.app.settings.still && !this.el.classList.contains('opening')) this.bill.animate([{ transform: 'scaleX(.06) rotate(-1deg)' }, { transform: 'scaleX(.7) rotate(-.6deg)' }, { transform: 'scaleX(1.02) rotate(.4deg)' }, { transform: 'none' }], { duration: 300, easing: 'steps(3)' }); // turned over
  }

  step(t) {
    const n = this.beat = (this.beat ?? -1) + 1;
    this.troupe.step().forEach((move, i) => this.pups[i].step(n, move));
    this.pups[n % this.pups.length].study();
    this.crowd.step();
    this.swing(this.letters, t, i => this.troupe.push(i, this.letters.length));
    this.follow();
    this.ribbon.style.rotate = `${(.5 * Math.sin(t * .9)).toFixed(2)}deg`;
    this.drift(t);
  }
  rest() {
    this.pups.forEach(p => p.pause());
    this.crowd.clear();
    this.follow(true);
    for (const el of [...this.letters, this.ribbon]) el.style.rotate = el.style.translate = '';
    this.calm();
  }

  start(cls) {
    const { app, saved } = this, seed = parseInt(new URLSearchParams(location.search).get('seed'), 16) || undefined;
    const going = saved && ['shop', 'fight', 'next'].includes(saved.phase);
    this.warm(cls, 950);
    setTimeout(hold(), 950); // first the dialog, then more of the arena
    const cards = CLASSES[cls].packs.map((pack, k) => h('button.core', { 'aria-pressed': 'false', onclick: () => { sfx('rack'); pick(k); } }, h('i.tick'), spread(pack), h('h3', ITEMS[pack[0][0]].name),
      h('div.text', ...pack.length < 2 ? [h('p', 'One of the other two starting racks, more racks around it and gear, all by chance. Everything lands ready to fight.')] : [
        ...describe(pack[0][0]).slice(2).map(([name, t]) => h('p', name && h('b', `${name}: `), ...rich(t))),
        h('p', h('b', 'Comes with '), list([...pack.slice(1).filter(([id]) => ITEMS[id].type !== 'bag').map(([id]) => ITEMS[id].name), pack.filter(([id]) => id === 'crate').length === 2 ? 'two crates' : 'a crate']))])));
    let picked;
    const pick = k => { picked = k; cards.forEach((el, i) => el.setAttribute('aria-pressed', i === k)); };
    pick(0);
    const shut = modal(h('div.choose.paper', h('h2', `${CLASSES[cls].name}: choose a starting pack`),
      h('p', going ? `This replaces your saved ${CLASSES[saved.cls].name} run at drill ${saved.round}.` : 'The rack with the gold outline is what your mech wears its weapons from. It stays with you for the whole run.'),
      h('div.duo.trio', ...cards),
      h('div.acts', h('button.cut-stub.starter', { onclick: () => { sfx('stamp'); shut.leave(); app.begin(cls, seed, picked, 210); } }, going ? 'Start new run' : 'Start run'),
        going && h('button.cut-stub', { onclick: () => { sfx('click'); shut(); } }, 'Keep my run'))), { wide: true });
  }
}
