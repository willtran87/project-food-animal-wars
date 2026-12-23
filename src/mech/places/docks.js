// Flooded Protein Docks: open water at dusk. Processing cranes and burst tanks stand at the sides, and the middle stays clear for the fight.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { Kit, paint, lamp, mist, room, dome } from './kit.js';

const V = (...a) => new THREE.Vector3(...a);
const LEVEL = .42; // the water comes up to the mechs' ankles
const SUN = V(.36, .07, -.93).normalize(), HAZE = 0x67525a;

export function docks({ tex, dim, puff }) {
  const kit = new Kit(41907), group = new THREE.Group();
  const red = rigs(kit, dim); kit.build(group);
  const sky = dome(group, HAZE, SKY, { sun: { value: SUN } }), sea = water();
  group.add(sea.mesh);
  const drift = mist(group, kit, tex, { color: 0xb58a90, count: 40, near: 15, far: 34, alpha: [.03, .08] }), glow = red.color.clone(), haze = new THREE.Color(HAZE), ember = new THREE.Color(.12, .022, .012);
  const { t, melt, rings, fog } = sea.uniforms;
  let next = 0;
  const ripple = (p, k) => { rings.value[next].set(p.x, p.z, t.value, k); next = (next + 1) % rings.value.length; };
  return {
    group, room: room([60, 40], 0x2c2630, PANELS), fog: HAZE, dense: .0112, drops: [.5, .47, .52],
    light: { key: [0xffe6d2, 860, -4, 16, 21], rim: [[0xff9a55, 1150, 14, 13, -15], [0x9aa4e6, 520, -16, 14, -12]], sky: [0xb7a3b8, 0x2a2430, .55] },
    tick(dt, time) { t.value = sky.t.value = time; drift(dt); red.color.copy(glow).multiplyScalar(time % 2.4 < 1.5 ? 1 : .12); },
    melt(k) { melt.value = sky.melt.value = k; fog.value.copy(haze).lerp(ember, k * .85); },
    /** A foot comes down: a ring on the water and a crown of spray. */
    step(p) { ripple(p, 1); spray(puff, p, V(0, 1, 0), 1); },
    /** A mech slides or pushes off. k: how hard. */
    skid(p, dir, k) { if (k > .5 || Math.random() < .12) ripple(p, .3 + .5 * k); spray(puff, p, dir, k); },
  };
}

function spray(puff, p, dir, k) {
  for (let i = 0, n = 3 + Math.round(7 * k); i < n; i++) {
    const a = Math.random() * 6.283, r = 1 + Math.random() * .7;
    puff(V(p.x + Math.sin(a) * r, LEVEL + .1, p.z + Math.cos(a) * r), { color: 0xc9bfc9, size: .25 + Math.random() * .3, grow: 2.4, life: .5 + Math.random() * .5, alpha: .4, g: 15, v: dir.clone().multiplyScalar(3.5 * k).add(V(Math.sin(a) * 2.6, 3 + Math.random() * 5 * k, Math.cos(a) * 2.6)) });
  }
}

/** What metal reflects: a burning strip of horizon behind, violet cloud above, a soft pale panel at the front. */
const PANELS = [
  [0, 5, -28, 56, 6, 0xff8a50, 2.4], [13, 6, -26, 9, 6, 0xffb070, 9], [0, 19, 0, 50, 40, 0x6a627c, .9], [-26, 9, 0, 4, 16, 0x8f9ad8, 4],
  [-12, 15, 14, 12, 5, 0xffe8d6, 8], [14, 12, 20, 14, 4, 0xe8e2ee, 3], [0, -12, 0, 60, 60, 0x2b2430, 1],
];

// ---------------------------------------------------------------- steelwork
/** Rust, seams and tide marks for tanks and crane houses. */
function rust({ rnd }) {
  const S = 512, c = Object.assign(document.createElement('canvas'), { width: S, height: S }), g = c.getContext('2d');
  g.fillStyle = '#8d8580'; g.fillRect(0, 0, S, S);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) {
    const k = 110 + rnd() * 60 | 0, at = (x + (y % 2) / 2) * 128 % S;
    for (const X of [at, at - S]) { g.fillStyle = `rgb(${k + 10},${k},${k - 6})`; g.fillRect(X, y * 64, 128, 64); g.strokeStyle = '#2a211d'; g.lineWidth = 3; g.strokeRect(X, y * 64, 128, 64); }
  }
  for (let i = 0; i < 90; i++) {
    const x = rnd() * S, y = rnd() * S, r = 10 + rnd() * 60, q = g.createRadialGradient(x, y, 0, x, y, r);
    q.addColorStop(0, `rgba(${96 + rnd() * 50 | 0},48,22,.6)`); q.addColorStop(1, 'rgba(90,44,20,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 60; i++) { const x = rnd() * S, y = rnd() * S, h = 40 + rnd() * 200, q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, 'rgba(40,22,14,.7)'); q.addColorStop(1, 'rgba(40,22,14,0)'); g.fillStyle = q; g.fillRect(x, y, 2 + rnd() * 9, h); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

function rigs(kit, dim) {
  const { rnd, between } = kit, skin = rust(kit);
  const steel = paint(0x4a3a35, .35, .75, { emissive: 0x120c0e }), dark = paint(0x2a2428, .2, .9, { emissive: 0x0c090c }), plate = paint(0xb09c92, .2, .8, { map: skin, emissive: 0x57434a, emissiveMap: skin }), stone = paint(0x6a6264, 0, .95, { map: skin, emissive: 0x1c1719, emissiveMap: skin }), yellow = paint(0xa5700f, .1, .7), meat = paint(0x9c4a42, 0, .42, { emissive: 0x2a0a08 }), fat = paint(0xd9b8a0, 0, .5, { emissive: 0x2a1a14 });
  const cyan = lamp(0x37dcea, 2.6), pink = lamp(0xff5a6e, 2.4), warm = lamp(0xffa64a, 4 * Math.max(dim, .45)), red = lamp(0xff0a04, 7);
  const tower = (x, z, w, y, m = steel) => { kit.truss(V(x, -2, z), V(x, y, z), w, m, w * 1.1, w * .1); kit.box(x, y, z, w * 1.5, .5, w * 1.5, dark); };
  const rail = (a, b) => kit.rail(a, b, yellow);

  const windows = (x, y, z, n, rows, w = .62, gap = .3) => { for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) if (rnd() < .8) kit.box(x + (i - (n - 1) / 2) * (w + gap), y - j * 1.15, z, w, .7, .12, warm); };

  // the big crane, far right: a tower, a level arm to the right and a raised boom across the sky to the left
  tower(37, -52, 5.4, 22);
  kit.box(37, 25.4, -52, 10, 6, 7.5, plate); kit.box(37, 28.9, -52, 11, .5, 8.4, dark); kit.box(37, 22.6, -48.1, 10.3, .5, .4, yellow); windows(34.2, 26.8, -48.2, 4, 2); kit.box(41.5, 30.4, -52, 2.4, 2.6, 2.4, dark);
  for (const x of [33, 37, 41]) kit.box(x + 1.9, 25.4, -48.1, .3, 6, .3, steel);
  kit.truss(V(41, 22.5, -52), V(76, 20.8, -48), 2.6, steel); rail(V(42, 23.9, -50.6), V(76, 22.2, -46.6));
  kit.truss(V(33, 27, -52), V(9, 47, -53), 2.4, steel); kit.truss(V(38, 29, -52), V(41, 41, -52), 1.5, steel);
  for (const [a, b] of [[V(41, 41, -52), V(9, 47, -53)], [V(41, 41, -52), V(66, 22, -49)], [V(41, 41, -52), V(52, 22.5, -50.6)]]) kit.tube(a, b, .09, dark);
  for (const x of [20.4, 21.8]) kit.tube(V(x, 36.8, -52.5), V(x, 17.5, -52.5), .07, dark);
  kit.box(21.1, 17, -52.5, 1.7, 1.5, 1, yellow); kit.tube(V(21.1, 16.4, -52.5), V(21.1, 15.1, -52.5), .28, dark); kit.tube(V(21.1, 15.2, -52.5), V(22.1, 14.6, -52.5), .28, dark);
  for (const [x, y, z] of [[41, 41.4, -52], [41.5, 32, -52], [32.2, 29.6, -48.4]]) kit.ball(x, y, z, .3, .3, .3, red);

  // the meat rail, left: a long gantry with slabs that still hang from its hooks, broken off at the end
  tower(-46, -38, 3.6, 21); tower(-25, -37, 3.4, 19.6);
  kit.truss(V(-72, 24.5, -38), V(-13, 19.9, -36.5), 2.9, steel); rail(V(-70, 25.9, -36.4), V(-14, 21.4, -35));
  kit.truss(V(-13, 19.9, -36.5), V(-7.4, 12.6, -35.5), 2.6, steel);
  for (const [x, y, z] of [[-7, 11, -35.2], [-8.6, 10.4, -34.6], [-7.8, 13.4, -36]]) kit.tube(V(x, y, z), V(x + between(-.4, .4), y - between(2, 5), z), .06, dark);
  for (let x = -58; x < -15; x += 3.1) {
    const y = 19.9 - (x + 13) * .078 - 1.6, h = between(3.4, 5.4), ry = between(-.7, .7);
    kit.tube(V(x, y, -36.9), V(x, y - 1.6, -36.9), .07, dark);
    if (rnd() < .78) { kit.ball(x, y - 1.6 - h / 2, -36.9, 1, h / 2, .62, meat, ry); kit.ball(x + .42, y - 1.8 - h / 2, -36.8, .5, h * .4, .55, fat, ry); }
  }
  kit.ball(-46, 22.1, -38, .24, .24, .24, red); kit.ball(-13, 21.7, -36.5, .24, .24, .24, red);

  // culture tanks: one whole, one tilted, one burst open with the growth spilling out of it
  const tank = (x, y, z, r, h, rz = 0, rx = 0) => {
    const turn = new THREE.Euler(rx, 0, rz), at = q => V(0, h * q, 0).applyEuler(turn).add(V(x, y, z));
    kit.can(x, y, z, r, h, plate, rz, rx);
    for (const q of [-.48, -.16, .16, .48]) { const p = at(q); kit.can(p.x, p.y, p.z, r * 1.035, .45, steel, rz, rx); }
    const top = at(.5); kit.can(top.x, top.y, top.z, r * .5, 1.2, dark, rz, rx);
  };
  tank(-31, 5, -26, 5, 11.4); tank(-42, 6.6, -29, 5.6, 14.5, .03); tank(-20.5, 1.7, -28.5, 3.9, 9, 1.18, .25);
  for (let i = 0; i < 30; i++) { const a = between(-1.2, 1.4), r = between(0, 3.6) ** 1.1; kit.knot(-15.6 + r * Math.cos(a) * .9, between(-.2, 2.1) * (1 - r / 5), -27 + r * Math.sin(a), between(.5, 1.35), between(.45, 1.1), between(.5, 1.3), rnd() < .72 ? meat : fat, between(0, 3)); }
  for (const [a, b, r] of [[V(-31, 9.6, -21.5), V(-24, 9.6, -21.5), .55], [V(-24, 9.6, -21.5), V(-24, -1, -21.5), .55], [V(-37, 3, -21), V(-37, 11, -23), .42], [V(-37, 3, -21), V(-28, 3, -20.6), .42]]) kit.tube(a, b, r, plate);
  kit.ball(-24, 9.6, -21.5, .7, .7, .7, steel);

  // the pumping platform, right
  for (const x of [25, 33, 41]) for (const z of [-32, -24]) kit.can(x, 2, z, .55, 9, steel);
  kit.box(33, 6.6, -28, 20, .8, 11, plate); kit.box(33, 6.1, -22.6, 20.4, .5, .4, yellow); rail(V(23.4, 7, -22.7), V(42.6, 7, -22.7));
  kit.box(28.5, 9.5, -29, 6, 5, 6, plate); kit.box(38, 8.7, -28, 5, 3.4, 5, dark); kit.can(34.4, 11.4, -30, 1.5, 9, plate); kit.can(37, 13, -31, .5, 13, steel); kit.ball(37, 19.8, -31, .2, .2, .2, red);
  windows(28.5, 10.9, -25.9, 5, 3); for (const x of [25.7, 31.3]) kit.box(x, 9.5, -25.9, .3, 5, .3, steel); kit.box(28.5, 12.2, -28.9, 6.6, .4, 6.8, dark);
  for (const x of [25.8, 27.6]) { kit.tube(V(x, 7.4, -23), V(x, 7.4, -20.8), .62, plate); kit.tube(V(x, 7.4, -20.8), V(x - .4, -1, -20), .62, plate); kit.ball(x, 7.4, -20.8, .74, .74, .74, steel); }
  for (let i = 0; i < 16; i++) kit.knot(26.4 + between(-1.9, 1.9), between(.1, 2.6), -20 + between(-.8, .9), between(.35, .85), between(.35, .9), between(.35, .8), rnd() < .7 ? meat : fat, between(0, 3));

  // a gantry that fell into the water, and wreckage around it
  kit.truss(V(15.5, 6.6, -37), V(31, -1.6, -20.5), 2.3, steel); kit.truss(V(13.4, -1, -33), V(15.6, 6.8, -37), 1.4, steel);
  kit.truss(V(-13, -1.4, -20), V(-22, 3, -15.5), 1.5, steel); kit.box(-8.8, .5, -31, 6, 1.6, 3, plate, .5, .1); kit.box(3.6, .3, -38, 8, 2, 3, plate, -.3, -.09);

  // market signs that still have power: a fish, and a bowl with steam above it
  const sign = (x, y, z, w, h, rz, m, lines) => {
    const c = Math.cos(rz), s = Math.sin(rz), at = ([u, v]) => V(x + u * c - v * s, y + u * s + v * c, z + .3);
    kit.box(x, y, z, w, h, .4, dark, 0, rz); for (const v of [-h / 2, h / 2]) { const p = at([0, v]); kit.box(p.x, p.y, z, w + .3, .22, .6, steel, 0, rz); }
    for (const l of lines) for (let i = 1; i < l.length; i++) kit.tube(at(l[i - 1]), at(l[i]), .085, m);
  };
  const arc = (x, y, rx, ry, a, b, n = 10) => Array.from({ length: n + 1 }, (_, i) => { const q = a + (b - a) * i / n; return [x + Math.cos(q) * rx, y + Math.sin(q) * ry]; });
  sign(-21, 2.7, -14.5, 7, 3.6, .17, cyan, [arc(-.5, -.75, 2.1, 1.7, .36, 2.78), arc(-.5, .75, 2.1, 1.7, -.36, -2.78), [[1.45, -.15], [2.7, .95], [2.4, 0], [2.7, -.95], [1.45, .15]], arc(-1.5, .2, .16, .16, 0, 6.28, 6)]);
  sign(22.5, 3.4, -13.5, 3.8, 5.2, -.1, pink, [arc(0, -.5, 1.4, 1.3, 3.14, 6.28), [[-1.6, -.5], [1.6, -.5]], ...[-.7, 0, .7].map(x => Array.from({ length: 7 }, (_, i) => [x + Math.sin(i * 1.3) * .16, .1 + i * .28]))]);
  kit.tube(V(-23.4, -2, -14.7), V(-23.9, 4, -14.7), .2, steel); kit.tube(V(24, -2, -13.7), V(24.4, 6.6, -13.7), .2, steel);

  // quay walls on both sides, with piles, bollards and lamps
  for (const s of [-1, 1]) {
    for (let i = 0; i < 5; i++) kit.box(s * (25 + i * 5.2), between(.6, 1), -7.5 - i * 1.1, 5, 3.4, 4.6, stone, between(-.05, .05), between(-.05, .05));
    kit.box(s * 21, .1, -6.4, 4.4, 1.8, 3.6, stone, .4 * s, .24 * s); kit.box(s * 17.8, -.1, -9.4, 2.6, 1.5, 2, stone, 1.1, -.3 * s);
    for (let i = 0; i < 7; i++) kit.can(s * (17.6 + i * 1.7), .4, -11.4 - (i % 3) * .8, .34, between(2.6, 5), dark, between(-.12, .12), between(-.1, .1));
    for (let i = 0; i < 6; i++) { const x = s * between(19.4, 22.6), z = between(-8, -5); kit.tube(V(x, .8, z), V(x + between(-.8, .8), between(1.7, 3), z + between(-.5, .5)), .055, steel); }
    kit.tube(V(s * 27, 2, -8.6), V(s * 27, 10.4, -8.6), .16, dark); kit.tube(V(s * 27, 10.4, -8.6), V(s * 25, 10.8, -8.6), .12, dark); kit.box(s * 24.8, 10.6, -8.6, 1.4, .2, .5, warm);
  }
  for (let i = 0; i < 26; i++) { const s = rnd() < .5 ? -1 : 1, x = s * between(13, 30), z = between(-24, -7); rnd() < .5 ? kit.can(x, LEVEL, z, .5, 1.5, plate, 1.4, between(0, 3)) : kit.box(x, LEVEL, z, between(1, 3.4), .24, between(.3, 1), dark, between(0, 3), between(-.1, .1)); }

  // the far shore: works, chimneys and more cranes, and a ship that ran aground
  for (let i = 0; i < 46; i++) {
    const x = between(-105, 105), z = between(-92, -74), open = Math.abs(x - 34) < 9 ? .35 : 1, h = between(4, 15) * open, w = between(5, 13);
    kit.box(x, h / 2 - 1, z, w, h, between(4, 9), dark);
    kit.box(x + between(-.25, .25) * w, h - .4, z, w * between(.3, .6), between(1.5, 5) * open, 4, dark); kit.box(x, h - .8, z + 1, w * 1.06, .4, 5, steel); // steps in the roofline
    if (rnd() < .6) kit.tube(V(x - w * .3, h, z), V(x - w * .3, h + between(3, 7) * open, z), .1, dark);
    if (rnd() < .4) kit.truss(V(x + w / 2, h * .6, z), V(x + w / 2 + between(6, 12), h * between(.4, .9), z), 1.1, dark, 2.4);
    if (rnd() < .5) kit.can(x + between(-w, w) / 3, h + 3 * open, z, between(.5, 1.3), between(8, 18) * open, dark);
    if (rnd() < .5) for (let k = 0; k < 4; k++) kit.box(x + between(-w, w) / 2.4, between(1, h - 1), z + 4.7, between(.3, .7), .28, .2, warm);
    if (rnd() < .16) kit.ball(x, h + 1.4, z, .32, .32, .32, red);
  }
  for (const [x, z, h, s] of [[-62, -74, 26, 1], [-9, -88, 21, -1], [64, -70, 29, -1]]) { kit.truss(V(x, -2, z), V(x, h, z), 3.4, dark, 4.5); kit.truss(V(x - 9 * s, h + 1, z), V(x + 25 * s, h + 9, z), 2.2, dark, 4); kit.tube(V(x + 23 * s, h + 8, z), V(x + 23 * s, h - 9, z), .12, dark); }
  kit.box(-34, 3, -62, 46, 11, 9, dark, .16, -.1); kit.box(-49, 11, -60, 9, 8, 7, dark, .16, -.1); kit.can(-47, 18, -60, 1.7, 7, dark, -.1);
  return red;
}

// ---------------------------------------------------------------- sky and water
const SKY = `
  float s = max(dot(v, sun), 0.), side = max(dot(normalize(v.xz), normalize(sun.xz)), 0.);
  c = mix(mix(haze * 1.25, vec3(.95, .3, .13), pow(side, 5.) * .85), vec3(.16, .13, .19), smoothstep(.02, .3, y));
  c = mix(c, vec3(.05, .055, .1), smoothstep(.22, .75, y));
  c += vec3(1.6, .62, .22) * pow(s, 60.) * .7 + vec3(.9, .3, .14) * pow(s, 7.) * .28;
  vec2 p = v.xz / (y + .16) * vec2(.85, 1.5) + vec2(t * .006, 0.);
  float k = fbm(p), lit = clamp((k - fbm(p + vec2(.1, -.2))) * 4. + .35, 0., 1.), thick = smoothstep(.38, .6, k) * smoothstep(.015, .11, y);
  vec3 under = mix(vec3(.06, .052, .075), vec3(1.15, .36, .2), lit * (.2 + .8 * pow(side, 2.)) * (1. - smoothstep(.15, .7, y)));
  c = mix(c, under, thick * .9);
  c = mix(haze, c, smoothstep(-.01, .09, y) * .85 + .15 * pow(side, 5.));`;

/** Slopes of small waves, as a tile that repeats: red and green hold the slope along x and z. */
function swell() {
  const S = 256, data = new Uint8Array(S * S * 4), waves = [];
  let seed = 77; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < 34; i++) { const a = rnd() * 6.283, f = 2 + rnd() ** 1.6 * 20, x = Math.round(Math.cos(a) * f), z = Math.round(Math.sin(a) * f); if (x || z) waves.push([x, z, rnd() * 6.283, 1 / Math.hypot(x, z) ** .55]); }
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    let x = 0, z = 0;
    for (const [u, v, q, k] of waves) { const l = Math.hypot(u, v), c = Math.cos((u * i + v * j) / S * 6.28318 + q) * k; x += c * u / l; z += c * v / l; }
    data.set([128 + x * 22, 128 + z * 22, 0, 255].map(n => Math.max(0, Math.min(255, n))), (j * S + i) * 4);
  }
  const t = new THREE.DataTexture(data, S, S);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
  return t;
}

function water() {
  const rings = Array.from({ length: 12 }, () => new THREE.Vector4(0, 0, -99, 0)); // where, when and how hard something hit the water
  const mesh = new Reflector(new THREE.PlaneGeometry(240, 240), { textureWidth: 1024, textureHeight: 1024, clipBias: .002, multisample: 0,
    shader: {
      name: 'Water', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, swell: { value: null }, t: { value: 0 }, melt: { value: 0 }, fog: { value: null }, rings: { value: null } },
      vertexShader: 'uniform mat4 textureMatrix; varying vec4 vR; varying vec3 vW; void main(){ vR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `uniform sampler2D tDiffuse, swell; uniform float t, melt; uniform vec3 fog; uniform vec4 rings[12]; varying vec4 vR; varying vec3 vW;
        vec2 slope(vec2 p){ return texture2D(swell, p).rg - .502; }
        void main(){
          vec2 g = vW.xz; vec3 v = cameraPosition - vW; float d = length(v); v /= d;
          vec2 n = slope(g / 23. + vec2(.009, .013) * t) * .4 + slope(g.yx / 8.7 - vec2(.018, .012) * t) * .6 + slope(g / 3.7 + vec2(-.03, .04) * t) * .6 + slope(g.yx / 1.9 + vec2(.05, -.03) * t) * .35;
          float foam = 0.;
          for (int i = 0; i < 12; i++) {
            vec4 r = rings[i]; float age = t - r.z; if (age < 0. || age > 2.2) continue;
            vec2 o = g - r.xy; float l = length(o), w = exp(-pow((l - 1. - age * 4.2) * 1.5, 2.)) * r.w * pow(1. - age / 2.2, 1.6);
            n += o / max(l, .1) * w * 1.3 * cos((l - age * 4.2) * 3.); foam += w * .3 + r.w * .3 * smoothstep(2.4, .6, l) * pow(max(1. - age * 1.2, 0.), 2.);
          }
          vec2 p = vR.xy / vR.w + n * vec2(.035, .1) * min(1., 14. / d);
          float blur = .004 + .1 / d; vec3 c = vec3(0.);
          for (int i = 0; i < 7; i++) c += texture2D(tDiffuse, p + vec2(n.y * .02, 1.) * (float(i) - 3.) * blur * .5).rgb;
          float fr = .1 + .9 * pow(1. - clamp(v.y + dot(n, v.xz) * .7, 0., 1.), 3.);
          vec3 deep = mix(vec3(.022, .026, .034), vec3(.03, .006, .004), melt);
          c = deep + c / 7. * fr + mix(vec3(.5, .42, .46), vec3(.5, .12, .07), melt) * min(foam, .6);
          float air = 1. - exp(-pow(d * .0112, 2.));
          gl_FragColor = vec4(mix(c, fog, air), 1.);
        }` } });
  const u = mesh.material.uniforms; // the reflector copies the values it is given, so the shared ones go in afterwards
  u.swell.value = swell(); u.fog.value = new THREE.Color(HAZE); u.rings.value = rings;
  mesh.rotation.x = -Math.PI / 2; mesh.position.y = LEVEL;
  return { mesh, uniforms: u };
}
