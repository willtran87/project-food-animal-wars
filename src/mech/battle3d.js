// The normal battle screen with its pilots replaced by live mechs. Rules, racks, cooldowns, log and report are inherited.
import { Battle } from '../ui/battle.js';
import { ITEMS } from '../data/items.js';
import { worn } from '../core/grid.js';
import { foretell } from './loadout.js';
import { escort } from './roster.js';
import { slotFor, used } from './framing.js';

const EDGE = 20, RIM = 8; // the racks: how far from the corner of the window, and the border round them
const SPARE = { x: 260, y: 210 }; // how far the bars and racks move out of the 1600x900 stage at most, to the edges of a window of another shape

export class MechBattle extends Battle {
  constructor(app, foe, seed, done, arena) {
    super(app, foe, seed, done);
    this.arena = arena; this.hold = true; this.wait = []; this.links = [];
  }
  tray(i) {
    if (!this.trays) {
      const parts = this.fight.sides.map(s => used(s.units.map(u => u.it))), cell = slotFor(parts), size = () => this.size;
      this.trays = parts.map((p, k) => ({ ...p, cell, get x() { return k ? size().w - EDGE - RIM - p.w * cell : EDGE + RIM; }, get y() { return size().h - EDGE - RIM - p.h * cell; } }));
    }
    return this.trays[i];
  }
  mount() { super.mount(); this.stretch(); addEventListener('resize', this.stretch); }
  unmount() { removeEventListener('resize', this.stretch); super.unmount(); }
  /** The arena fills the window, whatever its shape, so the bars and racks go to its edges too. */
  stretch = () => {
    const k = Math.min(innerWidth / 1600, innerHeight / 900), x = Math.min(SPARE.x, (innerWidth / k - 1600) / 2), y = Math.min(SPARE.y, (innerHeight / k - 900) / 2);
    this.size = { w: 1600 + 2 * x, h: 900 + 2 * y };
    this.el.style.inset = `${-y}px ${-x}px`;
    Object.assign(this.fx, { width: this.size.w, height: this.size.h });
    const rack = Math.max(...this.trays.map(t => t.w * t.cell)) + 2 * RIM + EDGE; // the mechs get what is left between the bars, the buttons and the racks
    this.arena.room = { up: this.size.h / 2 - 128, down: this.size.h / 2 - 78, side: this.size.w / 2 - 30, feet: this.size.w / 2 - rack + 70 };
    this.arena.shot = null; // look again: the window may have changed in the middle of a fight
  };
  font(size) { return `600 ${Math.round(size * 1.2)}px "Barlow Semi Condensed"`; }
  onStage(p) { const b = this.el.getBoundingClientRect(), k = b.width / this.size.w, q = this.arena.project(p); return { x: (q.x - b.left) / k, y: (q.y - b.top) / k }; }
  spot(i) { return this.onStage(this.arena.mechs[i].chest); }
  scenery() {
    const gear = [this.mine, this.foe].map(b => worn(b.items));
    gear.forEach((g, i) => this.arena.setPack(i, g, escort([this.mine, this.foe][i].items)));
    this.shields = gear.map(g => g.filter(i => ITEMS[i.id].type === 'shield').map(i => i.uid));
    return [];
  }
  /** Speed of the mechs: they follow the fight's speed up to a point where they can still be read. */
  get pace() { return Math.min(this.speed, 2.2); }

  /** The mechs stand ready until this is called. */
  start() { this.hold = false; this.arena.live = true; this.el.classList.add('live'); this.take(); }
  frame(dt) {
    if (!this.hold) return super.frame(dt);
    this.animate(dt); this.paint(dt); this.effects(dt);
  }
  animate(dt) {
    const d = dt * this.pace;
    this.arena.sync(this.fight, d);
    if ((this.glow = (this.glow || 0) + d) > .13) { this.glow = 0; this.fight.sides.forEach((s, i) => s.hp > 0 && this.fight.cornered(s) && this.arena.embers(i)); }
    this.arena.tick(d, dt);
    const due = this.wait.filter(w => (w.t -= d) <= 0);
    this.wait = this.wait.filter(w => w.t > 0);
    due.forEach(w => w.f());
  }

  skip() {
    this.paused = false; this.wait = [];
    super.skip();
    if (this.fight.night) this.arena.meltGoal = 1;
  }

  take(quiet) {
    if (this.hold) return;
    foretell(this.fight.events, this.shields);
    super.take(quiet);
  }
  show(e) {
    const a = this.arena;
    if (['hurt', 'miss', 'prevent', 'immune'].includes(e.k) && e.uid !== undefined) { this.wait.push({ t: this.launch(e), f: () => { if (e.k === 'prevent' && !e.block) a.prevented(e.side); super.show(e); } }); return; }
    if (e.k === 'rage') a.cornered(e.side);
    if (e.k === 'heal') a.healed(e.side);
    else if (e.k === 'act') this.work(e);
    else if (e.k === 'use') a.vent(e.side);
    else if (e.k === 'meltdown') a.meltGoal = 1;
    super.show(e);
  }
  /** An item works. If it came along as a drone, the drone shows it. */
  work(e) {
    const d = this.arena.drone(e.side, e.uid);
    if (!d) return this.arena.pulse(e.side);
    d.act(); this.links.push({ u: this.unit(e), side: e.side, drone: d, t: 0 });
  }
  /** Seconds until a blow lands. Damage without a swing comes from a drone or an accessory, and some mechs have rockets for that. */
  launch(e) {
    if (e.from !== undefined) return this.arena.flight(1 - e.side, e.from);
    const d = !e.tag && e.k === 'hurt' && this.arena.drone(e.by, e.uid);
    if (d) return d.strike(e.block);
    const u = e.tag ? null : this.fight.sides[e.by]?.by.get(e.uid);
    if (u?.def.weapon) return this.arena.flight(e.by, e.uid);
    return u && e.k === 'hurt' ? this.arena.rockets(e.by, (e.n + e.soak) / this.fight.sides[e.side].maxHp, e.block) : .1;
  }
  swing(e) {
    const u = this.unit(e), gap = this.fight.speedOf(u.unit) / this.speed * this.pace; // until this weapon goes off again, as the mechs see it
    this.arena.attack(e.side, e.uid, { ...e, gap, quick: gap < .65 || this.app.settings.still });
    this.links.push({ u, side: e.side, slot: this.arena.slot(e.side, e.uid), t: 0 });
  }
  struck(e) { this.arena.impact(e.side, e, (e.n + e.soak + (e.stop || 0)) / this.fight.sides[e.side].maxHp); }
  stopSpot(e, p) { if (!e.block) return p; const q = this.onStage(this.arena.face(e.side)); return { x: q.x + (e.side ? -56 : 56), y: q.y - (e.k === 'prevent' ? 80 : 20) }; }
  fallen(i) { this.el.classList.add('ko'); this.wait.push({ t: .1, f: () => this.arena.fall(i) }); }
  get outro() { return this.app.settings.still ? 1200 : 2900; }

  /** A line from the item in the pack to the part of the mech that fired. */
  effects(dt) {
    super.effects(dt);
    const g = this.g;
    this.links = this.links.filter(l => (l.t += dt) < .28);
    g.lineCap = 'round';
    for (const l of this.links) {
      const k = 1 - l.t / .28, p = l.drone ? this.onStage(l.drone.eye()) : l.slot ? this.onStage(this.arena.mechs[l.side].root(l.slot)) : l.u; // support fire has no place on the mech
      g.globalAlpha = k * .8; g.strokeStyle = ITEMS[l.u.unit.def.id].type === 'melee' ? '#bfe0ea' : '#ffb347'; g.lineWidth = 1 + 3 * k;
      g.beginPath(); g.moveTo(l.u.x, l.u.y); g.lineTo(p.x, p.y); g.stroke();
      g.beginPath(); g.arc(p.x, p.y, 30 - 18 * k, 0, 7); g.stroke();
    }
    g.globalAlpha = 1;
  }
}
