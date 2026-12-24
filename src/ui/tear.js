// The shop is paper, the battle is not. "Fight" tears the shop in two and the battle is behind it; afterwards the halves are taped
// together again. Both halves are still copies of the shop, moved by the browser alone, so they run on while the mechs are set up.
import { h, margin, stage } from './dom.js';
import { sfx } from './sound.js';

const HIGH = 900, BEAT = 62, OPEN = 11, SHUT = 8;
export const MEND = SHUT * BEAT; // until the halves meet
const rnd = (a, b) => a + Math.random() * (b - a);

/** Where the paper gives way, from top to bottom. */
function line() {
  const pts = [], lean = rnd(-70, 70), at = 800 + rnd(-25, 25);
  let off = 0;
  const { y: more } = margin(); // the window can be taller than the stage
  for (let y = -20 - more; y < HIGH + 30 + more; y += rnd(13, 30)) { off = off * .8 + rnd(-12, 12); pts.push([at + lean * (y / HIGH - .5) + off, y]); }
  return pts;
}
/** Everything on one side of that line, out to the edge of the window. dx, dy: how far the corner of what is cut lies outside the stage. */
const cut = (pts, way, dx = 0, dy = 0) => { const far = 800 + way * (1000 + margin().x), ends = [pts[0][1], pts.at(-1)[1]]; return `polygon(${[[far, ends[0]], ...pts, [far, ends[1]]].map(([x, y]) => `${(x + dx).toFixed(1)}px ${(y + dy).toFixed(1)}px`).join(',')})`; };

/** One half, way -1 on the left and 1 on the right, with the pale inside of the paper along its edge. */
function half(el, pts, way) {
  const copy = el.cloneNode(true), from = el.querySelectorAll('canvas'), { x: dx, y: dy } = margin();
  copy.classList.remove('arrive');
  copy.querySelectorAll('canvas').forEach((c, i) => { if (c.width && c.height) c.getContext('2d').drawImage(from[i], 0, 0); });
  return h('div.half', h('i.fibre', { style: `clip-path:${cut(pts.map(([x, y]) => [x - way * rnd(3, 13), y]), way, dx, dy)}` }), h('div.side', { style: `clip-path:${cut(pts, way)}` }, copy));
}
/** How a half lies at p: 0 in its place, then torn from the top, then gone. */
function pose(way, p) {
  const rip = Math.min(1, p / .5), go = Math.max(0, (p - .42) / .58) ** 1.7;
  return { transform: `translate(${(way * (1150 + margin().x) * go).toFixed(1)}px, ${(150 * go).toFixed(1)}px) rotate(${(way * (.9 + 4.6 * rip ** 1.5 + 12 * go)).toFixed(2)}deg)`, easing: 'steps(1)' };
}
const film = (n, f) => Array.from({ length: n + 1 }, (_, i) => f(i / n));

function sheets(el, ...more) {
  const pts = line(), halves = [-1, 1].map(way => half(el, pts, way));
  const box = h('div.rip', { inert: true, 'aria-hidden': 'true' }, ...more, ...halves);
  stage().append(box);
  return { pts, halves, box };
}

/** The first crack shows at once. open() tears the rest, when the battle is ready. */
export function tear(el) {
  const { pts, halves, box } = sheets(el);
  halves.forEach((e, i) => e.animate([{ transform: 'none', easing: 'steps(1)' }, { transform: `rotate(${i ? .45 : -.45}deg)`, easing: 'steps(1)' }, pose(i ? 1 : -1, 0)], { duration: 2 * BEAT, fill: 'forwards' }));
  return {
    drop: () => box.remove(),
    open() {
      sfx('rip');
      const scraps = Array.from({ length: 14 }, () => { const [x, y] = pts[Math.floor(rnd(0, pts.length))]; return h('i.shred', { style: `left:${x - 6}px;top:${y}px;--w:${rnd(7, 17).toFixed(0)}px` }); });
      box.append(...scraps);
      scraps.forEach(s => { const x = rnd(-130, 130), a = rnd(-300, 300), late = rnd(0, .3); s.animate(film(12, p => ({ transform: `translate(${(x * p).toFixed(1)}px, ${(-90 * p + 620 * p * p).toFixed(1)}px) rotate(${(a * p).toFixed(0)}deg) scaleY(${Math.cos(p * 9 + a).toFixed(2)})`, easing: 'steps(1)' })), { duration: 12 * 72, delay: late * 500, fill: 'both' }); });
      halves.forEach((e, i) => e.animate(film(OPEN, p => pose(i ? 1 : -1, p)), { duration: OPEN * BEAT, fill: 'forwards' }).onfinish = () => e.remove());
      setTimeout(() => box.remove(), 1150);
    },
  };
}

/** Brings the halves back over the shop, which is ready underneath, and tapes them. The tape comes off again by itself. */
export function mend(el) {
  const dark = h('i.dark'), { pts, halves, box } = sheets(el, dark);
  box.classList.add('bare'); // the goods stand up afterwards
  halves.forEach((e, i) => e.animate([...film(SHUT - 1, p => pose(i ? 1 : -1, .88 * (1 - p))), { transform: 'none', easing: 'steps(1)' }], { duration: MEND, fill: 'both' }));
  // a seam stays, in three pieces, and each closes with its tape
  const third = pts.length / 3, seam = [0, 1, 2].map(i => pts.slice(Math.floor(i * third), Math.floor((i + 1) * third) + 1).map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' '));
  setTimeout(() => { halves.forEach(e => e.remove()); dark.remove(); box.insertAdjacentHTML('afterbegin', `<svg class="seam" viewBox="0 0 1600 900">${seam.map(p => `<g><polyline points="${p}"/><polyline points="${p}"/></g>`).join('')}</svg>`); }, MEND);
  [.17, .5, .83].forEach((part, i) => {
    const [x, y] = pts[Math.round(pts.length * part)], turn = [-7, 5, -3][i], t = h('i.plaster', { style: `left:${x - 66}px;top:${y - 28}px` }), at = (...k) => k.map(([sx, sy, r, dy = 0]) => ({ transform: `translateY(${dy}px) rotate(${turn + r}deg) scale(${sx}, ${sy})`, easing: 'steps(1)' }));
    box.append(t);
    setTimeout(() => sfx('tape'), MEND + i * 95);
    setTimeout(() => box.querySelectorAll('.seam g')[i]?.replaceChildren(), MEND + 800 + i * 120);
    t.animate(at([0, 1, 0], [.4, 1.2, 0], [1, 1.08, 0], [1, 1, 0]), { duration: 200, delay: MEND + i * 95 - 40, fill: 'backwards' });
    t.animate(at([1, 1, 0], [.8, 1.1, -8], [.55, 1, -20, 6], [.3, .9, -34, 30], [.12, .8, -50, 66], [0, .8, -60, 90]), { duration: 380, delay: MEND + 760 + i * 120, fill: 'forwards' });
  });
  setTimeout(() => box.remove(), MEND + 1450);
}
