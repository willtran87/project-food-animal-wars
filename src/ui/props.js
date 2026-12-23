// What the pilots give off on the paper stage: flames, steam, bubbles, snow, radio waves. Every prop is cut card from
// tools/blender/paper_title.py, fixed to a spot of the pilot, and takes its next place on every beat. Card does not fade: it
// grows, winds, flips over or shrinks away.
import { FRAME } from '../data/poses.js';
import { h } from './dom.js';

/** What each pilot carries: kind, the spot in the pilot's picture (pose idle0, 288 pixels wide) and the size. */
const CARRIES = {
  toast: [['steam', 74, 74, .8], ['steam', 104, 70, 1], ['steam', 136, 66, .85], ['drip', 98, 122, 1], ['drip', 115, 131, .8]],
  berry: [['jet', 144, 213, .62]],
  sushi: [['snow', 84, 114, 1], ['snow', 102, 106, .8], ['hop', 162, 95, 1]],
  gecko: [['fire', 50, 91, .66], ['fire', 95, 121, .25], ['fire', 107, 112, .25], ['fire', 121, 108, .25]],
  hare: [['radio', 103, 95, .5], ['radio', 119, 99, .36], ['music', 112, 84, 1]],
  eel: [['spark', 90, 93, .5], ['ground', 81, 222, .44], ['ground', 108, 229, .36], ['ground', 178, 229, .38], ['ground', 204, 222, .46]],
  boar: [['gas', 91, 78, 1], ['steam', 67, 100, .62], ['smoke', 68, 192, 1]],
};
const BEHIND = new Set(['steam', 'gas', 'smoke', 'radio', 'music']); // these come out from behind the card
const EMBERS = ['#ffd35f', '#e47a38', '#b7342a'];

const cut = name => h(`i.prop.x-${name}`);
/** Puts a piece somewhere: (0, 0) is the spot it is fixed to. */
const place = (el, x, y, sx = 1, sy = sx, turn = 0) => { el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${turn.toFixed(0)}deg) scale(${sx.toFixed(2)}, ${sy.toFixed(2)})`; };
const frame = (el, i, of) => { el.style.backgroundPositionX = `${i * 100 / (of - 1)}%`; };
const swell = (k, up = .2, down = .25) => Math.max(0, Math.min(1, k / up, (1 - k) / down)); // grows at the start of a life and shrinks at its end
const noise = n => { const s = Math.sin(n * 127.1) * 43758.5; return s - Math.floor(s); };

/** Every kind makes its pieces and returns what they do on beat n; heat goes to 1 while the pilot is excited. */
const KINDS = {
  fire(add, size) {
    const el = add('flame'), sparks = size > .5 ? EMBERS.map(c => { const s = add('ember'); s.style.background = c; return s; }) : [];
    return (n, heat) => {
      frame(el, [0, 1, 2, 1][n % 4], 3);
      place(el, 0, 0, size * (.94 + .12 * noise(n) + .3 * heat), size * (.86 + .26 * noise(n + 9) + .55 * heat), 7 * (noise(n + 4) - .5));
      sparks.forEach((s, i) => { const k = (n / (15 - 5 * heat) + i / 3) % 1; place(s, 9 * Math.sin(k * 7 + i * 2) + (i - 1) * 5, -34 - k * (50 + 40 * heat), swell(k), swell(k) * Math.cos(k * 17 + i), k * 300); });
    };
  },
  jet(add, size) {
    const el = add('flame'), dust = [-1, 1, -1, 1].map(() => add('gust'));
    return (n, heat) => {
      frame(el, n % 3, 3);
      place(el, 0, 0, size * (.92 + .14 * noise(n)), -size * (.78 + .22 * noise(n + 5) + .2 * heat), 5 * (noise(n + 2) - .5));
      dust.forEach((d, i) => { const k = (n / 13 + i * .25) % 1, way = i % 2 ? 1 : -1; place(d, way * (8 + k * 46), 38 - 9 * Math.sin(k * 3), .55 * swell(k, .3, .5), undefined, way * k * 90); });
    };
  },
  steam(add, size) {
    const curls = [0, 1].map(() => add('curl')), off = noise(size * 77);
    return (n, heat) => curls.forEach((el, i) => {
      const k = (n / (26 - 9 * heat) + i / 2 + off) % 1;
      frame(el, (Math.floor(n / 2) + i) % 3, 3);
      place(el, 3 * Math.sin(k * 5 + i), 10 - k * (44 + 16 * heat), size * (.34 + .26 * k) * Math.min(1, (1 - k) * 5), size * .62 * swell(k, .45, .16), 5 * Math.sin(n * .5 + i * 2));
    });
  },
  drip(add, size) {
    const el = add('drop'), off = Math.floor(noise(size * 31) * 40);
    return (n, heat) => {
      const k = (n + off) % (heat ? 14 : 44), fall = Math.max(0, k - 9);
      if (k < 9) place(el, 0, 0, size * (.4 + k / 15), size * (.3 + k / 10)); // it gathers, falls and is flattened
      else if (fall < 6) place(el, 0, fall * fall * 2.9, size * .85, size * 1.15);
      else place(el, 0, 80, size * (fall < 9 ? 1.5 : 0), size * .35);
    };
  },
  snow(add, size) {
    const flakes = [0, 1, 2].map(() => add('flake')), off = noise(size * 19);
    return (n, heat) => flakes.forEach((el, i) => {
      const k = (n / (34 - 14 * heat) + i / 3 + off) % 1, up = Math.sin(Math.min(1, k * 2.4) * Math.PI) * 26;
      place(el, -8 - k * 46 + 6 * Math.sin(k * 12 + i), -4 - up * .7 + k * k * 74, size * .42 * swell(k, .15, .15), undefined, n * 15 + i * 40);
    });
  },
  hop(add) { // one of the eggs on the seal's head jumps now and then
    const el = add('roe');
    return (n, heat) => { const k = n % (heat ? 9 : 43); el.style.visibility = k < 8 ? '' : 'hidden'; if (k < 8) place(el, 5 * Math.sin(n), -26 * Math.sin(Math.PI * k / 8), 1, undefined, k * 45); };
  },
  radio(add, size) {
    const el = add('wave'), off = Math.floor(size * 20);
    return (n, heat) => { const k = Math.floor((n + off) / (heat ? 1 : 2)) % (heat ? 4 : 9); el.style.visibility = k < 4 ? '' : 'hidden'; frame(el, Math.min(2, k), 3); place(el, 0, -2, size * (1 + .3 * heat), undefined, -9 + 4 * (n % 2)); };
  },
  music(add) { // the radio plays the tune that everybody dances to
    const all = [0, 1, 2].map(i => { const el = add('note'); frame(el, i, 3); return el; });
    return (n, heat) => all.forEach((el, i) => {
      const k = (n / (42 - 14 * heat) + i / 3) % 1;
      place(el, (i - 1) * 16 * k + 13 * Math.sin(k * 9 + i * 2), -10 - k * 96 - (n % 4 ? 0 : 4), .62 * swell(k, .12, .1), undefined, 15 * Math.sin(n * Math.PI / 4 + i));
    });
  },
  gas(add) {
    const all = [0, 1, 2, 3].map(() => add('gas'));
    return (n, heat) => all.forEach((el, i) => {
      const k = (n / (27 - 11 * heat) + i / 4) % 1, pop = k > .93;
      place(el, 11 * Math.sin(k * 6.5 + i * 1.7) - k * 10, 4 - k * (74 + 22 * heat), pop ? .85 : (.16 + .46 * k) * Math.min(1, k * 9), pop ? .06 : undefined, Math.round(k * 5) * 24);
    });
  },
  smoke(add) {
    const all = [0, 1, 2].map(() => add('gust'));
    return (n, heat) => all.forEach((el, i) => { const k = (n / (17 - 6 * heat) + i / 3) % 1; place(el, -4 - k * 38, -k * k * 22, (.2 + .5 * k) * swell(k, .1, .3), undefined, -k * 120); });
  },
  spark(add, size) { // the coil of a pilot that runs on current: it crackles, and now and then it lets go
    const flash = add('burst'), arms = [-1, 0, 1].map(() => add('bolt')), bits = EMBERS.concat(EMBERS).map((c, i) => { const s = add('ember'); s.style.background = i % 2 ? '#fff3c4' : '#ffd35f'; return s; });
    let since = 99, wait = 20;
    return (n, heat) => {
      if (++since > wait || (heat > .5 && since > 7)) { since = 0; wait = 24 + 30 * noise(n); }
      const big = since < 5;
      flash.style.visibility = since < 4 ? '' : 'hidden';
      if (since < 4) { frame(flash, since % 2, 2); place(flash, 0, 0, size * [1.5, 2.1, 1.7, .9][since], undefined, since * 24); }
      arms.forEach((el, i) => {
        const seen = big || noise(n * 3 + i * 7) > .74;
        el.style.visibility = seen ? '' : 'hidden';
        if (seen) { frame(el, (n + i) % 3, 3); place(el, 0, 0, size * (big ? 1 : .55) * (noise(n + i) > .5 ? 1 : -1), size * (big ? 1.15 : .55) * (.8 + .4 * noise(n * 5 + i)), (i - 1) * 52 + 34 * (noise(n + i * 11) - .5)); }
      });
      bits.forEach((s, i) => { const k = since / 11, a = i * 1.05 - 2.6; s.style.visibility = k < 1 ? '' : 'hidden'; if (k < 1) place(s, Math.cos(a) * 62 * k, Math.sin(a) * 62 * k + 58 * k * k, 1.5 * swell(k, .05, .3), 1.5 * swell(k, .05, .3) * Math.cos(k * 15 + i), k * 400); });
    };
  },
  ground(add, size) { // sparks that jump from the ring down to the floor
    const el = add('bolt'), off = Math.floor(size * 91) + Math.floor(Math.random() * 40);
    return (n, heat) => {
      const seen = noise(Math.floor((n + off) / 2)) > (heat ? .25 : .58);
      el.style.visibility = seen ? '' : 'hidden';
      if (seen) { frame(el, (n + off) % 3, 3); place(el, 0, 0, size * (n % 2 ? 1 : -1), -size * (.85 + .4 * noise(n + off)), 30 * (noise(n * 2 + off) - .5)); }
    };
  },
};

/** Where spots of the pilot are in another pose: the picture around each is looked up again, near its old place. */
function follow(first, other, spots, far) {
  const R = 8, seen = (x, y) => x >= 0 && y >= 0 && x < FRAME && y < FRAME;
  const all = spots.map(([x, y]) => {
    const cost = (dx, dy) => {
      let sum = 0;
      for (let v = -R; v <= R; v += 2) for (let u = -R; u <= R; u += 2) {
        if (!seen(x + u, y + v) || !seen(x + u + dx, y + v + dy)) { sum += 200; continue; }
        const a = ((y + v) * FRAME + x + u) * 4, b = ((y + v + dy) * FRAME + x + u + dx) * 4;
        for (let c = 0; c < 4; c++) sum += Math.abs(first[a + c] - other[b + c]);
      }
      return sum + (Math.abs(dx) + Math.abs(dy)) * 12;
    };
    let best = [0, 0], low = cost(0, 0);
    const look = (cx, cy, r, step) => { for (let dy = cy - r; dy <= cy + r; dy += step) for (let dx = cx - r; dx <= cx + r; dx += step) { const c = cost(dx, dy); if (c < low) { low = c; best = [dx, dy]; } } };
    if (far > 8) { look(0, 0, far, 3); look(...best, 2, 1); } else look(0, 0, far, 1);
    return best;
  });
  const middle = i => all.map(m => m[i]).sort((a, b) => a - b)[all.length >> 1], mid = [middle(0), middle(1)];
  return all.map(m => Math.hypot(m[0] - mid[0], m[1] - mid[1]) > 11 && all.length > 2 ? mid : m); // one that went another way than the rest was mistaken
}

const known = new Map(); // what was learnt about a pilot stays for the next time the title is shown
/** The props of one pilot: two layers, one behind the pilot and one in front, measured in the pixels of the pilot's picture. */
export class Props {
  constructor(id) {
    this.back = h('span.props'); this.front = h('span.props');
    this.list = (CARRIES[id] || []).map(([kind, x, y, size]) => {
      const at = h('span'), add = name => { const el = cut(name); at.append(el); return el; };
      (BEHIND.has(kind) ? this.back : this.front).append(at);
      return { at, x, y, go: KINDS[kind](add, size) };
    });
    this.spots = this.list.map(p => [p.x, p.y]);
    if (!known.has(id)) known.set(id, new Map());
    this.moved = known.get(id); // pose: how far each spot has moved
    this.start = Math.floor(Math.random() * 60);
  }
  /** Learns a pose, idle0 first; read: gives the pilot's picture in that pose, far: how far a spot can have moved. */
  learn(pose, read, far = 0) {
    if (!this.list.length) return;
    if (pose === 'idle0') this.first = read();
    if (!this.moved.has(pose)) this.moved.set(pose, far ? follow(this.first, read(), this.spots, far) : this.spots.map(() => [0, 0]));
  }
  put(style) { this.back.style.cssText = this.front.style.cssText = style; }
  step(n, pose, heat) {
    const moved = this.moved.get(pose);
    this.list.forEach((p, i) => {
      const [dx, dy] = moved?.[i] || [0, 0];
      p.at.style.transform = `translate(${p.x + dx}px, ${p.y + dy}px)`;
      p.go(n + this.start, heat);
    });
  }
}
