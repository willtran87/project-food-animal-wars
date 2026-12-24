// Between-battle screen: the shop room. Racks hang on the peg board, offers stand on the shelves, spare gear lies in the crate.
import { ITEMS, CLASSES, RARITY } from '../data/items.js';
import * as R from '../core/run.js';
import { COLS, ROWS, shape, cellsOf, test, starLinks, relations, chain, fusions, contents, isBag, isMain, worn, findSpot } from '../core/grid.js';
import { LIMIT, carried, placeOf } from '../core/arms.js';
import { Fight, BUFFS } from '../core/fight.js';
import { STATUS, pct } from '../core/text.js';
import { h, icon, rich, card, tastes, note, showTip, hideTip, hint, at, boxOf, toast, stage } from './dom.js';
import { itemImg, itemUrl, tiled, socketSpot } from './art.js';
import { Standee, PLACE } from './standee.js';
import { winFlags, stamp } from './shop.js';
import { mend, MEND } from './tear.js';
import { burst, pin, tell, twine } from './merge.js';
import { sfx } from './sound.js';
import { playMusic, stopMusic } from './music.js';
import { openManual, openSettings } from './panels.js';
import { GULP, facing, gulp, nameOf, outline, ties, touches, wires } from './links.js';
import { Dangle, act, anyAct, enliven, friends, isAlive } from './critters.js';
import { Room, middle } from './room.js';
import { toss, slide, press, pop } from './flight.js';

// These places are modelled into the backdrop: keep them in step with tools/blender/mech/room.py.
const C = 68, GX = 34, GY = 40;
const TRAY = { x: 612, y: 652, w: 432, h: 190 };
const SHELF = [[1268, 226], [950, 410], [1268, 410], [950, 594], [1268, 594]], WIDE = 310, TALL = 146; // left end and top of the board under each offer
const inBox = (p, b) => p.x >= b.x && p.y >= b.y && p.x < b.x + b.w && p.y < b.y + b.h;
const CHUTE = { x: 1086, y: 636, w: 236, h: 236 };
const PURSE = { x: 64, y: 629 }; // where scrap is counted
const DOZE = 40; // seconds without a hand on anything until the pilot nods off
const BOARD = { x: GX - 20, y: GY - 20, w: COLS * C + 40, h: ROWS * C + 40 };

/** Long weapons lie on the shelf, the rest stands. */
const laid = id => { const s = shape(id); return s.h > 2 && s.h > s.w && (s.w === 1 || ITEMS[id].weapon) ? 1 : 0; };
const lies = l => l.at.map(p => [p.uid, p.x, p.y, p.r].join()).sort().join(' ');

const CORES = 'Losing a battle burns one core. Lose all five and you wash out. One is issued again at drill 8, and one if you stay on after ten wins.';

export function rationCard(run) {
  const punch = Array.from({ length: R.WINS }, (_, i) => h(`span.punch${i < run.wins ? '.done' : ''}`, i < run.wins ? icon('medal') : String(i + 1)));
  const cores = Array.from({ length: R.LIVES }, (_, i) => icon(i < run.lives ? 'life' : 'dead'));
  return h('div.ration',
    h('div.round', h('b', `Drill ${run.round}`), h('span', run.survival ? `Extra drills, ${run.wins} wins` : `${CLASSES[run.cls].name}`)),
    h('div.punches', { role: 'img', 'aria-label': `${run.wins} of ${R.WINS} wins` }, ...punch),
    hint(h('div.cores', { role: 'img', 'aria-label': `${run.lives} spare cores left` }, ...cores), () => note('Spare cores', CORES)));
}

export class Bench {
  /** @param how it comes into view: 'arrive', piece by piece, or 'mend', from the two halves that the battle left. behind: it is put up behind the curtain and starts with open(); its pilot is still on the way */
  constructor(app, how = 'arrive', behind = false) {
    this.how = app.settings.still ? null : how; this.behind = behind; this.hush = { arrive: behind ? 560 : 420, mend: MEND }[this.how] || 0; // until then nobody sees what happens
    this.app = app; this.run = app.run; this.drag = null; this.hover = null;
    this.past = []; this.next = []; this.now = R.layout(this.run);
    this.pilot = new Standee(this.run.cls); this.calm = 0; this.zzz = 0; this.glance = 0;
    this.pilot.el.addEventListener('pointerdown', () => { this.react('cheer', .8); this.pilot.say('heart'); sfx('chirp', 5); }); // a pat on the back
    this.room = new Room(() => app.settings.still);
    this.room.bite = it => { this.react('wince', .55); if (isAlive(it.id)) this.crowd('hop', 40); };
    this.body = h('div.desk');
    this.el = h('div.screen.bench', h('i.walls'), this.room.el, this.body, this.room.front);
    this.hand = new Map(); this.flights = new Map(); this.stocked = new WeakSet(); this.shelf = []; // for travel() and restock()
    this.cash = this.run.scrap; this.cashFrom = 0; this.egg = 3; this.muse = 12;
    this.down = this.down.bind(this); this.move = this.move.bind(this); this.up = this.up.bind(this);
    this.key = this.key.bind(this); this.wheel = this.wheel.bind(this); this.menu = this.menu.bind(this);
  }

  mount() {
    stage().append(this.el);
    playMusic('shop', { slowly: 2 });
    addEventListener('pointermove', this.move); addEventListener('pointerup', this.up); addEventListener('pointercancel', this.up);
    addEventListener('keydown', this.key); addEventListener('wheel', this.wheel, { passive: false }); addEventListener('contextmenu', this.menu);
    this.draw();
    if (this.how === 'mend') mend(this.el);
    if (this.how === 'arrive') { this.el.classList.add('arrive', ...this.behind ? ['behind', 'empty'] : []); if (!this.behind) sfx('rustle'); }
    this.hush ? this.room.later(this.hush, () => this.welcome()) : this.welcome();
    let last = performance.now();
    const loop = now => {
      if (!this.el.isConnected) return;
      this.pilot.tick((now - last) / 1000, this.app.settings.still);
      this.tick((now - last) / 1000);
      last = now;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  /** Only to be looked at: nothing in it moves or listens. */
  draft() { this.draw(); return this; }
  /** The curtain opens. */
  open() { this.el.classList.remove('behind'); sfx('rustle'); }
  /** The pilot sets off for the title. */
  release() { this.el.classList.add('empty'); }
  /** The pilot steps onto its platter. */
  arrived() { this.el.classList.remove('empty'); this.pilot.hop(); sfx('land'); }
  welcome() {
    const last = this.run.history.at(-1);
    this.hush = 0;
    if (this.how === 'arrive') this.room.later(900, () => this.el.classList.remove('arrive'));
    if (!this.forged() && last?.win && this.run.phase === 'shop') { this.react('cheer', 1.3); this.pilot.say('star', 20); } else if (last && !last.win) this.pilot.say('sweat', 22);
    this.tell();
  }
  /** After a battle its stamp comes down on the clipboard, and a win puts one more flag on the string. */
  mark() {
    const slam = this.body.querySelector('.stamp'), flag = this.run.history.at(-1)?.win && this.body.querySelector('.wins i:last-child'), late = this.hush + 330;
    if (this.how !== 'mend' || !slam) return;
    this.go(slam, { frames: [[2.7, 0], [2.7, 1], [1.7, 1], [.93, 1], [1, 1]].map(([k, o]) => ({ scale: k, opacity: o, easing: 'steps(1)' })), ms: 300 }, late);
    this.room.later(late + 210, () => { sfx('stamp'); this.go(this.body.querySelector('.clipboard'), { frames: [0, 5, -2, 0].map(y => ({ translate: `0 ${y}px`, easing: 'steps(1)' })), ms: 220 }); });
    if (flag) { this.go(flag, { frames: [[0, 1], [.3, 1.5], [1.5, 1.5], [.2, 1.3], [-1.2, 1.2], [.3, 1.1], [1, 1]].map(([x, y]) => ({ scale: `${x} ${y}`, easing: 'steps(1)' })), ms: 520 }, late + 260); this.room.later(late + 420, () => { const p = middle(flag); this.room.confetti(p.x, p.y, 14, { up: 170, wide: 90 }); }); }
  }
  /** What has just been fused. Returns how many items that were. */
  forged() {
    const made = this.run.fused || [];
    this.run.fused = [];
    if (!made.length) return 0;
    sfx('fuse'); this.react('cheer', 1.1) || this.pilot.play('attack', .5);
    this.pilot.say('star');
    made.forEach(m => { const el = this.at(m.uid); if (el) { const p = middle(el); this.room.sparks(p.x, p.y, 26); this.go(el, pop()); } });
    made.forEach(m => toast(`Fused: ${ITEMS[m.id].name}${this.run.stash.some(i => i.uid === m.uid) ? ', now in storage' : ''}`, 'gold'));
    return made.length;
  }
  /** What gear did on its own: scrap and items it brought, eggs that hatched, boxes that were opened. */
  tell(tone) {
    (this.run.news || []).forEach(n => toast(`${ITEMS[n.id].name}: ${[n.scrap && `+${n.scrap} scrap`, ...n.got.map(id => ITEMS[id].name)].filter(Boolean).join(', ')}`, tone));
    this.run.news = [];
  }
  unmount() {
    hideTip(); this.el.remove(); stopMusic();
    removeEventListener('pointermove', this.move); removeEventListener('pointerup', this.up); removeEventListener('pointercancel', this.up);
    removeEventListener('keydown', this.key); removeEventListener('wheel', this.wheel); removeEventListener('contextmenu', this.menu);
  }

  changed() {
    const now = R.layout(this.run);
    if (now.of !== this.now.of) this.past = [], this.next = []; // a move can only be taken back while you own the same gear
    else if (lies(now) !== lies(this.now)) { this.past.push(this.now); this.next = []; }
    this.now = now;
    this.app.save(); hideTip(); this.draw();
  }
  /** Take back the last move, or make it again. */
  undo(from, to) {
    const was = this.drag ? null : from.pop();
    if (!was) return;
    to.push(this.now);
    R.restore(this.run, was);
    this.now = R.layout(this.run);
    sfx('drop');
    this.app.save(); hideTip(); this.draw();
  }

  // ---------------------------------------------------------------- motion
  tick(dt) {
    const d = this.drag, over = this.mouse && inBox(this.mouse, CHUTE);
    this.room.tick(dt, d?.live && d.from !== 'shop' ? (over ? 3 : 2) : over && !d ? 1 : 0, this.mouse);
    if (this.cash !== this.run.scrap && performance.now() > this.cashFrom) this.count(dt);
    if ((this.egg -= dt) < 0) this.stir();
    this.mood(dt, d?.live ? d : null, over);
  }
  /** What the pilot and the critters make of what you do. */
  mood(dt, d, over) {
    const { pilot } = this, still = this.app.settings.still, alive = d && isAlive(d.it.id), afraid = !!alive && d.from !== 'shop' && over;
    if (afraid && !this.el.classList.contains('afraid')) pilot.say('alarm');
    this.el.classList.toggle('afraid', afraid && !still);
    if ((this.muse -= dt) < 0) { this.muse = 16 + Math.random() * 16; if (!d && !pilot.asleep) pilot.say(['tune', 'hungry', 'heart'][Math.floor(Math.random() * 3)], 22); }
    if (alive && !still) {
      const pic = d.el.querySelector(':scope > img');
      if (pic) { pic.style.transformOrigin = `${d.ox}px ${d.oy}px`; pic.style.transform = (d.dangle ??= new Dangle()).step(d, dt, afraid); }
    }
    this.glance -= dt;
    pilot.look = d ? (inBox(d.p, BOARD) ? 'back' : d.p.x > 900 && d.p.y < 620 ? 'up' : 'ahead') : this.glance > 0 ? 'up' : null;
    this.calm = d || document.querySelector('.veil') ? 0 : this.calm + dt;
    if (this.calm > DOZE && !still) {
      pilot.asleep = true;
      if ((this.zzz -= dt) < 0) { this.zzz = 1.5; this.room.snore(536, 706); }
    } else if (pilot.asleep) { pilot.asleep = false; this.zzz = 0; if (!still) this.go(pilot.el, { frames: [0, -16, 0, -5, 0].map(y => ({ transform: `translateY(${y}px)`, easing: 'ease-out' })), ms: 420 }); }
  }
  /** The pilot shows what it feels. False if nothing may move. */
  react(name, len) { if (this.app.settings.still) return false; this.calm = 0; this.pilot.play(name, len); return true; }
  /** All critters on the racks do the same, one after the other. */
  crowd(name, gap) { if (!this.app.settings.still) this.run.items.filter(i => isAlive(i.id)).forEach((i, n) => act(this.at(i.uid), name, { delay: n * gap, k: .8 })); }
  /** A critter that moves in says hello, and its neighbours answer. */
  greet(it) {
    if (this.app.settings.still || !isAlive(it.id)) return;
    const near = friends(this.run.items, it);
    this.room.later(150, () => { act(this.at(it.uid), 'hop'); near.forEach((o, i) => act(this.at(o.uid), 'hop', { delay: 210 + i * 90, k: .8 })); if (near.length) sfx('chirp', cellsOf(near[0]).length); });
  }
  /** The scrap on the clipboard runs up or down to what you have. */
  count(dt) {
    const to = this.run.scrap, left = to - this.cash;
    this.cash = this.app.settings.still || Math.abs(left) < .5 ? to : this.cash + Math.sign(left) * Math.min(Math.abs(left), dt * Math.max(14, Math.abs(left) * 6));
    this.purse.textContent = Math.round(this.cash);
    if (this.cash === to) this.swell(this.purse);
  }
  swell(el) { if (!this.app.settings.still) el.animate([{ transform: 'scale(1.35)' }, { transform: 'none' }], { duration: 260, easing: 'ease-out' }); }
  /** Now and then an egg or a critter moves by itself, or something runs through a hose. */
  stir() {
    this.egg = 1.6 + Math.random() * 3;
    if (this.app.settings.still) return;
    const one = list => list[Math.floor(Math.random() * list.length)], egg = i => ITEMS[i.id].fx.some(f => f.hatches);
    const it = one([...this.run.items, ...this.run.stash].filter(i => egg(i) || isAlive(i.id))), hose = one([...this.wires.querySelectorAll('.wire')]);
    if (it) act(this.at(it.uid), egg(it) ? 'egg' : anyAct(), { k: .6 });
    if (hose && !this.drag && Math.random() < .5) gulp(hose);
  }

  at(uid) { return this.body.querySelector(`.it[data-uid="${uid}"]`); }
  /** Where every piece of gear is seen at this moment: its middle, the size of a slot, its rotation, and what it lies on. */
  seen() { return new Map([...this.body.querySelectorAll('.it[data-uid]')].map(el => [+el.dataset.uid, { ...middle(el), cell: +el.dataset.cell, r: +el.dataset.r, on: el.dataset.on }])); }
  go(el, { frames, ms }, delay = 0, high = false) {
    if (this.app.settings.still) return null;
    if (high) { el.style.zIndex = 16; el.classList.add('flying'); }
    const a = el.animate(frames, { duration: ms, delay, fill: 'backwards' });
    a.onfinish = () => { if (high) { el.style.zIndex = ''; el.classList.remove('flying'); } };
    return a;
  }

  /** Drawing puts everything in its new place at once. This lets what moved travel there from where it was seen, or from the hand. */
  travel(was) {
    const { hand, flights } = this, now = performance.now(), main = this.run.items.find(isMain)?.uid;
    let n = 0;
    for (const [uid, to] of this.seen()) {
      const el = this.at(uid), held = hand.get(uid), from = held || was.get(uid) || (this.source && { ...this.source, cell: to.cell, r: to.r, on: 'shop' }), old = flights.get(uid);
      if (!held && old && now < old.end && old.x === to.x && old.y === to.y && old.cell === to.cell) { // still on its way there
        const a = this.go(el, old.path, old.delay, old.high);
        if (a) a.currentTime = now - old.start;
        continue;
      }
      flights.delete(uid);
      if (!from) { this.go(el, pop()); this.room.sparks(to.x, to.y, 8); continue; }
      const way = { dx: from.x - to.x, dy: from.y - to.y, scale: from.cell / to.cell, turn: ((from.r - to.r) * 90 + 540) % 360 - 180 };
      if (Math.abs(way.dx) < 1 && Math.abs(way.dy) < 1 && way.scale === 1 && !way.turn) continue;
      let path, delay = 0, high = true, drop = false;
      if (held?.put) path = to.on === 'grid' ? press(way) : toss(way, { lift: 0, spin: 5 }), drop = to.on === 'stash';
      else if (to.on === 'stash' && from.on !== 'stash') path = toss(way, { lift: Math.min(60 + n % 3 * 34, Math.max(6, Math.min(from.y, to.y) - 60 - Math.abs(way.dx) * .06)), spin: 16 + n % 4 * 7 }), delay = Math.min(420, 45 * n++), drop = true; // kicked out, but not over the top of the screen
      else if (from.on !== to.on) path = toss(way, { lift: 34, spin: 12, pull: 9500 }), drop = true;
      else path = slide(way), high = !!held;
      if (!this.go(el, path, delay, high)) continue;
      flights.set(uid, { ...to, path, delay, high, start: now, end: now + delay + path.ms });
      if (drop) this.room.later(delay + path.land, () => this.land(uid, to));
      if (uid === main) this.body.querySelectorAll('.main-rack, .main-corners').forEach(e => this.go(e, path, delay));
    }
    hand.clear(); this.source = null;
  }
  /** Gear hits the crate or a rack: a thud, some dust, and what lies next to it jumps. */
  land(uid, { x, y, on }) {
    const el = this.at(uid), it = R.find(this.run, uid);
    if (!el || !it) return;
    const s = shape(it.id, it.r), cell = +el.dataset.cell, big = s.w * s.h;
    sfx(on === 'stash' ? 'land' : 'drop');
    this.room.dust(x, y + s.h * cell / 2 - 3, s.w * cell, 4 + big);
    this.room.thump(Math.min(1, .15 + big * .1));
    if (on === 'stash') for (const o of this.body.querySelectorAll('.tray .it')) if (o !== el && Math.abs(middle(o).x - x) < 130) o.animate([{ translate: '0 0' }, { translate: `0 ${-2 - Math.min(5, big)}px`, easing: 'ease-in' }, { translate: '0 0' }], { duration: 170 });
  }

  /** New offers stand up on their shelves, and the ones before them fold away. */
  restock(was) {
    const { run, shelf, room } = this, still = this.app.settings.still;
    let n = 0;
    run.shop.forEach((o, i) => {
      const old = was.get(i), el = this.body.querySelector(`.offer[data-slot="${i}"]`);
      if (shelf[i] && shelf[i] !== o && old && !still) this.clear(old, this.bought === i);
      if (!o || this.stocked.has(o)) return;
      this.stocked.add(o);
      const k = 55 * n++ + (shelf[i] ? 70 : 0) + this.hush, { rarity } = ITEMS[o.id], pic = el.querySelector('.pic'), up = a => ({ transform: `perspective(500px) rotateX(${a}deg)`, transformOrigin: '50% 100%' });
      if (!this.go(pic, { frames: [up(-92), up(-92), { ...up(17), offset: .5 }, { ...up(-8), offset: .72 }, { ...up(3), offset: .88 }, up(0)], ms: 420 }, k)) return; // stands up like a page of a pop-up book
      room.later(k + 200, () => { sfx('drop'); const b = SHELF[i]; room.dust(b[0] + 200, b[1] - 4, 120, 4); if (rarity !== 'c' && rarity !== 'r') { const c = getComputedStyle(el).getPropertyValue('--rc'); room.sparks(b[0] + 200, b[1] - 60, rarity === 'e' ? 12 : 24, c); room.confetti(b[0] + 200, b[1] - 60, rarity === 'e' ? 8 : 16, { colours: [c, '#f6ecd0'] }); } });
      this.go(el.querySelector('.tag'), { frames: [{ transform: 'perspective(300px) rotateX(-88deg)', transformOrigin: '50% 100%' }, { transform: 'perspective(300px) rotateX(16deg)', transformOrigin: '50% 100%', offset: .7 }, { transform: 'none', transformOrigin: '50% 100%' }], ms: 240 }, k + 90);
      const flag = el.querySelector('.flag'), match = el.querySelector('.match');
      if (match) { this.go(match, { frames: [0, 0, 1.7, 1.25, .88, 1.06, 1].map(a => ({ scale: a, easing: 'steps(1)' })), ms: 430 }, k + 330); room.later(k + 480, () => { sfx('stamp'); room.confetti(SHELF[i][0] + 48, SHELF[i][1] - 96, 7, { colours: ['#7fb34e', '#f6ecd0'], up: 150 }); }); } // slapped on last
      if (flag) this.go(flag, { frames: [-24, 17, -11, 7, -4, 2, 0].map((a, i) => ({ transform: `rotate(${a}deg) scale(${i ? 1 : 0})`, transformOrigin: '50% 8%', easing: 'ease-in-out' })), ms: 1300 }, k + 60);
      this.go(pic.querySelector('.backing'), { frames: [.3, .3, .7, 1.16, .95, 1.03, 1].map(a => ({ transform: `scale(${a})`, easing: 'steps(1)' })), ms: 430 }, k + 170); // slides out from behind
    });
    if (n > 1) this.glance = 1.3;
    this.shelf = [...run.shop]; this.bought = null;
  }
  /** Take an old offer off its shelf. After a sale only the price card is left to fall over. */
  clear(old, sold) {
    old.classList.add('gone'); old.removeAttribute('tabindex');
    old.querySelectorAll(sold ? '.pic, .pin, .match, .name' : '.pin, .match, .name').forEach(e => e.remove());
    this.room.el.append(old);
    const pic = old.querySelector('.pic'), tag = old.querySelector('.tag');
    if (pic) { pic.style.transformOrigin = '50% 100%'; pic.animate([{ transform: 'perspective(500px)' }, { transform: 'perspective(500px) rotateX(-92deg)' }], { duration: 170, easing: 'ease-in', fill: 'forwards' }); } // paper folds down flat
    old.querySelector('.flag')?.animate([{ transform: 'none', opacity: 1 }, { transform: 'translateY(50px) rotate(-20deg)', opacity: 0 }], { duration: 230, easing: 'ease-in', fill: 'forwards' });
    tag.animate([{ transform: 'perspective(300px)', opacity: 1 }, { transform: 'perspective(300px) rotateX(-90deg)', opacity: .6 }], { duration: 190, easing: 'ease-in', fill: 'forwards' }).onfinish = () => setTimeout(() => old.remove(), 60);
    tag.style.transformOrigin = '50% 100%';
  }
  /** An offer that was picked up and not bought goes back to its shelf. */
  putBack(slot, from) {
    const pic = this.body.querySelector(`.offer[data-slot="${slot}"] .pic img`), it = this.run.shop[slot];
    if (!pic || !it) return;
    const to = middle(pic), s = shape(it.id, laid(it.id)), cell = boxOf(pic).w / s.w;
    this.go(pic, slide({ dx: from.x - to.x, dy: from.y - to.y, scale: from.cell / cell, turn: ((from.r - laid(it.id)) * 90 + 540) % 360 - 180 }, 230));
  }

  // ---------------------------------------------------------------- drawing
  draw() {
    const run = this.run, was = this.seen(), old = new Map([...this.body.querySelectorAll('.offer[data-slot]')].map(el => [+el.dataset.slot, el])), rows = [...this.body.querySelectorAll('.clipboard .row b')].map(b => b.textContent), first = !this.body.firstChild;
    this.have = [...run.items, ...run.stash].map(i => i.id);
    this.merges = run.shop.map(o => o ? R.merges(run, o.id) : []); // for every offer
    this.body.replaceChildren(
      winFlags(run.wins), h('div.stand', { style: `left:${PLACE.x}px;top:${PLACE.y}px` }, this.pilot.el),
      this.board(), this.hatch(), this.tray(), this.clipboard(), this.advice(),
      h('button.fight', { onpointerdown: () => this.room.hold('fight'), onpointerenter: () => { if (!this.stats.guns) this.pilot.say('alarm'); }, onclick: () => this.app.fight() }, h('span.swing', h('b', 'Fight'), h('small', `Drill ${run.round}`))),
      h('div.chute', { 'aria-label': 'Sell chute' }, h('b', 'Sell'), h('span', 'for half its price')),
      h('nav.slips', h('button', { onclick: () => openManual(run.cls) }, 'Field manual'), h('button', { onclick: () => openSettings(this.app) }, 'Settings')),
      run.swap ? this.swap() : '',
    );
    const q = s => this.body.querySelector(s);
    this.room.bind({ fight: q('.fight .swing'), restock: q('.reroll .swing'), chute: q('.chute') });
    this.purse = q('.row.cash b'); this.purse.textContent = Math.round(this.cash);
    if (!first) { this.travel(was); [...this.body.querySelectorAll('.clipboard .row b')].forEach((b, i) => { if (i && b.textContent !== rows[i]) this.swell(b); }); }
    this.restock(old);
    if (first) this.mark();
  }

  hatch() {
    const run = this.run, menu = run.menu;
    const slots = run.shop.map((o, i) => {
      const [x, y] = SHELF[i], place = { style: `left:${x}px;top:${y - TALL}px` };
      if (!o) return h('div.offer.sold', { ...place, 'aria-label': 'Sold' }, !menu && h(`i.sold-card${this.bought === i ? '.fresh' : ''}`, 'Sold'));
      const d = ITEMS[o.id], r = laid(o.id), s = shape(o.id, r), cell = Math.min(C, 204 / s.w, TALL / s.h), price = R.priceOf(o), salvage = R.isSalvage(o.id);
      const el = h(`div.offer.r-${d.rarity}${o.held ? '.held' : ''}${price > run.scrap ? '.dear' : ''}${menu ? '.special' : ''}`, { ...place,
        tabindex: 0, role: 'button', 'aria-label': `${d.name}, ${price} scrap${this.merges[i].length ? `. ${tell(this.merges[i])}` : ''}`, data: { slot: i },
        onpointerdown: e => this.down(e, { from: 'shop', slot: i, it: { uid: -1, id: o.id, x: 0, y: 0, r, gl: [] } }),
        ondblclick: () => this.quickBuy(i),
        onkeydown: e => { if (e.key === 'Enter') this.quickBuy(i); },
      },
        h('div.pic', h('i.backing', { style: `--w:${s.w * cell}px;--h:${s.h * cell}px` }, h('i', { style: `background-image:url(${itemUrl(o.id, r)});filter:url(#back-${menu ? 'u' : d.rarity})` })), itemImg(o.id, r, cell)),
        h('div.tag', o.sale ? h('s', String(d.cost)) : h('b', String(price)), icon('scrap')),
        (o.sale || salvage) && h(`div.flag${salvage ? '.salvage' : ''}`, h('span', salvage ? 'Salvage' : 'Half'), o.sale && h('b', String(price))),
        this.merges[i].length > 0 && burst(this.merges[i]),
        h('div.name', d.name),
        !menu && h('button.pin', { 'aria-pressed': o.held, 'aria-label': o.held ? 'Release this offer' : 'Hold this offer for the next drill',
          onpointerdown: e => e.stopPropagation(), ondblclick: e => e.stopPropagation(), onclick: () => this.hold(i) }, o.held ? 'Held' : 'Hold'));
      if (isAlive(o.id) && !this.app.settings.still) { enliven(el.querySelector('.pic'), { id: o.id, r, uid: i }); el.addEventListener('pointerenter', () => { if (!this.drag) act(el.querySelector('.pic'), 'hop', { k: 1.2 }); }); }
      if (this.merges[i].length) { for (const on of ['pointerenter', 'focus']) el.addEventListener(on, () => this.tie(slot => slot === i)); for (const off of ['pointerleave', 'blur']) el.addEventListener(off, () => this.untie()); }
      return this.tipOn(el, () => card({ id: o.id, gl: [] }, { have: this.have }), () => ({ ...boxOf(el), x: 962, w: 616 })); // beside the shelves, so no offer is covered
    });
    const cost = R.rerollCost(run);
    if (menu) return h('section.hatch', { 'aria-label': menu === 'core' ? 'Frame cores' : 'Tunings' }, ...slots,
      h('button.reroll', { onpointerdown: () => this.room.hold('restock'), onclick: () => this.reroll() }, h('span.swing', h('b', 'Skip'), h('small', `Buy no ${menu === 'core' ? 'core' : 'tuning'}, see the usual offers`))));
    const p = R.perks(run), odds = Object.entries(R.ODDS).map(([k, by]) => [k, by[Math.min(run.round, by.length) - 1]]);
    return h('section.hatch', { 'aria-label': 'Serving hatch' }, ...slots,
      h('button.reroll', { onpointerdown: () => this.room.hold('restock'), onclick: () => this.reroll(), disabled: run.scrap < cost }, h('span.swing', h('b', 'Restock ', icon('scrap'), String(cost)),
        h('small', run.rerolls < 4 ? `${4 - run.rerolls} at this price` : 'Held offers stay'))),
      hint(h('div.odds', { tabindex: 0, 'aria-label': `Chances in drill ${run.round}` }, ...odds.map(([k, n]) => h(`span.r-${k}${n ? '' : '.no'}`, `${n}%`))),
        () => h('div.card.plain', h('header', h('h3', `Chances in drill ${run.round}`)), h('dl.chances',
          ...odds.flatMap(([k, n]) => [h(`dt.r-${k}`, RARITY[k].name), h('dd', `${n}%`)]),
          h('dt', 'Half price'), h('dd', pct(p.sale)), h('dt', 'Salvage, when the hatch opens'), h('dd', pct(p.salvage)),
          ...(p.swap ? [h('dt', 'Swap offer'), h('dd', pct(p.swap))] : [])),
          p.lift > 0 && h('div.fx', h('p', 'Your punch card moves one offer up a rarity.')))));
  }

  /** Runs twine from offers to the gear they would merge with. which(slot, item): whether this pair is meant. */
  tie(which) {
    if (this.drag || this.hush) return;
    this.untie();
    const ends = this.merges.flatMap((list, i) => list.flatMap(m => m.with.filter(it => which(i, it)).map(it => [this.body.querySelector(`.offer[data-slot="${i}"] .match`), this.at(it.uid)?.querySelector('.pair')]))).filter(([a, b]) => a && b);
    if (!ends.length) return;
    ends.flat().forEach(e => e.classList.add('called'));
    this.cord = twine(ends);
    this.body.append(this.cord.el);
  }
  untie() {
    if (this.drag?.live) return; // what an offer goes with stays marked while it is in the hand
    this.cord?.el.remove(); this.cord = null;
    this.body.querySelectorAll('.called').forEach(e => e.classList.remove('called'));
  }

  /** Someone at the hatch wants one of your items and offers another for it. */
  swap() {
    const { uid, id } = this.run.swap, it = R.find(this.run, uid);
    const pic = k => { const s = shape(k); return itemImg(k, 0, Math.min(34, 62 / s.w, 58 / s.h)); };
    const mark = on => this.el.querySelector(`.it[data-uid="${uid}"]`)?.classList.toggle('wanted', on);
    const el = h('button.swap', { 'aria-label': `Swap your ${ITEMS[it.id].name} for ${ITEMS[id].name}`, onclick: () => {
      const got = R.swap(this.run);
      this.source = middle(el);
      sfx('fuse');
      toast(`Swapped ${ITEMS[it.id].name} for ${ITEMS[got.id].name}${this.run.stash.includes(got) ? ', now in storage' : ''}`, 'gold');
      this.changed(); this.forged();
    } }, h('div', pic(it.id)), h('b', 'Swap'), h('div', pic(id)));
    this.tipOn(el, () => h('div.versus', h('div', h('p', 'You give'), card(it, { brief: true })), h('div', h('p', 'You get'), card({ id, gl: [] }, { brief: true }))));
    el.addEventListener('pointerenter', () => mark(true)); el.addEventListener('pointerleave', () => mark(false));
    return el;
  }

  /** Cards for racked gear open beside the board, so its fork slots and hoses stay visible. */
  tipOn(el, build, anchor = () => boxOf(el)) {
    el.addEventListener('pointerenter', () => { if (!this.drag && !this.hush && !el.classList.contains('flying')) showTip(build(), anchor()); }); // what flies past the pointer was not asked about
    el.addEventListener('pointerleave', () => { if (!this.drag) hideTip(); });
    el.addEventListener('focus', () => el.matches(':focus-visible') && showTip(build(), anchor()));
    el.addEventListener('blur', hideTip);
    return el;
  }

  piece(it, cell, from) {
    const d = ITEMS[it.id];
    const el = h(`div.it.t-${d.type}`, { tabindex: 0, 'aria-label': d.name, data: { uid: it.uid, cell, r: it.r, on: from },
      onpointerdown: e => this.down(e, { from, it }), ondblclick: () => this.quickMove(it, from),
      onkeydown: e => { if (e.key === 'Enter') this.quickMove(it, from); if (e.key === 'Delete') this.sell(it.uid); } },
      ...tiled(it.id, it.r, cell, from === 'grid' ? c => this.taken.has(`${it.x + c.x},${it.y + c.y}`) : undefined));
    if (!this.app.settings.still) enliven(el, it, from === 'stash' ? 1.7 : 1);
    if (d.sockets) el.append(h('div.gems', { style: socketSpot(it.id, it.r, cell) }, ...Array.from({ length: d.sockets }, (_, i) => h('i', it.gl[i] && itemImg(it.gl[i], 0, cell * .3)))));
    if (it.fl) el.append(tastes(it, cell));
    const turn = from === 'grid' ? this.turns.indexOf(it.uid) + 1 : 0;
    if (turn) el.append(h('b.turn', { title: `Served ${turn}${['th', 'st', 'nd', 'rd'][turn] || 'th'}` }, String(turn)));
    if (from === 'grid') this.pieces.set(it.uid, el);
    if (this.merges.some(list => list.some(m => m.with.includes(it)))) { el.append(pin(it, cell)); el.addEventListener('pointerenter', () => this.tie((i, o) => o === it)); el.addEventListener('pointerleave', () => this.untie()); }
    el.addEventListener('pointerenter', () => { if (this.drag) return; this.hover = { it, from }; if (isAlive(it.id) && !this.app.settings.still && !el.classList.contains('flying')) act(el, 'hop', { k: cell / C }); if (from === 'grid') this.showStars(it); });
    el.addEventListener('pointerleave', () => { if (this.drag) return; this.hover = null; if (from === 'grid') this.showStars(null); });
    const has = list => list.some(p => p.uid === it.uid), recipe = from === 'grid' && this.fus?.find(f => has(f.parts) || has(f.kept));
    return this.tipOn(el, () => card(it, { have: this.have, ties: from === 'grid' && ties(this.rel, it), note: recipe ? `${has(recipe.kept) ? `Helps make ${ITEMS[recipe.out].name} after this battle, and stays.` : `Becomes ${ITEMS[recipe.out].name} after this battle.`} Press F to stop it.` : it.hold ? 'Fusing is off for this item. Press F to allow it.'
      : from === 'grid' && placeOf(it.id) && !worn(this.run.items).includes(it) ? 'Fights from off stage. To put it on the mech, let it touch the rack with the gold outline.'
      : it.gl?.length ? 'Right-click removes the last gland.' : null }),
      from === 'grid' ? () => ({ ...boxOf(el), x: BOARD.x, w: BOARD.w }) : undefined);
  }

  board() {
    const run = this.run;
    this.fus = fusions(run.items);
    this.turns = chain(run.items).map(i => i.uid); // the order in which tickets are served
    this.rel = relations(run.items); this.pieces = new Map();
    const old = this.plugged, start = performance.now();
    this.plugged = new Set(this.rel.map(nameOf));
    this.isNew = r => old && !old.has(nameOf(r)) && performance.now() < start + GULP; // the pointer rests on gear that was just dropped, which draws its hoses again
    this.since = () => performance.now() - start;
    this.wires = h('div.layer.hoses', wires(this.rel, C, { isNew: this.isNew, still: this.app.settings.still, gear: run.items }));
    const fresh = this.rel.filter(this.isNew);
    if (fresh.length && !this.app.settings.still) { sfx(fresh.every(r => r.via === 'arc') ? 'zap' : 'gulp'); this.room.later(GULP - 90, () => fresh.forEach(r => this.swallow(r.to.uid))); }
    this.taken = new Set(run.items.filter(i => !isBag(i)).flatMap(cellsOf).map(c => `${c.x},${c.y}`));
    const slots = run.items.filter(isBag).flatMap(cellsOf).length;
    const layer = bags => run.items.filter(i => isBag(i) === bags).map(it => {
      const el = this.piece(it, C, 'grid');
      el.style.left = `${it.x * C}px`; el.style.top = `${it.y * C}px`;
      if (this.fus.some(f => [...f.parts, ...f.kept].some(p => p.uid === it.uid))) el.classList.add('fusing');
      return el;
    });
    this.marks = h('div.marks');
    const links = this.fus.flatMap(f => [...f.parts, ...f.kept].slice(1).map(p => [f.parts[0], p])).map(pair => {
      const [[x0, y0], [x1, y1]] = pair.map(p => { const s = shape(p.id, p.r); return [(p.x + s.w / 2) * C, (p.y + s.h / 2) * C]; });
      return h('div.fuse', { style: `left:${(x0 + x1) / 2 - 17}px;top:${(y0 + y1) / 2 - 17}px` }, icon('fuse', 'mid'));
    });
    const main = run.items.find(isMain);
    return h('section.board', { 'aria-label': 'Your racks' }, h('div.cells'), h('div.layer', ...layer(true)), main && h('div.main-rack', { style: this.rect(main) }), h('div.layer.gear', ...layer(false), ...links), this.wires, main && h('div.main-corners', { style: this.rect(main) }), this.marks,
      h('p.usage', h('b', `${this.taken.size}/${slots}`), ' slots in use'));
  }

  tray() {
    const list = [...this.run.stash];
    for (const it of list) { const s = shape(it.id, it.r); if (s.h > 2 && s.h > s.w) it.r = (it.r + 1) % 4; } // long gear lies down
    const size = it => { const s = shape(it.id, it.r); return s.w * s.h; };
    list.sort((a, b) => size(b) - size(a));
    const pile = cell => { // each item goes as low as it fits, as big as the crate allows
      const cols = Math.floor((TRAY.w - 8) / cell), rows = Math.floor((TRAY.h - 2) / cell), full = new Set();
      const at = [];
      for (const it of list) {
        const s = shape(it.id, it.r), room = (x, y) => { for (let i = 0; i < s.w * s.h; i++) if (full.has(`${x + i % s.w},${y + Math.floor(i / s.w)}`)) return false; return true; };
        let spot = null;
        for (let y = 0; y + s.h <= rows && !spot; y++) for (let x = 0; x + s.w <= cols && !spot; x++) if (room(x, y)) spot = { x, y };
        if (!spot) return null;
        for (let i = 0; i < s.w * s.h; i++) full.add(`${spot.x + i % s.w},${spot.y + Math.floor(i / s.w)}`);
        at.push({ it, x: 4 + spot.x * cell, y: spot.y * cell });
      }
      return { cell, at };
    };
    let rows = null;
    for (let c = C; !rows && c > 6; c -= 2) rows = pile(c);
    const free = this.run.items.some(i => !isBag(i));
    const el = h('section.tray', { 'aria-label': 'Storage' }, ...(rows?.at || []).map(({ it, x, y }) => {
      const p = this.piece(it, rows.cell, 'stash');
      p.style.left = `${x}px`; p.style.bottom = `${y}px`;
      return p;
    }), h('div.moves',
      h('button.plain', { onclick: () => this.undo(this.past, this.next), disabled: !this.past.length, title: 'Ctrl+Z' }, 'Undo'),
      h('button.plain', { onclick: () => this.undo(this.next, this.past), disabled: !this.next.length, title: 'Ctrl+Y' }, 'Redo'),
      h('button.plain', { onclick: () => { R.stowAll(this.run); sfx('drop'); this.changed(); }, disabled: !free }, 'Store all')));
    if (!list.length) el.append(h('p.empty', 'Gear left here does nothing in battle.'));
    return el;
  }

  /** The pilot's numbers, on the clipboard. */
  clipboard() {
    const run = this.run, c = CLASSES[run.cls];
    const f = new Fight(R.buildOf(run), { hp: 10, items: [] }, 1), s = f.sides[0];
    const guns = s.units.filter(u => u.def.weapon);
    const use = guns.reduce((n, u) => n + f.cost(u) / f.speedOf(u), 0);
    const dps = guns.reduce((n, u) => {
      const avg = (u.def.dmg[0] + u.def.dmg[1]) / 2 + u.dmg + s.st.spice, acc = Math.max(0, Math.min(1, f.accuracy(u)));
      return n + avg * acc * (1 + f.critChance(u)) / f.speedOf(u);
    }, 0);
    const fed = use > s.regen ? s.regen / use : 1;
    this.stats = { guns: guns.length, use, regen: s.regen };
    const core = run.items.concat(run.stash).find(i => ITEMS[i.id].core);
    const row = (ic, label, value, cls = '') => h(`div.row${cls}`, icon(ic), h('span', label), h('b', value));
    const open = BUFFS.filter(b => s.st[b]).map(b => hint(h('span.chip', icon(b), h('b', String(s.st[b]))), () => note(STATUS[b][0], STATUS[b][1])));
    return h('section.clipboard', { 'aria-label': 'Your mech' },
      h('header', h('h2', c.name), h('span', core ? `${c.frame} ${ITEMS[core.id].frame}` : c.frame)),
      row('scrap', 'Scrap', String(run.scrap), '.cash'),
      row('hull', 'Hull', String(s.maxHp), '.hull'),
      row('charge', 'Charge used / refilled', `${use.toFixed(1)} / ${s.regen.toFixed(1)}`, use > s.regen * 1.6 ? '.bad' : ''),
      row('damage', 'Damage per second', guns.length ? (dps * fed).toFixed(1) : 'no weapon', guns.length ? '' : '.bad'),
      row('armor', 'Opening armor', String(s.armor)),
      row('damage', 'Mech hands / back', ['hands', 'back'].map(p => `${carried(worn(run.items), p).length}/${LIMIT}`).join('  ')),
      stamp(run), h('div.chips', ...open),
      h('footer',
        h('div', h('span', 'Drill'), h('b', String(run.round))),
        h('div', h('span', 'Wins'), h('b', run.survival ? String(run.wins) : `${run.wins}/${R.WINS}`)),
        hint(h('div.cores', { role: 'img', 'aria-label': `${run.lives} spare cores left` }, ...Array.from({ length: R.LIVES }, (_, i) => icon(i < run.lives ? 'life' : 'dead'))), () => note('Spare cores', CORES))));
  }

  advice() {
    const { guns, use, regen } = this.stats, run = this.run;
    let t;
    if (run.menu === 'core') t = 'A frame core refits your mech for the rest of the run. Buy one, or skip.';
    else if (run.menu) t = 'A tuning changes how your whole kit works. Buy one, or skip.';
    else if (!guns) t = 'You have no weapon racked. Drag one from the hatch onto your racks.';
    else if (this.fus.length) t = `${ITEMS[this.fus[0].out].name} ${R.manual(run) ? 'is ready. Sell a Clock Gear to fuse it.' : 'will fuse after this battle.'}`;
    else if (!worn(run.items).some(i => ITEMS[i.id].weapon)) t = 'Your mech holds no weapon. Let one touch the rack with the gold outline.';
    else if (use > regen * 1.6) t = 'Your weapons burn {charge} faster than it refills, so some attacks will be skipped.';
    else if (run.stash.length) t = 'Gear in storage does nothing. Rack it, or sell it.';
    else if (run.round === 1) t = 'Welcome, trainee! Your instructor will be with you shortly.';
    else t = ['Press R or right-click while dragging to rotate.', 'Hover gear to see what it feeds and what feeds it. Put the right neighbour on each {star}.',
      'Racks can move too, and they carry what is inside.', 'Hold an offer to keep it for the next drill.'][run.round % 4];
    return h('p.advice', h('span', ...rich(t)));
  }

  // ---------------------------------------------------------------- marks
  /** A marked slot that nothing fills yet. Slots in use have a hose. */
  star({ x, y, c, lit }, it) { return h(`div.star${lit ? '.on' : ''}`, { style: `left:${x * C}px;top:${y * C}px;--turn:${facing(it, x, y)}deg` }, icon(c === '+' ? 'dia' : 'star')); }
  /** The lump has arrived. */
  swallow(uid) { this.at(uid)?.querySelector('img')?.animate([1, 1.07, .98, 1].map(k => ({ transform: `scale(${k})`, easing: 'ease-out' })), { duration: 300 }); }
  /** Brings forward what one piece of gear feeds and what feeds it. Without one, all hoses go back to rest. */
  showStars(it, items = this.run.items, rel = this.rel) {
    const still = this.app.settings.still;
    this.wires.replaceChildren(wires(rel, C, { it, still, isNew: this.isNew, since: this.since(), gear: items }));
    this.drag?.over?.replaceChildren(wires(it ? rel.filter(r => touches(r, it)) : [], C, { it, still, gear: it ? [it] : [] })); // also in front of the gear in hand
    outline(this.el.querySelector('.board'), this.pieces, rel, it);
    const open = it && !isBag(it) ? starLinks(items, it).filter(l => !l.item).map(l => this.star(l, it)) : [];
    this.marks.replaceChildren(...open);
    return open;
  }

  showDrop() {
    const d = this.drag, run = this.run;
    const skip = new Set([d.it.uid, ...(d.riders || []).map(i => i.uid)]);
    const others = run.items.filter(i => !skip.has(i.uid));
    const spot = this.spot();
    d.target = null; d.host = null; d.full = false;
    const out = [];
    let linked = false;
    if (spot) {
      const p = d.p, cx = Math.floor((p.x - GX) / C), cy = Math.floor((p.y - GY) / C);
      if (ITEMS[d.it.id].type === 'gland') {
        const host = run.items.find(o => !isBag(o) && o.uid !== d.it.uid && R.freeSockets(o) > 0 && cellsOf(o).some(c => c.x === cx && c.y === cy));
        if (host) {
          d.host = host;
          this.marks.replaceChildren(...cellsOf(host).map(c => h('div.spot.gem', { style: `left:${c.x * C}px;top:${c.y * C}px` })));
          return;
        }
      }
      const next = { ...d.it, ...spot, r: d.it.r }, t = test(others, next);
      const bag = isBag(next), ok = bag ? t.ok : !t.unsupported && !t.full;
      d.full = !bag && !t.unsupported && t.full;
      const cls = ok ? (t.hits.length ? 'swap' : 'ok') : 'bad';
      for (const c of cellsOf(next)) if (c.x >= 0 && c.y >= 0 && c.x < COLS && c.y < ROWS) out.push(h(`div.spot.${cls}`, { style: `left:${c.x * C}px;top:${c.y * C}px` }));
      if (ok) {
        d.target = spot;
        if (!bag) {
          const all = [...others.filter(o => !t.hits.includes(o)), next];
          out.push(...this.showStars(next, all, relations(all)));
          linked = true;
        }
      }
    }
    if (!linked) this.showStars(null, others, relations(others));
    this.marks.replaceChildren(...out);
  }
  rect(o) { const s = shape(o.id, o.r); return `left:${o.x * C}px;top:${o.y * C}px;width:${s.w * C}px;height:${s.h * C}px`; }

  // ---------------------------------------------------------------- dragging
  spot() {
    const { p, ox, oy, it } = this.drag, s = shape(it.id, it.r);
    const x = Math.round((p.x - ox - GX) / C), y = Math.round((p.y - oy - GY) / C);
    return x > -s.w && y > -s.h && x < COLS && y < ROWS && inBox(p, BOARD) ? { x, y } : null;
  }

  down(e, src) {
    if (e.button || this.drag) return;
    e.preventDefault();
    e.currentTarget.focus({ preventScroll: true });
    const p = at(e), pic = boxOf(e.currentTarget.querySelector('img')), s = shape(src.it.id, src.it.r);
    const fx = Math.max(.08, Math.min(.92, (p.x - pic.x) / pic.w)), fy = Math.max(.08, Math.min(.92, (p.y - pic.y) / pic.h));
    this.drag = { ...src, home: src.it, it: { ...src.it }, node: e.currentTarget, p, start: p, ox: fx * s.w * C, oy: fy * s.h * C, live: false,
      riders: src.from === 'grid' && isBag(src.it) ? contents(this.run.items, src.it) : [] };
  }

  lift() {
    const d = this.drag;
    d.live = true;
    for (let r = 0; r < 4; r++) new Image().src = itemUrl(d.it.id, r); // so that turning it doesn't flicker
    hideTip(); sfx('pick');
    if (isAlive(d.it.id)) sfx('chirp', cellsOf(d.it).length);
    d.node.classList.add('lifted'); d.node.getAnimations().forEach(a => a.cancel()); this.flights.delete(d.it.uid);
    for (const r of d.riders) this.el.querySelector(`[data-uid="${r.uid}"]`)?.classList.add('lifted');
    d.over = h('div.hoses.over', { style: `left:${GX}px;top:${GY}px;width:${COLS * C}px;height:${ROWS * C}px` });
    d.el = h('div.held-item');
    this.el.classList.add('dragging', isBag(d.it) ? 'moves-rack' : 'moves-gear');
    if (d.from !== 'shop') this.el.classList.add('sellable');
    if (d.from === 'grid' && !isBag(d.it)) this.vacate(cellsOf(d.home));
    stage().append(d.el, d.over);
    this.skin();
  }
  /** Show the slots of the gear in hand as free. Dropping it draws everything again. */
  vacate(cells) {
    for (const rack of this.run.items.filter(isBag)) {
      const holes = this.el.querySelectorAll(`.board [data-uid="${rack.uid}"] .hole`);
      cellsOf(rack).forEach((c, i) => { if (cells.some(o => o.x === c.x && o.y === c.y)) holes[i].classList.add('free'); });
    }
  }

  skin() {
    const d = this.drag;
    d.el.replaceChildren(...tiled(d.it.id, d.it.r, C), ...(d.it.r === d.home.r ? d.riders : []).map(r => {
      return h('div', { style: `left:${(r.x - d.home.x) * C}px;top:${(r.y - d.home.y) * C}px` }, ...tiled(r.id, r.r, C));
    }));
  }

  move(e) {
    const d = this.drag, was = this.mouse;
    this.calm = 0;
    this.mouse = e.target.closest?.('.veil') ? null : at(e);
    if (was && this.mouse) this.room.brush(was, this.mouse, d?.live ? 1.7 : 1);
    if (!d) return;
    d.p = at(e);
    if (!d.live) { if (Math.hypot(d.p.x - d.start.x, d.p.y - d.start.y) < 5) return; this.lift(); }
    this.follow();
  }
  follow() {
    const d = this.drag;
    d.el.style.transform = `translate(${d.p.x - d.ox}px,${d.p.y - d.oy}px)`;
    if (d.from === 'shop') { const s = shape(d.it.id, d.it.r); this.cord?.hang({ x: d.p.x - d.ox + s.w * C / 2, y: d.p.y - d.oy + s.h * C / 2 }); }
    this.showDrop();
  }
  rotate() {
    const d = this.drag;
    if (!d?.live) return;
    const s = shape(d.it.id, d.it.r);
    [d.ox, d.oy] = [s.h * C - d.oy, d.ox];
    d.it.r = (d.it.r + 1) % 4;
    sfx('turn');
    this.skin(); this.follow();
  }

  /** Nothing is in hand any more. What was starts its way from here, see travel(). */
  letGo(d) {
    this.drag = null;
    if (!d.live) return;
    d.el.remove(); d.over.remove();
    this.el.classList.remove('dragging', 'moves-rack', 'moves-gear', 'sellable');
    const here = (it, x, y) => { const s = shape(it.id, it.r); return { x: d.p.x - d.ox + (x + s.w / 2) * C, y: d.p.y - d.oy + (y + s.h / 2) * C, cell: C, r: it.r, on: d.from }; };
    this.hand.set(d.home.uid, here(d.it, 0, 0));
    if (d.it.r === d.home.r) for (const r of d.riders) this.hand.set(r.uid, here(r, r.x - d.home.x, r.y - d.home.y));
  }

  up() {
    this.room.release();
    const d = this.drag;
    if (!d) return;
    this.letGo(d);
    if (!d.live) return;
    const run = this.run, mine = this.hand.get(d.home.uid), worn0 = worn(run.items).length;
    if (d.target || inBox(d.p, TRAY)) for (const p of this.hand.values()) p.put = true;
    const pay = () => { const it = this.pay(d.slot); if (it) this.hand.set(it.uid, mine), this.source = { x: mine.x, y: mine.y }; return it; };
    if (d.host) {
      const g = d.from === 'shop' ? pay() : d.home;
      if (g && R.socket(run, g.uid, d.host.uid)) { R.settle(run); sfx('fuse'); }
    } else if (d.target) {
      const it = d.from === 'shop' ? pay() : d.home;
      if (it) {
        const res = R.place(run, it.uid, d.target.x, d.target.y, d.it.r);
        sfx(res.ok ? 'drop' : 'bad');
        if (d.from === 'shop') { sfx('buy'); if (res.ok) this.room.confetti(d.p.x, d.p.y, 9, { colours: ['#f6ecd0', '#e4d6ae'], up: 190 }); } // its card edge comes off: on the racks gear is real
        if (res.ok && worn(run.items).length > worn0) this.pilot.play('attack', .45); // the mech tries out what it was given
      }
    } else if (d.full) this.refuse(d.it.id);
    else if (d.from !== 'shop' && inBox(d.p, CHUTE)) { this.sell(d.home.uid); return; } else if (inBox(d.p, TRAY)) {
      if (d.from === 'shop') { if (pay()) sfx('buy'); } else { d.home.r = d.it.r; if (d.from === 'grid') R.stow(run, d.home.uid); sfx('drop'); }
    }
    this.changed();
    if (d.target && !d.host) { const it = run.items.find(i => i.uid === (d.from === 'shop' ? this.newest : d.home.uid)); if (it) this.greet(it); }
    if (d.from === 'shop' && run.shop[d.slot]) this.putBack(d.slot, mine);
  }

  pay(i) {
    const full = R.barred(this.run, ITEMS[this.run.shop[i].id]);
    const had = this.run.scrap, it = R.buy(this.run, i);
    if (it) { this.newest = it.uid; this.pilot.hop(); if (!['c', 'r'].includes(ITEMS[it.id].rarity)) { this.react('cheer', 1); this.pilot.say('star'); } this.bought = i; this.spend(had, { x: SHELF[i][0] + 50, y: SHELF[i][1] - 24 }); } else { sfx('bad'); this.sulk(); this.pilot.say(full ? 'alarm' : 'broke'); toast(full ? 'You can own only one spirit.' : 'Not enough scrap.', 'bad'); }
    this.tell('gold');
    return it;
  }
  sell(uid) {
    const it = R.find(this.run, uid);
    if (R.keeps(it)) { sfx('bad'); toast(`Your ${isMain(it) ? 'starting rack' : 'frame core'} cannot be sold.`, 'bad'); return this.changed(); }
    const el = this.at(uid), from = this.hand.get(uid) || { ...middle(el), cell: +el.dataset.cell }, got = R.sell(this.run, uid);
    sfx('sell');
    toast(!R.winds(it.id) ? `Sold ${ITEMS[it.id].name} for ${got} scrap.` : this.run.fused.length ? `The ${ITEMS[it.id].name} turns.` : `The ${ITEMS[it.id].name} turns, but nothing was ready to fuse.`);
    this.cashFrom = performance.now() + this.room.grind(it, from, got, PURSE);
    this.changed(); this.forged();
  }
  /** Scrap leaves the clipboard for whatever costs it. */
  spend(had, to) { this.cashFrom = 0; this.room.coins(had - this.run.scrap, PURSE, to, { gap: 28, len: .42, high: 110 }); }
  /** The pilot shakes its head. */
  sulk() { this.go(this.pilot.el, { frames: [0, -7, 7, -5, 4, 0].map(x => ({ transform: `translateX(${x}px)` })), ms: 320 }); }
  quickBuy(i) {
    const pic = this.body.querySelector(`.offer[data-slot="${i}"] .pic img`), o = this.run.shop[i], from = pic && { ...middle(pic), cell: boxOf(pic).w / shape(o.id, laid(o.id)).w, r: laid(o.id), on: 'shop' };
    const it = this.pay(i);
    if (!it) return;
    if (from) this.hand.set(it.uid, from), this.source = { x: from.x, y: from.y };
    sfx('buy');
    this.quickMove(it, 'stash');
  }
  quickMove(it, from) {
    if (from === 'grid') R.stow(this.run, it.uid);
    else {
      const s = findSpot(this.run.items, it);
      if (s) R.place(this.run, it.uid, s.x, s.y, s.r);
      else toast('No free space on your racks.', 'bad');
    }
    sfx('drop');
    this.changed();
  }
  /** Say why the mech can't wear this. */
  refuse(id) {
    sfx('bad'); this.sulk(); this.pilot.say('alarm');
    toast(`The mech’s ${placeOf(id) === 'back' ? 'back is' : 'hands are'} full. Swap one out, or use another rack.`, 'bad');
  }
  hold(i) { const o = this.run.shop[i]; if (this.run.menu) return; o.held = !o.held; sfx('click'); this.changed(); this.go(this.body.querySelector(`.offer[data-slot="${i}"] .pin`), { frames: [{ transform: 'scale(1.5) rotate(-8deg)' }, { transform: 'none' }], ms: 160 }); }
  reroll() {
    const had = this.run.scrap;
    if (!R.reroll(this.run)) return;
    sfx('roll'); sfx('chain');
    this.room.yank('restock'); this.room.thump(.5); this.spend(had, { x: 1160, y: 186 });
    this.changed();
    this.go(this.body.querySelector('.reroll .swing'), { frames: [1, .7, .15, -.15, -.7, -1, -.7, -.15, .15, .7, 1].map(x => ({ scale: `${x} 1`, easing: 'steps(1)' })), ms: 420 }); // the sign turns once round its strings
  }

  key(e) {
    this.calm = 0;
    if (document.querySelector('.veil')) return;
    const k = e.key.toLowerCase();
    if (e.ctrlKey || e.metaKey) {
      if (k !== 'z' && k !== 'y') return;
      e.preventDefault();
      return k === 'y' || e.shiftKey ? this.undo(this.next, this.past) : this.undo(this.past, this.next);
    }
    if (k === 'r') this.drag ? this.rotate() : null;
    if (k === 'escape' && this.drag) { const d = this.drag; this.letGo(d); const from = this.hand.get(d.home.uid); this.draw(); if (d.live && d.from === 'shop') this.putBack(d.slot, from); }
    if (k === 'f' && this.hover?.from === 'grid' && !isBag(this.hover.it)) { this.hover.it.hold = !this.hover.it.hold; sfx('click'); this.changed(); }
  }
  wheel(e) { if (this.drag?.live) { e.preventDefault(); this.rotate(); } }
  menu(e) {
    if (this.drag) { e.preventDefault(); return this.rotate(); }
    const offer = e.target.closest?.('.offer[data-slot]'), piece = e.target.closest?.('.it');
    if (offer) { e.preventDefault(); this.hold(+offer.dataset.slot); } else if (piece) {
      e.preventDefault();
      this.source = middle(piece);
      if (R.eject(this.run, +piece.dataset.uid)) { sfx('pick'); this.changed(); }
    }
  }
}
