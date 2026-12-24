// The closed curtain in front of anything that takes a while: a sign, a row of lamps that light up one by one as things arrive, and a pilot
// who can't wait. index.html holds the first one, so that it is there before any code; every other one is a copy of it.
import { h, margin, stage, settled } from './dom.js';
import { Puppet } from './theatre.js';
import { sfx } from './sound.js';

const pattern = document.getElementById('boot')?.cloneNode(true);
const LAMPS = 33, BEAT = 100;
const PEEK = [-150, -96, -40, -4, 6, 0], HIDE = [-20, -90, -170]; // how far the pilot has come out from behind the left half, a tenth of a second apart
const LEAVE = 380; // milliseconds in which the sign goes up
const DIM = 150; // from one lamp to the next: go-dark in curtain.css
const FALL = 580; // and in which the curtain falls shut

export { settled };

/** Nothing behind a curtain can be clicked. Messages stay: their box outlives every screen. */
const hush = () => { for (const el of stage().children) if (!el.matches('.toasts')) el.inert = true; };

/** The lamps go out one after the other. closed: when it is dark. */
export function lightsOut() {
  const el = h('i.lights-out');
  hush();
  stage().append(el);
  for (const i of [0, 1, 2]) setTimeout(() => sfx('lamp'), i * DIM);
  return { closed: new Promise(done => setTimeout(done, 3 * DIM + 160)), remove: () => { el.classList.add('up'); setTimeout(() => el.remove(), 260); } };
}

export class Curtain {
  /** words: what the sign says. el: a curtain that hangs already. falls: it falls shut in front of what is there now, which can't be used any more; `closed` waits for that. late: milliseconds until it starts to. */
  constructor(words, { el, still = false, chase = false, falls = false, late = 0 } = {}) {
    this.el = el || pattern.cloneNode(true); this.still = still; this.all = 0; this.done = 0;
    this.el.removeAttribute('id');
    this.el.classList.toggle('still', still);
    this.el.classList.toggle('chase', chase); // nobody knows how long it takes: the lamps run along the row
    this.sign = this.el.querySelector('p');
    if (words) this.sign.textContent = words;
    const more = Math.ceil(margin().x / 50); // the row goes on to the edges of the window
    this.lamps = Array.from({ length: LAMPS + 2 * more }, (_, i) => h('i.c-lamp', { style: `left:${(i - more) * 50}px` }));
    this.el.append(...this.lamps);
    if (falls) hush();
    if (!el) stage().append(this.el);
    if (falls) { this.el.style.setProperty('--late', `${late}ms`); this.el.classList.add('fell', 'falling'); setTimeout(() => sfx('drape'), late); }
    this.closed = falls ? new Promise(done => setTimeout(() => { this.el.classList.remove('falling'); done(); }, late + FALL)) : Promise.resolve();
    this.watch = this.watch.bind(this);
  }
  /** Waits for a list of promises. Each one that is kept lights its share of the lamps. */
  watch(list) {
    this.all += list.length;
    for (const p of list) Promise.resolve(p).then(() => { this.done++; const lit = this.lamps.length * this.done / this.all; this.lamps.forEach((el, i) => { if (i < lit) el.classList.add('on'); }); }, () => {});
    return Promise.all(list);
  }
  /** Room for a sentence instead of a word or two. Returns the element to write it in. */
  small() { this.el.classList.add('small'); return this.sign; }
  /** Once its picture is here, a pilot looks round the edge of the curtain. */
  peek(id) {
    if (this.gone || !this.el.isConnected) return;
    const pup = new Puppet(id), { x0, x1, y1 } = pup.box, k = Math.min(270 / (x1 - x0), 1.5), place = this.el.querySelector('.c-pilot');
    pup.el.style.cssText = `width:${pup.el.width / 2 * k}px;left:${862 - (x0 + x1) / 2 * k}px;top:${838 - y1 * k}px`;
    place.append(pup.el);
    if (this.still) return;
    let n = 0;
    const step = () => {
      if (!this.el.isConnected) return clearInterval(beat);
      const x = this.hiding != null ? HIDE[Math.min(this.hiding++, HIDE.length - 1)] : PEEK[Math.min(n, PEEK.length - 1)];
      place.style.translate = `${x}px 0`;
      pup.show(`idle${(n++ >> 2) % 4}`);
    }, beat = setInterval(step, BEAT);
    step();
  }
  /** The sign goes up and the pilot hides. The curtain stays shut: what comes next stands behind the same one. */
  async leave(cls = '') {
    this.gone = true;
    if (this.still) return;
    if (cls) this.el.classList.add(cls);
    this.hiding = 0;
    this.el.classList.add('leaving');
    await new Promise(done => setTimeout(done, LEAVE));
  }
  /** For the book, which hangs the same curtain and a sign of its own. If the sign hangs here already it turns its edge to us, and the book goes on with the back of it.
      Returns whether it did. */
  async turn() {
    const hangs = !this.still && this.sign.getBoundingClientRect().bottom > 0;
    await this.leave(hangs ? 'turns' : '');
    return hangs;
  }
  /** The book is there. Only the lamps are left, and they go out softly in front of its own. */
  fade() { this.gone = true; if (this.still) return this.remove(); this.el.classList.add('fading'); setTimeout(() => this.remove(), 900); }
  /** It opens on what is behind it now. */
  part() { this.gone = true; if (this.still) return this.remove(); this.el.classList.add('leaving', 'parting'); setTimeout(() => this.remove(), 850); }
  remove() { this.gone = true; this.el.remove(); }
}
