// The mess rat. It lives in the drain pipe beside the grinder, comes out for crumbs, and runs when you click it.
// Pictures and sizes: tools/blender/mech/rat.py. It changes nothing in the game.
import { h } from './dom.js';
import { sfx } from './sound.js';

const W = 150, FLOOR = 880; // one picture, and where its feet are (4 pixels above its lower edge)
const RUN = [0, 1, 2, 3, 4, 5], SNIFF = [6, 7], EAT = [8, 9], JUMP = 10;
const SNOUT = { run: [-66, 34], eat: [-31, 46] }; // from the middle of its feet to what it holds
const PIPE = { x: 1472, y: 800, w: 128, h: 84 }, MOUTH = { x: 1521, y: 843, rx: 17, ry: 30 }; // the opening
const HOME = 1614, DOOR = 1462; // out of sight, and just out of the pipe
const rnd = (a, b) => a + Math.random() * (b - a);

export class Rat {
  constructor(room) {
    this.room = room; this.scraps = []; this.x = HOME; this.dir = -1; this.t = 0; this.wait = rnd(9, 18); this.plan = null; this.hop = 0;
    this.el = h('div.rat', { hidden: true, onpointerdown: e => { e.stopPropagation(); this.scare(true); } });
    this.eyes = h('div.rat-eyes', { style: `left:${MOUTH.x - 11}px;top:${MOUTH.y - 4}px` });
    const { x, y, rx, ry } = MOUTH; // the pipe hides what is still inside: all that is right of its opening
    this.view = [h('div.pipe', { style: `left:${PIPE.x}px;top:${PIPE.y}px;width:${PIPE.w}px;height:${PIPE.h}px` }), this.eyes,
      h('div.burrow', { style: `clip-path:path("M0 700H${x}V${y - ry}A${rx} ${ry} 0 0 1 ${x} ${y + ry}V900H0Z")` }, this.el)];
  }

  // ---------------------------------------------------------------- what happens to it
  /** Crumbs that stay on the floor. */
  feed(colours) {
    if (this.room.still()) return;
    for (let i = 0; i < 3 && this.scraps.length < 6; i++) {
      const el = h('i.scrap', { style: `background:${colours[Math.floor(Math.random() * colours.length)]};--turn:${rnd(0, 360).toFixed()}deg` }), s = { x: rnd(1130, 1290), el };
      this.lay(s); this.room.front.append(el); this.scraps.push(s);
    }
    if (!this.plan) this.wait = Math.min(this.wait, rnd(1.1, 2));
  }
  lay(s) { s.el.style.transform = `translate(${s.x - 6}px,${FLOOR - 10}px) rotate(var(--turn))`; }
  /** A click or a loud noise. It drops what it carries and is gone. */
  scare(touched) {
    if (!this.plan || this.plan === 'flee') return;
    if (touched) sfx('squeak');
    if (this.food) { this.food.x = Math.max(1100, Math.min(1400, this.x + this.dir * 40)); this.lay(this.food); this.scraps.push(this.food); this.food = null; }
    this.plan = 'flee'; this.t = 0; this.hop = .3; this.wait = rnd(5, 9);
  }

  // ---------------------------------------------------------------- the frame
  tick(dt) {
    if (this.room.still()) { if (this.plan) { this.plan = null; this.x = HOME; this.el.hidden = true; this.eyes.classList.remove('on'); } return; }
    this.t += dt;
    if (!this.plan) {
      this.wait -= dt;
      this.eyes.classList.toggle('on', this.wait < 1.1);
      if (this.wait > 0) return;
      this.plan = this.scraps.length ? 'fetch' : 'peek'; this.t = 0; this.el.hidden = false; this.eyes.classList.remove('on');
    }
    this[this.plan](dt);
  }
  /** Runs there. True when it has arrived. */
  go(to, speed, dt) {
    const left = to - this.x, step = speed * dt;
    this.dir = Math.sign(left) || this.dir;
    this.x = Math.abs(left) <= step ? to : this.x + Math.sign(left) * step;
    this.show(RUN[Math.floor(this.t * speed / 21) % 6]);
    if (this.x !== to) return false;
    this.t = 0;
    return true;
  }
  /** Nothing to eat: it only puts its head out and sniffs. */
  peek(dt) {
    if (this.x > DOOR + 46) { if (this.go(DOOR + 46, 110, dt)) this.turns = Math.floor(rnd(3, 7)); return; }
    this.show(SNIFF[Math.floor(this.t * 3.2) % 2]);
    if (this.scraps.length) { this.plan = 'fetch'; this.t = 0; } else if (this.t * 1.6 > this.turns) { this.plan = 'home'; this.t = 0; }
  }
  /** To the nearest crumb. The last one goes home with it, the others are eaten on the spot. */
  fetch(dt) {
    const s = this.scraps.reduce((a, b) => (!a || Math.abs(b.x - this.x) < Math.abs(a.x - this.x) ? b : a), null);
    if (!s) { this.plan = 'home'; return; }
    if (!this.go(s.x + (s.x < this.x ? 60 : -60), 300, dt)) return;
    this.dir = Math.sign(s.x - this.x) || this.dir;
    this.scraps.splice(this.scraps.indexOf(s), 1); this.food = s;
    this.plan = this.scraps.length ? 'eat' : 'home'; this.t = 0;
  }
  eat() {
    this.show(EAT[Math.floor(this.t * 9) % 2], 'eat');
    if (Math.floor(this.t * 5) !== this.bites) { this.bites = Math.floor(this.t * 5); sfx('nibble'); this.room.crumbs(this.x + this.dir * 34, FLOOR - 42, 1, [this.food.el.style.background], { up: 90, wide: 60 }); }
    if (this.t < 1.15) return;
    this.food.el.remove(); this.food = null; this.plan = 'fetch'; this.t = 0;
  }
  home(dt) { if (this.go(HOME, 330, dt)) this.rest(); }
  flee(dt) {
    if (this.hop > 0) { this.hop -= dt; this.show(JUMP); return; }
    if (this.go(HOME, 620, dt)) this.rest();
  }
  rest() { this.food?.el.remove(); this.food = null; this.plan = null; this.el.hidden = true; this.wait = this.scraps.length ? Math.max(1.5, Math.min(this.wait, 9)) : rnd(26, 55); }

  show(i, kind = 'run') {
    const up = 9 * Math.max(0, Math.min(1, (this.x - DOOR) / 50)) + Math.max(0, Math.sin(Math.max(0, this.hop) / .3 * Math.PI)) * 16; // the pipe lies a little higher than the floor
    this.el.style.backgroundPositionX = `${-i * W}px`;
    this.el.style.transform = `translate(${(this.x - W / 2).toFixed(1)}px,${(FLOOR - 96 - up).toFixed(1)}px) scaleX(${-this.dir})`;
    if (this.food) { const [x, y] = SNOUT[kind]; this.food.el.style.transform = `translate(${this.x - x * this.dir - 6}px,${FLOOR - y - up - 5}px) rotate(var(--turn))`; }
  }
}
