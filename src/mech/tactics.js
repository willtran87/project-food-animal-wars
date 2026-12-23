// What a drone does between the moments its item works. It always has a plan: a strafing run, a duel with one of the opponent's drones,
// a clash on the ground, repairs on its mech's hull. All of it is for show; the fight itself is decided in core/fight.js.
import * as THREE from 'three';
import { weld } from './moves.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), NEAR = V(0, 0, 1);
const rand = (a, b) => a + (b - a) * Math.random(), coin = () => Math.random() < .5 ? 1 : -1, some = (k, y = k) => V(rand(-k, k), rand(-y, y), rand(-k, k));
const lerp = THREE.MathUtils.lerp;

/** How often a role picks each plan, in the air and on the ground. */
export const BOOK = {
  striker: [{ strafe: 4, duel: 3, orbit: .5 }, { charge: 3, clash: 3, suppress: 2, prowl: 1 }],
  medic: [{ repair: 4, orbit: 1.2, duel: 1.2, strafe: .6 }, { repair: 3, suppress: 1.6, clash: 1, prowl: 1 }],
  guard: [{ screen: 4, duel: 1.6, strafe: 1 }, { screen: 3, clash: 2.4, charge: 1, suppress: 1 }],
  herald: [{ orbit: 2.4, strafe: 2, duel: 2 }, { suppress: 2, clash: 2, charge: 1.6, prowl: 1.6 }],
  hexer: [{ haunt: 4, strafe: 1.4, duel: 1.6 }, { haunt: 3, suppress: 2, clash: 1.4 }],
};
const SLOW = ['suppress', 'screen', 'repair', 'prowl']; // all that a heavy machine without quick legs can do

/** A plan: how long it lasts, where to go at each moment, how fast, what to look at (nothing: where it is going), and what happens on the way. */
const PLANS = {
  /** Swing round the opponent in an arc and fire. */
  strafe(d) {
    const a = rand(.75, 1.25) * coin(), y = rand(6.4, 9.4), dip = rand(-2.6, 1.6), far = rand(6.8, 8.6), shots = [.2, .42, .66];
    return { time: rand(1.9, 2.5), speed: 15, look: () => d.foe.chest,
      goal(u) { const b = lerp(a, -a * .7, u); return d.foe.chest.setY(0).addScaledVector(d.front(), -far * Math.cos(b)).add(V(0, y + dip * Math.sin(Math.PI * u), far * .72 * Math.sin(b))); },
      tick(u) { if (u > shots[0]) { shots.shift(); d.fire(d.foe.chest.add(some(1.5, 2))); } } };
  },
  /** Get behind one of the opponent's drones, or in its face, and make it dodge. */
  duel(d) {
    const e = d.rivals(false)[0]; if (!e) return null;
    const shots = [.3, .55, .8], a = rand(0, 6.28); e.hunted = d;
    return { time: rand(2, 2.8), speed: 15, look: () => e.p, over: () => e.dead,
      goal(u) { return e.p.clone().add(V(Math.cos(a + u * 2.4) * 4.6, 1 + Math.sin(u * 7) * 1.1, Math.sin(a + u * 2.4) * 3.6)); },
      tick(u) { if (u > shots[0]) { shots.shift(); d.fire(e.p.clone().addScaledVector(e.vel, .12), e); } } };
  },
  /** Circle its own mech. */
  orbit(d) {
    const a = rand(0, 6.28), way = coin(), y = rand(6, 9), r = rand(4.8, 5.8); let shot = rand(.3, .7);
    return { time: rand(2, 3), speed: 13,
      goal(u, t) { const b = a + way * t * 1.7; return d.mech.chest.setY(0).add(V(Math.cos(b) * r, y + Math.sin(t * 2.1) * 1.3, Math.sin(b) * r * .85 + .8)); },
      tick(u) { if (d.role === 'herald' || d.role === 'medic') d.trail(.05, .35); if (u > shot) { shot = 9; d.fire(d.foe.chest.add(some(1.5, 2))); } } };
  },
  /** Hold still at a damaged spot and close it. */
  repair(d) {
    const p = V(rand(-1.8, 1.8), rand(-2.4, 2), 1.5), out = V(p.x * 1.5 + coin() * 1.6, d.low ? 0 : p.y * .4 + 1.6, d.low ? 5 : 4.2);
    return { time: rand(2, 2.8), speed: 11, look: () => d.mech.chest, goal: () => d.perch(d.mech.chest.add(out)),
      tick(u) { if (u > .28 && u < .92) weld(d, d.mech.chest.add(p).add(V(Math.sin(u * 40) * .3, Math.cos(u * 26) * .25, 0)), d.hue); } };
  },
  /** Stand between the opponent and its mech with a shield of light. */
  screen(d) {
    const z = rand(.6, 3), y = rand(5.4, 7.4); let next = .25, shot = rand(.4, .8);
    return { time: rand(2, 2.8), speed: 12, look: () => d.foe.chest, crouch: d.low ? .6 : 0, goal: () => d.perch(d.mech.chest.setY(y).addScaledVector(d.front(), d.low ? 5 : 4.8).add(V(0, 0, d.low ? z + 1.5 : z))),
      tick(u) { if (u > next) { next += .22; const f = d.front(); d.fx.plates(d.p.clone().add(V(0, d.low ? 1.6 : 0, 0)).addScaledVector(f, 1.7), f.addScaledVector(NEAR, .6).normalize(), d.hue, .52, .5); } if (u > shot) { shot = 9; d.fire(d.foe.chest.add(some(1.5, 2))); } } };
  },
  /** Hang around the opponent where it cannot reach. */
  haunt(d) {
    const a = rand(0, 6.28), way = coin(), y = rand(8, 10.4); let next = .25;
    return { time: rand(2.2, 3), speed: d.low ? 10 : 13, look: () => d.foe.chest,
      goal(u, t) { const b = a + way * t * 1.5; return d.perch(d.foe.chest.setY(y + Math.sin(t * 2.6)).add(V(Math.cos(b) * 5, 0, d.low ? 3.4 + Math.sin(b) * 1.6 : Math.sin(b) * 4.2))); },
      tick(u) { if (u > next) { next += .28; d.fire(d.foe.chest.add(some(1.4, 2))); } } };
  },
  /** Run at the opponent's legs, snap, and get out. */
  charge(d) {
    const z = rand(2.6, 4.4); let bitten = 0;
    return { time: 2.8, speed: d.swift, over: () => bitten && d.plan.t - bitten > 1.1,
      goal: () => bitten ? d.home() : d.foe.ground.addScaledVector(d.front(), -3.6).add(V(0, 0, z)),
      tick() { if (bitten || d.p.distanceTo(d.foe.ground.addScaledVector(d.front(), -3.6).add(V(0, 0, z))) > 1.8) return; bitten = d.plan.t; d.kick = 1; const p = d.foe.ground.add(V(0, rand(1.2, 2.6), 1.6)).addScaledVector(d.front(), -1); d.fx.sparks(p, d.front().negate().setY(.6), 9, d.hue, { speed: 9, life: .3 }); d.fire(d.foe.chest); d.vel.copy(d.front().multiplyScalar(-9)).setY(6.5); } };
  },
  /** Meet one of the opponent's ground drones head on. Both get the same fight. */
  clash(d) {
    const e = d.rivals(true)[0]; if (!e || e.low !== d.low) return null;
    const pit = { z: rand(3, 4.6), x: rand(-1.4, 1.4), hits: 0, t: 0 };
    const half = (me, him) => ({ time: 3.4, speed: me.swift, look: () => him.p, over: () => him.dead || pit.hits >= 3 && me.vel.y <= 0 && me.p.y < .05,
      goal: () => me.mech.ground.lerp(me.foe.ground, .5).add(V(pit.x, 0, pit.z)).addScaledVector(me.front(), -.9),
      tick(u) {
        if (me !== d || pit.hits >= 3 || me.plan.t < pit.t || me.p.distanceTo(him.p) > 2.7) return;
        pit.hits++; pit.t = me.plan.t + .55;
        const p = me.p.clone().lerp(him.p, .5).add(V(0, 1.4, .3)), last = pit.hits === 3;
        me.fx.sparks(p, UP, last ? 26 : 15, me.hue, { speed: 12, spread: 1.2, life: .4 }); me.fx.ring(p, NEAR, me.hue, last ? 2.4 : 1.5, .22); me.flare(p, 1.3); me.dust();
        for (const q of [me, him]) { q.kick = 1; q.vel.copy(q.front().multiplyScalar(last ? -11 : -6)).setY(last ? 7.5 : 4); q.vel.z += rand(-2, 2); }
      } });
    if (e.free) { e.plan = { t: 0, name: 'clash', ...half(e, d) }; }
    return half(d, e);
  },
  /** Dig in and fire. */
  suppress(d) {
    const shots = [.16, .36, .56, .78], out = d.home().sub(d.mech.ground).add(V(rand(-1, 1), 0, rand(-.6, 1.4)));
    return { time: rand(2, 2.7), speed: d.swift * .7, crouch: .85, look: () => d.foe.chest, goal: () => d.mech.ground.add(out),
      tick(u) { if (u > shots[0]) { shots.shift(); const e = Math.random() < .35 && d.rivals()[0]; e ? d.fire(e.p.clone(), e) : d.fire(d.foe.chest.add(some(1.4, 2))); } } };
  },
  /** Cross in front of its mech, and fire once. */
  prowl(d) {
    const way = coin(), z = rand(3.4, 5.4); let shot = rand(.3, .7);
    return { time: rand(1.8, 2.6), speed: d.swift * .6, goal: u => d.mech.ground.add(V(way * lerp(-5, 5, u), 0, z)), tick(u) { if (u > shot) { shot = 9; d.fire(d.foe.chest.add(some(1.4, 2))); } } };
  },
  /** The fight is won. */
  parade(d) {
    const a = rand(0, 6.28); let next = .2;
    return { time: 9, speed: d.low ? d.swift * .5 : 10, goal: (u, t) => d.low ? d.home() : d.mech.chest.setY(0).add(V(Math.cos(a + t * 1.3) * 5.4, 9 + Math.sin(t * 1.8), Math.sin(a + t * 1.3) * 4.4)),
      tick(u, t) { if (!d.low) d.trail(.06, .5); else if (t > next) { next = t + rand(1.1, 1.7); d.k = 0; d.fired = true; if (d.p.y < .05) d.vel.y = 5; } } };
  },
};

/** The next plan. Never the same one twice in a row, unless there is no other. */
export function plan(d) {
  if (d.arena.ko) return { t: 0, name: 'parade', ...PLANS.parade(d) };
  const book = Object.entries(BOOK[d.role][+d.low]).filter(([k]) => d.D.gait !== 'stand' || SLOW.includes(k));
  if (d.D.gait === 'stand' && !book.length) book.push(['suppress', 1]);
  for (let go = 0; go < 6; go++) {
    let n = Math.random() * book.reduce((s, [k, w]) => s + (k === d.last ? w * .1 : w), 0);
    const [name] = book.find(([k, w]) => (n -= k === d.last ? w * .1 : w) <= 0) || book[0], p = PLANS[name](d);
    if (p) { d.last = name; return { t: 0, name, ...p }; }
  }
  return { t: 0, name: 'orbit', ...PLANS[d.low ? 'suppress' : 'orbit'](d) };
}
