// Small paper things of the shop that tell how the run goes: a string of flags, one for each win, and the stamp of the last battle.
import { h, stage } from './dom.js';

// ---- every picture that only the style sheet uses. A missing one leaves a gap
const PICTURES = ['backdrops/shop', 'backdrops/shop-mill', ...['awning', 'sign', 'restock', 'tag', 'half', 'salvage', 'sheet', 'memo', 'leaf', 'pennants', 'stub', 'ham', 'garlic', 'chilli', 'bubble', 'moods', 'wins', 'won', 'butterfly', 'sold', 'plaster', 'merge', 'merge-pin'].map(n => `title/${n}`)];
let pictures;
/** Downloads them while the title is on. */
export const fetchShop = () => pictures ??= [...PICTURES, ...stage().matches('.snug') ? [] : ['left', 'right', 'above', 'below'].map(n => `backdrops/shop-${n}`)].map(n => Object.assign(new Image(), { src: `assets/${n}.webp` }));
/** Unpacks them just before the shop is shown: the big ones take a sixth of a second, which would be seen. Nobody waits longer than a second for it. */
export const unpackShop = () => Promise.race([Promise.all(fetchShop().map(el => el.decode().catch(() => {}))), new Promise(done => setTimeout(done, 1000))]);

const SAG = 15, FLAGS = 10, WIDE = 240; // as in flag_at() in tools/blender/paper_title.py

export function winFlags(wins) {
  const n = Math.min(FLAGS, wins);
  return h('div.wins', { role: 'img', 'aria-label': `${wins} of ${FLAGS} wins` }, ...Array.from({ length: n }, (_, i) => {
    const t = (i + .5) / FLAGS, lean = Math.atan(SAG * 4 * (1 - 2 * t) / WIDE) * 180 / Math.PI;
    return h('i.won', { style: `left:${(WIDE * t - 10).toFixed(1)}px;top:${(2 + SAG * 4 * t * (1 - t)).toFixed(1)}px;rotate:${lean.toFixed(1)}deg;background-position:${i % 3 * 50}% 0` });
  }));
}

export function stamp(run) {
  const last = run.history.at(-1);
  return last ? h(`div.stamp${last.win ? '' : '.lost'}`, last.win ? 'Passed' : 'Failed') : '';
}

const PERCHES = [[1336, 62], [1560, 60], [905, 64], [702, 246], [600, 626], [1055, 626], [1092, 638], [650, 32], [1262, 212], [30, 32]];
const WINGS = [0, 1, 2, 1], CELL = [40, 28];
const any = list => list[Math.floor(Math.random() * list.length)];
/** A paper butterfly that lives by the lamps. It sits on edges where nothing has to be read, and flies off when the pointer comes near. */
export class Butterfly {
  constructor() { this.el = h('i.butterfly'); this.at = any(PERCHES); this.rest = 4 + Math.random() * 5; this.clock = 0; this.n = 0; this.show(this.at, 0, 0); }
  show([x, y], wing, turn) { this.el.style.cssText = `transform:translate(${(x - CELL[0] / 2).toFixed(1)}px,${(y - CELL[1] * .7).toFixed(1)}px) rotate(${turn.toFixed(0)}deg);background-position:${wing * 50}% 0`; }
  step(dt, mouse) {
    if ((this.clock += dt) < .1) return;
    this.clock = Math.min(.1, this.clock - .1); this.n++;
    if (this.way) {
      const { from, to, over, beats } = this.way, p = Math.min(1, ++this.way.k / beats), q = 1 - p, flit = Math.sin(this.n * 1.9) * 9 * Math.sin(Math.PI * p);
      const x = q * q * from[0] + 2 * q * p * over[0] + p * p * to[0], y = q * q * from[1] + 2 * q * p * over[1] + p * p * to[1] + flit;
      this.show([x, y], WINGS[this.n % 4], Math.max(-24, Math.min(24, (to[0] - from[0]) / 18)));
      if (p === 1) { this.at = to; this.way = null; this.rest = 7 + Math.random() * 12; }
      return;
    }
    const near = mouse && Math.hypot(mouse.x - this.at[0], mouse.y - this.at[1]) < 60;
    if ((this.rest -= .1) < 0 || near) {
      const to = any(PERCHES.filter(p => p !== this.at && (!mouse || Math.hypot(mouse.x - p[0], mouse.y - p[1]) > 160))), far = Math.hypot(to[0] - this.at[0], to[1] - this.at[1]);
      this.way = { from: this.at, to, over: [(this.at[0] + to[0]) / 2 + (Math.random() - .5) * 200, Math.max(24, Math.min(this.at[1], to[1]) - 90)], beats: Math.round(9 + far / 38), k: 0 };
    } else if (this.n % 4 === 0) this.show(this.at, [0, 0, 1, 2, 2, 2, 1, 0][(this.n >> 2) % 8], 0); // opens and shuts its wings
  }
}
