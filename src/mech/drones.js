// The drones that a pack's spirits and critters bring to battle. This is their body: how they fly, run, turn, recoil and fall.
// What they do next: tactics.js. What their weapons and tools look like: moves.js. Who comes along and what each can do: roster.js.
import * as THREE from 'three';
import { DRONES } from './roster.js';
import { AIDS, ARMS, HITS, HUE, land } from './moves.js';
import { plan } from './tactics.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), E = new THREE.Euler();
const { clamp, lerp } = THREE.MathUtils, ease = t => t * t * (3 - 2 * t), rand = (a, b) => a + (b - a) * Math.random(), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// places beside the mech: how far behind it (or, below 0, in front), how high, and how far towards the camera. One for each drone of a mech.
const AIR = [[5.3, 8.8, 2.2], [-4.3, 9.9, .8], [5.9, 4.9, 3]], FLOOR = [[-4.7, 0, 3], [-1.6, 0, 5], [4.4, 0, 3.4]];
const JET = [[.01, .16, .4], [.05, .45, .85], [1, 2, 2.4]], FLAME = [[.5, .12, .015], [.9, .3, .05], [2.2, 1.3, .6]];
/** For each way of moving. grip: how fast it changes course. tilt: how far its back leans to the camera, so that what it carries can be seen. swift: its speed on the ground. beat, reach: its wings. */
const GAIT = {
  fly: { grip: 4.6, tilt: .1, beat: 3.2, reach: .1 }, hover: { grip: 3.6, tilt: .2, beat: 2.6, reach: .08 }, flap: { grip: 4.2, tilt: .14, beat: 7, reach: .5 }, buzz: { grip: 8, tilt: .14, beat: 58, reach: .5 },
  run: { grip: 6, swift: 15 }, walk: { grip: 5, swift: 10.5 }, crawl: { grip: 6, swift: 10.5 }, hop: { grip: 5, swift: 11 }, roll: { grip: 3.4, swift: 9 }, stand: { grip: 3, swift: 3.4 },
};
const REACH = .26, GRAB = .3, GRAVITY = 24; // seconds that a swift attack needs to arrive, and that a bite holds on; how hard the ground pulls
const ROOM = { x: 12, back: -5, front: 5.8, top: 11.6 }; // the part of the arena the camera shows

export class Drone {
  /** model: a fresh copy of its model file. slot: which of its mech's three places it has. */
  constructor(arena, side, id, model, slot) {
    const D = DRONES[id];
    Object.assign(this, { arena, side, id, model, D, slot, s: side ? 1 : -1, fx: arena.fx, hue: HUE[D.hue], low: D.low, role: D.role, G: GAIT[D.gait], swift: GAIT[D.gait].swift });
    this.n = {}; this.parts = [];
    model.traverse(o => { if (o.name && !o.isMesh) this.n[o.name] ??= o; });
    model.scale.setScalar(D.size);
    const engine = [], torch = [];
    this.barrels = [];
    for (const [k, o] of Object.entries(this.n)) {
      if (/^fire\d/.test(k)) engine.push({ jet: o, size: o.scale.x * D.size });
      else if (/^torch\d/.test(k)) torch.push({ jet: o, size: o.scale.x * D.size });
      else if (/^barrel\d/.test(k)) this.barrels.push(o);
      else if (/^(wing|tail|head|jaw|spin|roll|wheel|arm|leg|thigh|shin|foot|gun|pod|fin|blade)/.test(k)) this.parts.push({ k, o, q: o.quaternion.clone(), at: o.position.clone(), left: k.endsWith('L'), nest: false });
    }
    for (const p of this.parts) { let o = p.o.parent; while (o && o !== model) { if (/^(gun|head)/.test(o.name)) p.nest = true; o = o.parent; } } // a gun on a turning head does not turn twice
    const order = [...new Set(this.parts.filter(p => /^(thigh|leg)/.test(p.k)).map(p => p.k.replace(/^(thigh|leg)|[LR]$/g, '')))]; // pairs of legs, front to back
    for (const p of this.parts) if (/^(leg|thigh|shin|foot)/.test(p.k)) {
      p.row = order.indexOf(p.k.replace(/^(leg|thigh|shin|foot)|[LR]$/g, ''));
      p.phase = (p.left ? 0 : Math.PI) + (p.row % 2 ? Math.PI : 0); p.bound = (p.left ? 0 : .5) + p.row * 2.5; // at a trot, and at a gallop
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
    this.t = rand(0, 9); this.step = rand(0, 6); this.k = 1; this.fired = true; this.todo = []; this.held = []; this.shots = []; this.lean = this.pitch = this.kick = this.recoil = this.flip = this.spun = this.crouch = this.speed = this.look = this.nod = this.sway = 0;
    this.p = this.home(); this.yaw = this.facing(this.foe.chest);
    if (!arena.calm) this.p.add(V(this.s * rand(9, 13), this.low ? 0 : rand(1, 4), this.low ? 0 : -2)); // it comes in from behind its mech
    this.place();
  }
  leave() { this.model.removeFromParent(); this.model.userData.skeleton.dispose(); }

  // ---------------------------------------------------------------- where things are
  get mech() { return this.arena.mechs[this.side]; }
  get foe() { return this.arena.mechs[1 - this.side]; }
  /** Free to begin something else. */
  get free() { return !this.dead && !this.rush && this.k >= 1 && !(this.plan?.name === 'clash'); }
  /** The opponent's drones that still fly, or run; without an answer to that, all of them. Nearest first. */
  rivals(low) { return this.arena.drones[1 - this.side].filter(e => !e.dead && (low === undefined || e.low === low)).sort((a, b) => a.p.distanceTo(this.p) - b.p.distanceTo(this.p)); }
  front() { return this.foe.ground.sub(this.mech.ground).normalize(); }
  at(k) { const o = this.n[k]; return o ? o.getWorldPosition(V()) : this.model.localToWorld(V(0, this.low ? 1.6 : .3, .6)); }
  eye() { return this.at('eye'); }
  muzzle() { return this.at(this.n.muzzle ? 'muzzle' : 'eye'); }
  /** Its guns take turns. */
  barrel(i = 0) { return this.barrels.length ? this.barrels[i % this.barrels.length].getWorldPosition(V()) : this.muzzle(); }
  /** Its place beside the mech. */
  home() {
    const m = this.mech, [x, y, z] = (this.low ? FLOOR : AIR)[this.slot], tall = m.frame.tall || 0;
    return V(m.pos.x + m.drift.x + this.s * x, this.low ? 0 : y + m.air * .6 + tall * .5, m.pos.z + m.drift.z + z);
  }
  /** A place that suits it: on the ground if it cannot fly. */
  perch(v) { return this.low ? v.setY(0) : v; }
  facing(to) { return Math.atan2(to.x - this.p.x, to.z - this.p.z); }

  // ---------------------------------------------------------------- what its moves are made of
  later(t, f) { this.todo.push({ t, f }); }
  /** Do something every frame for a while. f gets how much of the time has passed, from 0 to 1. */
  hold(time, f) { this.held.push({ t: 0, time, f }); }
  flare(p, k) { this.arena.hangar.puff(p, { color: this.hue.clone().multiplyScalar(.4), size: .5 * k, grow: 1.6, life: .12, alpha: 1, add: true }); }
  /** A straight line of light for this frame only. */
  beam(a, b, color, size) { const d = b.clone().sub(a), len = d.length(); this.fx.add(this.fx.glow, { p: a.clone().lerp(b, .5), v: d.multiplyScalar(.02 / len), life: this.dt * 1.6, size: size * rand(.8, 1.2), fixed: len, color, solidLight: true }); }
  /** Light that stays behind where it flew. */
  trail(size, life) { const d = this.p.clone().sub(this.was), len = d.length(); if (len > .02 && len < 3) this.fx.add(this.fx.glow, { p: this.p.clone().addScaledVector(d, -.5), v: d.multiplyScalar(.02 / len), life, size, fixed: len * 1.1, color: this.hue }); }
  shell(p) { this.fx.bits(p, V(-Math.sin(this.yaw) * .4, 1, .6), 1, [new THREE.Color(.62, .42, .12)], { speed: 5, spread: .5, size: .1, life: .7 }); }
  cloud(color, n = 5) { const p = this.foe.chest; for (let i = 0; i < n; i++) this.arena.hangar.puff(p.clone().add(V(rand(-1.6, 1.6), rand(-1.6, 1.4), rand(0, 1.6))), { color, size: 1.1, grow: 2.2, life: rand(.6, 1.1), alpha: .3 }); }
  splat(p, k) { this.flare(p, 1.8 * k); this.fx.sparks(p, UP, Math.round(12 * k), this.hue, { speed: 9 * k, spread: 1.2, life: .4 }); this.arena.hangar.puff(p, { color: 0x5a524a, size: .8 * k, grow: 2.6, life: .7, alpha: .26, v: V(0, 1, 0) }); }
  dust() { if (this.arena.hangar.site.skid) return this.arena.wash(this.p.clone().setY(.2), V(rand(-1, 1), .4, rand(0, 1)).normalize(), .5); for (let i = 0; i < 4; i++) this.arena.hangar.puff(this.p.clone().add(V(rand(-.8, .8), .2, rand(-.6, .6))), { size: .5, grow: 2.6, life: .7, alpha: .12, v: V(rand(-2, 2), .6, rand(-1, 1)) }); }
  /** Throw something that bursts on the opponent. */
  lobbed(time, off, burst) { this.fx.lob(this.barrel(0), this.foe.chest.add(off), time, [this.hue.clone().multiplyScalar(.4)], { size: .42, high: 2.2 }); this.later(time, burst); }
  /** A small rocket on a curved path, with a trail of light. */
  missile(from, to, time, { high = 2, wide = 0, size = .08, late = 0, dim = .8 } = {}) { this.shots.push({ color: this.hue.clone().multiplyScalar(dim), a: from, m: from.clone().lerp(to, .42).add(V(0, high, wide)), b: to, was: from.clone(), t: -late, time, size }); }

  // ---------------------------------------------------------------- what the fight and its plans ask of it
  /** The item did its work without a blow: show it. */
  act() { if (this.dead || !this.D.aid || this.k < .3 || this.rush) return; this.k = 0; this.fired = false; }
  /** The item does damage. Returns the seconds until it lands. */
  strike(block) {
    const hit = HITS[this.D.hit]; if (this.dead || !hit) return .1;
    const to = (block ? this.foe.face : this.foe.chest).add(V(rand(-.5, .5), rand(-.8, .8), rand(-.4, .6)));
    this.kick = 1; this.model.updateWorldMatrix(true, true);
    return hit(this, to);
  }
  /** Light fire at a point, or at a drone, which gets out of the way. */
  fire(at, foe) {
    if (this.dead || this.arena.calm) return;
    const time = ARMS[this.D.arm](this, at);
    if (foe) return this.later(Math.max(0, time - .22), () => { if (!foe.evade()) foe.scratch(); });
    this.later(time, () => { const n = at.clone().sub(this.foe.chest).setY(rand(0, .6)).normalize(); this.fx.sparks(at, n, 5, HUE.steel, { speed: 9, life: .22 }); });
  }
  /** Its mech attacks: join in, now and then. */
  join() { if (this.free && this.arena.live && !this.arena.calm && this.t - (this.joined || 0) > 1.3 && this.plan?.name !== 'repair' && Math.random() < .5) { this.joined = this.t; this.fire(this.foe.chest.add(V(rand(-1.2, 1.2), rand(-1.6, 1.6), rand(-1, 1)))); } }
  /** Burst out of the line of fire, rolling. Says whether it managed. */
  evade() {
    if (this.dead || this.rush || this.t - (this.dodged || 0) < .7 || Math.random() < .25) return false;
    this.dodged = this.t; const way = this.p.z > 1.5 ? -1 : 1;
    if (this.low) { this.vel.z += way * 6; this.vel.y = 4.5; } else { this.vel.add(V(rand(-3, 3), rand(-2, 5), way * 10)); this.flip = 1; this.turn = way * this.s; }
    this.burn = 1.2; return true;
  }
  /** Hit by light fire: it shakes, that is all. */
  scratch() { if (this.dead) return; this.fx.sparks(this.p, UP, 9, HUE.fire, { speed: 8, life: .35, spread: 1.2 }); this.arena.hangar.puff(this.p.clone(), { color: 0x3a3430, size: .5, grow: 3, life: .9, alpha: .3, v: V(0, 1.5, 0) }); this.vel.add(V(rand(-4, 4), this.low ? 0 : rand(-3, 1), rand(-3, 3))); this.sway = 1; }
  /** Its mech takes a heavy blow. */
  jolt(k) { if (this.dead || this.rush || this.p.distanceTo(this.mech.chest) > 7) return; this.sway = Math.max(this.sway, k); this.vel.addScaledVector(this.p.clone().sub(this.mech.chest).setY(0).normalize(), 5 * k); }
  /** grip: whether it holds on, if it runs on the ground. */
  dash(to, grip = this.low) {
    if (this.arena.calm) { this.fx.tracer(this.muzzle(), to, this.hue, .14, 2, .12); return .12; }
    const stop = to.clone().addScaledVector(this.front(), -1.7).add(V(0, 0, 1)); // it does not go through the armour
    if (this.low) stop.y = Math.min(stop.y - 1, 3.6);
    this.plan = null; this.rush = { grip, t: 0, from: this.p.clone(), off: stop.sub(this.foe.chest), high: this.low ? 1.6 : -1.2 };
    this.dust();
    return REACH;
  }

  // ---------------------------------------------------------------- every frame
  tick(dt, calm) {
    if (!dt) return;
    const m = this.mech, aid = AIDS[this.D.aid], { arena } = this;
    this.t += dt; this.dt = dt; this.was = this.p.clone();
    for (const l of this.todo) if ((l.t -= dt) <= 0 && !this.dead) l.f(); this.todo = this.todo.filter(l => l.t > 0);
    for (const h of this.held) if (!this.dead) h.f(Math.min(1, (h.t += dt) / h.time)); this.held = this.held.filter(h => h.t < h.time);
    this.fly(dt);
    if (this.k < 1) this.k = Math.min(1, this.k + dt / (aid?.time || 1));
    if (!this.fired && this.k > .26) { this.fired = true; if (!m.drop) { this.kick = 1; this.flare(this.eye(), 1.3); aid.fire(this); if (aid.hold && !calm) this.hold(aid.time * .5, u => aid.hold(this, u)); } }
    if (m.drop && !this.dead) { this.plan = this.rush = null; this.held = []; this.shots = []; this.turn = this.s; this.vel.add(V(rand(-3, 3), this.low ? 3 : 2, rand(-1, 3))); }
    if (m.drop) this.dead = Math.min(1, this.dead + dt * 1.2); // it goes down with its mech
    for (const [k, rate] of [['kick', 6], ['recoil', 9], ['sway', 3.4]]) this[k] *= Math.exp(-dt * rate);
    if (this.flip) this.flip = Math.max(0, this.flip - dt / .55);

    if (this.rush) this.charge(dt);
    else if (this.dead) this.wreck(dt);
    else this.steer(dt, calm, aid);

    const e = 1 - Math.exp(-dt * 9), ground = Math.hypot(this.vel.x, this.vel.z), eye = this.plan?.look?.() || (this.speed > 4.5 && this.plan && !this.rush ? null : this.foe.chest);
    this.speed = ground;
    if (!this.dead) {
      const goal = eye ? this.facing(eye) + (this.plan ? 0 : this.s * .32) : Math.atan2(this.vel.x, this.vel.z), by = wrap(goal - this.yaw);
      this.yaw = wrap(this.yaw + clamp(by * e, -dt * 9, dt * 9)); this.wheel = lerp(this.wheel || 0, by, e);
      const to = this.foe.chest.sub(this.eye()); // its sensors and guns stay on the opponent, as far as they turn
      this.look = lerp(this.look, clamp(wrap(Math.atan2(to.x, to.z) - this.yaw), -.8, .8), e); this.nod = lerp(this.nod, clamp(Math.atan2(to.y, Math.hypot(to.x, to.z)), -.5, .7), e);
    }
    const c = Math.cos(this.yaw), n = Math.sin(this.yaw), side = this.vel.x * c - this.vel.z * n, ahead = this.vel.x * n + this.vel.z * c, up = this.low && this.p.y > .05;
    this.lean = lerp(this.lean, this.low ? -clamp(this.wheel, -.4, .4) * Math.min(1, ground / 8) * .5 : clamp(-side * .055, -.75, .75) + n * this.G.tilt, e);
    this.pitch = lerp(this.pitch, this.rush ? .35 : up ? clamp(-this.vel.y * .05, -.5, .5) : this.low ? 0 : clamp(ahead * .022, -.3, .4) - (this.D.gait === 'flap' ? clamp(this.vel.y * .06, -.4, .4) : 0), e);
    this.crouch = lerp(this.crouch, this.plan?.crouch || 0, 1 - Math.exp(-dt * 7));
    this.step += dt * Math.min(ground, 14) * (this.D.gait === 'run' ? 1.25 : 1.9);
    this.burn = this.dead ? 0 : Math.max(this.burn - dt * 2, .35 + Math.min(.8, this.vel.length() * .06));
    if (!this.low && !this.dead && this.vel.length() > 9 && !calm) this.trail(.045, .22);
    this.move(dt, calm); this.place();
    if (this.dead && Math.random() < dt * 5) arena.hangar.puff(this.p.clone().add(V(0, .6, 0)), { color: 0x2a2624, size: .5, grow: 3, life: 1.4, alpha: .25, v: V(0, 1.8, 0) });
  }
  /** Follow the plan, or keep its place. */
  steer(dt, calm, aid) {
    const { arena, low, G } = this, busy = this.k < 1 && !calm && aid?.goal?.(this);
    if (this.plan && !busy) { this.plan.t += dt; if (this.plan.t > this.plan.time || this.plan.over?.()) this.plan = null; }
    if (!this.plan && !calm && (arena.live || arena.ko && arena.ko.t > 1.2)) this.plan = plan(this);
    const u = this.plan ? Math.min(1, this.plan.t / this.plan.time) : 0, goal = busy || (this.plan ? this.plan.goal(u, this.plan.t) : this.home());
    if (this.plan && !busy) this.plan.tick?.(u, this.plan.t);
    if (calm) { this.vel.addScaledVector(goal.sub(this.p), dt * 26).multiplyScalar(Math.exp(-dt * 8)); this.p.addScaledVector(this.vel, dt); return; }
    if (!low) goal.add(V(Math.sin(this.t * .9) * .25, Math.sin(this.t * 1.7) * .3, Math.cos(this.t * .7) * .2));
    this.inside(goal);
    const air = low && this.p.y > .02, y = this.vel.y, top = busy ? 24 : this.plan?.speed ?? 14, want = goal.sub(this.p).multiplyScalar(busy ? 6 : 3.4);
    if (low) want.y = 0;
    want.clampLength(0, low ? Math.min(top, this.swift * (busy ? 1.3 : 1)) : top);
    if (this.D.gait === 'hop' && !air) { // it only gets anywhere by leaping
      if (want.length() > 2.5 && (this.rest = (this.rest || 0) - dt) < 0) { this.vel.copy(want.setLength(Math.max(6, want.length()))).setY(8); this.rest = .16; this.dust(); } else this.vel.multiplyScalar(Math.exp(-dt * 12));
    } else this.vel.lerp(want, (1 - Math.exp(-dt * G.grip * (busy ? 2 : 1))) * (air ? .12 : 1));
    this.apart(dt);
    if (Math.abs(this.p.x) > this.edge(this.p.z)) this.vel.x -= Math.sign(this.p.x) * (Math.abs(this.p.x) - this.edge(this.p.z)) * dt * 40;
    if (low) this.vel.y = air || y > .1 ? y - GRAVITY * dt : this.vel.y > .1 ? this.vel.y : 0;
    this.p.addScaledVector(this.vel, dt);
    if (low && this.p.y < 0) { if (this.vel.y < -5) { this.dust(); this.sway = .4; } this.p.y = 0; this.vel.y = 0; }
    if (low && ground(this) > 8 && Math.random() < dt * 9) this.dust();
  }
  /** How far to the side the camera still sees at this depth: less, the nearer something is. */
  edge(z) { return ROOM.x - Math.max(0, z) * .5; }
  inside(v) { v.z = clamp(v.z, ROOM.back, this.low ? ROOM.front : ROOM.front - 1); const e = this.edge(v.z); v.x = clamp(v.x, -e, e); v.y = clamp(v.y, this.low ? 0 : 1.6, ROOM.top - Math.max(0, v.z) * .4); return v; }
  /** Keep clear of the other drones, and of both mechs. */
  apart(dt) {
    for (const e of this.arena.drones.flat()) {
      if (e === this || e.dead || this.plan?.name === 'clash' && e.plan?.name === 'clash') continue;
      const d = this.p.clone().sub(e.p), r = d.length() || 1;
      const near = this.low ? 3.4 : 2.8; if (r < near) { if (this.low) d.y = 0; this.vel.addScaledVector(d, (near - r) / r * dt * 26); }
    }
    for (const m of this.arena.mechs) {
      const g = m.ground, d = this.p.clone().sub(g).setY(0), r = d.length() || 1, wide = this.low ? 2.7 : 3.5;
      if (r < wide && (this.low || this.p.y < 10)) { if (d.z < 1) d.z += 1.2; this.vel.addScaledVector(d.normalize(), (wide - r) * dt * 60); }
    }
  }
  /** A swift attack: out in a straight dash, then hold on and shake if it bites, or pull up past the opponent if it flies. */
  charge(dt) {
    const r = this.rush, to = this.foe.chest.add(r.off), was = this.p.clone(); r.t += dt;
    if (r.t < REACH) {
      const u = (r.t / REACH) ** 1.4;
      this.p.lerpVectors(r.from, to, u).add(V(0, r.high * 4 * u * (1 - u), 0)); if (this.low) this.p.y = Math.max(0, this.p.y);
      this.vel.copy(this.p).sub(was).divideScalar(dt).clampLength(0, 26); this.trail(.09, .2);
      return;
    }
    const hit = to.clone().addScaledVector(this.front(), 1.3);
    if (!r.hit) { r.hit = true; this.kick = 1; land(this, hit, r.grip); }
    if (r.grip && r.t < REACH + GRAB) {
      this.p.copy(to).add(V(Math.sin(r.t * 70) * .14, Math.sin(r.t * 48) * .12, 0)); this.vel.set(0, 0, 0); this.kick = .6 + .4 * Math.sin(r.t * 50);
      if (Math.random() < .5) this.fx.sparks(hit, this.front().negate().setY(.6), 3, HUE.fire, { speed: 9, life: .3 });
      return;
    }
    this.rush = null;
    if (this.low && !r.grip) { this.vel.copy(this.front().multiplyScalar(-8)).add(V(0, 5, 2)); return; } // too heavy to turn somersaults
    this.vel.copy(this.front().multiplyScalar(this.low ? -10 : 9)).add(V(0, this.low ? 8 : 9, this.low ? 2 : 7)); this.flip = 1; this.turn = this.s; this.back = this.low;
  }
  /** Out of control. */
  wreck(dt) {
    const floor = this.low ? 0 : .7;
    this.vel.y -= (this.low ? GRAVITY : 15) * dt; this.vel.multiplyScalar(Math.exp(-dt * (this.p.y <= floor ? 5 : .5)));
    if (!this.low && this.p.y > floor + .3) { this.yaw += dt * 5 * this.s; if (Math.random() < dt * 40) this.arena.hangar.puff(this.p.clone(), { color: 0x2a2624, size: .5, grow: 3, life: 1.1, alpha: .35 }); if (Math.random() < dt * 20) this.fx.sparks(this.p, UP, 2, HUE.fire, { speed: 5 }); }
    this.p.addScaledVector(this.vel, dt);
    if (this.p.y < floor) { if (this.vel.y < -4) { this.dust(); this.splat(this.p.clone(), 1.6); this.fx.sparks(this.p, UP, 26, HUE.fire, { speed: 11, spread: 1.2, life: .6 }); } this.p.y = floor; this.vel.y = 0; }
  }
  /** Its rockets. */
  fly(dt) {
    for (const q of this.shots) {
      if ((q.t += dt) <= 0) continue;
      const u = Math.min(1, q.t / q.time), p = q.a.clone().multiplyScalar((1 - u) ** 2).addScaledVector(q.m, 2 * u * (1 - u)).addScaledVector(q.b, u * u), d = p.clone().sub(q.was), len = d.length();
      if (len > .001) { const v = d.multiplyScalar(.02 / len); this.fx.add(this.fx.glow, { p: p.clone().lerp(q.was, .5), v, life: .26, size: q.size, fixed: len * 1.1, color: q.color }); this.fx.add(this.fx.glow, { p: p.clone(), v: v.clone(), life: dt * 1.6, size: q.size * 1.8, fixed: .4, color: HUE.white, solidLight: true }); }
      q.was.copy(p);
      if (u >= 1) { this.flare(q.b, .9); this.fx.sparks(q.b, UP, 5, this.hue, { speed: 9, spread: 1.3, life: .25 }); }
    }
    this.shots = this.shots.filter(q => q.t < q.time);
  }

  place() {
    const { gait } = this.D, go = clamp(this.speed / 3, 0, 1), fast = clamp((this.speed - 5) / 4, 0, 1), rear = this.low && this.k < 1 ? Math.sin(Math.PI * this.k) * .3 : 0, roll = ease(this.flip) * Math.PI * 2 * (this.turn || 1), size = this.D.size;
    this.model.position.copy(this.p).add(V(-Math.sin(this.yaw), .25, -Math.cos(this.yaw)).multiplyScalar(this.recoil * .28));
    if (this.low) this.model.position.y += this.dead * .5 - this.crouch * (this.parts.some(p => p.k.startsWith('thigh')) ? .55 : .12) * size + (gait === 'stand' ? 0 : gait === 'roll' ? Math.sin(this.t * 38) * .02 * go : Math.abs(Math.sin(this.step)) * go * (gait === 'run' ? .1 + fast * .22 : .1));
    const shake = Math.sin(this.t * 31) * this.sway * .2, bound = gait === 'run' ? Math.sin(this.step * 2 + .6) * fast * .12 : 0;
    this.model.rotation.set(this.pitch - rear - this.recoil * .1 + bound + (this.back ? -roll * this.s : 0) + this.dead * (this.low ? .25 : .6), this.yaw, this.lean + shake + (this.back ? 0 : roll) + this.dead * (this.low ? 1.1 : .8) * this.s, 'YXZ');
    if (!this.flip) this.back = false;
    if (this.back) this.model.position.y += Math.sin(Math.PI * this.flip) * .8; // it turns over in the air, not on the floor
  }
  /** Its own moving parts, by the names its model gives them. */
  move(dt, calm) {
    const { beat = 3, reach = .06 } = this.G, { gait } = this.D, live = 1 - this.dead, go = clamp(this.speed / 3, 0, 1) * live, fast = gait === 'run' ? clamp((this.speed - 5) / 4, 0, 1) : 0;
    const act = Math.max(this.kick, this.k < 1 ? Math.sin(Math.PI * this.k) * .6 : 0) * live, t = calm ? 0 : this.t, up = this.low && this.p.y > .1 ? 1 : 0, dive = this.rush && !this.low ? 1 : 0, climb = clamp(this.vel.y * .08, -.5, .6);
    this.whirl = (this.whirl || 0) + (calm ? 0 : dt * (2 + act * 16 + this.speed * .25) * live);
    if (!calm && gait === 'flap') this.beat = (this.beat || 0) + dt * beat * (1 + climb + act * .6 + (this.speed < 4 ? .5 : 0));
    for (const { k, o, q, at, left, nest, phase = 0, bound = 0, fold = 1 } of this.parts) {
      const m = left ? 1 : -1;
      let x = 0, y = 0, z = 0;
      if (k.startsWith('wing')) {
        const late = k.startsWith('wing2') ? .5 : 0, b = gait === 'flap' ? this.beat || 0 : t * beat, glide = gait === 'flap' ? clamp((this.speed - 8) / 5, 0, .7) : 0;
        z = m * (Math.sin(b - late) * reach * (1 - glide) * live + act * .3 + glide * .12 - this.dead * .5); y = m * -dive * .9; x = climb * .2 * (gait === 'flap' ? 1 : 0);
      }
      else if (k.startsWith('tail')) { const i = +k.slice(4) || 1; y = (Math.sin(t * 2.3 - i * .8) * (.12 + go * .1) - (this.wheel || 0) * .22) * live; x = -act * .14 + (this.low ? 0 : climb * .25) + Math.sin(t * 1.7 - i * .7) * .05 * live; }
      else if (k.startsWith('head')) { x = -this.nod * .6 * live + Math.sin(t * 1.3) * .04 * live + act * .22 + this.dead * .3; y = this.look * .8 * live + Math.sin(t * .8) * .06 * live; }
      else if (k.startsWith('jaw')) x = act * .8 + this.dead * .3;
      else if (k.startsWith('gun')) { if (!nest) { x = -this.nod * live + this.dead * .5; y = this.look * live; } o.position.copy(at); o.position.z -= this.recoil * .22; }
      else if (k.startsWith('pod')) x = -act * .7;
      else if (k.startsWith('fin')) { x = clamp(climb + this.recoil * .4, -.5, .5); y = m * (this.wheel || 0) * .3; }
      else if (k.startsWith('blade')) { x = -act * 1.5 + this.dead * .4; y = m * act * .5; }
      else if (k.startsWith('wheel')) x = this.step * 1.4;
      else if (k.startsWith('spin')) y = this.whirl;
      else if (k.startsWith('roll')) z = this.whirl * 1.5;
      else if (k.startsWith('arm')) { x = -act * .9 - (this.plan?.name === 'repair' || this.plan?.name === 'screen' ? .5 : 0) + Math.sin(t * 1.6 + phase + (left ? 0 : 1.5)) * .1 * live - Math.sin(this.step + phase) * .3 * go * (this.low ? m : 0); z = m * act * .2; }
      else if (k.startsWith('leg')) { y = m * Math.sin(this.step * 1.6 + phase) * .38 * go; z = m * (Math.max(0, Math.cos(this.step * 1.6 + phase)) * .35 * go + up * .3 + this.crouch * .12); }
      else {
        const a = lerp(this.step + phase, this.step * 2 + bound, fast), swing = -Math.sin(a) * (.55 + fast * .3) * go * (1 - up), lift = Math.max(0, Math.cos(a)) * (.8 + fast * .3) * go * fold * (1 - up), sit = (this.crouch * .5 + up * .35) * fold;
        x = k.startsWith('thigh') ? swing - lift * .35 - sit : k.startsWith('shin') ? lift + sit * 2 : -swing * .6 - lift * .4 - sit;
      }
      o.quaternion.setFromEuler(E.set(x, y, z)).multiply(q);
    }
  }
}
const ground = d => Math.hypot(d.vel.x, d.vel.z);
