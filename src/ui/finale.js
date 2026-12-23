// The end of a run, on the stage of theatre.js. A full ration card gets a curtain call with flowers; a lost run leaves the pilot
// folded over under the last lamp.
import { CLASSES } from '../data/items.js';
import { FRAME } from '../data/poses.js';
import { isBag, relations, shape } from '../core/grid.js';
import * as R from '../core/run.js';
import { boxOf, card, h, hideTip, showTip, tastes } from './dom.js';
import { itemImg, socketSpot, tiled } from './art.js';
import { rationCard } from './bench.js';
import { wires } from './links.js';
import { sfx } from './sound.js';
import { Show, Puppet, canvas, layer } from './theatre.js';

const CELL = 42, FLOOR = 648, MIDDLE = 800, ROOM = 460; // the pilot stands between the two boards
const SIGN = { won: 'Ten wins', done: 'Last pilot standing', lost: 'Out of cores' };
const COLOURS = ['#ffd35f', '#efe3c2', '#e47a38', '#b7342a', '#8fbbab'];
const FLOWERS = [['rose', 602, 652, 74], ['posy', 1004, 646, -68], ['carrots', 690, 664, 98], ['posy', 486, 648, 62], ['rose', 912, 668, -84], ['carrots', 1118, 650, -104], ['rose', 372, 656, 81], ['posy', 1238, 654, -77]]; // where they come to lie
const BOW = [14, 32, 48, 58, 60, 60, 60, 60, 58, 46, 28, 10], SLUMP = [10, 26, 48, 70, 58, 64, 62]; // how far the card is folded, in degrees
const DEAF = 9999; // so many beats that everything has happened

/** Words cut from card, each letter on its own threads. Wide signs are cut smaller. */
function sign(text, wide) {
  const [, g] = canvas(1);
  g.font = '100px Scissor';
  const cap = 98 / g.measureText('H').actualBoundingBoxAscent, room = c => c === ' ' ? 52 : g.measureText(c).width * cap + 15;
  const letters = [...text.toUpperCase()], all = letters.reduce((n, c) => n + room(c), 0), k = Math.min(1, wide / all);
  let x = MIDDLE - all * k / 2, i = 0;
  return letters.flatMap(c => {
    const w = room(c) * k, mid = x + w / 2;
    x += w;
    if (c === ' ') return [];
    const el = layer(`letter-${c.toLowerCase()}`, 'p-letter');
    el.style.cssText = `left:${mid - 80 * k}px;top:${137 - 145 * k}px;width:${160 * k}px;--i:${i++}`;
    return [el];
  });
}

/** A pilot whose card can be folded at the waist, towards the audience. */
class Soloist {
  constructor(id) {
    this.pup = new Puppet(id);
    const { box } = this.pup, k = Math.min(1.9, ROOM / (box.x1 - box.x0), 372 / (box.y1 - box.y0)), size = FRAME * k;
    this.crease = Math.round(FRAME * 2 * (box.y0 + (box.y1 - box.y0) * .54) / FRAME);
    const at = `left:${MIDDLE - (box.x0 + box.x1) / 2 * k}px;top:${FLOOR - box.y1 * k}px;width:${size}px`;
    this.halves = [0, 1].map(() => { const [el, g] = canvas(FRAME * 2); el.style.cssText = `${at};transform-origin:50% ${this.crease / FRAME * 50}%`; return { el, g }; });
    this.el = h('div.soloist', { 'aria-hidden': 'true' }, h('i.base'), ...this.halves.map(p => p.el));
    this.show('idle0');
  }
  /** The pictures with closed eyes and raised arms. */
  async learn() {
    const pic = Object.assign(new Image(), { src: `assets/pilots/${this.pup.id}-bench.webp` });
    await pic.decode();
    this.pup.view.moods = pic;
    for (const pose of ['cheer0', 'cheer1', 'blink', 'sleep0', 'idle0']) this.pup.show(pose);
    this.key = '';
  }
  /** deg: how far it is folded. The flap turns out of the light, and the print is worn off along the crease. */
  show(pose, deg = 0) {
    const key = `${pose} ${deg > 0}`, n = FRAME * 2, y = this.crease, { style } = this.halves[1].el;
    style.transform = deg ? `perspective(560px) rotateX(${-deg}deg)` : '';
    style.filter = deg ? `brightness(${(1 - deg / 460).toFixed(2)})` : '';
    if (this.key === key) return;
    this.key = key;
    this.pup.show(pose);
    this.halves.forEach(({ g }, i) => {
      g.clearRect(0, 0, n, n);
      if (i) g.drawImage(this.pup.el, 0, 0, n, y + 1, 0, 0, n, y + 1); else g.drawImage(this.pup.el, 0, y, n, n - y, 0, y, n, n - y);
      if (!deg) return;
      g.globalCompositeOperation = 'source-atop';
      const shade = g.createLinearGradient(0, y, 0, i ? y - 150 : y + 90);
      shade.addColorStop(0, i ? '#0f1a1d00' : '#0f1a1d9e'); shade.addColorStop(1, i ? '#0f1a1d3d' : '#0f1a1d00');
      g.fillStyle = shade; g.fillRect(0, 0, n, n);
      g.fillStyle = '#efe3c28c'; g.fillRect(0, i ? y - 3 : y, n, i ? 4 : 2);
      g.globalCompositeOperation = 'source-over';
    });
  }
}

/** The last pack, as it was packed, with its links. */
function lastPack(items) {
  const at = it => { const s = shape(it.id, it.r); return `left:${it.x * CELL}px;top:${it.y * CELL}px;width:${s.w * CELL}px;height:${s.h * CELL}px;z-index:${isBag(it) ? 0 : 1}`; };
  const box = h('div.mini.lastpack', ...items.map(it => {
    const el = h('div.it', { style: at(it) }, ...tiled(it.id, it.r, CELL),
      it.gl?.length > 0 && h('div.gems', { style: socketSpot(it.id, it.r, CELL) }, ...it.gl.map(g => h('i', itemImg(g, 0, CELL * .3)))), it.fl && tastes(it, CELL));
    el.onpointerenter = () => showTip(card(it, { brief: true }), boxOf(box));
    el.onpointerleave = hideTip;
    return el;
  }));
  box.append(h('div.layer', wires(relations(items), CELL, { still: true, gear: items })));
  return box;
}

/** Every round of the run: won, lost or never reached. */
function rounds(run) {
  const won = new Map(run.history.map(r => [r.round, r.win])), of = win => run.history.filter(r => r.win === win).map(r => r.round).join(', ') || 'none';
  return h('div.rounds', h('h3', 'Round by round'), h('div', { role: 'img', 'aria-label': `Rounds won: ${of(true)}. Rounds lost: ${of(false)}.` },
    ...Array.from({ length: R.ROUNDS }, (_, i) => h(`i${won.has(i + 1) ? won.get(i + 1) ? '.won' : '.out' : ''}`, String(i + 1)))));
}

export class Finale extends Show {
  constructor(app) { super(app); this.run = app.run; }

  mount() {
    const { app, run } = this, { still } = app.settings, lost = this.lost = run.phase === 'lost', more = run.phase === 'won';
    const pilot = this.pilot = new Soloist(run.cls), text = SIGN[run.phase];
    this.letters = sign(text, 1240);
    this.beats = -1;

    const set = lost ? [] : [this.harbour()];
    if (lost) this.sheets = this.set('drape-l', 'drape-r', 'valance');
    const { sheets } = this, halves = [layer('panel', 'left'), layer('panel', 'right')];
    this.toss = lost ? [] : FLOWERS.map(([name, x, y, rot], i) => ({ el: layer(name, 'toss'), x, y, rot, at: 24 + i * 5 + i % 3 * 2 }));
    this.bits = lost ? [] : Array.from({ length: 46 }, (_, i) => ({ el: h('i.bit', { style: `background:${COLOURS[i % 5]}` }), x: 90 + (i * 379) % 1420, at: (i * .618) % 1, speed: .13 + i % 4 * .022, spin: 50 + i % 7 * 22 }));
    const boards = [rationCard(run), lastPack(run.items)].map((inner, i) => h(`div.placard.${i ? 'right' : 'left'}`, layer(i ? 'pack' : 'ration'), inner));
    this.boards = boards;

    const words = run.phase === 'done' ? `You reached round ${R.ROUNDS} with ${run.wins} wins. Nobody is left to fight.`
      : more ? 'The ration card is full. You can retire here, or keep fighting stronger builds until round 18.' : `You held out for ${run.round} rounds and won ${run.wins}.`;
    const go = (name, note, act) => h(`button.cut-ticket${more ? '' : '.alone'}`, { onclick: () => { sfx('click'); act(); } }, h('b', name), h('span', note));
    const el = h(`div.screen.theatre.finale${lost ? '.lost' : ''}${still ? '.still' : '.opening'}`,
      ...lost ? halves : set, layer('floor'), sheets['drape-l'], sheets['drape-r'],
      ...lost ? [h('i.p-night'), h('i.p-pool'), h('i.p-cone')] : [],
      ...this.bits.map(b => b.el), ...boards,
      h('h1', { 'aria-label': text }, ...this.letters),
      pilot.el, ...this.toss.map(f => f.el),
      ...lost ? [] : halves, sheets.valance, this.lamps,
      h('div.playbill', h('div', h('h2', CLASSES[run.cls].name), h('p', words)), rounds(run)),
      h('div.tickets',
        more ? go('Keep fighting', 'One spare core comes back', () => { R.survive(run); app.next(); }) : go('New run', 'Pick a pilot', () => app.abandon()),
        more && h('button.cut-stub', { onclick: () => { sfx('click'); app.abandon(); } }, 'Retire')));
    const ready = Promise.all([pilot.learn(), ...[...el.querySelectorAll('.sheet')].map(s => s.decode())]);
    if (still) ready.then(() => this.rest(), () => {});
    this.raise(el, 2600, ready);
  }

  raised() { this.beats = 0; }

  step(t) {
    if (this.beats < 0) { if (this.el.classList.contains('opening')) return; this.beats = DEAF; } // "Reduce motion" was switched off here
    const n = this.beats++;
    this.swing(this.letters, t);
    this.boards.forEach((el, i) => { el.style.rotate = `${(.45 * Math.sin(t * .9 + i * 2.2)).toFixed(2)}deg`; });
    if (this.lost) return this.slump(n);
    this.drift(t);
    this.call(n);
    for (const f of this.toss) this.fly(f, n - f.at);
    for (const b of this.bits) {
      const k = (t * b.speed + b.at) % 1;
      b.el.style.transform = `translate(${(b.x + 26 * Math.sin(k * 11 + b.at * 9)).toFixed(1)}px, ${(40 + k * 600).toFixed(1)}px) rotate(${Math.round(k * b.spin * 9)}deg) scaleY(${Math.cos(k * b.spin * .5).toFixed(2)})`;
    }
  }
  /** Cheers, bows, looks around, and again. */
  call(n) {
    const { pilot } = this, k = (n - 16) % 70;
    const bow = n > 16 && k >= 14 ? BOW[k - 14] || 0 : 0;
    pilot.show(n > 16 && k < 14 ? `cheer${(k >> 1) % 2}` : bow > 20 ? 'sleep0' : k === 40 ? 'blink' : `idle${(n >> 1) % 4}`, bow);
  }
  /** Sways, folds over and stays that way, breathing a little. */
  slump(n) {
    const { pilot } = this, k = n - 20;
    pilot.el.style.rotate = k >= 0 || n < 11 ? '' : `${[2.5, 2.5, -3, -3, 3.5, 3.5, -2, -2, 1][n - 11]}deg`;
    pilot.show(k < -4 ? 'idle0' : 'sleep0', k < 0 ? 0 : SLUMP[k] ?? 62 + 1.6 * Math.sin(n * .11));
    if (k === 3) sfx('drop');
  }
  /** Thrown from the seats: up, over and down on the boards. */
  fly(f, n) {
    const k = Math.max(0, Math.min(1, n / 9)), hop = n > 9 && n < 12 ? 9 : 0, from = f.x + (f.x < MIDDLE ? 130 : -130);
    f.el.style.visibility = n < 0 ? 'hidden' : '';
    f.el.style.transform = `translate(${from + (f.x - from) * k}px, ${960 + (f.y - 960) * k - 1050 * k * (1 - k) - hop}px) rotate(${f.rot + (1 - k) * 420}deg) scale(${1.5 - .5 * k})`;
    if (n === 9) sfx('drop');
  }

  rest() {
    const { pilot } = this;
    for (const el of [...this.letters, ...this.boards]) el.style.rotate = '';
    pilot.el.style.rotate = '';
    pilot.show(this.lost ? 'sleep0' : 'cheer0', this.lost ? 62 : 0);
    if (this.lost) return;
    this.calm();
    for (const f of this.toss) this.fly(f, DEAF);
    this.bits.forEach(b => { b.el.style.transform = `translate(${b.x}px, ${40 + b.at * 600}px) rotate(${b.spin}deg)`; });
  }
  unmount() { hideTip(); super.unmount(); }
}
