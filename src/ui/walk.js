// The way from the title to the shop: the chosen pilot hops across in front of the curtain while the set is changed behind it. It is the
// same cut-out in both places, so it never leaves the stage.
import { FRAME } from '../data/poses.js';
import { h, stage } from './dom.js';
import { Puppet } from './theatre.js';

const HOP = 260, AIR = .8, HIGH = 64, TILT = 4, STEPS = 16; // ms to a hop, the share of it in the air, how high, degrees of lean, keyframes
const BEAT = 110; // from one picture of its breathing to the next
export const HOPS = 5;

/** from, to: where it stands { x, y, k }: the middle between its feet, and the size of a pixel of its picture. hop(n) resolves after n more
    hops; in between it waits on the ground. done() takes it off the stage, also half-way.
    The way is handed to the browser as an animation of the transform, so it stays smooth while the page is busy building the shop. */
export function walk(id, from, to) {
  const pup = new Puppet(id), { x0, x1, y1 } = pup.box, left = to.x < from.x, base = Math.max(from.k, to.k); // drawn at its larger size, so that it is only ever shrunk
  const el = h('div.c-walker', { 'aria-hidden': 'true' }, pup.el);

  /** Where it is after `hops` hops, whole or not. */
  const at = hops => {
    const p = hops / HOPS, go = p * p * (3 - 2 * p), n = Math.min(HOPS - 1, Math.floor(hops)), t = hops - n;
    const air = t < AIR ? t / AIR : 0, down = t < AIR ? 0 : Math.sin(Math.PI * (t - AIR) / (1 - AIR)); // it lands, and gives a little
    const arc = 4 * air * (1 - air), k = (from.k + (to.k - from.k) * go) / base;
    const x = from.x + (to.x - from.x) * go, y = from.y + (to.y - from.y) * go - HIGH * arc;
    return `translate(${x}px, ${y}px) rotate(${(n % 2 ? TILT : -TILT) * Math.sin(Math.PI * air)}deg) scale(${k * (1 + .05 * down)}, ${k * (1 - .07 * down)})`;
  };

  let goal = 0, frame = 0, move = null, back = left;
  const pose = () => {
    const anchor = back ? FRAME - (x0 + x1) / 2 : (x0 + x1) / 2;
    pup.show(`idle${frame % 4}`, back);
    pup.el.style.cssText = `width:${FRAME * base}px;left:${-anchor * base}px;top:${-y1 * base}px`;
  };
  const beat = setInterval(() => { frame++; pose(); }, BEAT);
  pose();
  el.style.transform = at(0);
  stage().append(el);
  return {
    hop(count) {
      const a = goal, b = goal = Math.min(HOPS, goal + count);
      if (b === a) return Promise.resolve();
      const frames = Array.from({ length: (b - a) * STEPS + 1 }, (_, i) => ({ transform: at(a + i / STEPS) }));
      el.style.transform = at(b); // where it stays when the animation is over
      move = el.animate(frames, { duration: (b - a) * HOP, easing: 'linear' });
      return move.finished.then(() => { if (b === HOPS) { back = false; pose(); } }, () => {});
    },
    done() { clearInterval(beat); move?.cancel(); el.remove(); },
  };
}
