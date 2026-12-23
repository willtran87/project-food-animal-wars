// Building blocks for places. Everything that shares a shape and a material is drawn in one go.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';

const V = (...a) => new THREE.Vector3(...a), UP = V(0, 1, 0), SIDE = V(1, 0, 0);
const blank = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blank.needsUpdate = true;

/** Materials without a picture get a white one, so that they share the walls' shader. */
export const plain = (...mats) => { for (const m of mats) m.map = m.emissiveMap = blank; return mats[0]; };
export const paint = (color, metalness, roughness, more) => new THREE.MeshStandardMaterial({ color, metalness, roughness, map: blank, emissiveMap: blank, ...more });
export const lamp = (color, k) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k) });

export class Kit {
  constructor(seed) {
    this.rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    this.between = (a, b) => a + (b - a) * this.rnd();
    this.sets = new Map();
    this.cube = new THREE.BoxGeometry(1, 1, 1); this.drum = new THREE.CylinderGeometry(1, 1, 1, 20); this.lump = new THREE.IcosahedronGeometry(1, 2);
    this.funnel = new THREE.CylinderGeometry(1, .2, 1, 20); this.spike = new THREE.CylinderGeometry(1, .02, 1, 8); // wide at the top
    this.knob = new THREE.SphereGeometry(1, 22, 14); // an uneven lump, for tissue, snow, ash and bread
    const at = this.knob.attributes.position, p = V();
    for (let i = 0; i < at.count; i++) { p.fromBufferAttribute(at, i); p.multiplyScalar(1 + .13 * Math.sin(p.x * 4.1 + 1) * Math.sin(p.y * 3.7 + 2) + .1 * Math.sin(p.z * 5.3 + p.x * 3) + .05 * Math.sin(p.y * 9 + p.z * 7)); at.setXYZ(i, p.x, p.y, p.z); }
    this.knob.computeVertexNormals();
    this.frame = null;
  }
  put(geo, m, at, turn, size) {
    if (!this.sets.has(m)) this.sets.set(m, new Map());
    const shapes = this.sets.get(m);
    if (!shapes.has(geo)) shapes.set(geo, []);
    const m4 = new THREE.Matrix4().compose(at, turn, size);
    shapes.get(geo).push(this.frame ? m4.premultiply(this.frame) : m4);
  }
  /** Whatever fill() adds is moved and turned as one piece. */
  group([x, y, z], [rx, ry, rz], fill, size = 1) {
    const outer = this.frame, own = new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(size, size, size));
    this.frame = outer ? own.premultiply(outer) : own; fill(); this.frame = outer;
  }
  box(x, y, z, w, h, d, m, ry = 0, rz = 0, rx = 0) { this.put(this.cube, m, V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(w, h, d)); }
  can(x, y, z, r, h, m, rz = 0, rx = 0) { this.put(this.drum, m, V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, 0, rz)), V(r, h, r)); }
  ball(x, y, z, w, h, d, m, ry = 0) { this.put(this.lump, m, V(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), V(w, h, d)); }
  knot(x, y, z, w, h, d, m, ry = 0) { this.put(this.knob, m, V(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), V(w, h, d)); }
  /** A funnel, or with `spike` a thorn: wide at the top. d: its depth, if it is not round. */
  cone(x, y, z, r, h, m, { rz = 0, rx = 0, ry = 0, d = r, geo = this.funnel } = {}) { this.put(geo, m, V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(r, h, d)); }
  /** A pipe or cable from a to b. */
  tube(a, b, r, m) { const d = b.clone().sub(a), l = d.length(); this.put(this.drum, m, a.clone().lerp(b, .5), new THREE.Quaternion().setFromUnitVectors(UP, d.divideScalar(l)), V(r, l, r)); }
  /** A girder from a to b. */
  beam(a, b, w, h, m) {
    const u = b.clone().sub(a), l = u.length(); u.divideScalar(l);
    const s = V().crossVectors(Math.abs(u.y) > .9 ? SIDE : UP, u).normalize(), t = V().crossVectors(u, s);
    this.put(this.cube, m, a.clone().lerp(b, .5), new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(s, t, u)), V(w, h, l));
  }
  /** A lattice girder from a to b, s wide. */
  truss(a, b, s, m, step = s * 1.25, t = s * .11) {
    const u = b.clone().sub(a), l = u.length(), n = Math.max(1, Math.round(l / step)); u.divideScalar(l);
    const p = V().crossVectors(Math.abs(u.y) > .9 ? SIDE : UP, u).normalize(), q = V().crossVectors(u, p);
    const edge = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => p.clone().multiplyScalar(i * s / 2).addScaledVector(q, j * s / 2)), at = (i, k) => a.clone().addScaledVector(u, l * k / n).add(edge[i % 4]);
    for (let i = 0; i < 4; i++) {
      this.beam(at(i, 0), at(i, n), t, t, m);
      for (let k = 0; k < n; k++) { this.beam(at(i + k % 2, k), at(i + 1 - k % 2, k + 1), t * .6, t * .6, m); this.beam(at(i, k), at(i + 1, k), t * .6, t * .6, m); }
    }
  }
  /** Pipes through all points, thinner towards the end, with rounded joints if they are thick enough to show. */
  chain(points, from, to, m) {
    const size = i => from + (to - from) * i / (points.length - 1);
    for (let i = 1; i < points.length; i++) {
      const k = (size(i - 1) + size(i)) / 2, p = points[i];
      this.tube(points[i - 1], p, k, m); if (k > .12) this.ball(p.x, p.y, p.z, k, k, k, m);
    }
  }
  /** A railing from a to b. */
  rail(a, b, m, step = 3) {
    const up = (p, y) => p.clone().setY(p.y + y), n = Math.max(1, Math.round(a.distanceTo(b) / step));
    for (const y of [.6, 1.2]) this.tube(up(a, y), up(b, y), .05, m);
    for (let i = 0; i <= n; i++) { const p = a.clone().lerp(b, i / n); this.box(p.x, p.y + .6, p.z, .09, 1.2, .09, m); }
  }
  build(group) {
    for (const [m, shapes] of this.sets) for (const [geo, list] of shapes) {
      const mesh = new THREE.InstancedMesh(geo, m, list.length);
      list.forEach((x, i) => mesh.setMatrixAt(i, x));
      mesh.receiveShadow = !m.isMeshBasicMaterial;
      group.add(mesh);
    }
    this.sets.clear();
  }
}

/** Low haze that drifts around the middle. Returns a function that moves it. */
export function mist(group, { rnd, between }, tex, { color, count = 46, near = 7, far = 25, alpha = [.025, .075] }) {
  const all = [];
  for (let i = 0; i < count; i++) {
    const a = rnd() * 6.283, r = between(near, far), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color, opacity: between(...alpha), depthWrite: false, fog: true }));
    s.position.set(Math.sin(a) * r, between(.3, 2.6), Math.cos(a) * r); s.scale.set(between(8, 17), between(2.5, 6), 1);
    s.userData = { a, r, w: between(-.012, .012) };
    group.add(s); all.push(s);
  }
  return dt => { for (const s of all) { const u = s.userData; u.a += u.w * dt; s.position.x = Math.sin(u.a) * u.r; s.position.z = Math.cos(u.a) * u.r; } };
}

/** Points along a cable that hangs between a and b. */
export const sag = (a, b, drop, n = 10) => Array.from({ length: n + 1 }, (_, i) => a.clone().lerp(b, i / n).add(V(0, -4 * drop * (i / n) * (1 - i / n), 0)));

/** What metal reflects in a place: a big box with bright panels, all facing the middle. A panel: position, width, height, colour, strength. */
export function room([w, h], base, panels) {
  const s = new THREE.Scene(), add = (geo, color, k = 1) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), side: THREE.DoubleSide })); s.add(m); return m; };
  add(new THREE.BoxGeometry(w, h, w), base);
  for (const [x, y, z, pw, ph, color, k] of panels) { const m = add(new THREE.PlaneGeometry(pw, ph), color, k); m.position.set(x, y, z); m.lookAt(0, 3, 0); }
  return s;
}

/** Dry ground that takes shadows. tile: how many units one picture covers. */
export function ground(group, map, { w, d = w, z = 0, tile = w, roughness = .9, metalness = 0, glow = 0 }) {
  map.wrapS = map.wrapT = THREE.RepeatWrapping; map.repeat.set(w / tile, d / tile); map.anisotropy = 8;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map, emissiveMap: map, emissive: glow, roughness, metalness }));
  mesh.rotation.x = -Math.PI / 2; mesh.position.z = z; mesh.receiveShadow = true;
  group.add(mesh);
}

/** A picture drawn once. */
export function canvas(size, draw) {
  const c = Object.assign(document.createElement('canvas'), { width: size, height: size }); draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
/** Soft blots, cracks or stains that cross the edges, so that the picture can repeat. paint(x, y) draws one. */
export const wrap = (x, y, r, size, paint) => { for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) if (x + dx > -r && x + dx < size + r && y + dy > -r && y + dy < size + r) paint(x + dx, y + dy); };
export function blot(g, x, y, r, color, alpha) { // color: 'r,g,b'
  const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${color},${alpha})`); q.addColorStop(1, `rgba(${color},0)`);
  g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2);
}

/** Reflections on a floor, sharper where the green of `wet` is dark. seam: the size of the floor's plates, or 0. */
export function mirror(group, wet, { w = 76, d = w, z = 0, gain = 1, seam = 7.6, dry = [.46, .74] } = {}) {
  const mesh = new Reflector(new THREE.PlaneGeometry(w, d), { textureWidth: 1024, textureHeight: 1024, clipBias: .002, multisample: 0,
    shader: {
      name: 'Wet', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, wet: { value: null }, gain: { value: gain }, plate: { value: seam || 1e6 }, range: { value: null } },
      vertexShader: `uniform mat4 textureMatrix; varying vec4 vR; varying vec3 vW; void main(){ vR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `uniform sampler2D tDiffuse, wet; uniform float gain, plate; uniform vec2 range; varying vec4 vR; varying vec3 vW;
        void main(){
          vec2 g = vW.xz; float w = texture2D(wet, g / 15.2).g, f = texture2D(wet, g / 3.1).g;
          float dry = smoothstep(range.x, range.y, w * .75 + f * .25);
          vec2 p = vR.xy / vR.w + (f - .5) * .012;
          float b = .0015 + dry * .011; vec3 c = vec3(0.);
          for (int i = 0; i < 12; i++) { float a = float(i) * 2.4, r = sqrt(float(i) + .5) * .29; c += texture2D(tDiffuse, p + vec2(cos(a) * .55, sin(a) * 1.9) * r * b).rgb; }
          vec3 v = normalize(cameraPosition - vW); float fr = pow(1. - max(v.y, 0.), 3.2);
          float d = length(cameraPosition - vW);
          vec2 j = abs(fract(g / plate) - .5); float seam = smoothstep(.4975, .499, max(j.x, j.y));
          c = max(c / 12. - vec3(.012, .015, .018), 0.);
          gl_FragColor = vec4(c * mix(1.3, .5, dry) * (.3 + .85 * fr) * exp(-d * .012) * (1. - seam * .8) * gain, 1.);
        }` } });
  mesh.material.uniforms.wet.value = wet; mesh.material.uniforms.range.value = new THREE.Vector2(...dry); // set afterwards: the reflector copies what it is given
  mesh.material.blending = THREE.AdditiveBlending; mesh.material.transparent = true; mesh.material.depthWrite = false;
  mesh.rotation.x = -Math.PI / 2; mesh.position.set(0, .012, z);
  group.add(mesh);
}
/** Damp patches for `mirror`. */
export function damp({ rnd }) {
  const t = canvas(1024, g => {
    g.fillStyle = '#8c8c8c'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 900; i++) { const x = rnd() * 1024, y = rnd() * 1024, r = 14 + rnd() * 95, k = rnd() < .5 ? 0 : 255; wrap(x, y, r, 1024, (u, v) => blot(g, u, v, r, `${k},${k},${k}`, .11)); }
  });
  t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  return t;
}

/** Light that can be seen in the air. Returns a material for `shaft`. */
export const glow = (color, gain = .085, fade = 1.6) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, color: { value: new THREE.Color(...color) }, gain: { value: gain }, fade: { value: fade } },
  vertexShader: 'varying vec2 u; varying vec3 n, v; void main(){ u = uv; n = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.); v = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
  fragmentShader: 'varying vec2 u; varying vec3 n, v; uniform float t, gain, fade; uniform vec3 color; void main(){ float e = pow(clamp(abs(dot(normalize(n), normalize(v))), 1e-4, 1.), 2.2); float k = .85 + .15 * sin(u.x * 30. + t * .3); gl_FragColor = vec4(color * e * k * pow(clamp(u.y, 1e-4, 1.), fade) * gain, 1.); }' });
/** A shaft of light from a, r0 wide, to b, r1 wide. */
export function shaft(group, material, a, b, r0, r1) {
  const d = a.clone().sub(b), l = d.length(), c = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, l, 40, 1, true).translate(0, -l / 2, 0), material);
  c.position.copy(a); c.quaternion.setFromUnitVectors(UP, d.divideScalar(l)); c.renderOrder = 2;
  group.add(c);
  return c;
}

export const NOISE = `
  float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
  float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * noise(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p; a *= .5; } return s; }`;
/** An open sky. body: GLSL that sets the colour c from the direction v and its height y. low: how far below the horizon it goes on, as a part of the whole circle. */
export function dome(group, haze, body, uniforms = {}, low = .54) {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { t: { value: 0 }, melt: { value: 0 }, haze: { value: new THREE.Color(haze) }, ...uniforms },
    vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 d; uniform float t, melt; uniform vec3 haze; ${Object.entries(uniforms).map(([k, u]) => `uniform ${u.value.isVector3 ? 'vec3' : 'float'} ${k};`).join(' ')} ${NOISE}
      void main(){ vec3 v = normalize(d), c = haze; float y = max(v.y, 0.); ${body}
        gl_FragColor = vec4(mix(c, vec3(dot(c, vec3(.4))) * vec3(1.5, .2, .1), melt * .8), 1.); }` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(110, 48, 32, 0, Math.PI * 2, 0, Math.PI * low), m);
  mesh.renderOrder = -1; mesh.frustumCulled = false;
  group.add(mesh);
  return m.uniforms;
}

/** A fire on a plane that faces the camera's side. Returns a material for `flame`. */
export const burning = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } },
  vertexShader: 'varying vec2 u; varying float s; void main(){ u = uv; s = modelMatrix[3].x * 3.7 + modelMatrix[3].z; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `varying vec2 u; varying float s; uniform float t; ${NOISE}
    void main(){
      float n = fbm(vec2(u.x * 3.4 + s, u.y * 2.6 - t * 1.9)), m = fbm(vec2(u.x * 7. - s, u.y * 5. - t * 3.1)), x = abs(u.x - .5 + (n - .5) * .55 * u.y) * 2.;
      float a = smoothstep(.62 * (1. - u.y * .72), .06, x + (m - .4) * .5 * (.3 + u.y)) * smoothstep(1., .35, u.y + n * .35) * smoothstep(0., .06, u.y);
      gl_FragColor = vec4(mix(vec3(1.5, .22, .02), vec3(4.4, 2.2, .6), smoothstep(.35, .95, a)) * a, 1.);
    }` });
export function flame(group, material, x, y, z, w, h) { const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material); mesh.position.set(x, y + h / 2, z); mesh.renderOrder = 2; group.add(mesh); }

/** Ash, frost or embers that fill a box and drift for ever. Returns the uniform that holds the time. */
export function flakes(group, { rnd }, { count, color, size, box: [w, h, d], at: [x, y, z] = [0, 0, 0], drift: [vx, vy, vz], alpha = .7, add = false }) {
  const at = new Float32Array(count * 3), odd = new Float32Array(count), t = { value: 0 };
  for (let i = 0; i < count; i++) { at.set([rnd() * w, rnd() * h, rnd() * d], i * 3); odd[i] = rnd(); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(at, 3)); geo.setAttribute('odd', new THREE.BufferAttribute(odd, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { t, color: { value: new THREE.Color(...color) }, size: { value: size }, alpha: { value: alpha }, box: { value: V(w, h, d) }, drift: { value: V(vx, vy, vz) } },
    vertexShader: `attribute float odd; uniform float t, size; uniform vec3 box, drift; varying float a;
      void main(){ vec3 p = mod(position + drift * t * (.6 + .8 * odd) + vec3(sin(t * .7 + odd * 40.), 0., cos(t * .6 + odd * 70.)) * .6, box) ; a = smoothstep(0., .12, p.y / box.y) * smoothstep(1., .85, p.y / box.y) * (.4 + .6 * odd);
        vec4 q = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * q; gl_PointSize = max(1., size * (.5 + odd) * projectionMatrix[1][1] * 450. / -q.z); a *= smoothstep(3., 9., -q.z); }`,
    fragmentShader: 'uniform vec3 color; uniform float alpha; varying float a; void main(){ float r = length(gl_PointCoord - .5); gl_FragColor = vec4(color, a * alpha * smoothstep(.5, .1, r)); }' });
  const all = new THREE.Points(geo, m); all.position.set(x - w / 2, y, z - d / 2); all.frustumCulled = false; all.renderOrder = 3;
  group.add(all);
  return t;
}
