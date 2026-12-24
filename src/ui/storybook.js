// The opening: a pop-up book on the stage of the title tells how the food wars began. This file has the book, the theatre round it and
// the show; book/kit.js the timetable, book/pages.js what stands on the seven pages, book/sound.js what is heard.
// It moves like the title, ten steps a second, and every step follows from its number alone: draw(120) is always the same picture.
import { h, margin, settled } from './dom.js';
import { pelmet, wings } from './theatre.js';
import { S, E, END, OPEN, FOLD, PAGES, BANG, BEAT, PLUG, CABLE, GLOW, BULBS, FULL, DYING, LAST, SHUT, FALL, BULB, TEXT, SIZE, OLD, Page, cable, cut, dies, flipped, frame, key, light, lights, net, pageAt, put, run, says, show } from './book/kit.js';
import { FILL, FOUND, KNOT, WIRES, PLUGGED, night } from './book/pages.js';
import { CUES, Sounds, popping } from './book/sound.js';

/** One of something for each bulb. The row goes on to the edges of the window. */
const row = draw => { const more = Math.ceil(margin().x / 50); return Array.from({ length: BULB + 2 * more }, (_, i) => draw(i - more)); };
export const STILLS = [E[1] - 3, S[2] + 56, E[3] - 20, E[4] - 18, E[5] - 6, E[6] - 22, S[7] + 50]; // one picture for each page when nothing may move
const ANGLES = [0, 4, 12, 25, 42, 62, 84, 107, 129, 148, 163, 174, 180];
/** What is printed and glued on the back of every page. */
const BACKS = {
  1: () => [cut('rays', 230, -270), cut('sun', 600, 100), cut('clouds', 80, 60), cut('land', 80, 180)], 2: () => [cut('rays', 230, -270), cut('clouds', 80, 60), cut('land', 80, 180)],
  3: () => [cut('dusk', 80, 60)], 4: () => [cut('rays', 230, -270), cut('clouds', 80, 60), cut('land', 80, 180)], 5: () => [cut('rays', 230, -270), cut('clouds', 80, 60), cut('coast', 80, 200)],
  6: () => [cut('rays', 230, -270), cut('sun', 600, 100), cut('clouds', 80, 60), cut('land', 80, 180)], 7: () => [cut('ash', 80, 60)],
};

/** The pictures that are seen while the book lies closed. */
export const CLOSED = ['wall', 'drape-l', 'drape-r', 'floor', 'cover', 'rays', 'sun', 'clouds', 'land', 'page', 'ground', 'lip', 'front', 'valance', 'bulb', 'panel'];

/** For each page the beats of the rehearsal: what is special about it, and how it stands up, folds down and turns. */
const DRILL = [[S[1] - 11, S[1] + 18, S[1] + 22], [S[2] + 20, S[2] + 60, S[2] + 90], [S[3] + 33, S[3] + 37, S[3] + 65], [S[4] + 4, S[4] + 23, S[4] + 60], [S[5] + 19, S[5] + 33, FOUND + 1], [S[6] + 40, BANG + 1, S[6] + 78], [S[7] + 2, S[7] + 36, S[7] + 104]]
  .map((own, i) => [...own, S[i + 1] + 1, S[i + 1] + 12, E[i + 1] - 12, E[i + 1] + 2, E[i + 1] + 10]);

/** The largest pictures, and the beats at which they are fetched. */
const LARGE = { [OPEN - 18]: 'gold', [OPEN - 12]: 'wise' };

export class Storybook {
  /** still: no movement, one picture for each page. done: called when it is over; without it the book offers to be read again. */
  constructor({ still = false, volume = .5, music = .5, done = null } = {}) {
    Object.assign(this, { still, volume, music, done, jobs: [] });
    this.el = h('section.book', { 'aria-label': 'The Loaf That Never Ran Out' });
    this.build();
    const fetch = names => names.map(src => { const i = new Image(); i.src = src; return i.decode().catch(() => i.complete && i.naturalWidth || console.error('No picture', src)); });
    const all = [...Object.keys(SIZE).map(n => `assets/book/${n}.webp`), ...Object.keys(OLD).map(n => `assets/title/${n}.webp`)], closed = CLOSED.map(n => `assets/${SIZE[n] ? 'book' : 'title'}/${n}.webp`);
    this.loads = [document.fonts.load('20px Scissor'), ...fetch([...closed, 'assets/title/opener.webp'])]; // what the closed book shows; the pages follow while it waits to be opened
    this.ready = Promise.all(this.loads);
    this.pictures = this.ready.then(() => Promise.all(fetch(all.filter(src => !closed.includes(src))))).then(() => { this.fetched = true; });
    this.keys = e => { if (this.running && e.key === 'Escape') this.finish(); }; // it is told at its own pace: nothing turns a page early, it can only be skipped as a whole
    addEventListener('keydown', this.keys);
    this.draw(0);
  }

  // ---------------------------------------------------------------- what there is
  build() {
    const job = f => this.jobs.push(f), every = (el, f) => { job(b => f(el, b)); return el; };
    this.pages = Array.from({ length: PAGES }, (_, i) => { const p = new Page(i + 1, this.still); FILL[i + 1](p); return p; });
    this.cues = [...CUES, ...popping(this.pages)];
    this.sheets = this.pages.map((p, i) => [...new Map([...BACKS[i + 1](), ...[p.el, p.sign].flatMap(el => [...el.querySelectorAll('.cut')])].filter(el => el.style.backgroundImage).map(el => [el.style.backgroundImage, el])).values()]); // one of each picture on a page

    // dusk falls with page 3 and lifts as the bulbs come on; the nights of page 2; and the last evening
    const gloom = every(h('div.gloom'), (el, b) => put(el, { opacity: Math.max(night(b) * .34, b < E[6] ? key(b, [E[2] + FOLD, 0], [S[3] + 6, .5], [GLOW, .5], [BULBS, .34], [FULL, .1], [FULL + 2, 0]) : key(b, [E[6] + FOLD, 0], [S[7] + 4, .22], [DYING, .3], [LAST - 9, .66], [LAST - 1, .68], [LAST, .9])).toFixed(2) }));
    const blaze = every(h('div.blaze'), (el, b) => put(el, { opacity: key(b, [BULBS, 0], [FULL - 1, .6], [FULL, 1.6], [FULL + 5, 1], [DYING, 1], [LAST - 9, .1], [LAST, 0]).toFixed(2) }));
    const bulbs = () => row(i => { const one = cut('bulb'), on = lights(i), off = dies(i);
      return every(h('div.lampion', { style: `left:${i * 50}px;top:16px` }, one), (el, b) => { const lit = b >= on && b < off && b !== off - 2 - i % 3; frame(one, lit ? 1 : 0); el.classList.toggle('on', lit); }); });
    // the curtain opens on the book and falls after page 7, when the front of the stage is dark too. It stays dark: the title begins behind the same curtain and brings the light back
    const house = b => `brightness(${key(b, [LAST - 9, 1], [LAST, .45]).toFixed(2)})`, width = b => b < 14 ? key(b, [1, 1], [3, .9], [9, .06], [10, .03], [11, 0]) : (1 - Math.cos(Math.PI * key(b, [SHUT - 1, 0], [SHUT + FALL, 1]))) / 2;
    const curtain = [1, -1].map(s => every(cut('panel', s < 0 ? -10 : 750, -30), (el, b) => { const w = width(b); show(el, w > 0); put(el, { filter: house(b), transformOrigin: s < 0 ? '0 50%' : '100% 50%', transform: `scaleX(${(s < 0 ? w : -w).toFixed(3)})${s < 0 ? '' : ' translateX(100%)'}` }); }));

    // the strip with the story
    const lines = TEXT.map(([n, , text]) => {
      const from = says(n, 0), line = h(`p.telling${text.length > 60 ? '.long' : ''}`, { 'aria-label': text });
      text.split(' ').forEach((w, i) => line.append(every(h('span', { 'aria-hidden': 'true' }, w), (el, b) => { const s = b - says(n, i); put(el, { opacity: s >= 0 ? 1 : 0, transform: s === 0 ? 'translateY(-7px) rotate(-5deg) scale(1.12)' : 'none' }); })));
      return every(line, (el, b) => show(el, b >= from && b < E[n]));
    });

    this.el.append(cut('wall', -40, -30), this.nook = h('div.nook'), cut('drape-l', -40, -30), cut('drape-r', 1340, -30), cut('floor', -40, 770), this.volumeOf(job),
      ...this.pages.map(p => p.el), ...this.wires(job, every), ...this.pages.map(p => p.sign), ...lines, gloom, ...this.pages.map(p => p.glow),
      ...curtain, every(wings(), (el, b) => put(el, { filter: house(b) })), every(pelmet(), (el, b) => put(el, { filter: house(b) })), every(cut('valance', -40, -16), (el, b) => put(el, { filter: house(b) })), ...bulbs(), blaze);
  }

  /** The book itself. Every spread is there as a whole, and once more as the two halves of the leaves that turn. */
  volumeOf(job) {
    const suns = [];
    const spread = n => { const back = BACKS[n](); if (n !== 3 && n !== 7) suns.push(back[0]); return [h('div.view', ...back), cut('page', 100, 60), cut('ground', 110, 560)]; };
    const half = (side, ...kids) => h('div.half.' + side, h('div.all', ...kids, h('div.fold')));
    const covers = () => [cut('cover', 80, 50), cut('lip', 130, 690)];
    const wholes = [1, 2, 3, 4, 5, 6, 7].map(n => { const [c, lip] = covers(); return h('div.all', c, ...spread(n), lip, h('div.fold')); });
    const leaves = [1, 2, 3, 4, 5, 6].map(n => h('div.flap', half('r', ...spread(n)), half('l', ...spread(n + 1))));
    const [c, lip] = covers(), lid = h('div.flap', half('r', cut('front', 790, 50)), half('l', c, ...spread(1), lip));
    lid.firstChild.querySelector('.fold').remove();
    const shade = h('div.shade'), shadow = shade.appendChild(h('div')), volume = h('div.volume', ...wholes.toReversed(), shade, ...leaves, lid);
    const steep = (flap, v) => { const dim = `brightness(${(1 - .45 * Math.sin(v * Math.PI / 180)).toFixed(2)})`; put(flap.firstChild, { filter: dim }); put(flap.lastChild, { filter: dim }); }; // the steeper it stands, the less light it gets
    job(b => {
      const a = run(ANGLES, b - OPEN), turning = n => n > 0 && n < PAGES && b >= E[n] + FOLD && b < S[n + 1];
      put(volume, { transform: `translateX(${(-337 * (1 - a / 180)).toFixed(1)}px)` });
      show(lid, b < S[1]); put(lid, { transform: `rotateY(${-a}deg)` }); steep(lid, a);
      leaves.forEach((leaf, i) => { const on = turning(i + 1); show(leaf, on); if (!on) return; const t = run(ANGLES, b - E[i + 1] - FOLD); put(leaf, { transform: `rotateY(${-t}deg)` }); steep(leaf, t); });
      wholes.forEach((el, i) => { const n = i + 1, old = turning(n), young = turning(n - 1); // while a leaf turns, the left half of the old spread and the right half of the new one can be seen
        show(el, n === 1 ? b > OPEN && b < S[2] : b >= E[n - 1] + FOLD && (n === PAGES || b < S[n + 1]));
        put(el, { clipPath: old ? 'inset(0 800px 0 0)' : young || (n === 1 && b < S[1]) ? 'inset(0 0 0 800px)' : 'none' }); });
      const open = b < S[1] ? a : run(ANGLES, b - E[pageAt(b) - 1] - FOLD), tall = Math.sin(open * Math.PI / 180), wide = 690 * Math.abs(Math.cos(open * Math.PI / 180)) + 230 * tall; // what the leaf in the air keeps the light from
      show(shade, tall > .01 && (b >= S[1] || open <= 90)); // under the left half of the cover there is no book yet
      put(shadow, { width: `${wide.toFixed(0)}px`, transform: open > 90 ? 'scaleX(-1)' : 'none', opacity: (.25 + .5 * tall).toFixed(2) });
      for (const s of suns) put(s, { transform: `rotate(${this.still ? 0 : Math.floor(b / 2) * .8}deg)` });
    });
    return volume;
  }

  /** The cable from the tortoise to the bulbs. Between two pages it is drawn back to the curtains. */
  wires(job, every) {
    const all = net(), runs = [...WIRES, ''].map(d => cable(all, d)), sparks = [...WIRES, ''].map(d => light(all, d));
    const jack = cut('plug'), flash = cut('spark', 612, 408), KEPT = [53, 43]; // how much of each cable hangs on its curtain
    job(b => {
      show(all, b >= CABLE); show(jack, false); show(flash, b >= PLUG && b < PLUG + 4); put(flash, { rotate: `${(b % 2) * 14}deg` });
      if (b < CABLE) return;
      const laid = KEPT.map(k => key(b, [CABLE, 0], [PLUG - 4, 100], ...[3, 4, 5, 6].flatMap(n => [...n > 3 ? [[S[n] + 3, k], [S[n] + PLUGGED - 2, 100]] : [], [E[n], 100], [E[n] + FOLD, k]])));
      runs.slice(0, 2).forEach((ps, i) => ps.forEach(p => p.setAttribute('stroke-dasharray', `${laid[i].toFixed(1)} 200`)));
      const n = pageAt(b), at = n === 3 ? PLUG : S[n] + PLUGGED, joined = n <= 5 && b >= at - 4 && b < E[n], bright = b < DYING && b >= GLOW; // on page 6 it ends at the machine
      if (joined) {
        const x = key(b, [at - 4, 560], [at - 2, 548], [at - 1, 552], [at, 600]), y = key(b, [at - 4, 590], [at - 2, 482], [at, 473]);
        show(jack, true); put(jack, { transform: `translate(${x}px, ${y}px)` });
        runs[2].forEach(p => p.setAttribute('d', `M${KNOT}C${KNOT[0] - 10} ${KNOT[1] - 50} ${x - 40} ${y + 60} ${x + 12} ${y + 30}`));
        sparks[2].forEach(p => p.setAttribute('d', runs[2][0].getAttribute('d')));
      }
      runs[2].forEach(p => { p.style.display = joined ? '' : 'none'; });
      const front = key(b, [GLOW, 100], [BULBS, 0]);
      sparks.slice(0, 2).forEach((pair, i) => pair.forEach(p => { // dashes of light that run outwards
        let dash = '0', from = 0;
        for (let s = 100 - ((this.still ? 0 : b * 3) % 9) - 90; s < 100; s += 9) if (s >= front && s > 0 && s + 3.5 <= laid[i]) { dash += ` ${(s - from).toFixed(1)} 3.5`; from = s + 3.5; }
        p.style.display = bright && from ? '' : 'none'; p.setAttribute('stroke-dasharray', dash + ' 200');
      }));
      sparks[2].forEach(p => { p.style.display = joined && b >= Math.max(at, GLOW - 2) ? '' : 'none'; p.setAttribute('stroke-dasharray', '20 32'); p.setAttribute('stroke-dashoffset', this.still ? 0 : b * 17 % 52); });
    });
    return [all, jack, flash, ...[[60, 176], [57, 606], [1540, 176], [1543, 606]].map(([x, y]) => every(cut('clamp', x - 24, y - 20), (el, b) => show(el, b >= CABLE + (y < 300 ? 2 : 4))))];
  }

  draw(b) {
    this.beat = b;
    for (const f of this.jobs) f(b);
    for (const p of this.pages) p.draw(b);
  }

  // ---------------------------------------------------------------- showing it
  button(cls, text, click) { const b = h('button.' + cls, { type: 'button', onclick: click }, text); this.el.append(b); return b; }
  /** The sign on two threads that opens the book. turned: it hung here while the pictures came, and this is its back. Otherwise it comes down. */
  hang(text, click, turned) { const b = h('button.begin', { type: 'button', onclick: click }, text); this.el.append(h(`div.hanger${turned ? '.over' : ''}`, b)); return b; }
  clear() {
    this.el.querySelectorAll('button:not(.begin)').forEach(b => b.remove());
    const sign = this.el.querySelector('.hanger:not(.up)');
    if (!sign) return;
    if (this.still) return sign.remove();
    sign.inert = true; sign.classList.add('up'); setTimeout(() => sign.remove(), 400); // it goes up as the curtain opens
  }
  /** Browsers allow no sound before a click, so somebody has to open the book. */
  invite(turned) { this.clear(); this.draw(0); if (this.done) this.button('skip', 'Skip the story', () => this.finish()); this.hang('Open the book', () => this.open(), turned).focus({ preventScroll: true }); }
  /** The first time a browser draws a kind of light, shade or fold, it stops to prepare for it, up to a quarter of a second for each. So all pages are drawn
      a few times at once behind a closed curtain, before anybody can open the book. One small picture stands in for all of theirs: those come in read(). */
  async rehearse() {
    if (this.still) return;
    const cover = this.cover = h('div.all.cover', cut('floor', -40, 770), flipped(cut('panel', 750, -30)), cut('panel', -10, -30), wings(), pelmet(), cut('valance', -40, -16), ...row(i => cut('bulb', i * 50 - 20, -4))), rest = () => new Promise(done => requestAnimationFrame(() => setTimeout(done, 20)));
    this.el.append(cover); this.el.classList.add('drill');
    for (let i = 0; i < DRILL[0].length; i++) {
      await rest();
      if (this.cover !== cover) return; // somebody has opened the book
      this.draw(DRILL[i % PAGES][i]); this.pages.forEach((p, n) => p.draw(DRILL[n][i]));
    }
    await rest(); if (this.cover !== cover) return;
    this.el.classList.remove('drill');
    for (const b of [OPEN + 4, S[1] + 12]) { this.draw(b); await rest(); if (this.cover !== cover) return; } // the first page with its own pictures
    this.uncover();
  }
  /** A large picture stops everything for up to a sixth of a second when it is shown for the first time, and again when it was not seen for half a minute.
      So each is shown beforehand in a nook behind the valance, two dots of it. Those of the next page come one by one, a beat for each: the story moves in
      steps of a beat, and nobody sees the stop between two of them. Those of page 1 and the largest come while the closed book lies there and nothing moves;
      the largest stay. */
  read(b) {
    const n = b < S[1] ? 1 : pageAt(b) + 1, i = b - (n === 1 ? OPEN - 22 : S[n - 1] + 24), next = i >= 0 && this.sheets[n - 1]?.[i];
    if (i === 0) this.nook.querySelectorAll('.cut:not(.stays)').forEach(el => el.remove());
    for (const el of [next && next.cloneNode(), LARGE[b] && cut(LARGE[b])]) if (el) {
      if (!next || el.style.backgroundImage !== next.style.backgroundImage) el.classList.add('stays');
      el.style.cssText += ';left:0;top:0;transform:none;display:block;opacity:1;filter:none';
      this.nook.append(el);
    }
  }
  /** Opens the book, as soon as its pages are here. */
  open() {
    if (this.fetched) return this.play();
    const button = this.el.querySelector('.begin');
    if (button) button.textContent = 'Opening…';
    const asked = this.asked = {};
    this.pictures.then(() => { if (this.asked === asked) this.play(); });
  }
  /** Takes the painted curtain away, and puts the book back as it lay: behind it may be any page. */
  uncover() { if (!this.cover) return; this.cover.remove(); this.cover = null; this.el.classList.remove('drill'); this.draw(0); }
  /** One picture, and nothing moves. */
  show(b) { this.stop(); this.draw(b); }

  play(from = 0) {
    this.stop(); this.clear();
    if (this.still) return this.leaf(0);
    this.button('skip', 'Skip', () => this.finish());
    this.running = true;
    this.sound = new Sounds(this.volume, this.music, from);
    let start = performance.now() - from * BEAT, last = from - 1, left;
    this.away = () => { if (document.hidden) left = performance.now(); else if (left) { start += performance.now() - left; left = 0; } }; // the story waits while nobody sees it, as its music does
    document.addEventListener('visibilitychange', this.away);
    const tick = now => {
      const b = Math.max(from, Math.floor((now - start) / BEAT));
      if (b !== last) {
        for (const [at, name, x] of this.cues) if (at > last && at <= b && b - at < 3) this.sound[name](x);
        this.sound.feed(b);
        this.draw(Math.min(b, END));
        while (last < b) this.read(++last);
      }
      if (b >= END) return this.end();
      this.raf = requestAnimationFrame(tick);
    };
    this.raf = requestAnimationFrame(tick);
  }
  /** Reduced motion: a still for each page, turned by hand. */
  leaf(n) {
    this.clear(); this.draw(STILLS[n]);
    if (n === PAGES - 1) return this.done ? this.button('again', 'Raise the curtain', () => this.done()).focus() : this.end();
    if (this.done) this.button('skip', 'Skip', () => this.finish());
    this.button('again', 'Turn the page', () => this.leaf(n + 1)).focus();
  }
  finish() { this.stop(.3); if (!this.done) this.draw(END); this.end(); }
  end() { this.running = false; if (this.done) return this.done(); this.clear(); this.button('again', 'Watch it again', () => this.play()).focus(); }
  /** soft: how gently the sound goes, see Sounds.stop. */
  stop(soft) { this.asked = null; this.uncover(); cancelAnimationFrame(this.raf); document.removeEventListener('visibilitychange', this.away); this.running = false; this.sound?.stop(soft); this.sound = null; }
  /** melt: for so many milliseconds the last picture melts away over the screen that comes next. */
  unmount(melt = 0) {
    this.stop(.3);
    removeEventListener('keydown', this.keys);
    if (!melt || !this.el.isConnected) return this.el.remove();
    this.el.inert = true;
    this.el.classList.add('leaving');
    // Building the screen behind stops the browser for most of a second. Melting starts after that, or the fade would be over unseen.
    settled(3000).then(() => { this.el.animate({ opacity: [1, 0] }, { duration: melt, easing: 'ease-in-out', fill: 'forwards' }).onfinish = () => this.el.remove(); });
  }
}
