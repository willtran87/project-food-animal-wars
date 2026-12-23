// Gear that is alive: it breathes, hops when you look at it, dangles from your hand, and is afraid of the grinder.
// Everything here moves the picture inside a tile, never the tile, so the slots stay easy to read.
import { ITEMS } from '../data/items.js';
import { cellsOf } from '../core/grid.js';

export const isAlive = id => ITEMS[id].type === 'critter' || ITEMS[id].tags.includes('critter');
const FEET = ['50% 100%', '0% 50%', '50% 0%', '100% 50%']; // where a picture stands, by its rotation

/** Lets a picture breathe. `calm` slows it down, for critters that wait in storage. */
export function enliven(el, { id, r = 0, uid = 0 }, calm = 1) {
  if (!isAlive(id)) return;
  const len = (2.3 + (uid * 7 % 10) / 8) * calm, lying = r % 2;
  el.classList.add('alive');
  el.style.setProperty('--breath', `${len.toFixed(2)}s`);
  el.style.setProperty('--since', `${(-(performance.now() / 1000 + uid * .7) % len).toFixed(2)}s`); // every drawing makes a new picture, which goes on where the old one was
  el.style.setProperty('--feet', FEET[r]);
  el.style.setProperty('--in', lying ? '.962 1.01' : '1.01 .962');
}

const ACTS = {
  hop: k => ({ ms: 460, frames: [['0px', 1, 1], ['0px', 1.07, .9], [`${-10 * k}px`, .96, 1.06], [`${-11 * k}px`, 1, 1], ['0px', 1.06, .92], ['0px', 1, 1]].map(([y, a, b]) => ({ transform: `translateY(${y}) scale(${a},${b})`, easing: 'ease-out' })) }),
  tilt: () => ({ ms: 900, frames: [0, -7, -7, 6, 6, 0].map(a => ({ transform: `rotate(${a}deg)`, easing: 'ease-in-out' })) }),
  stretch: () => ({ ms: 800, frames: [[1, 1], [1.05, .9], [.96, 1.05], [.97, 1.04], [1, 1]].map(([a, b]) => ({ transform: `scale(${a},${b})`, easing: 'ease-in-out' })) }),
  shiver: () => ({ ms: 380, frames: [0, -2, 2, -2, 2, -1, 0].map(x => ({ transform: `translateX(${x}px)` })) }),
  egg: () => ({ ms: 520, frames: [0, -7, 6, -5, 3, 0].map(a => ({ transform: `rotate(${a}deg)` })) }),
};
/** One small act of the picture in `el`. k: how high it hops, 1 on the racks. */
export function act(el, name, { k = 1, delay = 0 } = {}) {
  const pic = el?.querySelector('img');
  if (!pic || pic.getAnimations().some(a => a.id === 'act' && a.playState === 'running')) return;
  const { ms, frames } = ACTS[name](k);
  pic.animate(frames, { duration: ms, delay, id: 'act' });
}
export const anyAct = () => ['hop', 'tilt', 'tilt', 'stretch', 'shiver'][Math.floor(Math.random() * 5)];

/** Living gear that touches this piece. */
export function friends(items, it) {
  const mine = cellsOf(it), next = o => cellsOf(o).some(c => mine.some(m => Math.abs(m.x - c.x) + Math.abs(m.y - c.y) === 1));
  return items.filter(o => o !== it && isAlive(o.id) && next(o));
}

/** A critter in your hand swings behind the pointer. */
export class Dangle {
  constructor() { this.a = 0; this.v = 0; this.s = 0; }
  /** @param d the drag, with the pointer in d.p. Returns the transform of the picture. */
  step(d, dt, afraid) {
    const p = this.p || d.p, vx = (d.p.x - p.x) / Math.max(dt, .004), vy = (d.p.y - p.y) / Math.max(dt, .004);
    this.p = { ...d.p };
    const to = Math.max(-24, Math.min(24, vx * -.028));
    for (let i = 0; i < 3; i++) { this.v += (210 * (to - this.a) - 9 * this.v) * dt / 3; this.a += this.v * dt / 3; }
    this.s += (Math.max(-.1, Math.min(.1, vy * .00016)) - this.s) * Math.min(1, dt * 14);
    const shake = afraid ? Math.sin(performance.now() / 17) * 2.6 : 0;
    return `translateX(${shake.toFixed(1)}px) rotate(${this.a.toFixed(2)}deg) scale(${(1 - this.s).toFixed(3)},${(1 + this.s).toFixed(3)})`;
  }
}
