// The hangar: wet floor with reflections, steelwork, light shafts, drifting haze, and one-shot effects.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';

const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(20261);
const between = (a, b) => a + (b - a) * rnd();

function puff() {
  const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.35, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

export class Hangar {
  constructor(scene, renderer) {
    this.scene = scene;
    this.t = 0;
    this.live = [];
    scene.background = new THREE.Color(0x2b343c);
    scene.fog = new THREE.FogExp2(0x2b343c, .0205);
    this.build();
    this.lights();
    // reflections in metal and wet surfaces come from the hangar itself
    const env = new THREE.PMREMGenerator(renderer), room = this.softbox();
    scene.environment = env.fromScene(room).texture;
    scene.environmentIntensity = .42;
    this.floor();
    this.haze();
  }

  softbox() {
    const s = new THREE.Scene();
    const add = (x, y, z, w, h, c, k) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 3, 0); s.add(m);
    };
    s.add(new THREE.Mesh(new THREE.BoxGeometry(60, 34, 60), new THREE.MeshBasicMaterial({ color: 0x0a0d10, side: THREE.DoubleSide })));
    add(-14, 15, 12, 12, 5, 0xffe2c0, 9); add(16, 14, -10, 5, 14, 0xdbe5ea, 11); add(-18, 11, -13, 4, 14, 0xdde6ea, 9);
    add(0, 16, 0, 26, 2.2, 0xdfeaff, 8); add(0, 16, 9, 26, 1.2, 0xdfeaff, 6); add(20, 4, 14, 8, 2, 0xffb468, 4); add(-22, 3, 2, 10, 1.2, 0xffa650, 4); add(0, 5, 26, 30, 5, 0x9db4cc, 1.1);
    add(0, -14, 0, 60, 60, 0x1a2026, 1);
    return s;
  }

  build() {
    const plate = this.plating(), g = new THREE.Group(), steel = new THREE.MeshStandardMaterial({ color: 0x20262c, metalness: .7, roughness: .55 }), dark = new THREE.MeshStandardMaterial({ color: 0x14181c, metalness: .5, roughness: .7 }), wall = new THREE.MeshStandardMaterial({ color: 0x4a555f, map: plate, emissive: 0x1d262d, emissiveMap: plate, metalness: .4, roughness: .7 });
    const yellow = new THREE.MeshStandardMaterial({ color: 0xb87d12, metalness: .2, roughness: .6, emissive: 0x6b4305, emissiveIntensity: .35 }), cold = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xdcebff).multiplyScalar(3.2) }), warm = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffa040).multiplyScalar(3) });
    this.lamps = [cold, warm];
    const blank = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blank.needsUpdate = true;
    for (const m of [steel, dark, yellow]) m.map = m.emissiveMap = blank; // so that they share the walls' shader
    const sets = new Map(), M = new THREE.Matrix4();
    const box = (x, y, z, w, h, d, m, ry = 0, rz = 0) => {
      if (!sets.has(m)) sets.set(m, []);
      sets.get(m).push(M.clone().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, rz)), new THREE.Vector3(w, h, d)));
    };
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
    const cube = new THREE.BoxGeometry(1, 1, 1);
    for (const [m, list] of sets) {
      const I = new THREE.InstancedMesh(cube, m, list.length);
      list.forEach((x, i) => I.setMatrixAt(i, x));
      I.receiveShadow = !m.isMeshBasicMaterial;
      g.add(I);
    }
    this.scene.add(g);
  }

  /** Panel lines, rivets, stains and rust runs for the big flat walls. */
  plating() {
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

  lights() {
    const spot = (c, k, x, y, z, a, shadow) => {
      const l = new THREE.SpotLight(c, k, 70, a, .55, 1.6);
      l.position.set(x, y, z); l.target.position.set(0, 4, 0);
      if (shadow) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 4; l.shadow.camera.far = 45; l.shadow.bias = -.0004; l.shadow.normalBias = .03; }
      this.scene.add(l, l.target);
      return l;
    };
    this.key = spot(0xffe9cf, 580, -11, 17, 14, .62, true);
    this.rim = [spot(0xe2e8ea, 560, 13, 17, -12, .6, true), spot(0xe6eaea, 400, -15, 13, -12, .6, false)];
    // muzzle flash and reactor glow exist from the start: adding a light later would rebuild every shader
    this.flash = new THREE.PointLight(0xffa040, 0, 40, 1.5);
    this.glow = new THREE.PointLight(0xff8a1e, 0, 9, 1.8);
    this.scene.add(this.flash, this.glow);
    this.sky = new THREE.HemisphereLight(0xb9bebf, 0x1d1a17, .5);
    this.scene.add(this.sky);
  }

  floor() {
    const c = Object.assign(document.createElement('canvas'), { width: 1024, height: 1024 }), g = c.getContext('2d');
    g.fillStyle = '#8c8c8c'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 900; i++) { // damp patches wrap around, so the tile repeats cleanly
      const x = rnd() * 1024, y = rnd() * 1024, r = 14 + rnd() * 95, k = rnd() < .5 ? 0 : 255;
      for (const dx of [-1024, 0, 1024]) for (const dy of [-1024, 0, 1024]) {
        if (x + dx < -r || x + dx > 1024 + r || y + dy < -r || y + dy > 1024 + r) continue;
        const q = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
        q.addColorStop(0, `rgba(${k},${k},${k},.11)`); q.addColorStop(1, `rgba(${k},${k},${k},0)`);
        g.fillStyle = q; g.fillRect(x + dx - r, y + dy - r, r * 2, r * 2);
      }
    }
    const wet = new THREE.CanvasTexture(c);
    wet.wrapS = wet.wrapT = THREE.RepeatWrapping; wet.repeat.set(5, 5); wet.anisotropy = 8;
    const base = new THREE.Mesh(new THREE.PlaneGeometry(76, 76), new THREE.MeshLambertMaterial({ color: 0x14181b }));
    base.rotation.x = -Math.PI / 2; base.receiveShadow = true;
    this.scene.add(base);
    const mirror = new Reflector(new THREE.PlaneGeometry(76, 76), { textureWidth: 1024, textureHeight: 1024, clipBias: .002, multisample: 0,
      shader: {
        name: 'Wet', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, wet: { value: wet } },
        vertexShader: `uniform mat4 textureMatrix; varying vec4 vR; varying vec3 vW; void main(){ vR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
        fragmentShader: `uniform sampler2D tDiffuse, wet; varying vec4 vR; varying vec3 vW;
          void main(){
            vec2 g = vW.xz; float w = texture2D(wet, g / 15.2).g, f = texture2D(wet, g / 3.1).g;
            float dry = smoothstep(.46, .74, w * .75 + f * .25);
            vec2 p = vR.xy / vR.w + (f - .5) * .012;
            float b = .0015 + dry * .011; vec3 c = vec3(0.);
            for (int i = 0; i < 12; i++) { float a = float(i) * 2.4, r = sqrt(float(i) + .5) * .29; c += texture2D(tDiffuse, p + vec2(cos(a) * .55, sin(a) * 1.9) * r * b).rgb; }
            vec3 v = normalize(cameraPosition - vW); float fr = pow(1. - max(v.y, 0.), 3.2);
            float d = length(cameraPosition - vW);
            vec2 j = abs(fract(g / 7.6) - .5); float seam = smoothstep(.4975, .499, max(j.x, j.y));
            c = max(c / 12. - vec3(.012, .015, .018), 0.);
            gl_FragColor = vec4(c * mix(1.3, .5, dry) * (.3 + .85 * fr) * exp(-d * .012) * (1. - seam * .8), 1.);
          }` } });
    mirror.material.blending = THREE.AdditiveBlending; mirror.material.transparent = true; mirror.material.depthWrite = false;
    mirror.rotation.x = -Math.PI / 2; mirror.position.y = .012;
    this.mirror = mirror;
    this.scene.add(mirror);
  }

  haze() {
    this.tex = puff();
    // shafts under the roof lamps
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } },
      vertexShader: 'varying vec2 u; varying vec3 n, v; void main(){ u = uv; n = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.); v = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
      fragmentShader: 'varying vec2 u; varying vec3 n, v; uniform float t; void main(){ float e = pow(clamp(abs(dot(normalize(n), normalize(v))), 1e-4, 1.), 2.2); float k = .85 + .15 * sin(u.x * 30. + t * .3); gl_FragColor = vec4(vec3(.55, .7, .9) * e * k * pow(clamp(u.y, 1e-4, 1.), 1.6) * .085, 1.); }' });
    this.shafts = m;
    for (const [x, z, r] of [[-12.8, 0, 5], [12.8, -14, 5], [0, -14, 6], [12.8, 0, 4.5], [-12.8, -14, 5], [0, 14, 5]]) {
      const c = new THREE.Mesh(new THREE.CylinderGeometry(1, r, 20, 40, 1, true), m);
      c.position.set(x, 10.1, z); c.renderOrder = 2;
      this.scene.add(c);
    }
    // low mist
    this.mist = [];
    for (let i = 0; i < 46; i++) {
      const a = rnd() * 6.283, r = between(7, 25), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.tex, color: 0x9fb2c4, opacity: between(.025, .075), depthWrite: false, fog: true }));
      s.position.set(Math.sin(a) * r, between(.3, 2.6), Math.cos(a) * r); s.scale.set(between(8, 17), between(2.5, 6), 1);
      s.userData = { a, r, w: between(-.012, .012) };
      this.scene.add(s); this.mist.push(s);
    }
  }

  /** A sprite that grows, drifts and fades. */
  puff(p, { color = 0xb9b2a6, size = 1, grow = 3, life = 1.4, alpha = .3, v = new THREE.Vector3(), add = false } = {}) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.tex, color, opacity: alpha, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, rotation: Math.random() * 6 }));
    s.position.copy(p); s.scale.setScalar(size);
    this.scene.add(s);
    this.live.push({ s, t: 0, life, size, grow, alpha, v });
  }

  steam(p, v) { this.puff(p, { color: 0xd8d2c8, size: .3, grow: 5, life: 1.9, alpha: .13, v }); }

  dust(p) {
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * 6.283 + Math.random() * .4;
      this.puff(new THREE.Vector3(p.x + Math.sin(a) * 1.9, .25, p.z + Math.cos(a) * 1.9), { size: .8, grow: 2.6, life: 1.3, alpha: .13, v: new THREE.Vector3(Math.sin(a) * 2.6, .5, Math.cos(a) * 2.6) });
    }
  }

  /** Muzzle flash and smoke; with a tracer that flies off unless the caller draws its own. hue: fire, juice or cold. */
  shot(p, d, tracer = true, hue = 'fire') {
    const hot = (r, g, b) => hue === 'juice' ? new THREE.Color(r, g * .3, b * 1.6) : hue === 'cold' ? new THREE.Color(b * .6, r * .8, r) : new THREE.Color(r, g, b);
    const l = this.flash;
    l.position.copy(p).addScaledVector(d, .8); l.intensity = 320;
    this.puff(p.clone().addScaledVector(d, .5), { color: hot(5, 2.6, .8), size: 2.1, grow: 1.5, life: .12, alpha: 1, add: true });
    for (let i = 1; i < 6; i++) this.puff(p.clone().addScaledVector(d, i * .62), { color: hot(4, 1.7, .35), size: 1.8 - i * .2, grow: 1.6, life: .1 + i * .02, alpha: .9, add: true });
    for (let i = 0; i < 16; i++) this.puff(p, { color: 0x9a938a, size: .7, grow: 6, life: 1.2 + Math.random() * 1.6, alpha: .2, v: d.clone().multiplyScalar(2 + Math.random() * 9).add(new THREE.Vector3(Math.random() - .5, Math.random() * .8, Math.random() - .5).multiplyScalar(2)) });
    if (!tracer) return;
    const m = new THREE.Mesh(new THREE.CylinderGeometry(.09, .16, 3.4, 8), new THREE.MeshBasicMaterial({ color: hot(9, 4.4, 1.1), fog: false }));
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); m.position.copy(p).addScaledVector(d, 2);
    this.scene.add(m);
    this.live.push({ m, t: 0, life: .5, v: d.clone().multiplyScalar(120) });
  }

  tick(dt) {
    this.t += dt; this.shafts.uniforms.t.value = this.t;
    this.flash.intensity *= Math.exp(-dt * 16);
    for (const s of this.mist) { const u = s.userData; u.a += u.w * dt; s.position.x = Math.sin(u.a) * u.r; s.position.z = Math.cos(u.a) * u.r; }
    this.live = this.live.filter(e => {
      e.t += dt;
      const k = e.t / e.life, o = e.s || e.m;
      if (k >= 1) { this.scene.remove(o); o.material.dispose(); return false; }
      o.position.addScaledVector(e.v, dt);
      if (e.s) { e.v.multiplyScalar(Math.exp(-dt * 2.4)); o.scale.setScalar(e.size * (1 + e.grow * Math.sqrt(k))); o.material.opacity = e.alpha * (1 - k) ** 1.5; }
      return true;
    });
  }
}
