// What moves in the shop room: food on its rail, signs on their chains, the grinder, and the crumbs, dust and scrap that fly about.
// The pictures come from tools/blender/mech/room.py, what is paper from tools/blender/paper_title.py (placed by shop.css). With "Reduce motion" on, nothing here moves by itself.
import { h, boxOf, stage } from './dom.js';
import { tiled } from './art.js';
import { shape } from '../core/grid.js';
import { sfx } from './sound.js';
import { toss } from './flight.js';
import { Rat } from './rat.js';
import { Butterfly } from './shop.js';

const RAIL = 252, FOOD = { ham: 752, garlic: 806, chilli: 862 }; // where the hooks are
const MILL = { x: 1086, y: 676, w: 236, turns: 8 }, MOUTH = { x: 1204, y: 708 }, SPOUT = { x: 1204, y: 846 }, FLOOR = 872;
const PAPER = ['#c9332c', '#ffd35f', '#5d938a', '#f6ecd0', '#e47a38', '#a07cc4']; // the colours of the title screen
const rnd = (a, b) => a + Math.random() * (b - a);

/** Something that hangs. It swings from side to side, and it can be pulled down. */
class Swing {
  constructor(box, { beat, idle, reach, push, drag = .9 }) { Object.assign(this, { box, idle, reach, push, drag, w: beat * Math.PI * 2, at: Math.random() * 9, a: 0, v: 0, y: 0, vy: 0, held: false }); }
  step(dt) {
    this.at += dt;
    this.v += (-this.w * this.w * this.a - this.drag * this.v) * dt; this.a += this.v * dt;
    this.vy += (520 * ((this.held ? 9 : 0) - this.y) - 13 * this.vy) * dt; this.y += this.vy * dt;
  }
  show(still) {
    if (!this.el) return;
    const wind = this.idle * Math.sin(this.at * this.w) * (.65 + .35 * Math.sin(this.at * .37));
    this.el.style.transform = still ? (this.held ? 'translateY(5px)' : '') : `translateY(${this.y.toFixed(2)}px) rotate(${(wind + this.reach * Math.tanh(this.a / this.reach)).toFixed(3)}deg)`;
  }
}

/** For shop.css: cuts a picture out of cream card with a margin, the edge of the card and a shadow. Its own soft shadow is left out. */
/** The card behind an offer says how rare it is, in the colours of the pennants above the shelves (tools/blender/paper_title.py). u has no pennant. */
export const BACKING = { c: '#b9d8c5', r: '#4f9c98', e: '#a67fca', l: '#f7a534', g: '#ec6a35', u: '#ffe03a' };
const dark = c => `#${c.match(/\w\w/g).map(x => Math.round(parseInt(x, 16) * .56).toString(16).padStart(2, '0')).join('')}`;
/** Cut wider than the offer's own card, by hand, from paper with a grain. */
const backing = ([k, c]) => `<filter id="back-${k}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
<feComponentTransfer in="SourceAlpha"><feFuncA type="linear" slope="6" intercept="-3.6"/></feComponentTransfer><feMorphology operator="dilate" radius="5"/><feGaussianBlur stdDeviation="5.5"/><feComponentTransfer result="wide"><feFuncA type="linear" slope="14" intercept="-1.6"/></feComponentTransfer>
<feTurbulence type="fractalNoise" baseFrequency=".018" seed="8" result="hand"/><feDisplacementMap in="wide" in2="hand" scale="9" xChannelSelector="R" yChannelSelector="G" result="cut"/>
<feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="3" seed="3" result="grain"/><feDiffuseLighting in="grain" surfaceScale=".4" diffuseConstant="1.15" lighting-color="${c}"><feDistantLight azimuth="235" elevation="60"/></feDiffuseLighting><feComposite in2="cut" operator="in" result="card"/>
<feFlood flood-color="${dark(c)}"/><feComposite in2="cut" operator="in"/><feOffset dx="1.4" dy="2" result="edge"/>
<feFlood flood-color="#0a1416" flood-opacity=".6"/><feComposite in2="cut" operator="in"/><feGaussianBlur stdDeviation="2.4"/><feOffset dx="4" dy="5" result="shadow"/>
<feMerge><feMergeNode in="shadow"/><feMergeNode in="edge"/><feMergeNode in="card"/></feMerge></filter>`;
const CUT = `<svg width="0" height="0" style="position:absolute"><filter id="cut-card" x="-30%" y="-30%" width="165%" height="170%" color-interpolation-filters="sRGB">
<feComponentTransfer in="SourceAlpha" result="solid"><feFuncA type="linear" slope="6" intercept="-3.6"/></feComponentTransfer><feComposite in="SourceGraphic" in2="solid" operator="in" result="print"/>
<feGaussianBlur in="solid" stdDeviation="2.3"/><feComponentTransfer result="wide"><feFuncA type="linear" slope="14" intercept="-.8"/></feComponentTransfer>
<feFlood flood-color="#f6ecd0"/><feComposite in2="wide" operator="in" result="card"/><feFlood flood-color="#8d7a55"/><feComposite in2="wide" operator="in"/><feOffset dx="1.2" dy="1.8" result="edge"/>
<feFlood flood-color="#0a1416" flood-opacity=".62"/><feComposite in2="wide" operator="in"/><feGaussianBlur stdDeviation="2"/><feOffset dx="4" dy="5" result="shadow"/>
<feMerge><feMergeNode in="shadow"/><feMergeNode in="edge"/><feMergeNode in="card"/><feMergeNode in="print"/></feMerge></filter>
<filter id="ink"><feTurbulence type="fractalNoise" baseFrequency=".35" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 4.6" result="worn"/><feComposite in="SourceGraphic" in2="worn" operator="in"/></filter>${Object.entries(BACKING).map(backing).join('')}</svg>`; // ink: the stamp has not taken everywhere
/** One small piece of everything the shop filters, too faint to see. The graphics card builds a filter when it is first drawn, which stops
    the picture for half a second; with this it happens while the first curtain is still shut. */
export function primer() {
  const el = h('div.primer', { 'aria-hidden': 'true' }, ...['url(#cut-card)', 'url(#back-c)', 'url(#ink)', 'drop-shadow(3px 5px 3px #160d08b0)', 'brightness(1.18) drop-shadow(0 3px 4px #000a)', 'grayscale(.75) drop-shadow(0 0 2px #101a1d)', 'brightness(.84) sepia(.12) drop-shadow(0 3px 3px #000a)'].map(filter => h('i', { style: `filter:${filter}` }, h('b'))));
  el.insertAdjacentHTML('beforeend', CUT);
  return el;
}

export class Room {
  /** @param still says whether motion is reduced */
  constructor(still) {
    this.still = still; this.t = 0; this.bits = []; this.due = []; this.spin = 0; this.phase = 0; this.heat = 0; this.busy = 0; this.steam = 0;
    this.swings = { fight: new Swing({ x: 700, y: 0, w: 216, h: 156 }, { beat: .62, idle: .4, reach: 4, push: .05 }), restock: new Swing({ x: 990, y: 42, w: 236, h: 202 }, { beat: .72, idle: .8, reach: 9, push: .1 }) };
    const food = Object.entries(FOOD).map(([name, x], i) => {
      const s = this.swings[name] = new Swing({ x: x - 26, y: RAIL, w: 52, h: 134 }, { beat: [.78, .92, 1.02][i], idle: [1.5, 2, 2.3][i], reach: 26, push: 1, drag: .75 });
      return s.el = h(`div.hung.hung-${name}`, { style: `left:${x - 50}px;top:${RAIL - 8}px` });
    });
    this.mill = h('div.mill'); this.needle = h('div.needle');
    this.el = h('div.room', { 'aria-hidden': 'true' }, h('i.awning'), h('i.sheet-paper'), h('i.memo-paper'), ...food, this.needle, this.mill);
    this.el.insertAdjacentHTML('afterbegin', CUT);
    this.maw = h('div.maw'); this.air = h('canvas.air');
    this.rat = new Rat(this); this.bite = null; // bite: what else happens when the rollers catch something
    this.butterfly = new Butterfly();
    this.front = h('div.front', { 'aria-hidden': 'true' }, ...this.rat.view, this.maw, this.air, this.butterfly.el);
    this.puff = h('canvas', { width: 32, height: 32 }); // one soft cloud, for dust
    const g = this.puff.getContext('2d'), soft = g.createRadialGradient(16, 16, 0, 16, 16, 16);
    soft.addColorStop(0, '#d8c39a'); soft.addColorStop(.45, '#d8c39a80'); soft.addColorStop(1, '#d8c39a00'); g.fillStyle = soft; g.fillRect(0, 0, 32, 32);
    this.coin = new Image(); this.coin.src = 'assets/mechs/pack/icon-scrap.webp';
  }

  /** The signs and the grinder's words are drawn again with the rest of the screen. Only the plate in a button swings: what you click stays where it is. */
  bind({ fight, restock, chute }) {
    this.swings.fight.el = fight; this.swings.restock.el = restock; this.chute = chute;
    Object.values(this.swings).forEach(s => s.show(this.still()));
    chute.style.setProperty('--heat', this.heat.toFixed(2));
  }

  // ---------------------------------------------------------------- pushes
  hold(name) { this.swings[name].held = true; }
  release() { Object.values(this.swings).forEach(s => { s.held = false; }); }
  /** A tug at a chain. */
  yank(name, k = 1) { const s = this.swings[name]; s.vy += 230 * k; s.v += rnd(14, 24) * k * (Math.random() < .5 ? -1 : 1); }
  /** Something heavy came down: everything that hangs trembles. */
  thump(k = 1) { for (const s of Object.values(this.swings)) s.v += rnd(-1, 1) * k * s.idle * 11; }
  /** The pointer went from one place to another, and brushed what hangs there. */
  brush(was, p, k = 1) {
    for (const s of Object.values(this.swings)) {
      const b = s.box;
      if (p.x > b.x && p.x < b.x + b.w && p.y > b.y && p.y < b.y + b.h) s.v -= Math.max(-40, Math.min(40, p.x - was.x)) * s.push * k;
    }
  }

  // ---------------------------------------------------------------- the frame
  later(ms, fn) { this.due.push({ at: this.t + ms / 1000, fn }); }

  /** @param want how the grinder is used: 0 not, 1 looked at, 2 gear is in hand, 3 gear is held over it */
  tick(dt, want, mouse) {
    dt = Math.min(dt, .05); this.t += dt;
    const still = this.still(), on = this.t < this.busy;
    const now = this.due.filter(d => this.t >= d.at);
    this.due = this.due.filter(d => this.t < d.at);
    now.forEach(d => d.fn()); // which may call later() again
    if (!still) this.butterfly.step(dt, mouse);
    if (still !== this.quiet) this.el.classList.toggle('still', this.quiet = still);
    for (const s of Object.values(this.swings)) { if (!still) for (let i = 0; i < 3; i++) s.step(dt / 3); s.show(still); }
    const speed = still ? 0 : on ? 210 : [0, 14, 7, 52][want], heat = on ? 1 : [0, .45, .6, 1][want]; // pictures in a second
    this.spin += (speed - this.spin) * Math.min(1, dt * (speed > this.spin ? 9 : 2.2)); // it takes a while to run down
    if (this.spin < .4 && !speed) this.spin = 0;
    const was = this.heat;
    this.heat += (heat - this.heat) * Math.min(1, dt * 9);
    if (Math.abs(heat - this.heat) < .01) this.heat = heat;
    if (this.heat !== was) this.chute?.style.setProperty('--heat', this.heat.toFixed(2));
    if (this.spin) { this.phase = (this.phase + this.spin * dt) % MILL.turns; this.mill.style.backgroundPositionX = `${-Math.floor(this.phase) * MILL.w}px`; }
    this.mill.style.transform = on && !still ? `translate(${rnd(-.8, .8).toFixed(1)}px,${rnd(-.8, .8).toFixed(1)}px)` : '';
    this.steam += ((on ? .95 : .38 + this.spin / 200) - this.steam) * Math.min(1, dt * 3);
    this.needle.style.transform = `rotate(${(-200 + 230 * this.steam + (still ? 0 : Math.sin(this.t * 7) * Math.sin(this.t * 1.7) * 3 + (on ? rnd(-6, 6) : 0))).toFixed(1)}deg)`;
    this.rat.tick(dt);
    this.fly(dt);
  }

  // ---------------------------------------------------------------- what flies about
  crumbs(x, y, n, colours, { up = 420, wide = 210 } = {}) {
    if (this.still()) return;
    for (let i = 0; i < n; i++) this.bits.push({ x: x + rnd(-1, 1) * 10, y, vx: rnd(-wide, wide), vy: -rnd(up * .3, up), a: rnd(0, 6), va: rnd(-14, 14), r: rnd(3, 8), c: colours[Math.floor(Math.random() * colours.length)], t: 0, len: rnd(.6, 1.1) });
  }
  dust(x, y, w, n = 7) {
    if (this.still()) return;
    for (let i = 0; i < n; i++) { const s = rnd(-1, 1); this.bits.push({ dust: true, x: x + s * w / 2, y, vx: s * rnd(30, 90), vy: -rnd(6, 34), r: rnd(12, 24), t: 0, len: rnd(.35, .6) }); }
  }
  sparks(x, y, n = 16, colour = '#ffe14d') {
    if (this.still()) return;
    for (let i = 0; i < n; i++) { const a = rnd(0, Math.PI * 2), v = rnd(90, 330); this.bits.push({ spark: true, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, c: colour, t: 0, len: rnd(.3, .6) }); }
  }
  /** Scraps of coloured paper, that flutter down. */
  confetti(x, y, n, { colours = PAPER, up = 330, wide = 150 } = {}) {
    if (this.still()) return;
    for (let i = 0; i < n; i++) this.bits.push({ paper: true, x: x + rnd(-1, 1) * 24, y, vx: rnd(-wide, wide), vy: -rnd(up * .45, up), a: rnd(0, 6), va: rnd(-5, 5), at: rnd(0, 6), r: rnd(4, 8), c: colours[i % colours.length], t: 0, len: rnd(1.5, 2.6) });
  }
  /** Somebody sleeps here. */
  snore(x, y) { if (!this.still()) this.bits.push({ z: true, x, y, r: rnd(24, 34), at: rnd(0, 6), t: 0, len: 2.4 }); }
  /** Scrap on its way from one place to another. */
  coins(n, from, to, { gap = 45, len = .55, high = 150 } = {}) {
    if (this.still()) return;
    for (let i = 0; i < Math.min(n, 9); i++) this.bits.push({ coin: true, from: { x: from.x + rnd(-14, 14), y: from.y + rnd(-6, 6) }, to, high: high * rnd(.7, 1.2), a: rnd(0, 6), va: rnd(-10, 10), t: -i * gap / 1000, len });
  }

  fly(dt) {
    if (!this.bits.length) { if (this.drawn) { this.air.width = this.air.width; this.drawn = false; } return; }
    const el = this.air, k = Math.max(1, Math.min(2, stage().getBoundingClientRect().width / 1600 * devicePixelRatio)), g = this.drawn ? el.getContext('2d') : (el.width = 1600 * k, el.height = 900 * k, el.getContext('2d'));
    this.drawn = true;
    g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, 1600, 900);
    for (const b of this.bits) {
      const u = (b.t += dt) / b.len;
      if (u < 0) continue;
      if (b.coin) {
        const e = Math.min(1, u) ** 1.5, x = b.from.x + (b.to.x - b.from.x) * e, y = b.from.y + (b.to.y - b.from.y) * e - b.high * 4 * u * (1 - u);
        if (u >= 1) { sfx('coin'); continue; }
        g.save(); g.translate(x, y); g.rotate(b.a + b.va * b.t); g.drawImage(this.coin, -13, -13, 26, 26); g.restore();
        continue;
      }
      if (b.z) {
        const s = Math.floor(b.t * 10) / 10 / b.len, x = b.x + s * 34 + Math.sin(b.at + s * 7) * 7, y = b.y - s * 78; // a letter of card, in steps
        g.save(); g.translate(x, y); g.rotate(.22 * Math.sin(b.at + s * 9)); g.font = `${b.r * Math.min(1, s * 5, (1 - s) * 5)}px Scissor`; g.lineJoin = 'round';
        g.fillStyle = '#0a141690'; g.fillText('Z', 3, 4); g.lineWidth = 5; g.strokeStyle = '#8d7a55'; g.strokeText('Z', 1, 1.5); g.strokeStyle = '#f6ecd0'; g.strokeText('Z', 0, 0); g.fillStyle = '#5d938a'; g.fillText('Z', 0, 0); g.restore();
        continue;
      }
      if (b.paper) { // falls slowly, swings from side to side and shows its two sides in turn; like all paper here it moves in steps and doesn't fade
        b.vx *= 1 - 1.6 * dt; b.vy += (b.vy < 0 ? 620 : 260) * dt; b.vy = Math.min(b.vy, 135);
        b.x += (b.vx + 46 * Math.cos(b.at + b.t * 5)) * dt; b.y += b.vy * dt;
        if (b.y > FLOOR) { b.y = FLOOR; b.vx = 0; b.lies ??= b.t; }
        const s = Math.floor((b.lies ?? b.t) * 10) / 10, k = Math.min(1, (1 - u) * 6);
        g.save(); g.translate(b.x, b.y); g.rotate(b.a + b.va * s); g.scale(k, k * (.25 + .75 * Math.abs(Math.cos(b.at + s * 6))));
        g.fillStyle = '#0a141670'; g.fillRect(-b.r + 1.5, -b.r * .6 + 2.5, b.r * 2, b.r * 1.2); g.fillStyle = b.c; g.fillRect(-b.r, -b.r * .6, b.r * 2, b.r * 1.2); g.restore();
        continue;
      }
      b.x += b.vx * dt; b.y += b.vy * dt;
      g.globalAlpha = Math.max(0, Math.min(1, (1 - u) * (b.dust ? .42 : 2.5)));
      if (b.dust) { const r = b.r * (1 + u); g.drawImage(this.puff, b.x - r, b.y - r, r * 2, r * 2); } else if (b.spark) {
        b.vx *= 1 - 3 * dt; b.vy *= 1 - 3 * dt;
        g.strokeStyle = b.c; g.lineWidth = 2.5; g.beginPath(); g.moveTo(b.x, b.y); g.lineTo(b.x - b.vx * .045, b.y - b.vy * .045); g.stroke();
      } else {
        b.vy += 1500 * dt;
        if (b.y > FLOOR && b.vy > 0) { b.y = FLOOR; b.vy *= -.3; b.vx *= .5; b.va *= .4; }
        const a = b.a += b.va * dt, r = b.r;
        g.fillStyle = b.c; g.beginPath(); // an uneven bit with four corners
        [1, .7, 1.1, .6].forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](b.x + Math.cos(a + i * 1.57) * r * q, b.y + Math.sin(a + i * 1.57) * r * q)); g.fill();
      }
      g.globalAlpha = 1;
    }
    this.bits = this.bits.filter(b => b.t < b.len);
  }

  // ---------------------------------------------------------------- the grinder
  /** Sold gear falls between the rollers. `from` is where its middle was seen, `to` where the scrap goes. Returns when the scrap is there, in milliseconds. */
  grind(it, from, worth, to) {
    if (this.still()) return 0;
    const s = shape(it.id, it.r), w = s.w * from.cell, ht = s.h * from.cell, k = Math.min(1, 156 / w, 230 / ht);
    const el = h('div.meal', { style: `left:${MOUTH.x - w / 2}px;top:${MOUTH.y - ht / 2}px;width:${w}px;height:${ht}px` }, ...tiled(it.id, it.r, from.cell));
    const rest = -ht * k / 2 - 4, { frames, land } = toss({ dx: from.x - MOUTH.x, dy: from.y - MOUTH.y - rest }, { lift: 46, spin: 10, pull: 9000, stop: true });
    this.front.prepend(el);
    const fall = frames.map(({ transform, offset }) => ({ offset, transform: `translateY(${rest}px) ${transform} scale(${1 - (1 - k) * offset})` }));
    const eat = 340 + ht * k * 1.5, n = Math.round(eat / 38);
    el.animate(fall, { duration: land, fill: 'forwards' }).onfinish = () => {
      this.maw.append(el); // from here on the rollers hide what is below them
      this.busy = this.t + eat / 1000 + .12; this.spin = Math.max(this.spin, 120);
      sfx('grind'); this.thump(.8); this.rat.scare(); this.bite?.(it);
      const colours = tints(el.querySelector('img'));
      for (let i = 0; i < n; i++) this.later(i * 38, () => { this.crumbs(MOUTH.x + rnd(-.5, .5) * w * k, MOUTH.y - 2, 2, colours); if (i % 3 === 0) this.crumbs(SPOUT.x + rnd(-24, 24), SPOUT.y, 1, colours, { up: 60, wide: 70 }); });
      el.animate(Array.from({ length: n + 1 }, (_, i) => ({ transform: `translate(${(i % 2 ? 3 : -3) * (i < n)}px,${rest + (ht * k + 14) * (i / n) ** 1.15}px) rotate(${(i % 2 ? 2.4 : -2.4) * (i > 0)}deg) scale(${k})` })), { duration: eat, fill: 'forwards' }).onfinish = () => el.remove();
      this.later(eat * .35, () => this.confetti(MOUTH.x, MOUTH.y - 14, 12 + s.w * s.h * 3));
      this.later(eat + 500, () => this.rat.feed(colours));
      this.later(eat * .55, () => this.coins(worth, SPOUT, to, { high: 210, len: .6 }));
    };
    return land + eat * .55 + 600;
  }
}

const seen = new Map();
/** A few colours out of a picture. */
function tints(img) {
  if (seen.has(img.src)) return seen.get(img.src);
  const out = [], n = 10;
  if (img.complete && img.naturalWidth) {
    const c = h('canvas', { width: n, height: n }), g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, 0, 0, n, n);
    const d = g.getImageData(0, 0, n, n).data;
    for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) out.push(`rgb(${d[i]},${d[i + 1]},${d[i + 2]})`);
  }
  if (!out.length) return ['#8a8f88', '#c9a25e', '#7a4a32'];
  seen.set(img.src, out);
  return out;
}

/** The middle of an element. */
export const middle = el => { const b = boxOf(el); return { x: b.x + b.w / 2, y: b.y + b.h / 2 }; };
