// The paper theatre: what the title screen and the end screen share. The pictures are sheets of cut card from
// tools/blender/paper_title.py, stacked in theatre.css. What moves, moves like stop motion: everything takes its next place
// together, ten times a second.
import { FRAME, BENCH } from '../data/poses.js';
import { h, stage } from './dom.js';
import { PilotView } from './art.js';

const LEAN = { // how far a sheet moves away from the pointer: the near ones against the far ones
  rays: [-3, -2], sun: [-3, -2], clouds: [-5, -3], far: [-15, -4], cloud1: [-13, -4], cloud2: [-13, -4], mid: [-10, -3], near: [-6, -1], 'drape-l': [9, 0], 'drape-r': [9, 0], valance: [6, 2],
};
const BEAT = 100; // milliseconds between two pictures

const kept = new Map(); // the sheets themselves: a picture that is already unpacked goes on stage, a second copy would be unpacked again
const picture = name => Object.assign(new Image(), { src: `assets/title/${name}.webp`, alt: '', draggable: false });
/** A sheet to put on stage. Each has one place, so it is made once; a second one of the same name is a copy. */
export function layer(name, cls = '') {
  const el = kept.get(name) || picture(name);
  kept.delete(name);
  el.className = `sheet p-${name}${cls ? ` ${cls}` : ''}`;
  el.style.cssText = '';
  return el;
}
/** Unpacks pictures before they are needed. Those in `paper` are used by the style sheet, so only the browser keeps them. */
export const unpack = (names, paper = []) => Promise.all([...names, ...paper].map(name => {
  if (kept.has(name)) return null;
  const el = picture(name);
  if (!paper.includes(name)) kept.set(name, el);
  return el.decode();
}));

// ------------------------------------------------------------------ pilots
export const canvas = n => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; return [c, g]; };
const cuts = new Map(); // finished cut-outs, kept for the next time the title is shown
let bench; // three canvases to work on, shared by all cut-outs

/** A pose of a pilot, cut out of cream card with a margin, with the thickness of the card and its shadow. */
function cutout(view, pose) {
  const key = `${view.skin}|${pose}`;
  if (cuts.has(key)) return cuts.get(key);
  const n = FRAME * 2, [[print, p], [card, c], [flat, f]] = bench ||= [canvas(n), canvas(n), canvas(n)], [out, o] = canvas(n);
  const dye = (from, colour) => {
    f.globalCompositeOperation = 'copy';
    f.drawImage(from, 0, 0);
    f.globalCompositeOperation = 'source-in';
    f.fillStyle = colour;
    f.fillRect(0, 0, n, n);
  };
  view.draw(pose);
  p.globalCompositeOperation = 'copy';
  p.drawImage(view.el, 0, 0, n, n);
  dye(print, '#f6ecd0');
  c.clearRect(0, 0, n, n);
  for (let i = 0; i < 16; i++) c.drawImage(flat, 8 * Math.cos(i * Math.PI / 8), 8 * Math.sin(i * Math.PI / 8)); // the margin
  dye(card, '#8d7a55');
  Object.assign(o, { shadowColor: '#0a1416a0', shadowOffsetX: 9, shadowOffsetY: 10, shadowBlur: 9 });
  o.drawImage(flat, 2, 3); // the cut edge
  o.shadowColor = 'transparent';
  o.drawImage(card, 0, 0);
  o.drawImage(print, 0, 0);
  if (view.moods || !BENCH.includes(pose)) cuts.set(key, out); // without its picture a mood is drawn as idle, and that must not stay
  return out;
}

/** The part of a frame that a pilot fills, in frame pixels. */
function extent(view) {
  const [, g] = canvas(FRAME);
  view.draw('idle0');
  g.drawImage(view.el, 0, 0, FRAME, FRAME);
  const d = g.getImageData(0, 0, FRAME, FRAME).data;
  let x0 = FRAME, x1 = 0, y0 = FRAME, y1 = 0;
  for (let y = 0; y < FRAME; y++) for (let x = 0; x < FRAME; x++) if (d[(y * FRAME + x) * 4 + 3] > 99) { x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y0 = Math.min(y0, y); y1 = y + 1; }
  return { x0, x1, y0, y1 };
}

export class Puppet {
  constructor(id) {
    this.id = id;
    this.view = new PilotView(id);
    [this.el, this.g] = canvas(FRAME * 2);
    this.box = extent(this.view);
    this.phase = Math.random() * 4;
    for (let i = 3; i >= 0; i--) this.show(`idle${i}`); // all made now, before anything moves
  }
  show(pose) {
    if (pose === this.pose) return;
    this.pose = pose;
    const pic = cutout(this.view, pose), n = this.el.width;
    this.g.clearRect(0, 0, n, n);
    this.g.drawImage(pic, 0, 0);
  }
  act() { this.since = 0; }
  /** One beat: idle, or two beats of drawing back, two of striking and two of coming to rest. */
  step(t) {
    if (this.since != null && this.since < 6) return this.show(['wind', 'wind', 'strike', 'strike', 'follow', 'follow'][this.since++]);
    this.show(`idle${Math.floor(t / .22 + this.phase) % 4}`);
  }
}

// ------------------------------------------------------------------ the stage
const clamp = v => Math.max(-1, Math.min(1, v));

/** A screen on the stage. It fills step(t), one beat, and rest(), where everything stands with "Reduce motion" on. */
export class Show {
  constructor(app) { this.app = app; }

  /** Takes out sheets that lean with the pointer. */
  set(...names) {
    const sheets = Object.fromEntries(names.map(n => [n, layer(n)]));
    this.deep = names.map(n => ({ el: sheets[n], x: LEAN[n][0], y: LEAN[n][1] }));
    return sheets;
  }
  /** The Ark in the evening sun, with everything on it that moves by itself. */
  harbour() {
    const s = this.sheets = this.set(...Object.keys(LEAN));
    this.puffs = [[438, 306], [1166, 338]].flatMap(([x, y], k) => [0, 1, 2].map(i => ({ el: layer('puff'), x, y, at: i / 3 + k * .17, way: k ? 1 : -1 })));
    this.clouds = [s.cloud1, s.cloud2];
    return h('div.scene', { 'aria-hidden': 'true' }, s.rays, s.sun, s.clouds, ...this.puffs.map(p => p.el), s.far, ...this.clouds, s.mid, s.near, h('i.p-dusk'));
  }
  drift(t) {
    this.clouds.forEach((el, i) => { el.style.rotate = `${(2.2 * Math.sin(t * .8 + i * 2)).toFixed(2)}deg`; });
    this.sheets.rays.style.rotate = `${(t * 2.4 % 360).toFixed(2)}deg`;
    for (const p of this.puffs) {
      const k = (t * .16 + p.at) % 1, size = Math.min(1, k * 4, (1 - k) * 5) * (.55 + k * .6);
      p.el.style.transform = `translate(${p.x - 45 + p.way * k * 46 + 6 * Math.sin(k * 9)}px, ${p.y - 45 - k * 150}px) scale(${size.toFixed(2)}) rotate(${Math.round(k * 60) * p.way}deg)`;
    }
  }
  calm() {
    for (const el of [...this.clouds, this.sheets.rays]) el.style.rotate = '';
    this.puffs.forEach(p => { p.el.style.transform = `translate(${p.x - 45 + p.way * p.at * 46}px, ${p.y - 45 - p.at * 150}px) scale(${.55 + p.at * .6})`; });
  }

  /** Letters that hang on threads: they swing a little, each in its own time. */
  swing(letters, t) { letters.forEach((el, i) => { el.style.rotate = `${(1.1 * Math.sin(t * 1.15 + i * 1.9) + .5 * Math.sin(t * 2.3 + i)).toFixed(2)}deg`; }); }

  /** Shows the screen. With the class "opening" everything waits until the pictures flow, then gets the class "raised" for `long` milliseconds. */
  raise(el, long = 0, ready = Promise.resolve()) {
    this.el = el;
    stage().append(el);
    if (el.classList.contains('opening')) {
      const start = performance.now();
      let last = start, calm = 0, all = false;
      ready.catch(e => console.warn('The stage is missing a picture.', e)).then(() => { all = true; });
      const wait = now => { // the first pictures can take the graphics card a moment; at most 3 seconds
        calm = all && now - last < 40 ? calm + 1 : 0;
        last = now;
        if (calm < 4 && now - start < 3000) return requestAnimationFrame(wait);
        el.classList.add('raised');
        this.raised?.();
        setTimeout(() => el.classList.remove('opening', 'raised'), long);
      };
      requestAnimationFrame(wait);
    }
    this.eye = { x: 0, y: 0 }; this.aim = { x: 0, y: 0 };
    this.look = e => { this.aim = { x: clamp(e.clientX / innerWidth * 2 - 1), y: clamp(e.clientY / innerHeight * 2 - 1) }; };
    addEventListener('pointermove', this.look);
    let beat = -1;
    const loop = now => {
      if (!el.isConnected) return;
      requestAnimationFrame(loop);
      const quiet = this.app.settings.still;
      el.classList.toggle('still', quiet);
      if (quiet) {
        if (beat !== -2) { this.rest(); for (const d of this.deep) d.el.style.translate = ''; }
        beat = -2;
        return;
      }
      this.lean();
      if (Math.floor(now / BEAT) !== beat) this.step((beat = Math.floor(now / BEAT)) * BEAT / 1000);
    };
    requestAnimationFrame(loop);
  }
  lean() {
    const { eye, aim } = this;
    if (Math.abs(aim.x - eye.x) + Math.abs(aim.y - eye.y) < .002) return;
    eye.x += (aim.x - eye.x) * .07; eye.y += (aim.y - eye.y) * .07;
    for (const d of this.deep) d.el.style.translate = `${(eye.x * d.x).toFixed(2)}px ${(eye.y * d.y).toFixed(2)}px`;
  }

  unmount() {
    removeEventListener('pointermove', this.look);
    this.el.remove();
    for (const el of this.el.querySelectorAll('.sheet:not(.p-puff)')) kept.set(el.classList[1].slice(2), el);
  }
}
