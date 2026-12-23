// Lattice Scar: the last deck of a collapsed command tower, high over a glowing trench. There are no walls, only depth, and the fallen tower lies across the sky.
import * as THREE from 'three';
import { Kit, paint, lamp, mist, room, canvas, wrap, blot, mirror, damp, dome, flakes, sag, NOISE } from './kit.js';

const V = (...a) => new THREE.Vector3(...a);
const HAZE = 0x2a2239, BACK = -19; // BACK: where the deck breaks off

export function scar({ tex, dim }) {
  const kit = new Kit(55441), group = new THREE.Group(), m = palette(kit, dim);
  deck(kit, m); spine(kit, m); ruins(kit, m); kit.build(group);
  const bolts = storm(kit, group);
  mirror(group, damp(kit), { w: 60, d: 48, z: 6, gain: .58, seam: 6 });
  const sky = dome(group, HAZE, SKY, { flash: { value: 0 } }, 1), veil = trench(group);
  const fog = mist(group, kit, tex, { color: 0x8a5cd0, count: 40, near: 25, far: 46, alpha: [.05, .14] });
  const sparks = flakes(group, kit, { count: 260, color: [2.6, .9, 1.9], size: .075, box: [80, 34, 44], at: [0, -6, -32], drift: [.5, 1.5, .2], alpha: .9, add: true });
  const signal = m.signal.color.clone();
  let wait = 3, lit = 0;
  return {
    group, room: room([64, 44], 0x15111f, PANELS), fog: HAZE, dense: .0122,
    light: { key: [0xf3f0ff, 900, -4, 17, 20], rim: [[0xa566ff, 1700, 10, -5, -20], [0xb98cff, 760, -15, 15, -12]], sky: [0x6f688f, 0x4a2a7a, .7] },
    tick(dt, t, calm) {
      sky.t.value = veil.t.value = sparks.value = t; fog(dt);
      m.signal.color.copy(signal).multiplyScalar(.72 + .28 * Math.sin(t * 2.1) + (Math.sin(t * 9.7) > .93 ? .5 : 0));
      if (!calm && (wait -= dt) < 0) { wait = 3.5 + Math.random() * 6; lit = 1; const n = Math.random() * bolts.length | 0; bolts.forEach((b, i) => { b.visible = i === n; }); }
      lit = Math.max(0, lit - dt * 2.4); sky.flash.value = lit * lit * .8; // a soft glow behind the clouds, never a white screen
      if (lit < .45) for (const b of bolts) b.visible = false;
    },
    melt(k) { sky.melt.value = veil.melt.value = k; },
  };
}

const SKY = `
  float down = max(-v.y, 0.), back = max(-v.z, 0.);
  c = mix(vec3(.13, .075, .22), vec3(.03, .029, .05), smoothstep(0., .36, y));
  vec2 p = v.xz / (y + .17) * 1.15 + vec2(t * .012, t * .004); float k = fbm(p), edge = clamp((k - fbm(p + vec2(.07, .16))) * 5. + .4, 0., 1.);
  c = mix(c, mix(vec3(.014, .014, .026), vec3(.13, .115, .17) + vec3(.2, .08, .36) * (1. - smoothstep(0., .34, y)), edge), smoothstep(.3, .62, k) * smoothstep(0., .09, y) * .92);
  c += flash * vec3(.55, .5, .85) * smoothstep(.35, .8, k) * smoothstep(.02, .2, y) * smoothstep(.9, .3, length(v.xy - vec2(.38, .34)));
  c = mix(c, vec3(.42, .16, .82), exp(-abs(v.y) * 17.) * .38 * (.4 + .6 * back));
  c = mix(c, vec3(.2, .06, .42), smoothstep(0., .3, down));`;

const PANELS = [
  [0, -2, -29, 60, 7, 0x9b4dff, 6], [-29, -1, -6, 30, 5, 0x9b4dff, 3], [29, -1, -6, 30, 5, 0x9b4dff, 3], [0, 21, 0, 50, 50, 0x4c4766, .8],
  [-10, 17, -20, 26, 1.4, 0xf2e8ff, 9], [-12, 16, 16, 12, 5, 0xf6f2ff, 8], [15, 11, 20, 14, 4, 0xd6cdf0, 2.6], [0, -14, 0, 60, 60, 0x2c1c4a, 1],
];

const plates = ({ rnd, between }) => canvas(512, (g, S) => { // one deck plate
  g.fillStyle = '#74717c'; g.fillRect(0, 0, S, S);
  for (let i = 0; i < 700; i++) { g.strokeStyle = `rgba(${rnd() < .5 ? '40,38,48' : '170,168,184'},${between(.04, .16)})`; g.lineWidth = between(.6, 2); const y = rnd() * S, x = rnd() * S; g.beginPath(); g.moveTo(x, y); g.lineTo(x + between(20, 160), y + between(-3, 3)); g.stroke(); }
  for (let i = 0; i < 40; i++) blot(g, rnd() * S, rnd() * S, between(20, 110), rnd() < .7 ? '26,22,32' : '120,86,70', .4);
  g.strokeStyle = '#17151d'; g.lineWidth = 9; g.strokeRect(0, 0, S, S); g.strokeStyle = 'rgba(190,186,205,.5)'; g.lineWidth = 2; g.strokeRect(8, 8, S - 16, S - 16); g.fillStyle = '#23202b'; g.fillRect(S / 2 - 3, 0, 6, S);
  for (let i = 24; i < S; i += 58) for (const [x, y] of [[i, 22], [i, S - 22], [22, i], [S - 22, i]]) { g.fillStyle = '#26232e'; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); g.fillStyle = 'rgba(200,196,214,.6)'; g.fillRect(x - 2, y - 3, 3, 2); }
  g.fillStyle = '#2a2733'; g.fillRect(S * .66, S * .2, 74, 40); g.fillStyle = '#8b8896'; g.fillRect(S * .66 + 8, S * .2 + 16, 58, 6);
});

function palette(kit, dim) {
  const skin = plates(kit);
  return {
    deck: paint(0x5b5866, .55, .5, { map: skin }), steel: paint(0x6a6674, .35, .65, { emissive: 0x15121b }), hull: paint(0x8c8794, .25, .75, { map: skin, emissive: 0x3a3446, emissiveMap: skin }), dark: paint(0x1f1c28, .3, .8, { emissive: 0x08060d }), far: paint(0x2a2438, 0, 1, { emissive: 0x0e0a18 }),
    flesh: paint(0xb8616e, 0, .38, { emissive: 0x4a1c28 }), sinew: paint(0xd8949a, 0, .42, { emissive: 0x5a3038 }), cable: paint(0x15131b, .1, .6), signal: lamp(0xe6d2ff, 5 * Math.max(dim, .55)), violet: lamp(0x9a4dff, 4 * Math.max(dim, .5)),
  };
}

/** Plates of steel, whole where the mechs fight and torn along the back. */
function deck(kit, m) {
  const { rnd, between } = kit, P = 6;
  for (let i = -7; i <= 7; i++) for (let j = 0; j < 9; j++) {
    const x = i * P, z = 27 - j * P, last = j === 8, side = Math.abs(i) > 5; // the last row ends at z = -24
    if ((last || side && j > 4) && rnd() < .46) { if (rnd() < .6) kit.box(x + between(-1, 1), -1.6 - between(0, 1.4), z + 2, between(2, 4.4), .3, between(2, 4), m.hull, between(-.4, .4), between(-.4, .4), between(.3, .9)); continue; }
    const torn = last || side && j > 4;
    kit.box(x, -.5 - (torn ? between(0, .14) : 0), z + (torn ? between(0, .5) : 0), P - .05, 1, P - .05, m.deck, 0, torn ? between(-.02, .02) : 0, torn ? between(0, .05) : 0);
    kit.box(x, -1.5, z, P - .6, 1, P - .4, m.dark);
  }
  for (let i = -8; i <= 8; i++) { // girders and bars that stick out over the edge
    const x = i * 5 + between(-1, 1), z = BACK - 4; kit.beam(V(x, -1.4, z + 6), V(x + between(-.6, .6), between(-2.6, -1), z - between(1, 4.5)), .4, .8, m.steel);
    if (rnd() < .7) kit.chain([V(x + 1.6, -.3, z + 1), V(x + 1.7, .1, z - .8), V(x + 1.9 + between(-.4, .4), between(.7, 1.9), z - 1.6)], .07, .05, m.steel);
    if (Math.abs(x) > 12 && rnd() < .65) { kit.box(x, .6, z + 4.4, .16, 1.3, .16, m.steel, 0, between(-.3, .3)); kit.tube(V(x, 1.2, z + 4.4), V(x + between(2, 4), between(.6, 1.3), z + 4.2), .07, m.steel); }
  }
  for (const s of [-1, 1]) { // wreckage at the sides
    kit.box(s * 19, .8, -13, 5, 1.6, 3.4, m.hull, s * .4, s * .12); kit.box(s * 23, 1.6, -9, 3.6, 3.2, 3, m.hull, -.3); kit.truss(V(s * 16.4, .2, -17), V(s * 27, 5.4, -13), 1.5, m.steel); kit.box(s * 24, 2.2, -7.4, 1.2, .2, .1, m.violet);
    for (let k = 0; k < 9; k++) kit.box(s * between(14.4, 25), between(.1, .35), between(-18, -4), between(.4, 1.8), between(.2, .6), between(.4, 1.4), rnd() < .5 ? m.steel : m.hull, between(0, 3), between(-.4, .4));
    kit.chain([V(s * 15, .2, -15), V(s * 18, .3, -11), V(s * 21, .3, -13), V(s * 26, .4, -8)], .22, .16, m.cable); kit.chain([V(s * 16, .2, -18), V(s * 19, .3, -15.6), V(s * 24, .3, -16)], .3, .2, m.flesh);
  }
}

/** The upper half of the tower, fallen across the trench like a broken spine: a huge open lattice with tissue in its joints and one line that still carries a signal. */
function spine(kit, m) {
  const { rnd, between } = kit, A = V(-62, 37, -34), B = V(82, 17, -66), S = 9.5, N = 15, u = B.clone().sub(A), L = u.length(); u.divideScalar(L);
  const p = V().crossVectors(V(0, 1, 0), u).normalize(), q = V().crossVectors(u, p), edge = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const at = (k, i, r = 1) => A.clone().addScaledVector(u, L * k / N).addScaledVector(p, edge[i % 4][0] * S / 2 * r).addScaledVector(q, edge[i % 4][1] * S / 2 * r);
  for (let i = 0; i < 4; i++) {
    kit.beam(at(0, i), at(N, i), 1.15, 1.15, m.steel); kit.beam(at(0, i, 1.09), at(N, i, 1.09), .5, .5, m.hull);
    for (let k = 0; k < N; k++) {
      if (rnd() < .92) kit.beam(at(k + (i % 2), i), at(k + 1 - (i % 2), i + 1), .62, .9, m.steel);
      kit.beam(at(k, i), at(k, i + 1), .7, .9, m.steel); const j = at(k, i); kit.box(j.x, j.y, j.z, 1.9, 1.9, 1.9, m.dark, .4, -.1);
      if (rnd() < .3) kit.beam(at(k + .2, i, 1.05), at(k + .8, i, 1.05), .3, 2.6, m.hull);
      // tissue: knots on the joints, and strands that pull from beam to beam
      if (rnd() < .7) for (let n = 0; n < 4; n++) { const c = at(k + between(-.16, .16), i, between(.88, 1.03)); kit.knot(c.x + between(-.5, .5), c.y + between(-.9, .5), c.z, between(.5, 1.7), between(.4, .95), between(.6, 1.2), rnd() < .6 ? m.flesh : m.sinew, between(0, 3)); }
      for (let n = 0; n < 3; n++) if (rnd() < .62) { const a = at(k + between(0, .5), i), b = at(k + between(.4, 1.1), i + 1, between(.55, 1)), mid = a.clone().lerp(b, .5).add(V(0, -between(.2, 1.5), 0)); kit.chain([a, a.clone().lerp(mid, .55).add(V(0, -.2, 0)), mid, b], between(.24, .62), between(.1, .3), rnd() < .55 ? m.flesh : m.sinew); }
    }
  }
  let last = null; // the signal line, jagged like a nerve
  for (let k = 0; k <= N * 5; k++) { const c = A.clone().addScaledVector(u, L * k / (N * 5)).addScaledVector(p, between(-1.1, 1.1)).addScaledVector(q, between(-1.1, 1.1)); if (last) kit.tube(last, c, .17, m.signal); if (k % 5 === 0) for (let i = 0; i < 4; i++) if (rnd() < .6) kit.tube(c, at(k / 5, i, .9), .13, m.sinew); last = c; }
  for (let i = 0; i < 26; i++) { const k = between(1, N - 3), a = at(k, 0), b = at(k + between(1, 2.6), i % 2); kit.chain(sag(a, b, between(2, 7.5), 9), .2, .2, m.cable); }
  for (let i = 0; i < 34; i++) { const a = at(between(0, N), i % 2), l = between(1.5, 7); kit.chain([a, a.clone().add(V(between(-.3, .3), -l / 2, 0)), a.clone().add(V(between(-.6, .6), -l, 0))], .13, .05, i % 3 ? m.cable : m.flesh); }
}

/** Beyond the deck: the stump of the tower, and broken bridges at every height. */
function ruins(kit, m) {
  const { rnd, between } = kit;
  for (let i = 0; i < 15; i++) { const a = between(0, 6.283), r = between(0, 8), h = between(6, 25) * (1 - r / 16); kit.beam(V(4 + Math.sin(a) * r, -20, -78 + Math.cos(a) * r), V(4 + Math.sin(a) * r * 1.2, h, -78 + Math.cos(a) * r), between(1.4, 3), between(1.4, 3), m.far); }
  for (const [r, y, from, to] of [[15, 8, .6, 4.6], [21, 1, -1.9, 2.2], [11, 14, 2.4, 6]]) for (let k = 0, n = Math.round((to - from) * r / 3.4); k < n; k++) { // ramps that wound around it
    const at = q => { const a = from + (to - from) * q / n; return V(4 + Math.sin(a) * r, y + q / n * 5, -78 + Math.cos(a) * r); };
    kit.beam(at(k), at(k + 1), 3, .8, m.far); if (k % 2) kit.beam(at(k), at(k).add(V(0, -between(3, 9), 0)), .5, .5, m.far); for (const h of [.9, 1.6]) kit.beam(at(k).add(V(0, h, 0)), at(k + 1).add(V(0, h, 0)), .12, .12, m.far);
  }
  for (let i = 0; i < 5; i++) kit.box(4 + between(-5, 5), between(-4, 12), -69, between(.4, .8), between(3, 9), .3, m.violet);
  const bridge = (a, b, w) => { // it ends in the air
    kit.beam(a, b, w, .7, m.hull); kit.beam(a.clone().add(V(0, -1.6, 0)), b.clone().add(V(0, -1.2, 0)), w * .4, 1, m.steel); kit.rail(a.clone().add(V(0, .3, w / 2)), a.clone().lerp(b, .9).add(V(0, .3, w / 2)), m.steel, 2.4);
    for (let i = 0; i < 9; i++) { const p = a.clone().lerp(b, between(.35, 1)).add(V(0, -.6, between(-w, w) / 2)), l = between(1.6, 6); kit.chain([p, p.clone().add(V(between(-.4, .4), -l * .6, 0)), p.clone().add(V(between(-.8, .8), -l, 0))], .14, .05, rnd() < .7 ? m.steel : m.flesh); }
  };
  bridge(V(-56, 17, -40), V(-29, 14.5, -36), 4); bridge(V(-60, 5, -36), V(-31, 3.4, -33), 4.4); bridge(V(66, 9, -42), V(34, 6.4, -37), 4.4); bridge(V(60, 24, -44), V(38, 22.4, -42), 3.6); bridge(V(48, -3, -32), V(27, -2, -30), 4);
  for (let i = 0; i < 22; i++) { const x = between(-90, 90), z = between(-96, -60); if (Math.abs(x - 4) < 24) continue; const h = between(-4, 15); kit.beam(V(x, -30, z), V(x + between(-5, 5), h, z), between(2, 5), between(2, 5), m.far); if (rnd() < .6) kit.beam(V(x, h - 2, z), V(x + between(-14, 14), h - between(0, 6), z), 2.4, .8, m.far); }
}

/** Lightning far behind the clouds: a few bolts that are drawn once and shown now and then. */
function storm(kit, group) {
  const { between, rnd } = kit, light = lamp(0xcfc4ff, 3);
  return [[34, -96], [52, -88], [-30, -100], [16, -100]].map(([x, z]) => {
    const g = new THREE.Group(); g.visible = false;
    const fork = (p, n, r) => { for (let i = 0; i < n; i++) { const q = p.clone().add(V(between(-3.2, 3.2), -between(2, 4.6), 0)); kit.tube(p, q, r, light); if (rnd() < .3 && n > 4) fork(q, Math.floor(n / 2), r * .55); p = q; } };
    fork(V(x, 56, z), 11, .17); kit.build(g); group.add(g);
    return g;
  });
}

/** Burning mist that rises out of the trench, in three layers. */
function trench(group) {
  const u = { t: { value: 0 }, melt: { value: 0 } };
  for (const [z, w, h, y, k] of [[-31, 150, 20, -4, .36], [-52, 200, 30, -2, .46], [-88, 260, 40, 0, .6]]) {
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...u, size: { value: new THREE.Vector3(w, h, z) }, gain: { value: k } },
      vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec2 u; uniform float t, melt, gain; uniform vec3 size; ${NOISE}
        void main(){
          vec2 p = vec2(u.x * size.x, u.y * size.y) * .085 + size.z; p.y -= t * .22; float n = fbm(p + fbm(p * 1.7 + t * .05) * .9);
          float a = smoothstep(.95, .1, u.y + (.5 - n) * 1.5) * smoothstep(0., .12, u.x) * smoothstep(1., .88, u.x), hot = smoothstep(.5, .78, n) * smoothstep(.75, .15, u.y);
          vec3 c = mix(vec3(.2, .065, .46), vec3(.85, .42, 1.5), hot) * a * (.35 + n) * gain;
          gl_FragColor = vec4(mix(c, vec3(dot(c, vec3(.6))) * vec3(1.5, .3, .12), melt * .9), 1.);
        }` }));
    mesh.position.set(0, y, z); mesh.renderOrder = 1; group.add(mesh);
  }
  return u;
}
