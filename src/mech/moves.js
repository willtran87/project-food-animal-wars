// What the drones' weapons and tools look like. HITS and AIDS show what an item really does, at the moment it does it.
// ARMS is the light fire in between: it rattles on armour or goes wide, and never does damage.
import * as THREE from 'three';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), NEAR = V(0, 0, 1), C = (...c) => new THREE.Color(...c);
const rand = (a, b) => a + (b - a) * Math.random(), some = (k, y = k, z = k) => V(rand(-k, k), rand(-y, y), rand(-z, z));
export const HUE = { cyan: C(.7, 2.6, 3), gold: C(3.2, 2.2, .7), green: C(1.1, 3.2, .5), sick: C(1.5, 2.8, .2), fire: C(3.6, 1.5, .3), pink: C(3, 1.4, 1.8), violet: C(1.9, .7, 3.4), ice: C(1.4, 2.3, 3.4), blood: C(3.2, .3, .35), steel: C(2, 2.2, 2.5), white: C(2.5, 2.6, 2.6), volt: C(3.4, 3, .9) };
const PALE = C(2.2, 3, 3.2), GREEN = HUE.green, HOT = C(3.4, 1.7, .5), SMOKE = 0x6a625a;

/** How its damage reaches the opponent. Each returns the seconds until it lands. to: the place that is hit. */
export const HITS = {
  bite: (d, to) => d.dash(to),
  dive: (d, to) => d.dash(to),
  shoot(d, to) {
    for (let i = 0; i < 7; i++) d.later(i * .035, () => { const a = d.barrel(i); d.fx.tracer(a, to.clone().add(some(.5)), i % 2 ? d.hue : HOT, .13, 1.7, .11); d.recoil = 1; if (i % 3 === 0) d.flare(a, 1.1); d.shell(a); });
    return .16;
  },
  spines(d, to) {
    for (let i = 0; i < 14; i++) { const a = d.eye().add(some(.8, .4)).add(V(0, .5, 0)); d.missile(a, to.clone().add(some(1.2, 1.6)), .22 + i * .008, { high: rand(1, 3.4), size: .035, late: i * .01, dim: .45 }); }
    d.flare(d.eye(), 1.4); d.recoil = 1.4; return .26;
  },
  spit(d, to) { const a = d.muzzle(); for (let i = 0; i < 3; i++) d.fx.lob(a, to.clone().add(some(.6)), .28, [d.hue], { size: .56 - i * .12, high: 1.6 + i * .5, late: i * .03 }); d.later(.28, () => d.splat(to, 1.2)); d.flare(a, 1); d.recoil = 1; return .28; },
  lob(d, to) { for (let i = 0; i < 8; i++) d.fx.lob(d.muzzle(), to.clone().add(some(1.3)), .28, [C(1, .86, .5)], { size: rand(.24, .42), high: rand(1.6, 3.4), late: i * .018 }); d.later(.28, () => d.splat(to, .9)); d.flare(d.muzzle(), 1.1); d.recoil = 1; return .28; },
  slam(d, to) { // walks right into the opponent and swings with its whole weight
    const time = d.dash(to, false);
    d.later(time, () => { d.kick = 1; d.splat(to, 1.7); d.fx.ring(to, d.front().add(NEAR).normalize(), HOT, 2.8, .3); d.fx.bits(to, d.front().negate().setY(.6), 8, [C(.5, .5, .52)], { speed: 11, spread: .8, size: .14, life: .7 }); });
    return time;
  },
  shock(d, to) { // a current that keeps jumping across, and out over the hull
    const at = to.clone().sub(d.foe.chest);
    d.flare(d.muzzle(), 1.8); d.recoil = .8; d.fx.ring(d.muzzle(), d.front(), d.hue, 1.3, .2);
    d.hold(.45, () => {
      const p = d.foe.chest.add(at);
      if (Math.random() < .6) d.fx.bolt(d.muzzle(), p, d.hue, .05, .09, .9); if (Math.random() < .5) d.fx.bolt(d.barrel(0), d.muzzle(), PALE, .04, .08, .5);
      if (Math.random() < .5) d.fx.bolt(p, d.foe.chest.add(some(2, 3, 1)), PALE, .04, .1, .8); if (Math.random() < .4) d.fx.sparks(p, d.front().negate().setY(.5), 3, d.hue, { speed: 9, life: .3 });
    });
    return .1;
  },
  drain(d, to) { // out of the opponent, through the drone, into its mech, for as long as it holds on
    const at = to.clone().sub(d.foe.chest);
    d.hold(.6, () => { const p = d.foe.chest.add(at); d.beam(d.muzzle(), p, d.hue, .1); d.beam(d.eye(), d.mech.chest, d.hue, .05); if (Math.random() < .5) d.fx.tracer(p, d.muzzle(), d.hue, .17, .45, .2); if (Math.random() < .3) d.fx.sparks(p, d.front().negate(), 2, d.hue, { speed: 6, life: .25 }); });
    return .08;
  },
  flame(d, to) { // a jet that spreads on its way and sweeps over the hull
    const at = to.clone().sub(d.foe.chest), cold = d.D.hue !== 'fire', c = d.hue.clone().multiplyScalar(cold ? .5 : .75), wide = rand(-1, 1);
    d.fx.sparks(d.muzzle(), to.clone().sub(d.muzzle()).normalize(), 14, d.hue, { speed: 34, spread: .22, life: .3, g: 4 });
    d.flare(d.muzzle(), 1.6); d.recoil = 1;
    d.hold(.5, u => {
      const a = d.muzzle(), way = d.foe.chest.add(at).add(V(0, Math.sin(u * 6) * .9, wide * (u - .4) * 3)).sub(a), life = rand(.16, .24);
      for (let i = 0; i < 2; i++) d.arena.hangar.puff(a.clone().addScaledVector(way, rand(0, .35)).add(some(.12)), { color: c, size: rand(.35, .6), grow: 2.6, life, alpha: .85, v: way.clone().multiplyScalar(.9 / life * rand(.75, 1.05)).add(some(1.6)), add: true });
      if (Math.random() < .4) d.fx.sparks(d.foe.chest.add(at), d.front().negate().setY(.7), 2, d.hue, { speed: 9, life: .35 });
    });
    return .16;
  },
};

/** The moment a swift attack arrives: bite: whether it holds on. */
export function land(d, p, bite) {
  const back = d.front().negate();
  d.fx.sparks(p, back.clone().setY(.5), 18, HOT, { speed: 14, life: .4 }); d.fx.ring(p, back.clone().add(NEAR).normalize(), d.hue, bite ? 1.5 : 2.2, .22); d.flare(p, 1.5);
  if (!bite) d.fx.splash(p, back, 10, d.hue, { speed: 10, life: .3 });
}

const near = (d, x = 2.6, y = 1.2, z = 3.4) => d.perch(d.mech.chest.addScaledVector(d.front(), x).add(V(0, y, z)));
/** What it does when its item works without a blow. goal: where it goes for that. fire: the moment itself. hold: for as long as it lasts, from then on. */
export const AIDS = {
  tend: { time: 1.3, goal: d => near(d, .4, 1.4, 3.8), fire(d) { // brings fresh plating to the hull
    const p = d.mech.chest;
    d.fx.plates(p.addScaledVector(NEAR, 1.7), d.front().add(NEAR).normalize(), d.hue, .8, .75); d.fx.ring(p, NEAR, d.hue, 2.6, .45); d.fx.splash(p, NEAR, 18, PALE, { speed: 7, life: .5 });
  }, hold(d, u) { weld(d, d.mech.chest.add(V(Math.sin(u * 9) * 1.2, Math.cos(u * 7), 1.4)), d.hue, 2); } },
  mark: { time: 1.1, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -7).add(V(0, 2.4, 3))), fire(d) { // marks the opponent for the mech's weapons
    const p = d.foe.chest;
    for (let i = 0; i < 3; i++) d.fx.ring(p, d.arena.camera.position.clone().sub(p).normalize(), i % 2 ? PALE : d.hue, 3.4 - i * .9, .5, i * .07, true);
  }, hold(d) { d.beam(d.muzzle(), d.foe.chest, d.hue, .045); if (Math.random() < .3) d.fx.sparks(d.foe.chest, d.front().negate(), 1, d.hue, { speed: 5, life: .2 }); } },
  bless: { time: 1.3, goal(d) { const a = d.k * 9 + (d.side ? 0 : Math.PI); return d.mech.chest.add(V(Math.cos(a) * 4.6, 4.6 - d.k * 3.6, Math.sin(a) * 4.2)); }, fire(d) { // circles down round the mech and leaves whatever it caught
    const p = d.mech.chest;
    for (let i = 0; i < 4; i++) d.fx.ring(p.clone().add(V(0, 3.4 - i * 1.7, 0)), UP, i % 2 ? PALE : d.hue, 3 - i * .25, .5, i * .08);
    d.fx.motes(p, 14, d.hue, 2.8);
  }, hold(d) { d.trail(.1, .5); } },
  mend: { time: 1.2, goal: d => near(d), fire(d) { // sprays what heals into the hull
    const p = d.mech.chest;
    for (let i = 0; i < 3; i++) d.fx.ring(p.clone().add(V(0, 1.6 - i * 1.6, 0)), UP, i % 2 ? d.hue : GREEN, 2.7, .45, i * .08);
    d.fx.motes(p, 10, GREEN, 2.3);
  }, hold(d) { const a = d.eye(), p = d.mech.chest.add(some(1.3, 1.2, .5)); d.beam(a, d.mech.chest, GREEN, .07); if (Math.random() < .6) d.fx.tracer(a, p, Math.random() < .5 ? GREEN : d.hue, .13, .45, .16); if (Math.random() < .25) d.fx.motes(p, 1, GREEN, .6); } },
  charge: { time: 1.2, goal: d => near(d), fire(d) { // current for the hull: the wounds close where it runs in
    const p = d.mech.chest;
    for (let i = 0; i < 3; i++) d.fx.ring(p.clone().add(V(0, 1.6 - i * 1.6, 0)), UP, i % 2 ? GREEN : d.hue, 2.7, .45, i * .08);
    d.fx.motes(p, 8, GREEN, 2.3);
  }, hold(d, u) { const p = d.mech.chest.add(some(1.5, 2, .6)); if (Math.random() < .5) d.fx.bolt(d.barrel(Math.floor(u * 9)), p, d.hue, .05, .12, .8); if (Math.random() < .3) d.fx.bolt(d.barrel(0), d.barrel(1), PALE, .035, .1, .6); if (Math.random() < .35) d.fx.motes(p, 1, GREEN, .5); } },
  siphon: { time: 1.2, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -4.6).add(V(0, 2.2, 3))), fire(d) { // sucks the juice out of the opponent and sends it home
    d.fx.ring(d.foe.chest, d.front(), d.hue, 2.4, .5, 0, true); d.fx.motes(d.mech.chest, 8, HUE.blood, 2);
  }, hold(d) { const p = d.foe.chest.add(some(.4)); d.beam(d.eye(), p, HUE.blood, .07); if (Math.random() < .6) d.fx.tracer(p, d.eye(), HUE.blood, .13, .4, .18); if (Math.random() < .5) d.fx.tracer(d.p.clone(), d.mech.chest.add(some(1.2)), d.hue, .1, .5, .22); if (Math.random() < .25) d.fx.sparks(p, d.front().negate(), 2, d.hue, { speed: 5, life: .2 }); } },
  magnet: { time: 1.2, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -5.6).add(V(0, 0, 3.8))), fire(d) { // pulls loose metal off the opponent
    const a = d.barrel(0), p = d.foe.chest;
    for (let i = 0; i < 9; i++) d.fx.lob(p.clone().add(some(1.6, 2, 1)), a, rand(.3, .5), [C(.5, .48, .45)], { size: rand(.14, .3), high: rand(.2, 1.4), late: i * .03 });
    d.fx.ring(p, d.front(), d.hue, 2.8, .5, 0, true); d.fx.ring(a, d.front(), PALE, 1.6, .35, .3, true); d.later(.5, () => { d.flare(a, 1.6); d.fx.sparks(a, UP, 14, d.hue, { speed: 7, spread: 1.3, life: .4 }); });
  }, hold(d) { if (Math.random() < .35) d.fx.bolt(d.barrel(0), d.foe.chest.add(some(1.2)), d.hue, .04, .1, .9); } },
  plate: { time: 1.2, goal: d => near(d, 5, .4, 1.8), fire(d) { // a wall of light in front of the mech
    const f = d.front(), q = d.mech.chest.addScaledVector(f, 3.4);
    d.fx.plates(q, f.clone().addScaledVector(NEAR, .7).normalize(), PALE, 1.25, .8, 2); d.fx.ring(q, f, d.hue, 3, .4); d.fx.splash(q, f, 16, d.hue, { speed: 8, life: .45 });
  }, hold(d) { d.beam(d.eye(), d.mech.chest.addScaledVector(d.front(), 3.4), PALE, .05); } },
  cheer: { time: 1.1, goal: d => d.low ? null : d.mech.chest.add(V(-d.s * 1.6, 5, 2)), fire(d) { // a wave of its own colour that reaches the mech
    const p = d.mech.chest;
    d.fx.ring(d.p.clone().add(V(0, .3, 0)), UP, d.hue, 2.2, .35); for (let i = 0; i < 3; i++) d.fx.ring(p.clone().add(V(0, i * 1.5 - 1.6, 0)), UP, d.hue, 2.9, .45, .1 + i * .07); d.fx.motes(p, 10, d.hue, 2.4);
  }, hold(d) { d.beam(d.eye(), d.mech.chest, d.hue, .08); if (Math.random() < .5) d.fx.tracer(d.eye(), d.mech.chest.add(some(1.4)), d.hue, .15, .5, .18); } },
  howl: { time: 1.1, fire(d) { const a = d.muzzle(); for (let i = 0; i < 4; i++) { d.fx.ring(a.clone().addScaledVector(UP, i * .5), UP, d.hue, 1 + i * .9, .45, i * .08); d.fx.ring(d.mech.chest.add(V(0, i * 1.4 - 2, 0)), UP, d.hue, 2.8, .4, .2 + i * .06); } d.fx.motes(d.mech.chest, 8, d.hue, 2.4); } },
  steam: { time: 1.2, goal: d => near(d), fire(d) {
    for (let i = 0; i < 8; i++) d.arena.hangar.steam(d.eye(), V(rand(-1, 1), 1.4 + i * .3, rand(-1, 1)));
    d.fx.ring(d.mech.chest, UP, GREEN, 2.7, .45); d.fx.motes(d.mech.chest, 12, GREEN, 2.2); d.cloud(0x8f8a84);
  }, hold(d) { if (Math.random() < .4) d.arena.hangar.puff(d.eye(), { color: 0xd8d2c8, size: .35, grow: 4, life: .6, alpha: .22, v: d.mech.chest.sub(d.eye()).multiplyScalar(1.6) }); } },
  curse: { time: 1.1, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -6).add(V(0, 2, 3.4))), fire(d) { const p = d.foe.chest; for (let i = 0; i < 3; i++) d.fx.ring(p.clone().add(V(0, 1.6 - i * 1.5, 0)), UP, d.hue, 2.6, .55, i * .1, true); d.fx.motes(p, 12, d.hue, 2.2); }, hold(d) { if (Math.random() < .4) d.fx.bolt(d.muzzle(), d.foe.chest.add(some(.8)), d.hue, .06, .12, .7); } },
  jam: { time: 1.1, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -5.4).add(V(0, 1, 3.6))), fire(d) { const p = d.foe.chest; d.fx.splash(p, d.front().negate(), 22, d.hue, { speed: 9, life: .4 }); d.fx.ring(p, NEAR, d.hue, 2.6, .35, 0, true); }, hold(d) { if (Math.random() < .5) d.fx.bolt(d.muzzle(), d.foe.chest.add(some(1.6, 2, .6)), d.hue, .05, .1, 1.1); } },
  spores: { time: 1.1, fire(d) { for (let i = 0; i < 3; i++) d.lobbed(.34 + i * .07, some(1.6, 1, 1), () => d.cloud(0x6d8a3a, 3)); d.fx.motes(d.eye(), 8, d.hue, .9); d.recoil = 1.2; } },
  frost: { time: 1.2, goal: d => d.perch(d.foe.chest.addScaledVector(d.front(), -6.4).add(V(0, 2.4, 2.6))), fire(d) { d.cloud(0xb8d4e6, 5); d.fx.ring(d.foe.chest, UP, d.hue, 2.8, .5); }, hold(d) { const a = d.eye(), way = d.foe.chest.add(some(1.2)).sub(a); d.arena.hangar.puff(a, { color: 0xb8d4e6, size: .3, grow: 4, life: .36, alpha: .3, v: way.multiplyScalar(3.4) }); if (Math.random() < .7) d.fx.tracer(a, d.foe.chest.add(some(1.6)), d.hue, .07, .3, .28); } },
};
/** A repair arc: a short bright beam, sparks where it touches. */
export function weld(d, p, hue, n = 1) {
  d.beam(d.eye(), p, hue, .032);
  if (Math.random() < .55) d.fx.sparks(p, NEAR.clone().add(V(0, .5, 0)), n, HOT, { speed: 6, life: .4, spread: 1.1 });
  if (Math.random() < .12) d.flare(p, .5);
}

/** Light fire. at: a point on the opponent, or on one of its drones. Each says how long the shot is under way. */
export const ARMS = {
  gun(d, at) { const time = d.p.distanceTo(at) / 90; for (let i = 0; i < 5; i++) d.later(i * .06, () => { const a = d.barrel(i); d.fx.tracer(a, at.clone().add(some(.7)), HOT, .06, 1, time); d.recoil = .7; if (i % 2 === 0) d.flare(a, .55); d.shell(a); }); return time + .1; },
  laser(d, at) { const time = d.p.distanceTo(at) / 110; for (let i = 0; i < 3; i++) d.later(i * .1, () => { const a = d.barrel(i); d.fx.tracer(a, at.clone().add(some(.4)), d.hue, .075, 2.2, time); d.recoil = .4; d.flare(a, .5); }); return time + .1; },
  pods(d, at) { for (let i = 0; i < 4; i++) d.missile(d.barrel(i), at.clone().add(some(.9)), .5 + i * .04, { high: rand(1.4, 3.4), wide: rand(-3, 3), size: .075, late: i * .07 }); d.flare(d.barrel(0), .8); d.recoil = .8; return .55; },
  mortar(d, at) { const p = at.clone(); if (p.y < 5) p.y = Math.min(p.y, 1.2); d.fx.lob(d.barrel(0), p, .55, [d.hue.clone().multiplyScalar(.35)], { size: .36, high: 3.4 }); d.flare(d.barrel(0), .9); d.arena.hangar.puff(d.barrel(0), { color: SMOKE, size: .4, grow: 3, life: .6, alpha: .22, v: V(0, 1.4, 0) }); d.recoil = 1.3; d.later(.55, () => d.splat(p, .7)); return .55; },
  arc(d, at) { for (let i = 0; i < 3; i++) d.later(i * .07, () => d.fx.bolt(d.barrel(i), at.clone().add(some(.6)), d.hue, .045, .12, .8)); d.recoil = .4; return .1; },
};
