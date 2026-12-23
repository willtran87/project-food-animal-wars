// Cryo Nursery: a round shaft deep underground, lined with frozen seed cells, around one tree in a glass column. Its roots have broken out.
import * as THREE from 'three';
import { Kit, paint, lamp, mist, room, ground, canvas, wrap, blot, mirror, damp, flakes, NOISE } from './kit.js';

const V = (...a) => new THREE.Vector3(...a);
const HAZE = 0x7392a2, R = 37, MID = -9, TREE = V(0, 0, -31), GLASS = 7.6, FOOT = 9.4, TOP = 31; // the shaft, the column in it, and where its glass starts and ends

export function nursery({ tex, dim, puff }) {
  const kit = new Kit(29873), group = new THREE.Group(), m = palette(kit, dim);
  shell(kit, m); column(kit, m); roots(kit, m); kit.build(group);
  const pillar = liquid(group);
  ground(group, grating(kit), { w: 96, z: MID, tile: 9.6, roughness: .95, metalness: 0, glow: 0x0c1013 });
  mirror(group, damp(kit), { w: 74, z: -4, gain: .42, seam: 0, dry: [.4, .62] });
  const drift = mist(group, kit, tex, { color: 0xcfe2ea, count: 54, near: 14, far: 34, alpha: [.05, .15] });
  const frost = flakes(group, kit, { count: 380, color: [.95, 1, 1], size: .07, box: [54, 24, 46], at: [0, 0, -8], drift: [.12, -.32, .08], alpha: .9 });
  const rime = (p, dir, k) => { for (let i = 0, n = 2 + Math.round(6 * k); i < n; i++) { const a = Math.random() * 6.283; puff(V(p.x + Math.sin(a) * 1.4, .25, p.z + Math.cos(a) * 1.4), { color: 0xeef7fb, size: .5 + Math.random() * .6, grow: 3, life: .8 + Math.random() * .7, alpha: .3, v: dir.clone().multiplyScalar(3 * k).add(V(Math.sin(a) * 2.4, .5 + Math.random() * 1.6 * k, Math.cos(a) * 2.4)) }); } };
  return {
    group, room: room([64, 50], 0x5f7480, PANELS), fog: HAZE, dense: .0088, drops: [.75, .9, 1],
    light: { key: [0xf4f8ff, 800, -5, 17, 20], rim: [[0xaee6ff, 820, 7, 17, -16], [0xcfe2ff, 480, -15, 15, -11]], sky: [0xc9dde8, 0x6a7f8a, .6] },
    tick(dt, t) { pillar.t.value = frost.value = t; drift(dt); },
    melt(k) { pillar.melt.value = k; },
    step(p) { rime(p, V(0, .3, 0), 1.3); },
    skid: rime,
  };
}

const PANELS = [
  [0, 14, -29, 13, 22, 0xb8f2ff, 6], [-14, 18, 12, 12, 6, 0xf6fbff, 8], [16, 14, 14, 10, 8, 0xe8f4fb, 4], [0, 23, 0, 30, 30, 0xd4e8f2, 1.6],
  [-29, 9, -4, 5, 5, 0xffb860, 5], [29, 12, -8, 5, 5, 0xffb860, 5], [0, -14, 0, 60, 60, 0x8ea5b0, 1],
];

/** Frozen floor plates: solid ones and gratings, with snow in the seams. */
function grating({ rnd, between }) {
  return canvas(1024, (g, S) => {
    g.fillStyle = '#66757e'; g.fillRect(0, 0, S, S);
    for (const [x, y, w, h, grid] of [[0, 0, 512, 340, 1], [512, 0, 512, 340, 0], [0, 340, 340, 342, 0], [340, 340, 684, 342, 1], [0, 682, 684, 342, 0], [684, 682, 340, 342, 1]]) {
      const k = between(80, 104) | 0; g.fillStyle = `rgb(${k - 6},${k + 4},${k + 10})`; g.fillRect(x, y, w, h);
      if (grid) { g.fillStyle = '#26323a'; g.fillRect(x + 34, y + 34, w - 68, h - 68); g.fillStyle = '#7a8c96'; for (let u = x + 34; u < x + w - 34; u += 17) g.fillRect(u, y + 34, 5, h - 68); for (let v = y + 34; v < y + h - 34; v += 34) g.fillRect(x + 34, v, w - 68, 5); }
      else { g.fillStyle = 'rgba(70,86,96,.5)'; for (let v = y + 40; v < y + h - 30; v += 26) for (let u = x + 40 + (v % 52 ? 0 : 13); u < x + w - 40; u += 26) g.fillRect(u, v, 11, 3); }
      g.strokeStyle = '#3d4b54'; g.lineWidth = 8; g.strokeRect(x, y, w, h); g.strokeStyle = 'rgba(206,222,230,.75)'; g.lineWidth = 3; g.strokeRect(x + 7, y + 7, w - 14, h - 14);
      g.fillStyle = '#44525b'; for (const u of [x + 20, x + w - 20]) for (const v of [y + 20, y + h - 20]) { g.beginPath(); g.arc(u, v, 6, 0, 7); g.fill(); }
    }
    for (let i = 0; i < 170; i++) { const x = rnd() * S, y = rnd() * S, r = between(20, 120); wrap(x, y, r, S, (u, v) => blot(g, u, v, r, '206,222,230', between(.08, .4))); }
    for (let i = 0; i < 5200; i++) { g.fillStyle = `rgba(226,238,244,${between(.2, .7)})`; g.fillRect(rnd() * S, rnd() * S, between(1, 3), between(1, 3)); }
  });
}
/** A pane covered in frost flowers, clearer in the middle. */
const pane = ({ rnd, between }) => canvas(256, (g, S) => {
  g.fillStyle = '#5f8294'; g.fillRect(0, 0, S, S); blot(g, S / 2, S * .55, S * .5, '34,56,70', .75);
  for (let i = 0; i < 70; i++) { // ferns of ice that grow in from the edges
    const side = rnd() * 4 | 0, q = rnd() * S; let x = side === 0 ? 0 : side === 1 ? S : q, y = side === 2 ? 0 : side === 3 ? S : q, a = Math.atan2(S / 2 - y, S / 2 - x) + between(-.6, .6);
    g.strokeStyle = `rgba(232,246,252,${between(.3, .8)})`; g.lineWidth = between(1, 2.6);
    for (let k = 0, n = between(5, 13); k < n; k++) { const u = x + Math.cos(a) * 9, v = y + Math.sin(a) * 9; g.beginPath(); g.moveTo(x, y); g.lineTo(u, v); for (const s of [-1, 1]) { g.moveTo(u, v); g.lineTo(u + Math.cos(a + s) * 7, v + Math.sin(a + s) * 7); } g.stroke(); x = u; y = v; a += between(-.2, .2); }
  }
  for (const [x, y] of [[0, 0], [S, 0], [0, S], [S, S]]) blot(g, x, y, 96, '240,250,255', .85);
});
/** A cell that is still warm, with a seedling in it. */
const sprout = ({ rnd, between }) => canvas(256, (g, S) => {
  const q = g.createLinearGradient(0, 0, 0, S); q.addColorStop(0, '#7a4a12'); q.addColorStop(.6, '#f0a53a'); q.addColorStop(1, '#a8661c'); g.fillStyle = q; g.fillRect(0, 0, S, S);
  blot(g, S / 2, S * .56, S * .42, '255,232,150', .9); g.fillStyle = '#5a3410'; g.fillRect(0, S * .86, S, S * .14);
  g.strokeStyle = g.fillStyle = '#6d6a14'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(S / 2, S * .87); g.quadraticCurveTo(S * .47, S * .6, S / 2, S * .34); g.stroke();
  for (const [x, y, a, l] of [[.5, .36, -.6, 46], [.5, .36, -2.5, 46], [.49, .56, -.35, 56], [.49, .56, -2.8, 56], [.5, .72, -.2, 40], [.5, .72, -2.95, 40]]) { g.save(); g.translate(x * S, y * S); g.rotate(a); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * .5, -l * .42, l, 0); g.quadraticCurveTo(l * .5, l * .3, 0, 0); g.fill(); g.restore(); }
  for (const [x, y] of [[0, 0], [S, 0], [0, S], [S, S]]) blot(g, x, y, 74, '226,238,240', .75);
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,246,220,${between(.1, .5)})`; g.fillRect(rnd() * S, rnd() * S, 2, 2); }
});

/** Furrows along a root, with moss in them. */
const skin = ({ rnd, between }) => canvas(256, (g, S) => {
  g.fillStyle = '#8d8a6e'; g.fillRect(0, 0, S, S);
  for (let i = 0; i < 150; i++) { let x = rnd() * S; g.strokeStyle = `rgba(${rnd() < .6 ? '44,42,30' : '196,192,160'},${between(.2, .7)})`; g.lineWidth = between(1, 5); g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= S; y += 32) g.lineTo(x += between(-6, 6), y); g.stroke(); }
  for (let i = 0; i < 40; i++) blot(g, rnd() * S, rnd() * S, between(10, 46), rnd() < .6 ? '92,120,62' : '220,232,232', .45);
});

function palette(kit, dim) {
  const ice = pane(kit), warm = sprout(kit), rind = skin(kit);
  return {
    wall: paint(0x4d5e69, .25, .7, { emissive: 0x0c1115 }), frame: paint(0x6f828d, .3, .55, { emissive: 0x10171b }), dark: paint(0x27333b, .3, .7, { emissive: 0x070b0d }), snow: paint(0xd9e8ee, 0, .9, { emissive: 0x222b30 }),
    pane: paint(0xb9d6e2, .1, .3, { map: ice, emissive: 0x3d5866, emissiveMap: ice }), cell: paint(0xffffff, 0, .5, { map: warm, emissive: 0xffffff, emissiveMap: warm, emissiveIntensity: 1.25 }),
    bark: paint(0xa9a184, 0, .9, { map: rind, emissive: 0x1a1a12, emissiveMap: rind }), pale: paint(0x5f7f80, 0, .8, { map: rind, emissive: 0x1c3a40, emissiveMap: rind }), moss: paint(0x7f9a62, 0, .95, { emissive: 0x161d10 }), amber: lamp(0xffad4c, 3 * Math.max(dim, .55)), hazard: paint(0xb98a2a, .1, .6),
  };
}

/** The wall of the shaft: eight tiers of cells with a walkway below each. */
function shell(kit, m) {
  const { rnd, between } = kit, N = 48, H = 5.3;
  for (let i = -17; i <= 17; i++) {
    const a = i / N * 6.2832, x = Math.sin(a) * R, z = MID - Math.cos(a) * R;
    if (z > 20) continue;
    kit.group([x, 0, z], [0, -a, 0], () => {
      if (i % 4 === 2) kit.box(2.42, 21, .5, .8, 46, 1.7, m.dark); // a rib every four cells
      kit.box(0, 1.4, 0, 4.9, 2.8, 1.2, m.dark);
      for (let j = 0; j < 8; j++) {
        const y = 5.6 + j * H, live = rnd() < .15;
        kit.box(0, y, -.7, 4.95, H, .5, m.wall); kit.box(0, y, -.3, 3.5, 3.9, .3, live ? m.cell : m.pane);
        for (const s of [-1, 1]) { kit.box(s * 2.05, y, .05, .55, 4.6, .8, m.frame); kit.box(0, y + s * 2.2, .05, 4.7, .55, .8, m.frame); kit.box(s * 1.55, y + 1.75, .05, .7, .7, .6, m.frame, 0, .785); kit.box(s * 1.55, y - 1.75, .05, .7, .7, .6, m.frame, 0, .785); }
        if (live || rnd() < .16) kit.box(0, y + 2.25, .5, 1.3, .16, .12, m.amber);
        if (rnd() < .5) kit.ball(between(-1.4, 1.4), y - 1.9, .3, between(.5, 1.5), .2, .4, m.snow);
        kit.box(0, y - 2.65, 1.5, 4.95, .22, 2.2, m.dark); kit.box(0, y - 2.5, 1.7, 4.9, .1, 1.6, m.snow); kit.box(0, y - 2.75, 2.6, 4.95, .5, .16, m.frame);
        for (const h of [.6, 1.15]) kit.box(0, y - 2.6 + h, 2.55, 4.95, .07, .07, m.frame); kit.box(2.4, y - 2, 2.55, .1, 1.2, .1, m.frame);
        for (let k = 0; k < 5; k++) if (rnd() < .7) { const l = between(.4, 2) ** 1.3; kit.cone(between(-2.3, 2.3), y - 2.95 - l / 2, 2.6, .05 + l * .055, l, m.snow, { geo: kit.spike }); }
      }
    });
  }
  // machines and drifts at the foot of the wall
  for (let i = 0; i < 16; i++) { const s = i % 2 ? 1 : -1, a = s * between(.62, 1.35), r = R - between(4, 6.5), x = Math.sin(a) * r, z = MID - Math.cos(a) * r, h = between(1.4, 3.4); kit.box(x, h / 2, z, between(2, 4), h, 2, m.wall, -a); kit.box(x, h, z, 3, .3, 2.2, m.snow, -a); kit.can(x + s, h * .6, z + 1.6, .5, h * 1.2, m.frame); }
  for (let i = 0; i < 44; i++) { const s = i % 2 ? 1 : -1, a = s * between(.35, 1.5), r = R - between(3, 9); kit.knot(Math.sin(a) * r, -.1, MID - Math.cos(a) * r, between(1.5, 4.5), between(.3, .9), between(1.2, 3), m.snow, between(0, 3)); }
}

/** The life-support column: a base with a round door, the frame around the glass, and the crown. */
function column(kit, m) {
  const { x, z } = TREE, around = (n, r, f, from = 0) => { for (let i = 0; i < n; i++) { const a = from + i / n * 6.2832; f(x + Math.sin(a) * r, z + Math.cos(a) * r, a); } };
  kit.can(x, FOOT / 2, z, 10.4, FOOT, m.wall); kit.can(x, .5, z, 11.6, 1, m.dark); kit.can(x, FOOT, z, 11.4, .5, m.dark); kit.can(x, FOOT + .3, z, 11, .2, m.snow); kit.can(x, FOOT + .7, z, 8.4, 1.2, m.frame);
  around(28, 10.5, (u, v, a) => { if (Math.cos(a) < .8) kit.box(u, 4.8, v, .6, 8.6, .5, m.frame, a); });
  around(40, 11.2, (u, v, a) => { kit.box(u, FOOT + .85, v, .1, 1.2, .1, m.frame, a); for (const h of [.8, 1.4]) kit.box(u, FOOT + h, v, 1.8, .08, .08, m.frame, a); });
  around(12, 10.6, (u, v, a) => { if (Math.cos(a) > -.2) kit.box(u, 8.2, v, 1.3, .2, .3, m.amber, a); }, .26);
  // the door
  const f = z + 10.3; kit.can(x, 4.2, f, 5, .7, m.dark, 0, Math.PI / 2); kit.can(x, 4.2, f + .25, 4.4, .6, m.frame, 0, Math.PI / 2); kit.can(x, 4.2, f + .45, 3.9, .5, m.wall, 0, Math.PI / 2);
  kit.box(x, 4.2, f + .75, .16, 7.6, .12, m.dark); for (const s of [-1, 1]) { for (const q of [-1, 1]) kit.beam(V(s * .4, 4.2 + q * 3.4, f + .8), V(s * 3.4, 4.2 + q * .3, f + .8), .34, .2, m.frame); kit.box(s * .5, 4.2, f + .8, .3, 6.8, .2, m.frame); kit.box(s * 1.5, 4.2, f + .9, .9, 1.2, .3, m.dark); kit.box(s * 5.4, 4.6, f - .4, .5, 1.6, .5, m.amber); for (let k = 0; k < 4; k++) kit.box(s * (.7 + k * .7), 1.7, f + .76, .34, .7, .1, k % 2 ? m.dark : m.hazard, 0, .5); }
  // the frame: posts at the sides only, so that the tree can be seen
  around(20, GLASS + .7, (u, v, a) => { if (Math.cos(a) < .62) kit.box(u, (FOOT + TOP) / 2, v, .7, TOP - FOOT, .7, m.dark, a); });
  for (const y of [FOOT + 1.6, TOP - .6]) around(36, GLASS + .5, (u, v, a) => kit.box(u, y, v, 1.45, .7, .7, m.frame, a));
  for (const y of [16.5, 23.5]) around(36, GLASS + .6, (u, v, a) => { if (Math.cos(a) < .62) kit.box(u, y, v, 1.45, .5, .5, m.frame, a); });
  kit.can(x, TOP + 1.6, z, 10, 3.2, m.wall); kit.can(x, TOP + .1, z, 10.6, .5, m.frame); kit.can(x, TOP + 3.4, z, 11.4, .6, m.dark); kit.can(x, TOP + 10, z, 7, 14, m.wall); around(24, 10.1, (u, v, a) => kit.box(u, TOP + 1.7, v, .5, 2.6, .4, m.frame, a));
  around(18, 10.4, (u, v, a) => { const l = kit.between(.8, 3); if (Math.cos(a) > 0) kit.cone(u, TOP - l / 2, v, .14, l, m.snow, { geo: kit.spike }); });
  // the tree: every branch splits until it is thin, and bends back before it would touch the glass
  const grow = (p, d, l, r, n) => {
    const pts = [p]; let q = p;
    for (let i = 0; i < 3; i++) {
      d = d.clone().add(V(kit.between(-.3, .3), kit.between(-.04, .16), kit.between(-.3, .3))).normalize();
      const nx = q.x + d.x * l / 3 - TREE.x, nz = q.z + d.z * l / 3 - TREE.z, out = Math.hypot(nx, nz); if (out > GLASS - 1.5) { d.x -= nx / out * .9; d.z -= nz / out * .9; d.normalize(); }
      if (q.y > TOP - 4) d.y = Math.min(d.y, 0);
      q = q.clone().addScaledVector(d, l / 3); pts.push(q);
    }
    kit.chain(pts, r, r * .66, m.pale);
    if (n) for (let i = 0, c = n > 3 ? 3 : 2; i < c; i++) { const a = kit.between(0, 6.283), w = kit.between(.45, .95); grow(q, d.clone().add(V(Math.sin(a) * w, kit.between(-.1, .25), Math.cos(a) * w)).normalize(), l * kit.between(.68, .86), r * .62, n - 1); }
  };
  grow(V(0, FOOT + .6, z), V(.1, 1, 0), 6.4, 1.25, 5); grow(V(-.9, FOOT + .6, z + .5), V(-.35, 1, .1), 5.4, .7, 4); grow(V(1, FOOT + .6, z + .3), V(.45, 1, .1), 5.2, .62, 4);
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; kit.chain([V(0, FOOT + 3, z), V(Math.sin(a) * 2, FOOT + 1.8, z + Math.cos(a) * 2), V(Math.sin(a) * 6, FOOT + 1, z + Math.cos(a) * 6)], .7, .25, m.pale); }
}

/** Roots that burst out of the base: over its edge, across the floor, and up the wall. */
function roots(kit, m) {
  const { between } = kit;
  const creep = (points, r0, r1) => { // rounds off a rough path and lets it wander
    const c = new THREE.CatmullRomCurve3(points.map(p => V(...p))), n = Math.round(c.getLength() / 1.1), p = c.getPoints(n).map((q, i) => i && i < n ? q.add(V(between(-.22, .22), between(-.12, .16), between(-.22, .22))) : q);
    kit.chain(p, r0, r1, m.bark); p.forEach((q, i) => { if (i % 5 === 2 && kit.rnd() < .5) kit.ball(q.x, q.y + (r0 + (r1 - r0) * i / n) * .7, q.z, .5, .16, .5, kit.rnd() < .5 ? m.snow : m.moss, between(0, 3)); });
  };
  const z = TREE.z;
  for (const s of [-1, 1]) {
    creep([[s * 5, FOOT + 1.4, z + 5], [s * 7.4, FOOT + 1.9, z + 8.4], [s * 9.4, FOOT - 1.4, z + 9.2], [s * 9.8, 4, z + 9.6], [s * 12, .8, z + 12], [s * 17, .4, z + 14], [s * 23, .3, z + 12.6]], 1.05, .3);
    creep([[s * 6.6, FOOT + 1.4, z + 4], [s * 9.8, FOOT + 1.6, z + 6], [s * 11.4, 6, z + 6.4], [s * 14, 2, z + 7], [s * 20, .6, z + 9], [s * 27, .8, z + 8], [s * 31, 5, z + 5], [s * 30.6, 13, z + 3], [s * 32.4, 22, z + 6], [s * 31.8, 31, z + 5]], .95, .32);
    creep([[s * 3, FOOT + 1.4, z + 7], [s * 4.6, FOOT + 1.6, z + 10], [s * 6.4, 6.8, z + 11.2], [s * 7, 2.4, z + 11.6], [s * 8.6, .5, z + 14], [s * 12.6, .2, z + 16.6]], .72, .2);
    creep([[s * 8, FOOT + 1.4, z + 1], [s * 11.6, FOOT + 1.2, z + 2], [s * 15, 10, z], [s * 20, 14, z - 4], [s * 24, 21, z - 6], [s * 25, 30, z - 7], [s * 28, 39, z - 4]], .8, .3);
    creep([[s * 27, .8, z + 8], [s * 33, 3, z + 12], [s * 35, 11, z + 16], [s * 34.4, 20, z + 17], [s * 35.4, 28, z + 19]], .6, .2);
    creep([[s * 17, .4, z + 14], [s * 20, .5, z + 18], [s * 26, .3, z + 20], [s * 32, 1.5, z + 21]], .42, .16);
  }
  creep([[-1, FOOT + 1.4, z + 7], [-2.6, FOOT + 1.8, z + 10.4], [-5.4, 8.6, z + 11.4], [-7, 5, z + 11.6], [-6.4, 2, z + 12.6], [-9, .3, z + 16]], .6, .18);
  creep([[4, FOOT + 1.6, z + 8], [2.4, FOOT + 2, z + 10.6], [-.6, 8.9, z + 11.4], [-3.4, 8.7, z + 11.3]], .5, .2);
}

/** What fills the column: bright pale water behind the tree, and a skin of glass in front of it. */
function liquid(group) {
  const u = { t: { value: 0 }, melt: { value: 0 } }, geo = new THREE.CylinderGeometry(GLASS, GLASS, TOP - FOOT - 1, 48, 1, true);
  const add = (side, opts, frag) => {
    const mesh = new THREE.Mesh(geo, new THREE.ShaderMaterial({ side, uniforms: u, ...opts, vertexShader: 'varying vec2 u; varying vec3 n, v; void main(){ u = uv; n = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.); v = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
      fragmentShader: `varying vec2 u; varying vec3 n, v; uniform float t, melt; ${NOISE} void main(){ float e = abs(dot(normalize(n), normalize(v))); ${frag} gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(dot(gl_FragColor.rgb, vec3(.35))) * vec3(1.6, .3, .15), melt * .85); }` }));
    mesh.position.set(TREE.x, (FOOT + TOP) / 2 + .8, TREE.z); group.add(mesh);
    return mesh;
  };
  add(THREE.BackSide, {}, `float s = fbm(vec2(u.x * 46., u.y * 2.2 - t * .05)), k = .55 + .5 * smoothstep(0., .5, u.y) * smoothstep(1.15, .5, u.y);
    vec3 c = mix(vec3(.05, .4, .52), vec3(.42, 1.25, 1.42), k * (.55 + .7 * s)); gl_FragColor = vec4(c * (.3 + .42 * e), 1.);`);
  add(THREE.FrontSide, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }, `float s = fbm(vec2(u.x * 60. + t * .02, u.y * 3. - t * .12)); gl_FragColor = vec4(vec3(.4, .8, .92) * (pow(1. - e, 2.5) * .9 + .05 + .22 * smoothstep(.5, .8, s)) * .42, 1.);`).renderOrder = 1;
  return u;
}
