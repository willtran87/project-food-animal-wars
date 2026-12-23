// What it looks like when each gun fires, and what each weapon leaves behind where it lands.
// Every shot gets the arena, the mech, its gun, the slot, where it starts and ends, and the direction between them.
import * as THREE from 'three';

const V = (...a) => new THREE.Vector3(...a);
const RGB = (r, g, b) => new THREE.Color(r, g, b);
export const HOT = RGB(7, 3, .7), WHITE = RGB(7, 6, 4.4), SICK = RGB(1.2, 2.2, .3), ARC = RGB(3, 4.5, 7), JUICE = RGB(7, .5, 1.5), CORN = [RGB(.9, .74, .38), RGB(.95, .85, .6)];
const SLAG = [RGB(5, 1.5, .2), RGB(7, 3, .7), RGB(.12, .09, .08)], SKINS = [RGB(.6, .03, .02), RGB(.75, .1, .03), RGB(.9, .78, .5)];
const DRIP = [RGB(.5, .02, .1), RGB(.25, .005, .06)], FROST = RGB(.5, 4.6, 5.6), SHARDS = [RGB(.6, .85, .92), RGB(.35, .7, .8)], PEA = RGB(1.5, 4.2, .4), PEAS = [RGB(.2, .42, .06), RGB(.32, .55, .1)];
const BONE = [RGB(.72, .62, .44), RGB(.5, .4, .26)], CRUST = [RGB(.42, .2, .06), RGB(.62, .38, .14)], CAPS = [RGB(.3, .09, .04), RGB(.6, .5, .36)], SPIT = RGB(5.5, .8, 3.4);
const VIOLET = RGB(3, 1.1, 6), GOLD = RGB(6, 3.2, .6), BEAM = RGB(4.6, 5.6, 7), THORNS = [RGB(.5, .4, .26), RGB(.16, .05, .24)], LEAVES = [RGB(.14, .36, .06), RGB(.24, .5, .1)], INK = [RGB(.05, .06, .24), RGB(.12, .22, .04)], SHELL = [RGB(.5, .08, .04), RGB(.72, .62, .44)];
const FOIL = [RGB(.8, .82, .86), RGB(.5, .52, .56)];
const some = n => (Math.random() - .5) * n;

/** A trail of smoke along the arc that a lobbed shot takes. */
function trail(a, from, to, high, color, n = 9) {
  for (let i = 1; i < n; i++) { const k = i / n; a.hangar.puff(from.clone().lerp(to, k).add(V(0, high * 4 * k * (1 - k), 0)), { color, size: .4, grow: 2.6, life: .35 + k * .5, alpha: .2 }); }
}
function cold(a, m, slot, from, to, dir, k) {
  m.fire(slot, .22 * k);
  a.fx.tracer(from, to, FROST, .26 * k, 3, .1); a.fx.tracer(from, to, WHITE, .07 * k, 2.4, .1);
  a.hangar.puff(from, { color: RGB(.5, 3.6, 4.4), size: 1.1 * k, grow: 1.6, life: .1, alpha: 1, add: true });
  for (let i = 0; i < 5; i++) a.hangar.puff(from.clone().addScaledVector(dir, i * .5), { color: 0xc8e6ea, size: .5 * k, grow: 4, life: .5 + i * .12, alpha: .22, v: dir.clone().multiplyScalar(5 + i * 2).add(V(0, .4, 0)) });
  a.fx.bits(from, dir.clone().add(V(0, .3, 0)), Math.round(3 * k * k), SHARDS, { speed: 9, size: .16 * k, life: .6, spread: .6 });
  a.light(from, 70 * k);
}
/** A can thrown by hand. color: what leaks out of it on the way. */
const can = color => (a, m, g, slot, from, to, dir) => {
  m.fire(slot, .14);
  a.toss(g, from, to, g.W.flight, 1.7);
  trail(a, from, to, 1.7, color, 8);
  a.fx.sparks(from, dir, 4, WHITE, { speed: 7, spread: .5, life: .18 });
};
/** Something that is thrown and comes back. color: the streak it draws. */
const homing = color => (a, m, g, slot, from, to, dir) => {
  m.fire(slot, .14);
  a.toss(g, from, to, g.W.flight, .5);
  a.fx.tracer(from, to, color, .1, 2.2, g.W.flight);
  a.fx.sparks(from, dir, 5, color, { speed: 9, spread: .5, life: .2 });
  a.fx.ring(from, dir, color, .9, .16);
};
/** The shot of a juice rifle: a thin bright bolt in the colour of what it is fed with. */
const bolt = (color, flash, bits) => (a, m, g, slot, from, to, dir) => {
  m.fire(slot, .16);
  a.fx.tracer(from, to, color, .17, 2.6, .1); a.fx.tracer(from, to, WHITE, .06, 2.2, .1);
  a.fx.sparks(from, dir, 7, color, { speed: 12, spread: .5, life: .2 });
  a.hangar.puff(from, { color: flash, size: .9, grow: 1.4, life: .1, alpha: 1, add: true });
  a.fx.bits(from, dir.clone().add(V(0, .5, 0)), 2, bits, { speed: 7, size: .16, life: .7, spread: .8 });
  a.light(from, 60);
};

/** An arrow with a bright trail; the string throws dust off the bow. */
const arrow = (color, flash, bits, n = 1) => (a, m, g, slot, from, to, dir) => {
  m.fire(slot, .75);
  for (let i = 0; i < n; i++) {
    const end = i ? to.clone().add(V(0, some(1.8), some(1.8))) : to;
    a.fx.tracer(from, end, color, .13, 3.6, .1, i * .03); a.fx.tracer(from, end, WHITE, .05, 1.8, .1, i * .03);
  }
  a.fx.ring(from, dir, color, .8, .16);
  a.fx.sparks(from, dir, 6, color, { speed: 13, spread: .35, life: .2 });
  a.fx.bits(from, dir.clone().add(V(0, .4, 0)), 3, bits, { speed: 6, size: .16, life: .8, spread: .9 });
  a.hangar.puff(from, { color: flash, size: .7, grow: 1.6, life: .1, alpha: 1, add: true });
  a.light(from, 45);
};

export const SHOTS = {
  gatling(a, m, g, slot, from, to) {
    m.fire(slot, .1);
    for (let i = 0; i < 3; i++) a.fx.tracer(from, to.clone().add(V(0, some(1.4), some(1.6))), WHITE, .1, 1.5, .1, i * .045);
    a.hangar.puff(from, { color: RGB(5, 2.8, .9), size: 1.1, grow: 1, life: .09, alpha: 1, add: true });
    a.light(from, 90);
    a.fx.bits(g.model.localToWorld(V(0, 2.3, -.4)), V(0, 1, 0), 2, CORN, { speed: 6, size: .42, life: 1.4, spread: .7 });
  },
  blaster: bolt(JUICE, RGB(5, .5, 1.4), DRIP), // a quick bolt of juice that splashes
  spiker: bolt(VIOLET, RGB(2.4, .9, 4.6), THORNS), fourleaf: bolt(GOLD, RGB(4.6, 2.4, .5), LEAVES), nightshade: bolt(SICK, RGB(1.4, 2.8, .3), INK),
  longbow: arrow(JUICE, RGB(5, .5, 1.4), THORNS), urchinbow: arrow(VIOLET, RGB(2.4, .9, 4.6), THORNS, 3), fourleafbow: arrow(GOLD, RGB(4.6, 2.4, .5), LEAVES), nightshadebow: arrow(SICK, RGB(1.4, 2.8, .3), INK),
  cryo(a, m, g, slot, from, to, dir) { cold(a, m, slot, from, to, dir, 1); }, // a bolt of cold with fog and splinters of ice around it
  cryocannon(a, m, g, slot, from, to, dir) {
    cold(a, m, slot, from, to, dir, 1.6);
    a.fx.ring(from, dir, FROST, 1.5, .22);
    a.shake = Math.max(a.shake, .35);
  },
  peashooter(a, m, g, slot, from, to, dir) {
    m.fire(slot, .12);
    a.fx.lob(from, to, .1, PEAS, { size: .34, g: 0 }); a.fx.tracer(from, to, PEA, .1, 1.6, .1);
    a.fx.sparks(from, dir, 5, PEA, { speed: 11, spread: .4, life: .16 });
    a.hangar.puff(from, { color: RGB(1.6, 3.2, .4), size: .7, grow: 1.5, life: .09, alpha: 1, add: true });
    a.hangar.puff(from, { color: 0xb9c4a2, size: .5, grow: 4, life: .6, alpha: .2, v: dir.clone().multiplyScalar(4) });
    a.light(from, 40);
  },
  shockrail(a, m, g, slot, from, to, dir) { // the whole line lights up at once
    m.fire(slot, .3);
    a.fx.tracer(from, to, ARC, .16, 5, .07);
    for (let i = 0; i < 2; i++) a.fx.bolt(from, to, ARC, .09 - i * .03, .16 + i * .08, .22 + i * .2);
    a.fx.sparks(from, dir, 12, ARC, { speed: 15, spread: .7, life: .2 });
    a.fx.ring(from, dir, ARC, .9, .16);
    a.hangar.puff(from, { color: RGB(1.2, 2.2, 5), size: 1.2, grow: 1.5, life: .1, alpha: 1, add: true });
    a.light(from, 90);
  },
  mortar(a, m, g, slot, from, to) { // up in a high arc, and down on the opponent's head
    m.fire(slot, .8);
    a.hangar.shot(from, V(0, .5, .87).transformDirection(g.holder.matrixWorld), false); a.hangar.flash.intensity *= .5;
    a.fx.lob(from, to, g.W.flight, BONE, { size: 1.1, high: 4.5 });
    trail(a, from, to, 4.5, 0xa89c88);
    a.fx.bits(from, V(0, 1, 0), 5, BONE, { speed: 7, size: .2, life: 1, spread: .8 });
    a.shake = Math.max(a.shake, .45);
  },
  moltenmortar(a, m, g, slot, from, to) { // a gout of iron that has not set, with what comes loose from it
    m.fire(slot, .8);
    a.hangar.shot(from, V(0, .5, .87).transformDirection(g.holder.matrixWorld), false); a.hangar.flash.intensity *= .6;
    a.fx.lob(from, to, g.W.flight, SLAG, { size: 1.15, high: 4.5 });
    for (let i = 0; i < 3; i++) a.fx.lob(from, to.clone().add(V(0, some(1.6), some(1.8))), g.W.flight, SLAG, { size: .4, high: 3.8 + i * .7, late: i * .03 });
    trail(a, from, to, 4.5, 0x5a3c30);
    a.fx.sparks(from, V(0, 1, 0), 16, HOT, { speed: 13, spread: .8, life: .5 });
    a.light(from, 90);
    a.shake = Math.max(a.shake, .45);
  },
  sporelob(a, m, g, slot, from, to, dir) {
    m.fire(slot, .25);
    for (let i = 0; i < 2; i++) a.fx.lob(from, to.clone().add(V(0, some(1.2), some(1.4))), g.W.flight, CAPS, { size: .62, high: 2.2 + i, late: i * .04 });
    trail(a, from, to, 2.6, 0x9ab45a, 8);
    a.fx.motes(from, 5, SICK, .6);
    a.hangar.puff(from, { color: RGB(1.6, 2.8, .3), size: 1, grow: 1.7, life: .12, alpha: 1, add: true });
    a.light(from, 45); a.fx.sparks(from, dir, 5, SICK, { speed: 8, spread: .6, life: .25 });
  },
  toaster(a, m, g, slot, from, to, dir) { // two hot slices, one after the other
    m.fire(slot, .35);
    for (let i = 0; i < 2; i++) { a.fx.lob(from, to.clone().add(V(0, some(1), some(1.2))), g.W.flight, CRUST, { size: .85, high: .8, late: i * .05 }); a.fx.tracer(from, to, HOT, .08, 1.4, g.W.flight, i * .05); }
    a.fx.sparks(from, dir, 16, HOT, { speed: 12, spread: .6, life: .3 });
    a.fx.bits(from, dir, 5, CRUST, { speed: 9, size: .14, life: .8, spread: .7 });
    a.hangar.puff(from, { color: RGB(5, 2.2, .5), size: 1.5, grow: 1.4, life: .11, alpha: 1, add: true });
    a.light(from, 80);
  },
  leftovers(a, m, g, slot, from, to, dir) { // whatever was in the box, one piece after the other
    m.fire(slot, .5);
    [BONE, CRUST, PEAS, FOIL].forEach((what, i) => a.fx.lob(from, i ? to.clone().add(V(0, some(1.8), some(2))) : to, g.W.flight, what, { size: [.8, .6, .4, .55][i], high: 1.2 + i * .5, late: i * .03 }));
    a.fx.tracer(from, to, ARC, .12, 2.6, .12);
    a.fx.ring(from, dir, ARC, 1.3, .16);
    a.fx.sparks(from, dir, 14, ARC, { speed: 14, spread: .6, life: .25 });
    a.fx.bits(from, dir.clone().add(V(0, .4, 0)), 5, PEAS, { speed: 8, size: .15, life: .9, spread: .8 });
    a.light(from, 90); a.shake = Math.max(a.shake, .4);
  },
  returnrib: homing(WHITE), returnshiv: homing(BEAM),
  thorncannon(a, m, g, slot, from, to, dir) { // a ball of sloes with a cloud of thorns around it
    m.fire(slot, .85);
    a.hangar.shot(from, dir, false); a.hangar.flash.intensity *= .5;
    a.fx.tracer(from, to, JUICE, .36, 3.4, .1); a.fx.tracer(from, to, WHITE, .12, 2.6, .1);
    for (let i = 0; i < 4; i++) a.fx.tracer(from, to.clone().add(V(0, some(3), some(3))), VIOLET, .06, 1.6, .1, i * .02);
    a.fx.ring(from, dir, JUICE, 1.8, .2);
    a.fx.sparks(from, dir, 18, JUICE, { speed: 17, spread: .45, life: .3 });
    a.fx.bits(from, dir.clone().add(V(0, .3, 0)), 7, THORNS, { speed: 10, size: .2, life: .9, spread: .8 });
    a.fx.bits(from, dir.clone().add(V(0, .5, 0)), 4, LEAVES, { speed: 6, size: .2, life: 1.1, spread: 1 });
    a.light(from, 90); a.shake = Math.max(a.shake, .5);
  },
  can: can(0xb8b0a4), peabomb: can(0xc8e6ea), expired: can(0x8fa84e), flashfry: can(0xc48a5a),
  shriek(a, m, g, slot, from, to) { // rings of sound that widen on their way
    m.fire(slot, .3);
    const n = 7, dir = to.clone().sub(from).normalize();
    for (let i = 0; i < n; i++) a.fx.ring(from.clone().lerp(to, i / n), dir, SPIT, 1 + i * .42, .24, i * .014);
    a.hangar.puff(from, { color: RGB(4, .5, 2.4), size: 1.6, grow: 1.5, life: .12, alpha: 1, add: true });
    a.light(from, 70); a.shake = Math.max(a.shake, .3);
  },
  siege(a, m, g, slot, from, to, dir) {
    m.fire(slot, 1);
    a.hangar.shot(from, dir, false); a.hangar.flash.intensity *= .5;
    a.fx.tracer(from, to, HOT, .55, 5, .1); a.fx.tracer(from, to, WHITE, .2, 4, .1);
    a.fx.ring(from, dir, HOT, 2.6, .2);
    a.fx.sparks(from, dir, 30, HOT, { speed: 22, spread: .45, life: .35 });
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) a.hangar.puff(from.clone().addScaledVector(dir, -.6), { color: 0x8d8478, size: .8, grow: 4, life: .9 + i * .2, alpha: .22, v: V(-dir.z * s, .3, dir.x * s).multiplyScalar(6 + i * 3) });
    if (!a.calm) { a.skid(m, dir.clone().setY(.4), .9); m.go(m.drift.x - dir.x * 1.2, m.drift.z - dir.z * 1.2, 5); }
    a.shake = Math.max(a.shake, .8);
  },
};
/** The pulse cannon, and anything that has no look of its own. */
export function shell(a, m, g, slot, from, to, dir) {
  m.fire(slot, .7);
  a.hangar.shot(from, dir, false); a.hangar.flash.intensity *= .6;
  a.fx.tracer(from, to, HOT, .34, 3.6, .1);
  a.fx.sparks(from, dir, 14, HOT, { speed: 16, spread: .35, life: .25 });
  a.shake = Math.max(a.shake, .4);
}

const splash = (color, bits) => (a, p, out, k) => { a.fx.sparks(p, out, 6 + 10 * k, color, { speed: 11, life: .4 }); if (bits) a.fx.bits(p, out, Math.round(3 + 5 * k), bits, { speed: 7, size: .24, life: 1 }); };
const shock = (a, p, out, k) => { for (let i = 0; i < 3; i++) a.fx.bolt(p, p.clone().add(V(some(4), some(4.5), some(3))), ARC, .06, .18 + i * .05, .4); a.fx.sparks(p, out, 10 * k, ARC, { speed: 10, life: .25, spread: 1.2 }); };
const embers = (a, p, out, k) => { a.fx.motes(p, 5 + Math.round(6 * k), HOT, 1.4); a.fx.sparks(p, out, 8, HOT, { speed: 9, life: .5 }); };
const soup = [RGB(.5, .26, .05), RGB(.7, .45, .12)], suds = [RGB(.75, .85, .9), RGB(.4, .6, .7)], cake = [RGB(.8, .6, .35), RGB(.75, .25, .35), RGB(.85, .8, .7)], pulp = [RGB(.75, .28, .03), RGB(.5, .16, .02)], coins = [RGB(.85, .5, .12), RGB(.75, .75, .78)], tin = [RGB(.5, .5, .52), RGB(.6, .1, .05)], gems = [RGB(.9, .87, .82), RGB(.7, .72, .8)], meat = [RGB(.42, .06, .03), RGB(.6, .22, .08)], dough = [RGB(.85, .6, .62), RGB(.85, .83, .76)];
const cloud = (a, p, color, n = 5) => { for (let i = 0; i < n; i++) a.hangar.puff(p.clone().add(V(some(2), some(2), some(2))), { color, size: 1, grow: 3, life: 1, alpha: .26 }); };
const both = (...fns) => (...args) => fns.forEach(f => f(...args));
const wave = color => (a, p, out, k) => a.fx.ring(p, out.clone().normalize(), color, 1.2 + 2.2 * k, .22);
const blast = both(splash(HOT, SLAG), embers, wave(HOT));
/** What a weapon adds to the blow where it lands: juice, frost, sparks from a saw. */
export const LANDS = {
  thunder: shock, shockrail: shock, brand: embers, flambe: embers, skillet: embers, toaster: splash(HOT, CRUST),
  siphon: splash(JUICE), carrion: splash(JUICE, BONE), splicer: splash(JUICE), bramble: splash(JUICE), blaster: splash(JUICE, DRIP),
  spiker: splash(VIOLET, THORNS), fourleaf: splash(GOLD, LEAVES), nightshade: splash(SICK, INK), rotbore: splash(SICK, CAPS), crackers: splash(WHITE, SHELL), carvers: splash(HOT), glaive: splash(HOT), filleter: splash(FROST),
  cryo: splash(FROST, SHARDS), cryocannon: splash(FROST, SHARDS), swordfish: splash(FROST, SHARDS),
  peashooter: splash(PEA, PEAS), mortar: splash(HOT, BONE), crustmaul: splash(HOT, CRUST), saw: splash(HOT), drill: splash(HOT), gatling: splash(WHITE, CORN),
  mop: splash(RGB(.9, 2.2, 3), suds), conch: splash(WHITE, SHELL), lash: splash(JUICE, THORNS), bloodletter: splash(JUICE, DRIP), blackthorn: splash(JUICE, THORNS), freezerfang: both(splash(JUICE), splash(FROST, SHARDS)),
  ladle: splash(GOLD, soup), brothdrinker: splash(GOLD, soup), venomladle: both(splash(SICK, INK), (a, p) => a.fx.motes(p, 8, SICK, 1.6)), lighter: embers, everflame: embers, layersaber: splash(HOT, cake), mutineer: splash(WHITE),
  ghostshiv: both(wave(VIOLET), (a, p) => a.fx.motes(p, 12, VIOLET, 1.6)), arccutter: shock, blackout: both(shock, (a, p) => cloud(a, p, 0x2a2624, 3)), oyster: splash(WHITE, gems), cathedral: both(splash(GOLD, gems), wave(GOLD)),
  breadhammer: both(splash(HOT, CRUST), wave(HOT)), splitter: both(splash(HOT, CRUST), embers), halberd: splash(HOT, CRUST), sausagechain: both(splash(HOT, meat), embers),
  moltenshiv: both(splash(HOT, SLAG), embers), flamesaber: embers, infernosaber: both(embers, wave(HOT)), firelash: both(splash(HOT, SKINS), embers), fireladle: both(splash(HOT, SLAG), embers),
  moltendrill: splash(HOT, SLAG), blazingdrill: blast, moltenmortar: both(blast, (a, p) => cloud(a, p, 0x4a3a34, 3)),
  spikedladle: both(splash(HOT, soup), embers), brambleladle: splash(JUICE, INK), mochiladle: both(splash(FROST, dough), splash(GOLD)), nullknife: both(wave(FROST), splash(WHITE)),
  longbow: splash(JUICE, THORNS), urchinbow: splash(VIOLET, THORNS), fourleafbow: splash(GOLD, LEAVES), nightshadebow: both(splash(SICK, INK), (a, p) => a.fx.motes(p, 6, SICK, 1.4)),
  artichoke: splash(PEA, LEAVES), carvingstation: splash(HOT, BONE), gourd: both(splash(HOT, pulp), wave(HOT)), liondance: both(splash(GOLD, SHELL), splash(HOT)),
  longdrill: both(splash(HOT, tin), wave(HOT)), shears: splash(WHITE, tin), magpieladle: splash(GOLD, coins), returnrib: splash(WHITE, BONE), returnshiv: both(splash(BEAM), wave(BEAM)), thorncannon: both(splash(JUICE, THORNS), splash(JUICE, DRIP), wave(JUICE)),
  hexknife: both(splash(SICK, CAPS), wave(VIOLET)), sickle: both(splash(SICK, BONE), (a, p) => a.fx.motes(p, 8, SICK, 1.5)), warsickle: both(splash(SICK, BONE), wave(SICK), (a, p) => a.fx.motes(p, 12, SICK, 1.6)),
  illladle: both(splash(SICK, INK), splash(JUICE, DRIP), (a, p) => a.fx.motes(p, 8, SICK, 1.6)),
  wrench: both(shock, splash(HOT)), chainsaw: both(shock, splash(HOT, tin)), stormladle: both(shock, splash(GOLD, soup)), leftovers: both(splash(HOT, CRUST), splash(WHITE, BONE), splash(PEA, PEAS)),
  can: splash(WHITE, tin), peabomb: both(splash(FROST, PEAS), splash(FROST, SHARDS), (a, p) => cloud(a, p, 0xc8e6ea)), expired: both(splash(SICK, tin), (a, p) => cloud(a, p, 0x8fa84e, 7)), flashfry: both(embers, splash(HOT, tin), wave(HOT)),
  sporelob: (a, p) => { a.fx.motes(p, 10, SICK, 1.8); for (let i = 0; i < 3; i++) a.hangar.puff(p.clone().add(V(some(2), some(2), some(2))), { color: 0x8fa84e, size: 1, grow: 3, life: 1.1, alpha: .26 }); },
};
