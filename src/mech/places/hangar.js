// The hangar: a round bay with wet floor, steelwork, walkways and light shafts.
import * as THREE from 'three';
import { Kit, plain, mist, mirror, damp, glow, shaft, room } from './kit.js';

/** dim: how bright the lamps are, compared with the mech viewer. */
export function hangar({ tex, dim }) {
  const kit = new Kit(20261), g0 = new THREE.Group();
  steelwork(kit, dim); kit.build(g0);
  const base = new THREE.Mesh(new THREE.PlaneGeometry(76, 76), new THREE.MeshLambertMaterial({ color: 0x14181b }));
  base.rotation.x = -Math.PI / 2; base.receiveShadow = true; g0.add(base);
  mirror(g0, damp(kit));
  const light = glow([.55, .7, .9]), V = (...a) => new THREE.Vector3(...a);
  for (const [x, z, r] of [[-12.8, 0, 5], [12.8, -14, 5], [0, -14, 6], [12.8, 0, 4.5], [-12.8, -14, 5], [0, 14, 5]]) shaft(g0, light, V(x, 20.1, z), V(x, .1, z), 1, r); // under the roof lamps
  const drift = mist(g0, kit, tex, { color: 0x9fb2c4 });
  return { group: g0, room: room([60, 34], 0x0a0d10, PANELS), fog: 0x2b343c, dense: .0205, tick(dt, t) { light.uniforms.t.value = t; drift(dt); } };
}

const PANELS = [
  [-14, 15, 12, 12, 5, 0xffe2c0, 9], [16, 14, -10, 5, 14, 0xdbe5ea, 11], [-18, 11, -13, 4, 14, 0xdde6ea, 9], [0, 16, 0, 26, 2.2, 0xdfeaff, 8], [0, 16, 9, 26, 1.2, 0xdfeaff, 6],
  [20, 4, 14, 8, 2, 0xffb468, 4], [-22, 3, 2, 10, 1.2, 0xffa650, 4], [0, 5, 26, 30, 5, 0x9db4cc, 1.1], [0, -14, 0, 60, 60, 0x1a2026, 1],
];

function steelwork(kit, dim) {
  const plate = plating(kit), steel = new THREE.MeshStandardMaterial({ color: 0x20262c, metalness: .7, roughness: .55 }), dark = new THREE.MeshStandardMaterial({ color: 0x14181c, metalness: .5, roughness: .7 }), wall = new THREE.MeshStandardMaterial({ color: 0x4a555f, map: plate, emissive: 0x1d262d, emissiveMap: plate, metalness: .4, roughness: .7 });
  const yellow = new THREE.MeshStandardMaterial({ color: 0xb87d12, metalness: .2, roughness: .6, emissive: 0x6b4305, emissiveIntensity: .35 }), cold = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xdcebff).multiplyScalar(3.2) }), warm = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffa040).multiplyScalar(3) });
  for (const l of [cold, warm]) l.color.multiplyScalar(dim);
  plain(steel, dark, yellow);
  const { rnd, between } = kit, box = kit.box.bind(kit);
  const R = 27;
  for (let i = 0; i < 20; i++) { // lattice columns around the bay
    const a = i / 20 * Math.PI * 2, x = Math.sin(a) * R, z = Math.cos(a) * R, ry = a;
    const c = Math.cos(ry), s = Math.sin(ry);
    for (const [dx, dz] of [[-.8, -.5], [.8, -.5], [-.8, .5], [.8, .5]]) box(x + dx * c + dz * s, 12, z - dx * s + dz * c, .24, 24, .24, steel, ry);
    for (let y = 1; y < 24; y += 2) { box(x, y, z, 1.9, .14, .14, steel, ry); box(x, y + 1, z, 2.2, .12, .12, steel, ry, (y % 4 < 2 ? 1 : -1) * .75); }
    box(Math.sin(a + .157) * (R + 5), 12, Math.cos(a + .157) * (R + 5), 9.5, 26, .5, wall, a + .157);
    for (const q of [-1.6, -1.1, 1.3]) box(Math.sin(a + .157 + q * .03) * (R + 4.2), 12, Math.cos(a + .157 + q * .03) * (R + 4.2), .32, 24, .32, steel, a);
    for (const y of [3, 9.2, 15.4]) box(Math.sin(a + .157) * (R + 4.4), y, Math.cos(a + .157) * (R + 4.4), 9.4, .5, .7, steel, a + .157);
    if (i % 2) box(Math.sin(a) * (R - .8), between(3, 9), Math.cos(a) * (R - .8), between(.9, 2), .14, .12, rnd() < .55 ? warm : cold, ry);
    for (let k = 0; k < 3; k++) box(Math.sin(a + .157) * (R + 4), between(1, 20), Math.cos(a + .157) * (R + 4), between(.5, 1.7), .12, .2, rnd() < .5 ? warm : cold, a + .157);
    for (let k = 0; k < 4; k++) box(Math.sin(a + between(.05, .26)) * (R + 3.6), between(0, 16), Math.cos(a + between(.05, .26)) * (R + 3.6), between(1, 3), between(1, 5), between(1, 2), dark, a + .157);
  }
  for (const y of [5.4, 11.5]) for (let i = 0; i < 40; i++) { // walkways
    const a = i / 40 * Math.PI * 2, q = R - 2.2;
    box(Math.sin(a) * q, y, Math.cos(a) * q, 4.3, .16, 1.9, steel, a);
    for (const h of [.55, 1.1]) box(Math.sin(a) * (q - .95), y + h, Math.cos(a) * (q - .95), 4.2, .06, .06, yellow, a);
    box(Math.sin(a) * (q - .95), y + .55, Math.cos(a) * (q - .95), .07, 1.1, .07, yellow, a);
  }
  for (let i = -4; i <= 4; i++) { // roof trusses and lamps
    box(i * 6.4, 22, 0, .5, 1.1, 60, steel); box(i * 6.4, 20.6, 0, .3, .3, 60, steel);
    for (let z = -24; z < 25; z += 3) box(i * 6.4, 21.3, z, .14, 1.9, .14, steel, 0, .5);
    if (i % 2 === 0) for (const z of [-14, 0, 14]) box(i * 6.4, 20.2, z, 3.2, .16, .7, cold);
  }
  for (const [x, z, h] of [[-17, 9, 2.2], [-19, 6, 3.1], [18, 10, 2.4], [19.5, 5, 1.6], [16, -14, 3.4], [-15, -16, 2.7], [-13, 17, 1.4]]) {
    box(x, h / 2, z, 3.4, h, 2.2, dark, between(-.5, .5)); box(x, h + .1, z, 3.5, .2, 2.3, steel, between(-.1, .1));
  }
  // overhead gantry crane, hanging cables and lit bay doors, for depth
  for (const z of [-9, -7.4]) box(0, 19, z, 58, .9, .35, yellow);
  box(7, 17.8, -8.2, 3.4, 1.9, 2.6, dark);
  for (let i = 0; i < 26; i++) { const a = between(0, 6.283), q = between(20, 26), h = between(3, 12); box(Math.sin(a) * q, 22 - h / 2, Math.cos(a) * q, .07, h, .07, dark); }
  for (let i = 0; i < 9; i++) { // lamps low on the walls: these are what the wet floor picks up
    const a = i / 9 * Math.PI * 2 + .3, q = R - .4;
    box(Math.sin(a) * q, 3.4, Math.cos(a) * q, .16, 1.7, .16, i % 3 ? warm : cold, a);
    box(Math.sin(a + .06) * q, 3.4, Math.cos(a + .06) * q, .16, 1.7, .16, i % 3 ? warm : cold, a);
  }
}

/** Panel lines, rivets, stains and rust runs for the big flat walls. */
function plating({ rnd }) {
  const S = 1024, c = Object.assign(document.createElement('canvas'), { width: S, height: S }), g = c.getContext('2d');
  g.fillStyle = '#8b9197'; g.fillRect(0, 0, S, S);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 4; ) {
    const w = rnd() < .4 ? 2 : 1, k = 105 + rnd() * 70 | 0, X = x * 256, Y = y * 128;
    g.fillStyle = `rgb(${k},${k + 4},${k + 9})`; g.fillRect(X, Y, w * 256, 128);
    g.strokeStyle = '#1c2024'; g.lineWidth = 7; g.strokeRect(X, Y, w * 256, 128);
    g.fillStyle = '#d0d6dc'; g.fillRect(X + 5, Y + 5, w * 256 - 10, 2);
    g.fillStyle = '#2a2f34'; for (let i = 18; i < w * 256; i += 30) { g.fillRect(X + i, Y + 14, 5, 5); g.fillRect(X + i, Y + 108, 5, 5); }
    if (rnd() < .3) { g.fillStyle = '#343a40'; for (let i = 0; i < 6; i++) g.fillRect(X + 60, Y + 34 + i * 10, w * 256 - 120, 5); }
    x += w;
  }
  for (let i = 0; i < 70; i++) { const x = rnd() * S, y = rnd() * S, h = 60 + rnd() * 260, q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, 'rgba(38,26,18,.55)'); q.addColorStop(1, 'rgba(38,26,18,0)'); g.fillStyle = q; g.fillRect(x, y, 4 + rnd() * 26, h); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
