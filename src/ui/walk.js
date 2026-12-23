// The way from the title to the shop: the chosen pilot hops across in front of the curtain while the set is changed behind it. It is the
// same cut-out in both places, so it never leaves the stage.
import { FRAME } from '../data/poses.js';
import { h, stage } from './dom.js';
import { Puppet } from './theatre.js';

const BEAT = 62, AIR = [0, 58, 52]; // three pictures to a hop
export const HOPS = 5;

/** from, to: where it stands { x, y, k }: the middle between its feet, and the size of a pixel of its picture. hop(n) resolves after n more
    hops; in between it waits on the ground, because the browser may stand still while it paints the shop. done() takes it off the stage, also half-way. */
export function walk(id, from, to) {
  const pup = new Puppet(id), { x0, x1, y1 } = pup.box, left = to.x < from.x, all = HOPS * AIR.length;
  const el = h('div.c-walker', { 'aria-hidden': 'true' }, pup.el);
  let n = 0, goal = 0, there = () => {};
  const pose = () => {
    const p = n / all, go = p * p * (3 - 2 * p), k = from.k + (to.k - from.k) * go, back = left && n < all, at = back ? FRAME - (x0 + x1) / 2 : (x0 + x1) / 2, up = AIR[n % AIR.length];
    pup.show(`idle${n % 4}`, back);
    pup.el.style.cssText = `width:${FRAME * k}px;transform:translate(${from.x + (to.x - from.x) * go - at * k}px, ${from.y + (to.y - from.y) * go - y1 * k - up}px) rotate(${up ? (Math.floor(n / AIR.length) % 2 ? 4 : -4) : 0}deg);transform-origin:${at * k}px ${y1 * k}px`;
  };
  const beat = setInterval(() => { if (n < goal) { n++; pose(); } if (n === goal) there(); }, BEAT);
  pose();
  stage().append(el);
  return {
    hop: count => new Promise(done => { there = done; goal = Math.min(all, goal + count * AIR.length); }),
    done: () => { clearInterval(beat); el.remove(); there(); },
  };
}
