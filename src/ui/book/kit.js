// What every page of the storybook uses: the timetable, the sheets, and paper that stands up and lies down.
import { h } from '../dom.js';

// ------------------------------------------------------------------ the timetable, in tenths of a second
export const BEAT = 100; // ms
export const OPEN = 34; // the cover opens
const LONG = [106, 118, 114, 94, 106, 92, 122]; // how long each page stands. It is read aloud, so to speak: first the sentence, then what happens, then a moment to look
export const FOLD = 4, TURN = 14; // a page folds down, its leaf turns
/** Page n stands up at S[n] and folds down at E[n]. Then its leaf turns. In front of the last page the curtain falls instead. */
export const S = [0], E = [0];
LONG.reduce((at, long) => { S.push(at); E.push(at + long); return at + long + FOLD + TURN; }, OPEN + TURN);
export const PAGES = LONG.length, END = E[PAGES];
export const pageAt = b => Math.max(1, S.findLastIndex((_, n) => n && b >= (n === 1 ? 0 : E[n - 1] + FOLD)));

// page 3: the plug goes in, the bread browns, the light runs out along the cable to the bulbs of the theatre
export const CABLE = S[3] + 16, PLUG = S[3] + 32, TOAST = S[3] + 36, DING = S[3] + 46, GLOW = S[3] + 49, BULBS = S[3] + 64, FULL = S[3] + 80;
// page 7: the bulbs go out again, from both ends, the last one in the middle. A moment of darkness, and the curtain falls, slowly; it opens on the title
export const FALL = 18, SHUT = END - FALL - 4, DYING = S[7] + 30, LAST = SHUT - 14;
export const BULB = 33, inward = i => Math.max(0, Math.min(i, 32 - i)), lights = i => BULBS + Math.round(inward(i) * (FULL - BULBS) / 16), dies = i => i === 16 ? LAST : DYING + Math.round(inward(i) * (LAST - 9 - DYING) / 15); // a wide window has more of them, before 0 and after 32
export const BANG = S[6] + 60; // the machine on page 6 salutes

export const TEXT = [ // page, beats after it stands up, what the book says
  [1, 12, 'Once there was a tortoise whose shell was made of bread.'],
  [2, 8, 'Every day the town cut its slices. Every night they grew back.'],
  [3, 12, 'A thing that never runs out can do more than feed you.'],
  [4, 8, 'So they made more, and nobody was ever hungry, or cold, or in the dark.'],
  [5, 8, 'Best of all, it could think. Show it a ship, and it would find the ship.'],
  [6, 8, 'Food, fuel and a pilot, all in one!'],
  [7, 12, 'The war lasted until there was no one left to feed.'],
];
const WORD = 3;
/** The beat in which word i of page n is said; without i, the one in which all is said. */
export const says = (n, i) => { const [, from, text] = TEXT[n - 1]; return S[n] + from + (i ?? text.split(' ').length) * WORD; };

// ------------------------------------------------------------------ the sheets
const each = (names, size) => Object.fromEntries(names.map(n => [n, size]));
/** Width, height and number of frames of the sheets in assets/book. */
export const SIZE = {
  wall: [1680, 860], 'drape-l': [300, 860], 'drape-r': [300, 860], cover: [1440, 640], page: [1400, 630], ground: [1380, 170], lip: [1340, 130], front: [740, 770],
  land: [1440, 500], clouds: [1440, 620], dusk: [1440, 620], bushes: [1440, 320], white: [340, 320, 6], gold: [340, 320, 6], slice: [245, 245], knife: [80, 670], butter: [110, 120, 3], socket: [60, 60], plug: [100, 60],
  home0: [310, 280], home1: [270, 220], home2: [270, 220], home3: [320, 300], field0: [220, 216], field1: [220, 216], dish: [100, 50],
  bottle: [130, 280, 2], can: [130, 210, 2], shaker: [110, 200, 2], clock: [130, 290, 2], grater: [150, 270, 2], houses0: [230, 140, 2], houses1: [230, 140, 2],
  tram: [200, 140, 2], bridge: [476, 132], wheel: [220, 220, 2], gondola: [50, 56, 2], stand: [180, 184], lamp: [70, 226, 2], clamp: [48, 40], bulb: [40, 40, 2], board: [380, 110], slip: [280, 110], spark: [140, 80],
  ...each([0, 1, 2, 3, 4, 5].flatMap(i => ['v' + i, 'w' + i]), [200, 270]),
  dial: [520, 520], ring: [640, 580], bank: [1440, 360], town: [290, 274], doze: [340, 320, 2], stitch: [245, 245], zed: [74, 70],
  cell: [112, 116, 2], pets: [120, 104, 6], skyline: [960, 180], ladder: [120, 280], clerk0: [200, 270], clerk1: [200, 270], battery: [320, 110], brains: [310, 110],
  munch: [340, 320], wise: [340, 320, 6], prof: [200, 270, 2], coast: [1440, 480], cards: [360, 170], globe: [210, 200], easel: [160, 220, 3], target: [440, 440], warship: [456, 296], waves: [480, 130], blast: [200, 200], biscuit: [60, 52],
  legs: [740, 270], cabin: [248, 186], hull: [540, 320], dome: [560, 270], plates: [700, 230], cannon: [530, 350], guard: [320, 440], door: [136, 184], flag: [80, 100, 3], plane: [130, 100], bunt: [420, 90], pilot: [300, 110],
  ash: [1440, 620], rubble: [1440, 340], cap: [156, 88], scarf: [152, 92],
};
export const OLD = { rays: [1140, 1140], sun: [400, 400], floor: [1680, 330], valance: [1680, 130], panel: [860, 850], puff: [90, 90] }; // from the title

/** Between the stops [beat, value], in a straight line. */
export const key = (b, ...stops) => {
  if (b <= stops[0][0]) return stops[0][1];
  for (let i = 1; i < stops.length; i++) if (b < stops[i][0]) { const [a, u] = stops[i - 1], [c, v] = stops[i]; return u + (v - u) * (b - a) / (c - a); }
  return stops.at(-1)[1];
};
/** One picture after another, the last one stays. */
export const run = (list, t) => list[Math.max(0, Math.min(list.length - 1, t))];
export const chance = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/** Up and down again in `long` beats, a few times. */
export const hop = (b, from, high = 14, times = 1, long = 5) => { const t = b - from; return t < 0 || t >= times * long ? 0 : -high * Math.sin(Math.PI * (t % long) / long); };

/** Writes a style only if it changes. */
export const put = (el, styles) => { const old = el.now ??= {}; for (const k in styles) if (old[k] !== styles[k]) el.style[k] = old[k] = styles[k]; };
export const show = (el, on) => put(el, { display: on ? '' : 'none' });
export const frame = (el, k) => put(el, { backgroundPosition: `${k * 100 / (el.frames - 1)}% 0` });

/** One sheet at a place on the stage, or in the piece it belongs to. wide: smaller or larger than it was made. */
export function cut(name, x = 0, y = 0, k = 0, wide = 0) {
  const [w, tall, n = 1] = SIZE[name] || OLD[name], s = wide ? wide / w : 1;
  const el = h('div.cut', { style: `left:${x}px;top:${y}px;width:${w * s}px;height:${tall * s}px;background-image:url(assets/${SIZE[name] ? 'book' : 'title'}/${name}.webp);background-size:${n * 100}% 100%` });
  el.frames = n;
  if (n > 1) frame(el, k);
  return el;
}
/** Seen in a mirror. */
export const flipped = el => { el.style.scale = '-1 1'; return el; };

const svg = (tag, props) => { const el = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const k in props) el.setAttribute(k, props[k]); return el; };
export const net = () => svg('svg', { viewBox: '0 0 1600 900', class: 'cable' });
export const stroke = (to, d, colour, width, shift) => { const p = svg('path', { d, pathLength: 100, stroke: colour, 'stroke-width': width, transform: shift ? `translate(${shift})` : '' }); to.append(p); return p; };
/** A black cable with its shadow and a glint, and the light that can run through it. */
export const cable = (to, d) => [stroke(to, d, '#0d1a1a59', 11, '4 6'), stroke(to, d, '#17100c', 11), stroke(to, d, '#4a4038', 7), stroke(to, d, '#85745f', 1.6, '-1 -1.5')];
export const light = (to, d) => [stroke(to, d, '#ffb52e', 9), stroke(to, d, '#fff3bd', 4)];

// ------------------------------------------------------------------ paper that stands up
export const RISE = [-84, -54, -20, 10, -5, 0], DROP = [-14, -42, -72, -86];
const SWAY = [0, .5, .2, -.4, -.6, 0, .4, -.3];
/** Something that stands up from the page at beat `from`, and lies down again when the page is done. move(b) gives [x, y, turn, size]. */
class Pop {
  constructor(x, y, w, tall, from, to, ...kids) {
    Object.assign(this, { from, to, seed: Math.round(x + y), loose: 1, sound: 'pop' });
    this.el = h('div.popup', { style: `left:${x}px;top:${y}px;width:${w}px;height:${tall}px` }, ...kids);
  }
  draw(b, still) {
    const up = b >= this.from && b < this.to + DROP.length;
    show(this.el, up);
    if (!up) return;
    const tip = b >= this.to ? DROP[b - this.to] : run(RISE, b - this.from);
    const [x = 0, y = 0, r = 0, s = 1] = this.move?.(b) || [];
    const sway = still ? 0 : SWAY[(Math.floor(b / 3) + this.seed) % SWAY.length] * .7 * this.loose;
    put(this.el, { transform: `perspective(1200px) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotateX(${tip}deg) rotate(${(r + sway).toFixed(2)}deg)${s === 1 ? '' : ` scale(${s.toFixed(3)})`}` });
  }
}

/** Everything that stands on page n. It is only drawn while its page is open. */
export class Page {
  constructor(n, still) {
    Object.assign(this, { n, still, S: S[n], E: E[n], from: n === 1 ? 0 : E[n - 1] + FOLD, to: n === PAGES ? Infinity : E[n] + FOLD, pops: [], jobs: [] });
    this.el = h('div.pops'); // on the book
    this.sign = h('div.pops'); // the board with the word, in front of the cable
    this.glow = h('div.all'); // light, which no dusk makes darker
  }
  add(...els) { this.el.append(...els); return els[0]; }
  job(f) { this.jobs.push(f); }
  every(el, f) { this.jobs.push(b => f(el, b)); return el; }
  /** t: beats after the page opens. */
  pop(x, y, w, tall, t, ...kids) { const p = new Pop(x, y, w, tall, this.S + t, this.E, ...kids); this.pops.push(p); this.el.append(p.el); return p; }
  /** The same for a single sheet. */
  stand(name, x, y, t, wide = 0, k = 0) { const [w, tall] = SIZE[name], s = wide ? wide / w : 1; return this.pop(x, y, w * s, tall * s, t, cut(name, 0, 0, k, wide)); }
  /** Smoke out of something. */
  puffs(x, y, from, to, size) {
    for (let i = 0; i < 3; i++) this.add(this.every(cut('puff', x - 45, y - 60), (el, b) => {
      const t = (b - from + i * 6) % 18, on = b >= from + (2 - i) * 6 && b < to; show(el, on);
      if (on) put(el, { transform: `translate(${(t * .9 + 3 * Math.sin(t / 2 + i)).toFixed(1)}px, ${(-t * 3.6).toFixed(1)}px) scale(${(size * (.35 + t * .045)).toFixed(2)})`, opacity: t > 13 ? ((18 - t) / 5).toFixed(2) : '1' });
    }));
  }
  /** Light around a place. on(b): how much, from 0 to 1. */
  halo(x, y, r, power, on) { this.glow.append(this.every(h('div.halo', { style: `left:${x - r}px;top:${y - r}px;width:${2 * r}px;height:${2 * r}px` }), (el, b) => put(el, { opacity: (on(b) * power).toFixed(2) }))); }
  /** A sheet with its lights off, and on top of it the same with its lights on. */
  lamps(name, on, wide = 0) { const lit = cut(name, 0, 0, 1, wide); lit.classList.add('lit'); return [cut(name, 0, 0, 0, wide), this.every(lit, (el, b) => put(el, { opacity: on(b) ? 1 : 0 }))]; }
  /** How far something that slides up behind the ground, t beats after the page opens, is still down. It goes down again with the page. */
  low(b, t = 0) { return b >= this.E ? run([30, 100, 190, 270], b - this.E) : run([270, 150, 60, -10, 5, 0], b - this.S - t); }
  /** Hills and bushes behind the ground. */
  behind(name, x, y) { this.add(h('div.view', this.every(cut(name, x, y), (el, b) => { show(el, b >= this.S); put(el, { transform: `translateY(${this.low(b)}px)` }); }))); this.ground(); }
  /** The ground of the page once more, in front of what slides up behind it. Not before the leaf has come to rest: it would lie on top of it. */
  ground() { this.add(this.every(cut('ground', 110, 560), (el, b) => show(el, b >= this.S))); }
  /** The board under the tortoise. The words in `old` are stuck over FOOD already; `word` is slapped on t beats after the page opens. */
  board(from, old = [], word, t) {
    const at = this.S + t, slips = [...old, word].filter(Boolean).map((name, i) => { const el = cut(name, (380 - SIZE[name][0]) / 2, -5), r = [-4, 3, -3, 2][i]; if (name !== word) { el.style.rotate = `${r}deg`; return el; }
      return this.every(el, (e, b) => { show(e, b >= at); put(e, { transform: b === at ? 'rotate(9deg) scale(1.5)' : b === at + 1 ? `rotate(${r - 3}deg) scale(.95)` : `rotate(${r}deg)` }); }); });
    const p = this.pop(610, 612, 380, 110, from, cut('board'), ...slips);
    p.sound = 'thud';
    if (word) p.move = b => [0, b === at + 1 ? 5 : 0];
    this.sign.append(p.el);
    return p;
  }
  /** Paper snow. */
  confetti(at, n, seed = 0) {
    if (this.still) return;
    for (let i = 0; i < n; i++) { const [p, q, r] = [i, i + 60, i + 130].map(k => chance(k + seed));
      this.sign.append(this.every(h('div.cut', { style: `left:${80 + 1440 * p}px;top:60px;width:${10 + 8 * q}px;height:${8 + 9 * r}px;background:${['#e9c04a', '#c6422f', '#f4e8c6', '#3f8078', '#e78a35'][i % 5]}` }), (el, b) => {
        const t = b - at - q * 14, on = t > 0 && t < 50; show(el, on);
        if (on) put(el, { transform: `translate(${(14 * Math.sin(t / 3 + 9 * r)).toFixed(1)}px, ${(t * (10 + 7 * r)).toFixed(1)}px) rotate(${Math.round(t * 23 * (q - .5) + 90 * r)}deg) scaleY(${(.35 + .65 * Math.abs(Math.cos(t / 2 + p * 9))).toFixed(2)})` });
      })); }
  }
  draw(b) {
    const on = b >= this.from && b < this.to;
    show(this.el, on); show(this.sign, on); show(this.glow, on && b <= this.E); // the lights go out as the page folds
    if (!on) return;
    for (const p of this.pops) p.draw(b, this.still);
    for (const f of this.jobs) f(b);
  }
}
