// The drones that a pack's spirits and critters bring to battle. Each keeps its place beside its mech, on the ground or in the air,
// and shows what its item does at the moment the item does it. Who comes along and what each can do: roster.js.
import * as THREE from 'three';
import { DRONES } from './roster.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), C = (...c) => new THREE.Color(...c);
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp, ease = t => t * t * (3 - 2 * t), rand = (a, b) => a + (b - a) * Math.random();
const HUE = { cyan: C(.7, 2.6, 3), gold: C(3.2, 2.2, .7), green: C(1.1, 3.2, .5), sick: C(1.5, 2.8, .2), fire: C(3.6, 1.5, .3), pink: C(3, 1.4, 1.8), violet: C(1.9, .7, 3.4), ice: C(1.4, 2.3, 3.4), blood: C(3.2, .3, .35), steel: C(2, 2.2, 2.5), white: C(2.5, 2.6, 2.6) };
const PALE = C(2.2, 3, 3.2), GREEN = HUE.green;
// places beside the mech: how far behind it (or, below 0, in front), how high, and how far towards the camera. One for each drone of a mech.
const AIR = [[5.3, 8.8, 2.2], [-4.3, 9.9, .8], [5.9, 4.9, 3]], FLOOR = [[-4.7, 0, 3], [-1.6, 0, 5], [4.4, 0, 3.4]];
const JET = [[.01, .16, .4], [.05, .45, .85], [1, 2, 2.4]], FLAME = [[.5, .12, .015], [.9, .3, .05], [2.2, 1.3, .6]];
const TILT = { fly: .1, hover: .26, flap: .16, buzz: .16 }; // how far its back leans to the camera, so that what it carries can be seen
const REACH = .24, RETURN = .5; // seconds that a drone needs to reach the opponent, and to come back

/** How its damage reaches the opponent. Each returns the seconds until it lands. to: the place that is hit. */
const HITS = {
  bite: (d, to) => d.dash(to),
  dive: (d, to) => d.dash(to),
  shoot(d, to) { const a = d.muzzle(); for (let i = 0; i < 3; i++) d.fx.tracer(a, to, d.hue, .13, 1.6, .12, i * .05); d.flare(a, 1); return .14; },
  spines(d, to) { for (let i = 0; i < 9; i++) d.fx.tracer(d.eye().add(V(rand(-.8, .8), rand(0, .6), rand(-.8, .8))), to.clone().add(V(rand(-1, 1), rand(-1.4, 1.4), rand(-1, 1))), d.hue, .07, 1, .2, i * .012); d.flare(d.eye(), 1.2); return .22; },
  spit(d, to) { d.fx.lob(d.muzzle(), to, .3, [d.hue], { size: .5, high: 1.6 }); d.flare(d.muzzle(), .8); return .3; },
  lob(d, to) { for (let i = 0; i < 4; i++) d.fx.lob(d.muzzle(), to.clone().add(V(rand(-1, 1), rand(-1, 1), rand(-1, 1))), .3, [C(1, .86, .5)], { size: rand(.26, .42), high: rand(1.6, 3), late: i * .02 }); d.flare(d.muzzle(), .8); return .3; },
  drain(d, to) { // out of the opponent, through the drone, into its mech
    d.fx.bolt(to, d.muzzle(), d.hue, .09, .32, .35); d.fx.bolt(d.eye(), d.mech.chest, d.hue, .06, .32, .25);
    for (let i = 0; i < 5; i++) d.fx.tracer(to, d.muzzle(), d.hue, .15, .5, .3, i * .05);
    return .08;
  },
  flame(d, to) { // a jet that spreads on its way
    const a = d.muzzle(), way = to.clone().sub(a), n = 12, cold = d.D.hue !== 'fire';
    for (let i = 0; i < n; i++) {
      const u = (i + .5) / n;
      d.arena.hangar.puff(a.clone().addScaledVector(way, u).add(V(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(u * .5)), { color: d.hue.clone().multiplyScalar(cold ? .5 : .75), size: .35 + u * 1.1, grow: 1.7, life: .2 + u * .16, alpha: .85 - u * .35, v: way.clone().multiplyScalar(.5), add: true });
    }
    d.fx.sparks(a, way.normalize(), 14, d.hue, { speed: 34, spread: .22, life: .3, g: 4 });
    d.flare(a, 1.4);
    return .14;
  },
};
/** What it does when its item works without a blow. own: on its own mech. */
const AIDS = {
  tend: { time: .95, goal: d => d.mech.chest.add(V(d.s * .4, 1.2, 3.6)), fire(d) { // brings fresh plating to the hull
    const p = d.mech.chest;
    d.fx.bolt(d.eye(), p, d.hue, .1, .3, .12); d.fx.ring(p, d.front(), d.hue, 2.4, .4); d.fx.splash(p, d.front(), 16, PALE, { speed: 6, life: .5 });
  } },
  mark: { time: .7, fire(d) { // marks the opponent for the mech's weapons
    const p = d.foe.chest, a = d.muzzle(), to = a.clone().sub(p).normalize();
    d.fx.bolt(a, p, d.hue, .06, .34, 0); d.fx.ring(p, to, d.hue, 1.9, .5); d.fx.ring(p, to, PALE, 1.1, .5, .1);
  } },
  bless: { time: 1.1, goal: d => d.mech.chest.add(V(-d.s * 1.4, 5.2, .6)), fire(d) { // passes over the mech and leaves whatever it caught
    const p = d.mech.chest;
    for (let i = 0; i < 3; i++) d.fx.ring(p.clone().add(V(0, 3 - i * 1.7, 0)), UP, i % 2 ? PALE : d.hue, 2.8 - i * .3, .45, i * .09);
    d.fx.motes(p, 10, d.hue, 2.6);
  } },
  mend: { time: .8, goal: d => d.near(), fire(d) { // sprays what heals into the hull
    const a = d.eye(), p = d.mech.chest;
    for (let i = 0; i < 6; i++) d.fx.tracer(a, p.clone().add(V(rand(-1.2, 1.2), rand(-1, 1), rand(-.6, .8))), i % 2 ? GREEN : d.hue, .12, .5, .2, i * .03);
    d.fx.motes(p, 6, GREEN, 2);
  } },
  plate: { time: .8, goal: d => d.near(), fire(d) {
    const p = d.mech.chest, q = p.clone().addScaledVector(d.front(), 1.6);
    d.fx.bolt(d.eye(), q, PALE, .07, .26, .1); d.fx.ring(q, d.front(), PALE, 2.6, .4); d.fx.ring(q, d.front(), d.hue, 1.9, .4, .08); d.fx.splash(q, d.front(), 12, PALE, { speed: 6, life: .45 });
  } },
  cheer: { time: .7, fire(d) { // a wave of its own colour that reaches the mech
    d.fx.ring(d.p.clone().add(V(0, .2, 0)), UP, d.hue, 1.8, .35); d.fx.ring(d.mech.chest, UP, d.hue, 2.6, .4, .16); d.fx.motes(d.mech.chest, 6, d.hue, 2.2);
  } },
  howl: { time: .8, fire(d) { const a = d.muzzle(); for (let i = 0; i < 3; i++) d.fx.ring(a.clone().addScaledVector(UP, i * .5), UP, d.hue, .8 + i * .7, .4, i * .08); d.fx.ring(d.mech.chest, UP, d.hue, 2.6, .4, .24); } },
  steam: { time: .8, goal: d => d.near(), fire(d) {
    for (let i = 0; i < 6; i++) d.arena.hangar.steam(d.eye(), V(rand(-1, 1), 1.4 + i * .3, rand(-1, 1)));
    d.fx.motes(d.mech.chest, 8, GREEN, 2); d.cloud(0x8f8a84);
  } },
  curse: { time: .7, fire(d) { const p = d.foe.chest; d.fx.bolt(d.muzzle(), p, d.hue, .06, .3, .7); d.fx.ring(p, UP, d.hue, 2.2, .45); d.fx.motes(p, 6, d.hue, 2); } },
  jam: { time: .7, fire(d) { const p = d.foe.chest; for (let i = 0; i < 2; i++) d.fx.bolt(d.muzzle(), p.clone().add(V(rand(-1, 1), rand(-1, 1), 0)), d.hue, .05, .28, .9); d.fx.splash(p, d.front().negate(), 12, d.hue, { speed: 7, life: .35 }); } },
  spores: { time: .8, fire(d) { d.lobbed(.34, () => d.cloud(0x6d8a3a)); d.fx.motes(d.eye(), 6, d.hue, .8); } },
  frost: { time: .7, fire(d) { d.lobbed(.3, () => d.cloud(0xb8d4e6)); d.fx.motes(d.eye(), 6, d.hue, 1); } },
};
const WINGS = { fly: [3.2, .1], hover: [2.6, .08], flap: [5.2, .42], buzz: [58, .5] }; // beats and reach

export class Drone {
  /** model: a fresh copy of its model file. slot: which of its mech's three places it has. */
  constructor(arena, side, id, model, slot) {
    const D = DRONES[id];
    Object.assign(this, { arena, side, id, model, D, slot, s: side ? 1 : -1, fx: arena.fx, hue: HUE[D.hue], low: D.low });
    this.n = {}; this.legs = []; this.parts = [];
    model.traverse(o => { if (o.name && !o.isMesh) this.n[o.name] ??= o; });
    model.scale.setScalar(D.size);
    const engine = [], torch = [];
    for (const [k, o] of Object.entries(this.n)) {
      if (/^fire\d/.test(k)) engine.push({ jet: o, size: o.scale.x * D.size });
      else if (/^torch\d/.test(k)) torch.push({ jet: o, size: o.scale.x * D.size });
      else if (/^(wing|tail|head|jaw|spin|roll|arm|leg|thigh|shin|foot)/.test(k)) this.parts.push({ k, o, q: o.quaternion.clone(), left: k.endsWith('L') });
    }
    const order = [...new Set(this.parts.filter(p => /^(thigh|leg)/.test(p.k)).map(p => p.k.replace(/^(thigh|leg)|[LR]$/g, '')))]; // pairs of legs, front to back
    for (const p of this.parts) if (/^(leg|thigh|shin|foot)/.test(p.k)) {
      const pair = p.k.replace(/^(leg|thigh|shin|foot)|[LR]$/g, '');
      p.phase = (p.left ? 0 : Math.PI) + (order.indexOf(pair) % 2 ? Math.PI : 0);
    }
    for (const p of this.parts) if (p.k.startsWith('thigh')) { // which way its knee folds
      const shin = this.n['shin' + p.k.slice(5)], foot = this.n['foot' + p.k.slice(5)], fold = shin.position.z - (shin.position.z + foot.position.z) * shin.position.y / (shin.position.y + foot.position.y || 1) >= 0 ? 1 : -1;
      for (const q of this.parts) if (q.k.endsWith(p.k.slice(5)) && /^(shin|foot)/.test(q.k)) q.fold = fold;
      p.fold = fold;
    }
    // what the flames ask of a mech
    this.vel = V(); this.dead = 0; this.burn = .5;
    const flames = (jets, flame) => { const d = this; return { gear: {}, jets, frame: { flame }, get vel() { return d.vel; }, get burn() { return d.burn; }, get dead() { return d.dead; } }; };
    this.burners = [flames(engine, JET), flames(torch, FLAME)].filter(b => b.jets.length);
    this.t = rand(0, 9); this.step = 0; this.k = 1; this.fired = true; this.late = []; this.yaw = this.turn(this.foe.chest.sub(this.home())); this.lean = 0; this.pitch = 0;
    this.p = this.home(); this.place();
  }
  leave() { this.model.removeFromParent(); this.model.userData.skeleton.dispose(); }
  get mech() { return this.arena.mechs[this.side]; }
  get foe() { return this.arena.mechs[1 - this.side]; }
  front() { return this.foe.chest.sub(this.mech.chest).setY(0).normalize(); }
  at(k) { const o = this.n[k]; return o ? o.getWorldPosition(V()) : this.model.localToWorld(V(0, this.low ? 1.6 : .3, .6)); }
  eye() { return this.at('eye'); }
  muzzle() { return this.at(this.n.muzzle ? 'muzzle' : 'eye'); }
  /** Its place beside the mech. */
  home() {
    const m = this.mech, [x, y, z] = (this.low ? FLOOR : AIR)[this.slot], tall = m.frame.tall || 0;
    return V(m.pos.x + m.drift.x + this.s * x, this.low ? 0 : y + m.air * .6 + tall * .5, m.pos.z + m.drift.z + z);
  }
  /** A step closer to the mech, for what it does to the hull. */
  near() { const h = this.home(); return h.lerp(this.mech.chest.setY(this.low ? 0 : this.mech.chest.y + 1.4).add(V(0, 0, 3)), this.low ? .3 : .55); }
  turn(to) { return Math.atan2(to.x, to.z) + this.s * .32; } // it looks at the opponent, and a little towards the camera
  flare(p, k) { this.arena.hangar.puff(p, { color: this.hue, size: .5 * k, grow: 1.6, life: .12, alpha: 1, add: true }); }
  cloud(color) { const p = this.foe.chest; for (let i = 0; i < 5; i++) this.arena.hangar.puff(p.clone().add(V(rand(-1.6, 1.6), rand(-1.6, 1.4), rand(0, 1.6))), { color, size: 1.1, grow: 2.2, life: rand(.6, 1.1), alpha: .3 }); }
  /** Throw something that bursts on the opponent. */
  lobbed(time, burst) { const p = this.foe.chest; this.fx.lob(this.eye(), p, time, [this.hue.clone().multiplyScalar(.4)], { size: .42, high: 1.8 }); this.late.push({ t: time, f: burst }); }

  /** The item did its work without a blow: show it. */
  act() { if (this.dead || !this.D.aid || this.k < .3 || this.rush) return; this.k = 0; this.fired = false; }
  /** The item does damage. Returns the seconds until it lands. */
  strike(block) {
    const hit = HITS[this.D.hit]; if (this.dead || !hit) return .1;
    const to = (block ? this.foe.face : this.foe.chest).add(V(rand(-.5, .5), rand(-.8, .8), rand(-.4, .6)));
    this.kick = 1; this.model.updateWorldMatrix(true, true);
    return hit(this, to);
  }
  dash(to) {
    if (this.arena.calm) { this.fx.tracer(this.muzzle(), to, this.hue, .14, 2, .12); return .12; }
    const stop = to.clone().addScaledVector(this.front(), -1.7); // it does not go through the armour
    if (this.low) stop.y = Math.min(stop.y - 1, 3.4);
    this.rush = { t: 0, from: this.p.clone(), to: stop, high: this.low ? 1.4 : -.8 };
    return REACH;
  }

  tick(dt, calm) {
    if (!dt) return;
    const m = this.mech, aid = AIDS[this.D.aid];
    this.t += dt;
    this.late = this.late.filter(l => { if ((l.t -= dt) > 0) return true; l.f(); });
    if (this.k < 1) this.k = Math.min(1, this.k + dt / aid.time);
    if (!this.fired && this.k > .34) { this.fired = true; if (!m.drop) { this.kick = 1; this.flare(this.eye(), 1); aid.fire(this); } }
    this.kick = (this.kick || 0) * Math.exp(-dt * 6);
    if (m.drop) { this.dead = Math.min(1, this.dead + dt * 1.2); this.rush = null; } // it goes down with its mech
    const was = this.p.clone(), r = this.rush, away = calm || !aid?.goal || this.k >= 1 ? 0 : ease(clamp(this.k < .34 ? this.k / .34 : (1 - this.k) / .66, 0, 1));
    if (r) {
      r.t += dt;
      const out = r.t < REACH, u = out ? (r.t / REACH) ** 1.5 : Math.min(1, (r.t - REACH) / RETURN), home = this.home();
      this.p.lerpVectors(out ? r.from : r.to, out ? r.to : home, out ? u : ease(u)).add(V(0, r.high * 4 * u * (1 - u) * (out ? 1 : .6), 0));
      if (this.low) this.p.y = Math.max(0, this.p.y);
      if (u >= 1 && !out) this.rush = null;
      this.vel.copy(this.p).sub(was).divideScalar(dt).clampLength(0, 14);
    } else {
      const goal = this.home();
      if (away) goal.lerp(aid.goal(this), away);
      if (!calm && !this.low) goal.add(V(Math.sin(this.t * .9) * .25, Math.sin(this.t * 1.7) * .22, Math.cos(this.t * .7) * .2));
      if (this.dead && !this.low) { this.vel.y -= 16 * dt; this.vel.multiplyScalar(Math.exp(-dt * .6)); }
      else if (this.dead) this.vel.multiplyScalar(Math.exp(-dt * 6));
      else this.vel.addScaledVector(goal.sub(this.p), dt * (away ? 90 : this.low ? 22 : 34)).multiplyScalar(Math.exp(-dt * (away ? 13 : this.low ? 7 : 8)));
      this.p.addScaledVector(this.vel, dt);
      const floor = this.low ? 0 : .8;
      if (this.p.y < floor) { if (this.dead && this.vel.y < -4) { this.arena.hangar.dust(this.p.clone().setY(.1)); this.fx.sparks(this.p, UP, 14, HUE.fire, { speed: 7 }); } this.p.y = floor; this.vel.multiplyScalar(.3); this.vel.y = 0; }
    }
    this.burn = this.dead ? 0 : .35 + Math.min(.6, this.vel.length() * .05);
    const speed = Math.hypot(this.vel.x, this.vel.z), far = this.foe.chest.sub(this.p), e = 1 - Math.exp(-dt * 8);
    if (!this.dead) this.yaw += Math.atan2(Math.sin(this.turn(far) - this.yaw), Math.cos(this.turn(far) - this.yaw)) * e;
    this.lean = lerp(this.lean, this.low ? 0 : clamp(-this.vel.x * .05 * this.s, -.45, .45) - this.s * TILT[this.D.gait], e);
    this.pitch = lerp(this.pitch, r ? .3 : this.low ? 0 : clamp(speed * .025, 0, .3), e);
    this.speed = speed; this.step += dt * Math.min(speed, 9) * 2.1;
    this.move(dt, calm); this.place();
    if (this.dead && Math.random() < dt * 5) this.arena.hangar.puff(this.p.clone().add(V(0, .6, 0)), { color: 0x2a2624, size: .5, grow: 3, life: 1.4, alpha: .25, v: V(0, 1.8, 0) });
  }
  place() {
    const { gait } = this.D, go = clamp((this.speed || 0) / 3, 0, 1), rear = this.low && this.k < 1 ? Math.sin(Math.PI * this.k) * .2 : 0;
    this.model.position.copy(this.p);
    if (this.low) this.model.position.y += Math.abs(Math.sin(this.step)) * go * (gait === 'hop' ? .7 : gait === 'stand' ? 0 : .12);
    this.model.rotation.set(this.pitch - rear + this.dead * (this.low ? .25 : .6), this.yaw, this.lean + this.dead * (this.low ? 1.1 : .8) * this.s, 'YXZ');
    if (this.low) this.model.position.y += this.dead * .5;
  }
  /** Its own moving parts, by the names its model gives them. */
  move(dt, calm) {
    const [beat, reach] = WINGS[this.D.gait] || [3, .06], live = 1 - this.dead, go = clamp(this.speed / 3, 0, 1) * live, act = Math.max(this.kick, this.k < 1 ? Math.sin(Math.PI * this.k) * .6 : 0) * live, t = calm ? 0 : this.t;
    for (const { k, o, q, left, phase = 0, fold = 1 } of this.parts) {
      const m = left ? 1 : -1;
      let x = 0, y = 0, z = 0;
      if (k.startsWith('wing')) { const late = k.startsWith('wing2') ? .5 : 0; z = m * (Math.sin(t * beat * (1 + go * .4) - late) * reach * live + act * .35 - this.dead * .5); }
      else if (k.startsWith('tail')) { const i = +k.slice(4) || 1; y = Math.sin(t * 2.3 - i * .8) * (.12 + go * .1) * live; x = -act * .12; }
      else if (k.startsWith('head')) { x = Math.sin(t * 1.3) * .04 * live + act * .22 + this.dead * .3; y = Math.sin(t * .8) * .1 * live; }
      else if (k.startsWith('jaw')) x = act * .7 + this.dead * .3;
      else if (k.startsWith('spin')) { this.whirl = (this.whirl || 0) + (calm ? 0 : dt * (1.6 + act * 14) * live); y = this.whirl; }
      else if (k.startsWith('roll')) { this.whirl = (this.whirl || 0) + (calm ? 0 : dt * (2.4 + act * 14) * live); z = this.whirl; }
      else if (k.startsWith('arm')) { x = -act * .8 + Math.sin(t * 1.6 + phase) * .05; z = m * act * .15; }
      else if (k.startsWith('leg')) { y = m * Math.sin(this.step * 1.6 + phase) * .32 * go; z = m * Math.max(0, Math.cos(this.step * 1.6 + phase)) * .3 * go; }
      else {
        const a = this.step + phase, swing = -Math.sin(a) * .55 * go, lift = Math.max(0, Math.cos(a)) * .8 * go * fold;
        x = k.startsWith('thigh') ? swing - lift * .35 : k.startsWith('shin') ? lift : -swing * .6 - lift * .4;
      }
      o.quaternion.setFromEuler(E.set(x, y, z)).multiply(q);
    }
  }
}
const E = new THREE.Euler();
