// The paper theatre: what the title screen and the end screen share. The pictures are sheets of cut card from
// tools/blender/paper_title.py, stacked in theatre.css. What moves, moves like stop motion: everything takes its next place
// together, ten times a second.
import { FRAME, BENCH } from '../data/poses.js';
import { h, stage } from './dom.js';
import { itemUrl, PilotView } from './art.js';
import { Props } from './props.js';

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
/** What a window sees beside the stage that is wider or taller than it, in curtain.css: a curtain on each side, with the floor under it, */
export const wings = () => h('div.wings', { 'aria-hidden': 'true' }, h('i.w-floor', h('i.w-box')), h('i.w-leg'), h('i.w-leg.right'));
/** and the valance and the wall above. It belongs right behind the valance of the stage. */
export const pelmet = () => h('div.pelmet', { 'aria-hidden': 'true' }, h('i.w-top', h('i.w-sky')));
/** Unpacks pictures before they are needed. Those in `paper` are used by the style sheet, so only the browser keeps them. */
export const unpack = (names, paper) => Promise.all(unpackEach(names, paper));
export const unpackEach = (names, paper = []) => [...names, ...paper].map(name => {
  if (kept.has(name)) return null;
  const el = picture(name);
  if (!paper.includes(name)) kept.set(name, el);
  return el.decode();
});

// ------------------------------------------------------------------ pilots
export const canvas = (n, willReadFrequently = false) => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently }); g.imageSmoothingEnabled = false; return [c, g]; };
const cuts = new Map(); // finished cut-outs, kept for the next time the title is shown
const benches = new Map(); // three canvases to work on for every size, shared by all cut-outs

/** A picture cut out of cream card with a margin, with the thickness of the card and its shadow. */
function onCard(source, n, margin, smooth) {
  if (!benches.has(n)) benches.set(n, [canvas(n, smooth), canvas(n), canvas(n)]);
  const [[print, p], [card, c], [flat, f]] = benches.get(n), [out, o] = canvas(n), k = margin / 8;
  const dye = (from, colour) => {
    f.globalCompositeOperation = 'copy';
    f.drawImage(from, 0, 0);
    f.globalCompositeOperation = 'source-in';
    f.fillStyle = colour;
    f.fillRect(0, 0, n, n);
  };
  p.imageSmoothingEnabled = smooth;
  p.globalCompositeOperation = 'copy';
  const w = source.naturalWidth || source.width, ht = source.naturalHeight || source.height, fit = smooth ? (n - 4 * margin) / Math.max(w, ht) : n / w;
  p.drawImage(source, (n - w * fit) / 2, smooth ? n - 2 * margin - ht * fit : 0, w * fit, ht * fit);
  if (smooth) { // smooth pictures have a soft shadow of their own, which is not cut out
    const d = p.getImageData(0, 0, n, n);
    for (let i = 3; i < d.data.length; i += 4) d.data[i] = d.data[i] > 150 ? 255 : 0;
    p.putImageData(d, 0, 0);
  }
  dye(print, '#f6ecd0');
  c.clearRect(0, 0, n, n);
  for (let i = 0; i < 16; i++) c.drawImage(flat, margin * Math.cos(i * Math.PI / 8), margin * Math.sin(i * Math.PI / 8)); // the margin
  dye(card, '#8d7a55');
  Object.assign(o, { shadowColor: '#0a1416a0', shadowOffsetX: 9 * k, shadowOffsetY: 10 * k, shadowBlur: 9 * k });
  o.drawImage(flat, 2 * k, 3 * k); // the cut edge
  o.shadowColor = 'transparent';
  o.drawImage(card, 0, 0);
  o.drawImage(print, 0, 0);
  return out;
}
/** A pose of a pilot, cut out. */
function cutout(view, pose, left = false) {
  const key = `${view.skin}|${pose}|${left}`;
  if (cuts.has(key)) return cuts.get(key);
  Object.assign(view, { facing: left ? 1 : 0, last: '' });
  view.draw(pose);
  Object.assign(view, { facing: 0, last: '' });
  const out = onCard(view.el, FRAME * 2, 8, false);
  if (view.moods || !BENCH.includes(pose)) cuts.set(key, out); // without its picture a mood is drawn as idle, and that must not stay
  return out;
}

const CROWD = ['dumplet', 'popimp', 'mochi', 'greensling', 'toad', 'chililing', 'crow', 'ironling', 'kingling', 'bloodling', 'shroomling', 'beetling', 'steamling', 'magpie'];
const UP = [66, 26, -7, 3, 0], DOWN = [-6, 18, 60, 118], STAY = 26;
/** Critters on sticks that pop up from behind the stage, look round and duck again. */
export class Crowd {
  constructor(places) { this.places = places; this.wait = 45; this.el = h('div.crowd', { 'aria-hidden': 'true' }); this.turn = Math.floor(Math.random() * CROWD.length); }
  async call() {
    this.wait = Infinity;
    const id = CROWD[this.turn++ % CROWD.length], pic = Object.assign(new Image(), { src: itemUrl(id) });
    try { await pic.decode(); } catch { this.wait = 40; return; }
    if (!cuts.has(id)) cuts.set(id, onCard(pic, 208, 6, true));
    const [x] = this.places.splice(Math.floor(Math.random() * (this.places.length - 1)), 1); // never the same gap twice in a row
    this.places.push(x);
    this.who = h('div.peek', { style: `left:${x - 52}px` }, h('i'), cuts.get(id));
    this.k = 0;
    this.tilt = Math.random() < .5 ? -1 : 1;
    this.who.style.visibility = 'hidden';
    this.el.append(this.who);
  }
  step() {
    if (this.who) {
      const k = this.k++, end = UP.length + STAY, y = UP[k] ?? (k < end ? 0 : DOWN[k - end]);
      if (y === undefined) { this.who.remove(); this.who = null; this.wait = 18 + Math.random() * 45; return; }
      const look = k > 12 && k < 21 ? -1 : 1, nod = k < end && k > 5 ? 6 * Math.sin(k * Math.PI / 4) : 0;
      this.who.style.visibility = '';
      this.who.style.transform = `translateY(${y + (k === 12 || k === 21 ? -5 : 0)}px) rotate(${(this.tilt * 5 + nod).toFixed(1)}deg) scaleX(${k === 12 || k === 21 ? .2 : look})`; // turned over like a card
    } else if (--this.wait < 0) this.call();
  }
  clear() { this.who?.remove(); this.who = null; this.wait = 30; }
}

let desk; // for reading pictures back
/** The pixels of a pose, as big as in the pilot's file. */
function pixels(view, pose) {
  desk ||= canvas(FRAME, true)[1];
  view.draw(pose);
  desk.clearRect(0, 0, FRAME, FRAME);
  desk.drawImage(view.el, 0, 0, FRAME, FRAME);
  return desk.getImageData(0, 0, FRAME, FRAME).data;
}
/** The part of a frame that a pilot fills, in frame pixels. */
function extent(d) {
  let x0 = FRAME, x1 = 0, y0 = FRAME, y1 = 0;
  for (let y = 0; y < FRAME; y++) for (let x = 0; x < FRAME; x++) if (d[(y * FRAME + x) * 4 + 3] > 99) { x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y0 = Math.min(y0, y); y1 = y + 1; }
  return { x0, x1, y0, y1 };
}

const known = new Map(); // the idle picture and the outline of each pilot: reading a picture back is slow while the graphics card is busy
/** The part of its frame that a pilot fills when it stands still. */
export function outline(id, view = new PilotView(id)) {
  if (!known.has(id)) { const first = pixels(view, 'idle0'); known.set(id, { first, box: extent(first) }); }
  return known.get(id).box;
}
const HIT = ['wind', 'wind', 'strike', 'strike', 'follow', 'follow'];
const FLIP = [1, .7, .2, .7]; // how wide the card looks while it is turned round, counted down

/** Makes each pilot's puppet once, one at a time when the page has a moment: their cut-outs and outlines are kept, so that the title is put up without a freeze. */
export async function prime(ids) {
  const moment = () => new Promise(done => requestIdleCallback(done, { timeout: 300 }));
  for (const id of ids) {
    await moment();
    const pup = new Puppet(id);
    await moment();
    pup.rig();
  }
}

export class Puppet {
  constructor(id) {
    this.id = id;
    this.view = new PilotView(id);
    [this.el, this.g] = canvas(FRAME * 2);
    outline(id, this.view);
    Object.assign(this, known.get(id));
    this.heat = 0; this.wink = 20 + Math.random() * 40;
    this.way = 1; this.flip = 0; // which way it faces, and how far it is with turning round
    for (let i = 3; i >= 0; i--) this.show(`idle${i}`); // all made now, before anything moves
  }
  /** Fixes the props to it, and puts all of it on one stick. */
  dress(width, left, top) {
    this.rig();
    this.at = { k: width / FRAME, left, top };
    this.stick = h('span.stick', this.props.back, this.el, this.props.front);
    this.face(1);
    return this.stick;
  }
  /** Makes its props and finds where they sit in each standing pose. What is found is kept for the pilot. */
  rig() {
    this.props = new Props(this.id);
    this.props.learn('idle0', () => this.first);
    for (const pose of ['idle1', 'idle2', 'idle3']) this.props.learn(pose, () => pixels(this.view, pose), 6);
  }
  /** Shows the other side. The props turn with it, and the middle of the pilot stays on the stick. */
  face(way) {
    const { k, left, top } = this.at, { x0, x1 } = this.box, x = way > 0 ? left : left + (x0 + x1 - FRAME) * k;
    this.way = way;
    this.el.style.cssText = `width:${FRAME * k}px;left:${x}px;top:${top}px`;
    this.props.put(`left:${x + (way > 0 ? 0 : FRAME * k)}px;top:${top}px;transform:scale(${way * k}, ${k})`);
  }
  /** Gets the pictures for the dance, once the curtain is open. */
  async warmUp(moods = ['blink', 'cheer0', 'cheer1']) {
    this.todo = ['idle0 -1', 'idle1 -1', 'idle2 -1', 'idle3 -1', 'wind', 'strike', 'follow'];
    const pic = Object.assign(new Image(), { src: `assets/pilots/${this.id}-bench.webp` });
    await pic.decode();
    this.view.moods = pic;
    this.todo.push(...moods, ...moods.includes('cheer1') ? [] : ['blink', 'cheer0', 'cheer1']);
  }
  /** Prepares one more picture. Spread over the beats, nobody sees that work is done. */
  study() {
    const job = this.todo?.shift();
    if (!job) return;
    const [pose, left] = job.split(' ');
    if (HIT.includes(pose)) this.props.learn(pose, () => pixels(this.view, pose), 30);
    else if (!pose.startsWith('idle') && pose !== 'blink') this.props.learn(pose, () => pixels(this.view, pose), 24);
    cutout(this.view, pose, !!left);
    if (pose === 'idle3') this.turns = true;
    if (pose === 'cheer1') this.ready = true;
  }
  show(pose, left = false) {
    const key = `${pose} ${left}`;
    if (key === this.key) return;
    this.key = key;
    const pic = cutout(this.view, pose, left), n = this.el.width;
    this.g.clearRect(0, 0, n, n);
    this.g.drawImage(pic, 0, 0);
  }
  act() { this.since = 0; this.heat = 1; if (this.way < 0) this.face(1); this.flip = 0; }
  /** Step n of the dance; move: what dance.js says. A chosen pilot first draws back, strikes and comes to rest. */
  step(n, move) {
    const hit = HIT[this.since], left = () => this.way < 0;
    if (hit) this.since++;
    else if (this.flip) { if (--this.flip === 2) this.face(-this.way); }
    else if (this.turns && move.way !== this.way) this.flip = FLIP.length - 1;
    const idle = `idle${Math.floor(move.clock) % 4}`, calm = this.ready && !hit && !left() && !this.flip, shut = calm && --this.wink < 0;
    if (this.wink < -1) this.wink = 18 + Math.random() * 45;
    const pose = hit || (calm && move.pose) || (shut ? 'blink' : idle);
    this.show(pose, left());
    this.heat = Math.max(move.heat, this.heat - .06);
    this.props.step(n, pose === 'blink' ? 'idle0' : pose, this.heat);
    this.stick.style.transform = hit ? '' : `translate(${move.x.toFixed(1)}px, ${move.y.toFixed(1)}px) rotate(${move.turn.toFixed(1)}deg) scale(${FLIP[this.flip]}, ${move.tall.toFixed(3)})`;
  }
  /** In the shop: takes a pose, faces that way, and stands there. A pose that is not prepared yet is shown as idle. */
  stand(n, pose, way, { heat = 0, y = 0, turn = 0 } = {}) {
    if (this.flip) { if (--this.flip === 2) this.face(-this.way); } else if (this.turns && way !== this.way) this.flip = FLIP.length - 1;
    const left = this.way < 0, known = pose.startsWith('idle') || cuts.has(`${this.view.skin}|${pose}|${left}`), now = known && !(left && !pose.startsWith('idle')) ? pose : `idle${(n >> 1) % 4}`;
    this.show(now, left);
    this.props.step(n, now === 'blink' ? 'idle0' : now, heat);
    this.stick.style.transform = `translateY(${y.toFixed(1)}px) rotate(${turn.toFixed(1)}deg) scaleX(${FLIP[this.flip]})`;
  }
  /** "Reduce motion": one picture that says it all. */
  pause() { if (this.way < 0) this.face(1); this.flip = 0; this.show('idle0'); this.props.step(64 - this.props.start, 'idle0', 0); this.stick.style.transform = ''; }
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
  /** The pelmet of this stage, which leans with the valance. */
  pelmet() { const el = pelmet(); this.deep.push({ el, x: LEAN.valance[0], y: LEAN.valance[1] }); return el; }
  /** The Ark in the evening sun, with everything on it that moves by itself. */
  harbour() {
    const s = this.sheets = this.set(...Object.keys(LEAN));
    this.puffs = [[438, 306], [1166, 338]].flatMap(([x, y], k) => [0, 1, 2].map(i => ({ el: layer('puff'), x, y, at: i / 3 + k * .17, way: k ? 1 : -1 })));
    this.clouds = [s.cloud1, s.cloud2];
    this.ship = h('i.p-zeppelin');
    this.gulls = [[392, 58, 0, 1], [348, 74, .55, .74]].map(([y, secs, at, size]) => ({ el: h('i.p-gull'), y, secs, at, size }));
    this.lamps = h('i.p-lamps'); // goes in front of the valance, and leans with it
    this.deep.push({ el: this.lamps, x: LEAN.valance[0], y: LEAN.valance[1] });
    return h('div.scene', { 'aria-hidden': 'true' }, s.rays, s.sun, s.clouds, ...this.puffs.map(p => p.el), s.far, this.ship, ...this.clouds, ...this.gulls.map(g => g.el), s.mid, s.near, h('i.p-dusk'));
  }
  drift(t) {
    const n = Math.round(t * 10), { far, near, mid } = this.sheets;
    // across the sky and back again, turned round behind the curtain
    const cross = (secs, at) => { const k = ((t - this.since) / secs + at) % 2, back = k > 1; return [back ? 1 - (k - 1) : k, back ? -1 : 1]; };
    this.since ??= t;
    const [k, way] = cross(48, .1);
    this.ship.style.backgroundPositionX = n % 2 ? '100%' : '0';
    this.ship.style.transform = `translate(${(-190 + k * 1690).toFixed(1)}px, ${(6 * Math.sin(t * .8)).toFixed(1)}px) rotate(${(1.6 * Math.sin(t * .6)).toFixed(2)}deg) scaleX(${way})`;
    for (const g of this.gulls) {
      const [q, turn] = cross(g.secs, g.at), glide = Math.sin(t * .9 + g.secs) > .55;
      g.el.style.backgroundPositionX = `${glide ? 50 : [0, 50, 100, 50][(n + g.y) % 4]}%`;
      g.el.style.transform = `translate(${(-60 + q * 1620).toFixed(1)}px, ${(g.y + 20 * Math.sin(t * .5 + g.secs) + (glide ? 0 : [-5, 0, 4, 1][(n + g.y) % 4])).toFixed(1)}px) scale(${g.size * turn}, ${g.size})`;
    }
    far.style.rotate = `${(.28 * Math.sin(t * .75)).toFixed(3)}deg`; // the Ark rides on rollers, the fields sway in the wind
    mid.style.transform = `skewX(${(.22 * Math.sin(t * .9 + 1)).toFixed(3)}deg)`;
    near.style.transform = `skewX(${(.9 * Math.sin(t * 1.3) + .4 * Math.sin(t * 2.9)).toFixed(3)}deg)`;
    ['drape-l', 'drape-r'].forEach((d, i) => { this.sheets[d].style.transform = `scaleX(${(1 + .014 * Math.sin(t * .7 + i * 1.3)).toFixed(4)})`; });
    this.lamps.style.backgroundPositionX = `${Math.floor(n / 4) % 3 * 50}px`;
    this.clouds.forEach((el, i) => { el.style.rotate = `${(2.2 * Math.sin(t * .8 + i * 2)).toFixed(2)}deg`; });
    this.sheets.rays.style.rotate = `${(t * 2.4 % 360).toFixed(2)}deg`;
    for (const p of this.puffs) {
      const k = (t * .16 + p.at) % 1, size = Math.min(1, k * 4, (1 - k) * 5) * (.55 + k * .6);
      p.el.style.transform = `translate(${p.x - 45 + p.way * k * 46 + 6 * Math.sin(k * 9)}px, ${p.y - 45 - k * 150}px) scale(${size.toFixed(2)}) rotate(${Math.round(k * 60) * p.way}deg)`;
    }
  }
  calm() {
    for (const el of [...this.clouds, this.sheets.rays, this.sheets.far]) el.style.rotate = '';
    for (const d of ['mid', 'near', 'drape-l', 'drape-r']) this.sheets[d].style.transform = '';
    this.ship.style.transform = 'translate(1130px, 0)';
    this.gulls.forEach((g, i) => { g.el.style.backgroundPositionX = '0'; g.el.style.transform = `translate(${i ? 330 : 1180}px, ${g.y}px) scale(${g.size})`; });
    this.puffs.forEach(p => { p.el.style.transform = `translate(${p.x - 45 + p.way * p.at * 46}px, ${p.y - 45 - p.at * 150}px) scale(${.55 + p.at * .6})`; });
  }

  /** Letters that hang on threads: they swing a little, each in its own time. push: how hard letter i is pushed on top of that. */
  swing(letters, t, push = () => 0) {
    letters.forEach((el, i) => {
      const p = push(i);
      el.style.rotate = `${(1.1 * Math.sin(t * 1.15 + i * 1.9) + .5 * Math.sin(t * 2.3 + i) + 7 * p).toFixed(2)}deg`;
      el.style.translate = p ? `0 ${(-12 * Math.abs(p)).toFixed(1)}px` : '';
    });
  }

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
