// Blackout Carnival: a round plaza at night, ringed by food stalls that became a checkpoint, under a broken Ferris wheel.
import * as THREE from 'three';
import { Kit, paint, lamp, mist, room, ground, canvas, blot, glow, shaft, dome, sag, burning, flame } from './kit.js';

const V = (...a) => new THREE.Vector3(...a);
const HAZE = 0x111a2a, HUB = V(2, 19.5, -54), WHEEL = 19.5, MID = -2; // MID: the plaza's centre along z

export function carnival({ tex, dim }) {
  const kit = new Kit(80621), group = new THREE.Group(), wheel = new THREE.Group();
  const paints = palette(kit, dim);
  stalls(kit, paints); towers(kit, paints); legs(kit, paints); kit.build(group);
  ride(kit, paints); kit.build(wheel); wheel.position.copy(HUB); wheel.rotation.set(.05, .34, .1); group.add(wheel);
  ground(group, plaza(kit), { w: 92, z: MID, roughness: .82 });
  const sky = dome(group, HAZE, SKY), beam = glow([.8, .88, 1], .17, 1.3);
  const lights = [-1, 1].map(s => { const c = shaft(group, beam, V(s * 29.5, 21.2, -22.5), V(s * 3, 12, -25), .5, 5.5); return { c, s, rest: c.quaternion.clone() }; });
  const fire = burning(), warmth = new THREE.SpriteMaterial({ map: tex, color: new THREE.Color(.42, .15, .035), depthWrite: false, blending: THREE.AdditiveBlending });
  for (const [x, z] of kit.drums) { flame(group, fire, x, 1.8, z, 2.6, 4); const s = new THREE.Sprite(warmth); s.position.set(x, 2.6, z); s.scale.setScalar(10); group.add(s); }
  const drift = mist(group, kit, tex, { color: 0x3a4a63, count: 44, near: 17, far: 38, alpha: [.06, .16] }), turn = new THREE.Quaternion(), UP = V(0, 1, 0);
  return {
    group, room: room([60, 40], 0x0b0f18, PANELS), fog: HAZE, dense: .0098, melt(k) { sky.melt.value = k; },
    light: { key: [0xf3f2ff, 940, -6, 17, 20], rim: [[0xffae62, 760, 14, 13, -13], [0x9db9ff, 900, -15, 17, -12]], sky: [0x5f7196, 0x2b1d18, .6] },
    tick(dt, t, calm) {
      sky.t.value = beam.uniforms.t.value = t; drift(dt);
      wheel.rotation.z = .1 + Math.sin(t * .23) * .035; // it creaks in the wind
      for (const { c, s, rest } of lights) c.quaternion.copy(turn.setFromAxisAngle(UP, calm ? 0 : Math.sin(t * .31 + s) * .22)).multiply(rest);
      fire.uniforms.t.value = t; warmth.opacity = .86 + .14 * Math.sin(t * 9) * Math.sin(t * 5.3);
    },
  };
}

const SKY = `
  float side = max(-v.z, 0.);
  c = mix(haze * 2.2, vec3(.008, .015, .04), smoothstep(0., .55, y));
  c += vec3(.16, .07, .03) * pow(1. - min(y * 2.6, 1.), 4.) * side;
  vec2 p = v.xz / (y + .2) * 1.3 + vec2(t * .008, 0.); float k = fbm(p);
  c = mix(c, vec3(.032, .042, .066), smoothstep(.42, .7, k) * smoothstep(.02, .16, y) * .8);
  vec2 q = v.xy * 150. / max(abs(v.z), .2); float s = hash(floor(q)); c += vec3(.6, .7, .9) * step(.993, s) * (s - .99) * 90. * smoothstep(.2, .02, length(fract(q) - .5)) * smoothstep(.12, .4, y) * (1. - smoothstep(.4, .6, k)) * .6;`;

const PANELS = [
  [-20, 17, -16, 7, 7, 0xdfe8ff, 12], [20, 17, -16, 7, 7, 0xdfe8ff, 9], [-11, 15, 16, 12, 5, 0xf2f3ff, 9], [14, 10, 20, 14, 4, 0xc8d2ea, 2.4],
  [24, 3, -8, 8, 3, 0xff8a38, 7], [-25, 3, -4, 7, 3, 0xff8a38, 6], [0, 9, -29, 44, 3, 0xffb866, 1.4], [0, -14, 0, 60, 60, 0x2b2220, 1],
];

/** Cracked paving with worn rings of paint: the middle of the picture is the middle of the plaza. */
function plaza({ rnd, between }) {
  return canvas(2048, (g, S) => {
    const C = S / 2, u = S / 92, ring = (a, b, c) => { g.fillStyle = c; g.beginPath(); g.arc(C, C, b * u, 0, 7); g.arc(C, C, a * u, 0, 7, true); g.fill(); };
    g.fillStyle = '#4d4743'; g.fillRect(0, 0, S, S);
    ring(0, 3.4, '#8f8371'); ring(3.4, 6.6, '#6b2d28'); ring(6.6, 7.8, '#a0937d'); ring(11.5, 15.6, '#70302a'); ring(15.6, 17, '#a3967f'); ring(21.6, 23, '#8c7f6c'); ring(23, 26, '#5d2a26');
    for (let i = 0; i < 2600; i++) { const x = rnd() * S, y = rnd() * S, r = between(2, 13); g.fillStyle = `rgba(${between(58, 84) | 0},${between(54, 76) | 0},${between(50, 70) | 0},${between(.5, .95)})`; g.beginPath(); for (let k = 0; k < 8; k++) { const q = r * between(.4, 1.3); g.lineTo(x + Math.cos(k * .785) * q, y + Math.sin(k * .785) * q); } g.fill(); } // the paint has flaked off
    g.strokeStyle = 'rgba(20,16,14,.75)'; g.lineWidth = 2; // stones: rings of joints, and joints across them
    for (let r = 1.7, k = 0; r < 60; r += 1.72, k++) { g.beginPath(); g.arc(C, C, r * u, 0, 7); g.stroke(); const n = Math.max(6, Math.round(r * 2.2)); for (let i = 0; i < n; i++) { const a = (i + (k % 2) / 2) / n * 6.283; g.beginPath(); g.moveTo(C + Math.cos(a) * r * u, C + Math.sin(a) * r * u); g.lineTo(C + Math.cos(a) * (r + 1.72) * u, C + Math.sin(a) * (r + 1.72) * u); g.stroke(); if (rnd() < .3) { g.fillStyle = `rgba(${rnd() < .6 ? '18,15,14' : '150,140,126'},${between(.08, .3)})`; g.beginPath(); g.arc(C, C, (r + 1.72) * u, a, a + 6.283 / n); g.arc(C, C, r * u, a + 6.283 / n, a, true); g.fill(); } } }
    for (let i = 0; i < 1100; i++) blot(g, rnd() * S, rnd() * S, between(10, 110), rnd() < .75 ? '24,20,19' : '112,103,92', .3);
    for (let i = 0; i < 70; i++) { let x = rnd() * S, y = rnd() * S, a = rnd() * 6.283; g.strokeStyle = 'rgba(12,10,9,.85)'; g.lineWidth = between(1.5, 4); g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 14; k++) { a += between(-.7, .7); x += Math.cos(a) * between(8, 30); y += Math.sin(a) * between(8, 30); g.lineTo(x, y); } g.stroke(); }
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${rnd() < .6 ? '20,17,15' : '170,160,145'},.35)`; g.fillRect(rnd() * S, rnd() * S, between(1, 4), between(1, 4)); }
  });
}
/** Chipped paint over tin. */
const chipped = ({ rnd, between }) => canvas(512, (g, S) => {
  g.fillStyle = '#b8b0a4'; g.fillRect(0, 0, S, S);
  for (let x = 0; x < S; x += 32) { g.fillStyle = 'rgba(40,34,30,.3)'; g.fillRect(x, 0, 3, S); g.fillStyle = 'rgba(255,250,240,.16)'; g.fillRect(x + 4, 0, 3, S); }
  for (let i = 0; i < 150; i++) { const x = rnd() * S, y = rnd() * S; g.fillStyle = `rgba(${rnd() < .6 ? '96,54,34' : '58,54,52'},${between(.4, .9)})`; g.beginPath(); for (let k = 0; k < 7; k++) g.lineTo(x + Math.cos(k) * between(2, 15), y + Math.sin(k) * between(2, 15)); g.fill(); }
  for (let i = 0; i < 60; i++) blot(g, rnd() * S, rnd() * S, between(20, 90), '50,38,30', .4);
});

function palette(kit, dim) {
  const skin = chipped(kit), worn = (c, e) => paint(c, .1, .8, { map: skin, emissive: e, emissiveMap: skin }), k = Math.max(dim, .5);
  return {
    steel: paint(0x4a4440, .4, .7, { emissive: 0x08080b }), dark: paint(0x23232a, .2, .85, { emissive: 0x06070b }), night: paint(0x141a28, 0, 1), iron: worn(0x7e7f80, 0x101216),
    red: worn(0xa03a2e, 0x200a08), cream: worn(0xd9caa8, 0x231f18), teal: worn(0x3f7a78, 0x0a1616), mustard: worn(0xb98a35, 0x1c1408), sack: paint(0x8b7a58, 0, 1, { emissive: 0x0c0a07 }), rust: worn(0x8c4a2a, 0x180a06),
    bulb: lamp(0xffb45a, 4.2 * k), dead: paint(0x5a5248, .1, .5), wheel: paint(0x8a8078, .2, .8, { map: skin, emissive: 0x4a4c56, emissiveMap: skin }), gay: worn(0xb8483a, 0x5a1d16), pale: worn(0xe6d8b6, 0x55503f), pane: lamp(0xffdfa8, 1.5 * k), lens: lamp(0xf2f6ff, 7 * k),
  };
}

function sandbags(kit, m, w, rows, z = 0, y = 0) { for (let j = 0; j < rows; j++) for (let i = 0; i < w - j; i++) kit.ball((i - (w - j - 1) / 2) * 1.12 + kit.between(-.06, .06), y + .28 + j * .46, z + kit.between(-.08, .08), .62, .3, .44, m, kit.between(-.2, .2)); }

function stalls(kit, m) {
  const { rnd, between } = kit, colours = [m.teal, m.cream, m.mustard, m.red, m.teal, m.cream];
  kit.drums = [];
  for (let i = -6; i <= 6; i++) {
    const a = i * .305, R = 29, x = Math.sin(a) * R, z = MID - Math.cos(a) * R;
    if (!i) { gate(kit, m, z); continue; }
    kit.group([x, 0, z], [0, -a, 0], () => {
      const wall = colours[(i + 12) % 6], trim = wall === m.red ? m.cream : m.red, tall = between(4.2, 5);
      kit.box(0, tall / 2, 0, 7.4, tall, 4, wall); kit.box(0, tall + .15, 0, 7.8, .3, 4.4, m.dark); kit.box(0, .3, 2.05, 7.5, .6, .3, m.dark);
      kit.box(0, 2.35, 2.02, 5.8, 2.5, .1, m.iron); for (let k = 0; k < 9; k++) kit.box(0, 1.25 + k * .28, 2.1, 5.8, .07, .08, m.dark); // the shutter
      kit.box(0, 1.05, 2.5, 6.6, .22, 1.1, trim);
      for (let k = 0; k < 8; k++) { kit.box((k - 3.5) * .95, tall - .35, 3.05, .95, .1, 2.5, k % 2 ? m.cream : m.red, 0, 0, .42); kit.cone((k - 3.5) * .95, tall - 1.18, 4.18, .46, .7, k % 2 ? m.cream : m.red, { d: .05, geo: kit.spike }); } // a striped awning
      if (i % 2) { kit.box(0, tall + 1.15, .8, 5.2, 1.5, .3, trim); for (let k = 0; k < 9; k++) for (const y of [.5, 1.8]) kit.ball((k - 4) * .6, tall + y, 1.02, .1, .1, .1, rnd() < .4 ? m.bulb : m.dead); food(kit, m, i, tall + 1.15); }
      else { kit.group([0, tall + .3, .9], [0, 0, 0], () => { sandbags(kit, m.sack, 6, 3, .6); kit.box(.3, 1.5, 0, 1, .6, 1.5, m.dark); kit.tube(V(.3, 1.65, .6), V(.3, 1.8, 3.4), .13, m.dark); kit.tube(V(.3, 1.65, .5), V(.3, 1.75, 1.9), .22, m.iron); }); } // a gun nest
      // armour plate, sandbags and wire turned the stalls into a barricade
      if (rnd() < .75) kit.box(between(-2.2, 2.2), 1.35, 4.5, between(2.2, 3.4), 2.7, .24, m.iron, between(-.15, .15), 0, -.24);
      if (rnd() < .6) kit.group([between(-2, 2), 0, 5.2], [0, between(-.2, .2), 0], () => sandbags(kit, m.sack, 5, 3));
      kit.box(4.7, 1.5, .6, 1.9, 3, .5, m.iron, .1, .04); kit.box(4.6, 3.4, .5, 2.2, .3, .3, m.steel, .1, .1); // the gap to the next stall
    });
    if (Math.abs(i) % 2 === 1 && Math.abs(i) < 6) kit.drums.push([Math.sin(a + .14 * Math.sign(i)) * (R - 5), MID - Math.cos(a + .14 * Math.sign(i)) * (R - 5)]);
  }
  for (const [x, z] of kit.drums) { kit.can(x, 1, z, .82, 2, m.rust); for (const y of [.1, .7, 1.4, 2]) kit.can(x, y, z, .88, .12, m.dark); kit.can(x + 1.9, .95, z + .3, .8, 1.9, m.rust); }
  for (const [x, z, r, h] of [[-40, -62, 13, 12], [-22, -78, 12, 15], [31, -72, 14, 14], [50, -58, 12, 11]]) { // the big tents behind, dark
    kit.can(x, 4, z, r, 8, m.night); kit.cone(x, 8 + h / 2, z, r * 1.06, h, m.night, { rx: Math.PI }); kit.tube(V(x, 7 + h, z), V(x, 12 + h, z), .14, m.night);
  }
}
/** What a stall used to sell, painted on its sign. */
function food(kit, m, i, y) {
  const n = Math.abs(i) % 3;
  if (n === 0) { kit.ball(0, y, 1, .95, .38, .12, m.mustard); kit.ball(0, y + .08, 1.06, 1.1, .16, .12, m.red); } // a sausage in a bun
  else if (n === 1) { kit.cone(0, y - .18, 1, .3, .9, m.mustard, { d: .12, geo: kit.spike }); kit.ball(0, y + .38, 1, .42, .34, .14, m.cream); } // an ice cream
  else { kit.box(0, y - .15, 1, .8, .8, .12, m.cream); for (const x of [-.3, 0, .3]) kit.ball(x, y + .4, 1.02, .24, .24, .12, m.mustard); } // popcorn
}
function gate(kit, m, z) {
  for (const s of [-1, 1]) { kit.truss(V(s * 4.4, 0, z), V(s * 4.4, 8, z), 1.2, m.steel); kit.box(s * 2.3, 1.6, z + .4, 4.2, 3.2, .4, m.iron, s * .12); }
  kit.box(0, 8.4, z, 11, 1.7, .6, m.red); kit.box(0, 9.4, z, 11.6, .3, .9, m.cream); for (let i = 0; i < 18; i++) kit.ball((i - 8.5) * .6, 7.7, z + .4, .1, .1, .1, kit.rnd() < .55 ? m.bulb : m.dead);
  kit.group([0, 0, z + 4.5], [0, 0, 0], () => sandbags(kit, m.sack, 6, 2));
}

function towers(kit, m) {
  const { rnd } = kit, tops = [];
  for (const s of [-1, 1]) {
    const x = s * 32, z = -25;
    kit.truss(V(x, 0, z), V(x, 17, z), 3.6, m.steel, 3.4, .3); kit.box(x, 17.2, z, 6.6, .5, 6.6, m.dark); kit.box(x, 19.4, z, 4.8, 3.8, 4.8, m.iron); kit.box(x, 21.6, z, 6, .4, 6, m.dark);
    for (const dx of [-1.4, 0, 1.4]) kit.box(x + dx, 19.8, z + 2.42, 1, 1.3, .1, m.pane); kit.box(x - s * 2.42, 19.8, z, .1, 1.3, 3, m.pane);
    kit.rail(V(x - 3.2, 17.4, z + 3.2), V(x + 3.2, 17.4, z + 3.2), m.steel, 1.6); kit.rail(V(x - s * 3.2, 17.4, z - 3.2), V(x - s * 3.2, 17.4, z + 3.2), m.steel, 1.6);
    kit.tube(V(x + 1, 21.6, z), V(x + 1, 28, z), .1, m.steel); kit.tube(V(x - 1.2, 21.6, z), V(x - 1.2, 25.4, z), .07, m.steel); kit.box(x + 1, 26.4, z, 1.8, .1, .1, m.steel);
    kit.tube(V(x - s * 2.6, 20, z + 2), V(x - s * 2.6, 21.2, z + 2.4), .16, m.dark); kit.can(x - s * 2.9, 21.2, z + 2.5, .85, 1.3, m.dark, Math.PI / 2); kit.ball(x - s * 2.62 - s * .95, 21.2, z + 2.5, .3, .62, .62, m.lens);
    kit.group([x - s * 5, 0, z + 5], [0, -s * .7, 0], () => sandbags(kit, m.sack, 7, 4)); kit.box(x - s * 1.5, 1.6, z + 4.4, 5, 3.2, .3, m.iron, -s * .6, 0, -.12);
    tops.push(V(x - s * 2.6, 22, z));
  }
  // strings of bulbs and pennants, most of them dead
  const lines = [[tops[0], HUB.clone().add(V(-3, 3, 0)), 5], [tops[1], HUB.clone().add(V(4, 3, 0)), 5], [tops[0], V(-27, 25, 12), 3], [tops[1], V(27, 25, 12), 3], [V(-27, 25, 12), V(-13, 22, -30), 5], [V(27, 25, 12), V(15, 22, -30), 5]];
  for (const [a, b, d] of lines) {
    const n = Math.round(a.distanceTo(b) / 1.5), p = sag(a, b, d, n); kit.chain(p, .05, .05, m.dark);
    p.forEach((q, i) => { if (!i || i === n) return; i % 2 ? kit.ball(q.x, q.y - .28, q.z, .17, .2, .17, rnd() < .62 ? m.bulb : m.dead) : rnd() < .55 && kit.cone(q.x, q.y - .75, q.z, .42, 1.3, rnd() < .5 ? m.red : m.cream, { d: .04, geo: kit.spike, rz: kit.between(-.2, .2) }); });
  }
  for (const s of [-1, 1]) kit.tube(V(s * 14, 0, -31), V(s * 14, 22, -30.6), .22, m.steel);
}

/** What the wheel stands on: striped legs. */
function legs(kit, m) {
  for (const dz of [-3.6, 3.6]) for (const s of [-1, 1]) {
    const a = HUB.clone().add(V(0, 0, dz)), b = V(HUB.x + s * 11, 0, HUB.z + dz * 1.8), n = 9;
    for (let i = 0; i < n; i++) kit.beam(a.clone().lerp(b, i / n), a.clone().lerp(b, (i + 1) / n), 1.35, 1.35, i % 2 ? m.pale : m.gay);
  }
  kit.can(HUB.x, HUB.y, HUB.z, 1.1, 9, m.dark, 0, Math.PI / 2); kit.box(HUB.x, 1.4, HUB.z + 7, 15, 2.8, 4, m.iron); kit.box(HUB.x, 3, HUB.z + 7, 15.6, .4, 4.6, m.dark);
}
/** The wheel around its own hub: a stretch of the rim has fallen out at the lower left, and most cabins are gone. */
function ride(kit, m) {
  const { rnd, between } = kit, N = 24, at = (k, r, z) => { const a = k / N * 6.2832; return V(Math.sin(a) * r, Math.cos(a) * r, z); }, lost = k => k % N > 14 && k % N < 19;
  kit.can(0, 0, 0, 1.9, 4.6, m.red, 0, Math.PI / 2); kit.can(0, 0, 0, 2.3, 3.6, m.wheel, 0, Math.PI / 2); kit.can(0, 0, 2.4, 1.2, .4, m.cream, 0, Math.PI / 2);
  for (let k = 0; k < N; k++) {
    for (const z of [-1.7, 1.7]) {
      if (!lost(k)) { kit.beam(at(k, WHEEL, z), at(k + 1, WHEEL, z), .34, .5, m.wheel); kit.beam(at(k, WHEEL - 1.7, z), at(k + 1, WHEEL - 1.7, z), .2, .26, m.wheel); kit.beam(at(k, WHEEL - 1.7, z), at(k + 1, WHEEL, z), .14, .14, m.wheel); }
      if (k % 2 === 0) { const r = lost(k) ? between(7, 14) : WHEEL; kit.beam(at(k, 1.6, z * .9), at(k, r, z), .24, .3, m.wheel); }
      else if (!lost(k)) kit.beam(at(k - 1, 9, z), at(k, WHEEL, z), .13, .13, m.wheel), kit.beam(at(k + 1, 9, z), at(k, WHEEL, z), .13, .13, m.wheel);
      if (!lost(k)) kit.beam(at(k, 9.4, z), at(k + 1, 9.4, z), .18, .24, m.wheel);
    }
    if (lost(k)) continue;
    kit.beam(at(k, WHEEL, -1.7), at(k, WHEEL, 1.7), .2, .2, m.wheel);
    for (let q = 0; q < 4; q++) { const p = at(k + q / 4, WHEEL + .42, 1.8); kit.ball(p.x, p.y, p.z, .24, .24, .24, k < 11 ? rnd() < .85 ? m.bulb : m.dead : rnd() < .2 ? m.bulb : m.dead); }
    if ([1, 3, 5, 6, 8, 10, 13, 21].includes(k)) cabin(kit, m, at(k, WHEEL, 0), k === 10 ? .5 : between(-.08, .08), rnd() < .5 ? m.pale : m.gay);
  }
  const p = at(19, WHEEL, 1.7); kit.chain([p, p.clone().add(V(.6, -3, .1)), p.clone().add(V(1.4, -6.4, .3)), p.clone().add(V(1.2, -8.6, .2))], .2, .1, m.wheel); // what is left of the rim there
}
function cabin(kit, m, p, tilt, colour) {
  kit.group([p.x, p.y, p.z], [0, 0, tilt - .1], () => {
    for (const x of [-1, 1]) kit.tube(V(0, 0, 0), V(x, -1.5, 0), .08, m.wheel);
    kit.box(0, -1.55, 0, 2.7, .3, 2.5, colour); kit.box(0, -3.7, 0, 2.6, 1.2, 2.4, colour); kit.box(0, -4.35, 0, 2.7, .2, 2.5, m.dark); kit.box(0, -2.4, 0, 2.2, 1.5, 2, m.dark);
    for (const x of [-1.2, 1.2]) for (const z of [-1.1, 1.1]) kit.box(x, -2.4, z, .16, 1.5, .16, colour);
  });
}
