// Ash Canteen: a ration hall as long as a street. Serving lines run down both sides, part of the roof has fallen in, and ash lies over everything.
import * as THREE from 'three';
import { Kit, paint, lamp, mist, room, ground, canvas, wrap, blot, glow, shaft, flakes, sag, dome } from './kit.js';

const V = (...a) => new THREE.Vector3(...a);
const HAZE = 0x5f5a53, BAY = 12, BAYS = 11, SPRING = 21, SPAN = 19; // where the arches start, and half their width

export function canteen({ tex, dim, puff }) {
  const kit = new Kit(60317), group = new THREE.Group();
  hall(kit, dim); kit.build(group);
  ground(group, ash(kit), { w: 80, d: 170, z: -45, tile: 27, roughness: 1 });
  const sky = dome(group, HAZE, SKY), light = glow([1, .95, .86], .17, .9);
  for (const [x, z, r] of [[13, -15, 2.1], [15, -25, 2.8], [11, -36, 2.4], [15, -48, 3.2], [12, -62, 3]]) shaft(group, light, V(x + 6, 38, z - 5), V(x - 21, -1, z + 6), r, r * 1.9);
  for (const [z, y, w, k] of [[-104, 8, 26, .5], [-80, 5, 46, .12]]) { // daylight at the far end
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: 0xfff2de, opacity: k, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    s.position.set(0, y, z); s.scale.set(w, w * .8, 1); group.add(s);
  }
  const drift = mist(group, kit, tex, { color: 0xb8aea0, count: 44, near: 12, far: 34, alpha: [.04, .11] });
  const falling = flakes(group, kit, { count: 460, color: [.46, .44, .41], size: .075, box: [56, 26, 56], at: [0, 0, -6], drift: [.35, -.7, .15], alpha: .75 });
  const plume = (p, dir, k) => { for (let i = 0, n = 2 + Math.round(6 * k); i < n; i++) puff(V(p.x + kick(1.6), .25, p.z + kick(1.6)), { color: 0x9b938a, size: .7 + Math.random() * .8, grow: 3, life: 1 + Math.random() * .9, alpha: .26, v: dir.clone().multiplyScalar(3.4 * k).add(V(kick(2.4), .8 + Math.random() * 1.8 * k, kick(2.4))) }); };
  return {
    group, room: room([64, 44], 0x3b3733, PANELS), fog: HAZE, dense: .0098,
    light: { key: [0xfff0dc, 860, -4, 17, 20], rim: [[0xf4f1ea, 820, 14, 19, -12], [0xffa24e, 420, -17, 11, -9]], sky: [0xb9b4ac, 0x3a342e, .55] },
    melt(k) { sky.melt.value = k; },
    tick(dt, t) { light.uniforms.t.value = falling.value = t; drift(dt); },
    step(p) { plume(p, V(0, .3, 0), 1.4); },
    skid: plume, // ash swallows the sparks
  };
}
const kick = k => (Math.random() * 2 - 1) * k;

const SKY = 'c = mix(haze, vec3(.86, .88, .88) * (.8 + .4 * fbm(v.xz / (y + .3) * 2.)), smoothstep(.1, .3, y));'; // a pale overcast, seen through the roof

const PANELS = [
  [12, 19, -8, 20, 14, 0xf6f0e4, 5], [0, 7, -31, 18, 14, 0xfff1da, 4], [-12, 16, 15, 12, 5, 0xffeedb, 8], [16, 10, 18, 12, 4, 0xe6e0d6, 3],
  [-28, 8, 0, 4, 3, 0xffa044, 8], [28, 8, 4, 4, 3, 0xffa044, 8], [0, -14, 0, 60, 60, 0x57504a, 1],
];

/** Trodden ash: soft drifts, crumbs, and the tracks of whatever slid through it. */
function ash({ rnd, between }) {
  return canvas(1024, (g, S) => {
    g.fillStyle = '#5d5852'; g.fillRect(0, 0, S, S);
    for (let i = 0; i < 420; i++) { const x = rnd() * S, y = rnd() * S, r = between(20, 130), c = rnd() < .5 ? '38,35,32' : '122,117,109'; wrap(x, y, r, S, (u, v) => blot(g, u, v, r, c, .13)); }
    g.lineCap = 'round';
    for (let i = 0; i < 26; i++) { // swept tracks: a dark groove with a pale ridge beside it
      const x = rnd() * S, y = rnd() * S, r = between(120, 420), a = rnd() * 6.283, l = between(.5, 1.7), w = between(5, 15);
      wrap(x, y, r + 20, S, (u, v) => { for (const [d, c] of [[0, 'rgba(36,33,30,.26)'], [w * .8, 'rgba(150,145,136,.2)']]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.arc(u, v, r + d, a, a + l); g.stroke(); } });
    }
    for (let i = 0; i < 9000; i++) { const k = rnd() < .6 ? 44 + rnd() * 26 : 122 + rnd() * 34; g.fillStyle = `rgba(${k},${k * .96},${k * .9},.5)`; g.fillRect(rnd() * S, rnd() * S, between(1, 3.4), between(1, 2.6)); }
    for (let i = 0; i < 90; i++) { const x = rnd() * S, y = rnd() * S, r = between(1.5, 5); g.fillStyle = 'rgba(28,25,23,.5)'; g.beginPath(); g.ellipse(x + 2, y + 2, r, r * .7, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(112,107,99,.8)'; g.beginPath(); g.ellipse(x, y, r * .9, r * .6, 0, 0, 7); g.fill(); }
  });
}
/** Riveted wall plates with soot and rust. */
function sheet({ rnd, between }) {
  return canvas(512, (g, S) => {
    g.fillStyle = '#847a70'; g.fillRect(0, 0, S, S);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const k = between(96, 150) | 0; g.fillStyle = `rgb(${k + 8},${k},${k - 10})`; g.fillRect(x * 128, y * 128, 128, 128); g.strokeStyle = '#2b2521'; g.lineWidth = 4; g.strokeRect(x * 128, y * 128, 128, 128); g.fillStyle = '#3a322c'; for (let i = 14; i < 128; i += 25) { g.fillRect(x * 128 + i, y * 128 + 8, 4, 4); g.fillRect(x * 128 + i, y * 128 + 116, 4, 4); } }
    for (let i = 0; i < 60; i++) blot(g, rnd() * S, rnd() * S, between(12, 70), rnd() < .55 ? '108,56,28' : '40,34,30', .45);
    for (let i = 0; i < 50; i++) { const x = rnd() * S, y = rnd() * S, h = between(40, 220), q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, 'rgba(38,28,22,.6)'); q.addColorStop(1, 'rgba(38,28,22,0)'); g.fillStyle = q; g.fillRect(x, y, between(2, 12), h); }
  });
}

function hall(kit, dim) {
  const { rnd, between } = kit, skin = sheet(kit);
  const steel = paint(0x57493f, .35, .72, { emissive: 0x0d0a08 }), dark = paint(0x342d29, .25, .85, { emissive: 0x0a0807 }), wall = paint(0xa39686, .2, .85, { map: skin, emissive: 0x2a2520, emissiveMap: skin });
  const tin = paint(0xb5aca0, .5, .45, { emissive: 0x14110e }), rust = paint(0x7d4a2c, .2, .8), belt = paint(0x26221f, 0, .8), drift = paint(0x79736a, 0, 1), loaf = paint(0x8a6c4e, 0, .95), rail = paint(0x8c5e2a, .2, .7);
  const warm = lamp(0xff7d1c, 3 * Math.max(dim, .6));
  const day = lamp(0xfff0da, 2.2);
  const open = (z, a) => a > .16 && a < .6 && z < -6 && z > -66; // the hole in the roof, on the right. a: 0 at the right wall, 1 at the left

  for (let i = 0; i < BAYS; i++) {
    const z = 10 - i * BAY, mid = z - BAY / 2, near = i < 6;
    for (const s of [-1, 1]) {
      near ? kit.truss(V(s * SPAN, 0, z), V(s * SPAN, SPRING, z), 1.6, steel, 2.2, .26) : kit.box(s * SPAN, SPRING / 2, z, 1.5, SPRING, 1.5, steel);
      kit.box(s * SPAN, .5, z, 2.6, 1, 2.6, dark); kit.box(s * SPAN, SPRING, z, 2.6, .8, 2.6, dark);
      kit.box(s * 29, 14, mid, .6, 30, BAY, wall);
      for (const y of [9.6, 17.4]) { // galleries
        kit.box(s * 24, y, mid, 9.6, .45, BAY, dark); kit.box(s * 19.3, y - .3, mid, .4, 1.3, BAY, steel);
        kit.rail(V(s * 19.4, y + .2, z), V(s * 19.4, y + .2, z - BAY), rail, near ? 3 : 6);
        if (near) { kit.beam(V(s * 19.4, y - .6, z - 2.6), V(s * 28, y - 3.4, z - 2.6), .3, .4, steel); kit.box(s * 27.5, y + 2.4, mid + between(-3, 3), 1.6, between(2.4, 4.2), between(2, 5), rnd() < .5 ? wall : dark); }
      }
      // the serving line: a belt on rollers, hoppers above it, and rations that never left
      kit.box(s * 17.6, 2.2, mid, 3, .34, BAY, belt);
      for (const x of [16, 19.2]) kit.box(s * x, 2.2, mid, .3, 1, BAY, steel);
      for (let k = 0; k < (near ? 6 : 2); k++) kit.can(s * 17.6, 1.7, z - 1 - k * 2, .5, 3, tin, Math.PI / 2);
      for (const dz of [2, 7.6]) { kit.box(s * 16.1, .9, z - dz, .36, 1.8, .36, steel); kit.box(s * 19, .9, z - dz, .36, 1.8, .36, steel); }
      kit.box(s * 16.3, 1.1, z - 5, .3, .9, 3.4, wall);
      if (near) for (let k = 0; k < 4; k++) if (rnd() < .6) { const lz = z - 1.4 - k * 2.7, lx = s * between(17, 18.3); rnd() < .5 ? kit.knot(lx, 2.8, lz, .55, .45, .95, loaf, between(-.4, .4)) : kit.box(lx, 2.75, lz, 1, .7, 1.3, loaf, between(-.3, .3)); }
      kit.knot(s * 17.6, 2.35, mid + between(-3, 3), 1.2, between(.3, .6), between(1.5, 3), drift);
      if (i % 2 === (s > 0 ? 1 : 0) || near) {
        const hz = mid - 1; // a hopper with three nozzles
        kit.cone(s * 21, 7, hz, 2.3, 2.8, tin); kit.can(s * 21, 8.5, hz, 2.4, .5, steel); kit.can(s * 21, 5.5, hz, .8, .5, steel); kit.box(s * 20.4, 5, hz, 2.2, .5, 3.4, steel);
        for (const dz of [-1.1, 0, 1.1]) { kit.can(s * 20, 4.5, hz + dz, .26, .8, tin); kit.can(s * 20, 4, hz + dz, .36, .2, steel); }
        kit.chain([V(s * 21, 8.8, hz), V(s * 22.4, 12.6, hz), V(s * 25, 13.4, hz + 1), V(s * 28.6, 13.4, hz + 1)], .5, .5, rust);
      }
      // emergency lamps: on the columns, and hanging under the gallery
      for (const y of [7.6, 15.6]) { kit.box(s * 18, y, z, .4, .75, .4, warm); kit.box(s * 18, y + .5, z, .6, .2, .6, dark); kit.box(s * 18.3, y + .75, z, 1, .12, .12, dark); }
      if (near) { kit.tube(V(s * 20, 9, mid), V(s * 20, 7.9 - (i % 3) * .5, mid), .04, dark); kit.box(s * 20, 7.6 - (i % 3) * .5, mid, .42, .6, .42, warm); }
    }
    // the vault: an arch in every bay, beams between them and plates on top
    const N = 14, at = (k, r) => { const a = Math.PI * k / N; return V(Math.cos(a) * r, SPRING + Math.sin(a) * r, z); };
    for (let k = 0; k < N; k++) {
      const hole = open(z, (k + .5) / N), gone = hole && rnd() < .55;
      if (!gone) { kit.beam(at(k, SPAN), at(k + 1, SPAN), .5, .8, steel); if (near) { kit.beam(at(k, SPAN + 1.7), at(k + 1, SPAN + 1.7), .3, .4, steel); kit.beam(at(k, SPAN), at(k + 1, SPAN + 1.7), .2, .2, steel); } }
      else if (rnd() < .7) { const p = at(k, SPAN), q = p.clone().add(V(between(-1.5, 1.5), -between(2, 5), between(-1, 1))); kit.beam(p, q, .35, .5, steel); }
      if (i < BAYS - 1) {
        if (!hole || rnd() < .4) kit.beam(at(k, SPAN + 1.2), at(k, SPAN + 1.2).setZ(z - BAY * (hole ? between(.3, .8) : 1)), .25, .35, steel);
        const a = Math.PI * (k + .5) / N, bare = open(mid, (k + .5) / N) ? .88 : .05;
        for (let q = 0; q < 2; q++) if (rnd() > bare) kit.box(Math.cos(a) * (SPAN + 2.1), SPRING + Math.sin(a) * (SPAN + 2.1), z - BAY * (q + .5) / 2, 4.8, .2, BAY / 2 - .12, wall, 0, a + Math.PI / 2);
      }
    }
  }
  // the far end: a wall with one tall window
  const end = 10 - (BAYS - 1) * BAY - .5; kit.box(0, 21, end, 60, 44, 1, wall);
  for (let i = -3; i <= 3; i++) { const h = 17 - Math.abs(i) ** 1.7 * 1.1; kit.box(i * 1.9, h / 2 + 1, end + .7, 1.5, h, .2, day); } for (const y of [5, 9, 13]) kit.box(0, y, end + 1, 14, .4, .3, dark);
  for (const s of [-1, 1]) for (const y of [24, 31]) kit.box(s * 5, y, end + .7, 3, 3.4, .2, day);
  // what came down: roof beams, rails and drifts of ash along the edges
  kit.truss(V(15.5, .6, -24), V(25, 13.5, -31), 1.7, steel); kit.truss(V(13.6, .5, -33), V(21, 6, -20), 1.2, steel); kit.beam(V(16, .3, -13), V(19, 6.4, -17), .5, .8, steel);
  kit.box(15.6, .8, -19, 5, .2, 4, wall, .5, .25); kit.box(17, 1.4, -27, 5, .2, 5, wall, -.4, -.4);
  for (const [a, b, d] of [[V(-19, 20, -14), V(-19, 19, -38), 4], [V(-19, 21, -26), V(6, 38, -38), 5], [V(19, 17, -2), V(19, 20, -26), 3]]) kit.chain(sag(a, b, d), .1, .1, dark);
  for (const s of [-1, 1]) { // collapsed serving rails
    kit.group([s * 15.4, 0, -4], [0, s * .5, s * .28], () => { for (const x of [-1, 0, 1]) kit.tube(V(x * .7, 1.6, -4), V(x * .7, 1.5, 4), .1, tin); for (const z of [-3.4, 0, 3.4]) for (const x of [-.8, .8]) kit.tube(V(x, 0, z), V(x, 1.6, z), .09, rust); });
  }
  for (let i = 0; i < 46; i++) { const s = i % 2 ? 1 : -1, z = between(-70, 6), x = s * between(14.4, 20); kit.knot(x, -.1, z, between(1.4, 4), between(.35, 1.1), between(1.6, 5), drift, between(0, 3)); }
  for (let i = 0; i < 60; i++) { const s = i % 2 ? 1 : -1; kit.box(s * between(13.6, 18.5), between(.05, .3), between(-46, 4), between(.3, 1.4), between(.15, .5), between(.3, 1.1), rnd() < .5 ? dark : rust, between(0, 3), between(-.4, .4)); }

  const tray = (at, turn, size) => kit.group(at, turn, () => { // a mess tray for giants
    kit.box(0, 0, 0, 6, .16, 4.2, tin);
    for (const z of [-2.1, 2.1]) kit.box(0, .3, z, 6.2, .6, .2, tin); for (const x of [-3, 3]) kit.box(x, .3, 0, .2, .6, 4.4, tin);
    kit.box(0, .25, .3, 5.9, .4, .18, tin); kit.box(-1, .25, -1, .18, .4, 2.6, tin); kit.box(1.1, .25, -1, .18, .4, 2.6, tin); kit.box(.6, .25, 1.2, .18, .4, 1.8, tin);
    kit.ball(-1.2, .05, 1.2, 1.4, .4, .7, drift); kit.ball(2, .05, -.9, .8, .35, 1, drift); kit.ball(-2, .05, -.9, .8, .3, .9, loaf);
  }, size);
  tray([-15.4, .5, -9], [.1, .5, .1], 1); tray([-16.4, 1, -6.6], [-.05, -.2, -.16], 1); tray([-14.6, .25, -14.5], [0, 1.2, .03], .85); tray([15.6, .5, -7.6], [.08, -.6, -.1], 1); tray([17, 1.1, -10], [0, .3, .3], .9); tray([14.8, .25, -2.4], [0, .2, 0], .8);
}
