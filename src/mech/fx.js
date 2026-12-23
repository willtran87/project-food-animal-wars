// Pooled battle particles: glowing streaks (sparks, tracers, embers) and solid bits (crumbs, popcorn). One draw call for each kind.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Z = V(0, 0, 1);
const rand = (a, b) => a + (b - a) * Math.random();
const spray = (dir, spread) => dir.clone().multiplyScalar(1 - spread * .5).add(V(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(spread)).normalize();

const FIRE = [[.5, .12, .015], [.9, .3, .05], [2.2, 1.3, .6]];

export class Particles {
  constructor(scene, glow = 1500, solid = 280) {
    const pool = (geo, mat, n) => {
      const m = new THREE.InstancedMesh(geo, mat, n);
      m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
      m.frustumCulled = false; m.count = 0; m.list = []; m.max = n;
      scene.add(m);
      return m;
    };
    this.glow = pool(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false }), glow);
    const crumb = new THREE.IcosahedronGeometry(.5, 1), at = crumb.attributes.position; // a torn lump, not a ball
    for (let i = 0; i < at.count; i++) { const x = at.getX(i), y = at.getY(i), z = at.getZ(i), k = .78 + .34 * Math.sin(x * 9 + 1) * Math.sin(y * 11 + 2) + .2 * Math.sin(z * 17 + x * 13); at.setXYZ(i, x * k * 1.15, y * k * .8, z * k); }
    this.solid = pool(crumb, new THREE.MeshStandardMaterial({ roughness: .85, flatShading: true }), solid);
    this.solid.castShadow = true;
    // thruster flames: three nested cones per nozzle, sharing the sparks' shader
    const cone = new THREE.ConeGeometry(.5, 1, 14, 1, true); cone.translate(0, .5, 0);
    this.flames = new THREE.InstancedMesh(cone, this.glow.material, 216);
    this.flames.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(648), 3); this.flames.frustumCulled = false; this.flames.count = 0;
    scene.add(this.flames);
    // shock rings, for blows a shield stops
    this.rings = pool(new THREE.RingGeometry(.88, 1, 48), this.glow.material, 60);
    // a shield of light is made of these: a thin rim round a dim pane
    const rim = new THREE.RingGeometry(.86, .96, 6), pane = new THREE.CircleGeometry(.86, 6), dim = (g, k) => g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(k), 3));
    dim(rim, 1); dim(pane, .13);
    this.panes = pool(mergeGeometries([rim, pane]), Object.assign(this.glow.material.clone(), { vertexColors: true, side: THREE.DoubleSide }), 90);
    this.o = new THREE.Object3D(); this.c = new THREE.Color();
  }
  add(pool, p) { if (pool.list.length >= pool.max) pool.list.shift(); pool.list.push({ t: 0, g: 0, drag: 0, ...p }); }

  sparks(p, dir, n, color, { speed = 11, spread = .8, life = .45, size = .055, len = .05, g = 16 } = {}) {
    for (let i = 0; i < n; i++) this.add(this.glow, { p: p.clone(), v: spray(dir, spread).multiplyScalar(speed * rand(.35, 1.2)), life: life * rand(.5, 1.3), size: size * rand(.6, 1.3), len, color, g, drag: 1.6 });
  }
  /** Sparks that burst outwards along a surface. n: the way it faces. */
  splash(p, n, count, color, opt) {
    for (let i = 0; i < count; i++) { const d = V(rand(-1, 1), rand(-1, 1), rand(-1, 1)); d.addScaledVector(n, -d.dot(n)).normalize().addScaledVector(n, rand(.1, .6)); this.sparks(p.clone().addScaledVector(d, rand(.1, 1)), d, 1, color, { spread: .1, ...opt }); }
  }
  /** into: it closes in instead of spreading. */
  ring(p, n, color, size, life = .3, late = 0, into = false) { this.add(this.rings, { p: p.clone(), n: n.clone(), color, size, life, into, t: -late }); }
  /** A shield of light: one six-sided pane with `rows` rings of others round it, facing along n. They light up from the middle outwards. */
  plates(p, n, color, size = .8, life = .6, rows = 1) {
    const x = V(n.z, 0, -n.x).normalize(), y = n.clone().cross(x);
    for (let q = -rows; q <= rows; q++) for (let r = -rows; r <= rows; r++) {
      const far = (Math.abs(q) + Math.abs(r) + Math.abs(q + r)) / 2; if (far > rows) continue;
      this.add(this.panes, { p: p.clone().addScaledVector(x, size * 1.5 * q).addScaledVector(y, size * 1.732 * (r + q / 2)).addScaledVector(n, -far * far * size * .12), n: n.clone(), color, size, life, t: -far * .05 });
    }
  }
  /** Lightning: a jagged line that stays for a moment. wild: how far it strays. */
  bolt(a, b, color, size, life, wild = .5) {
    const n = Math.max(3, Math.min(12, Math.round(a.distanceTo(b) / 1.1)));
    for (let i = 1, p = a; i <= n; i++) {
      const q = a.clone().lerp(b, i / n); if (i < n) q.add(V(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(wild));
      const d = q.clone().sub(p), len = d.length();
      this.add(this.glow, { p: p.clone().lerp(q, .5), v: d.multiplyScalar(.02 / len), life: life * rand(.7, 1.2), size, fixed: len, color });
      p = q;
    }
  }
  /** Something solid thrown from a to b in `time` seconds. high: how far the arc rises above the straight line. */
  lob(a, b, time, colors, { size = .6, high = 0, late = 0 } = {}) {
    const g = 8 * high / time ** 2, v = b.clone().sub(a).divideScalar(time); v.y += g * time / 2;
    this.add(this.solid, { p: a.clone(), v, life: time, size, whole: true, g, color: colors[0], t: -late, spin: V(rand(-9, 9), rand(-9, 9), rand(-9, 9)), turn: V(rand(0, 6), rand(0, 6), 0) });
  }
  /** Slow glowing specks that drift upwards. */
  motes(p, n, color, r = 2) {
    for (let i = 0; i < n; i++) this.add(this.glow, { p: p.clone().add(V(rand(-r, r), rand(-r, r) * .8, rand(-r, r))), v: V(rand(-.3, .3), rand(1, 2.4), rand(-.3, .3)), life: rand(.6, 1.2), size: rand(.05, .11), len: 0, color });
  }
  /** A shot that crosses from a to b in `time` seconds. */
  tracer(a, b, color, size, len, time, delay = 0) {
    const v = b.clone().sub(a).divideScalar(time);
    this.add(this.glow, { p: a.clone(), v, life: time, size, fixed: len, color, t: -delay, solidLight: true });
  }
  bits(p, dir, n, colors, { speed = 8, spread = .9, size = .3, life = 1.6 } = {}) {
    for (let i = 0; i < n; i++) this.add(this.solid, { p: p.clone(), v: spray(dir, spread).multiplyScalar(speed * rand(.3, 1.2)), life: life * rand(.6, 1.3), size: size * rand(.4, 1.2), color: colors[Math.floor(Math.random() * colors.length)], g: 20, spin: V(rand(-9, 9), rand(-9, 9), rand(-9, 9)), turn: V(rand(0, 6), rand(0, 6), rand(0, 6)) });
  }
  /** Draw every mech's thrusters. */
  jets(mechs) {
    const { o, c, flames } = this;
    let i = 0;
    for (const m of mechs) for (const g of Object.values(m.gear)) for (const { at, size } of g.fires) { // burners on a weapon: they always burn upwards
      at.getWorldPosition(o.position); o.quaternion.identity();
      for (const [n, [w, len]] of [[1, 3], [.66, 2.2], [.36, 1.3]].entries()) {
        o.scale.set(w * size, len * size * (.7 + Math.random() * .6), w * size);
        o.updateMatrix(); flames.setMatrixAt(i, o.matrix); flames.setColorAt(i++, c.setRGB(...FIRE[n]).multiplyScalar(1 - m.dead * .95));
      }
    }
    for (const m of mechs) for (const { jet, size } of m.jets) {
      const k = Math.max(0, Math.min(1.05, .1 + m.burn * .75 + m.vel.length() * .03) * (1 - m.dead * 1.4));
      jet.getWorldPosition(o.position); jet.getWorldQuaternion(o.quaternion);
      for (const [n, [w, len]] of [[1, 2.7], [.68, 2], [.4, 1.25]].entries()) {
        const l = k * len * size * (.82 + Math.random() * .36);
        o.scale.set(w * size * (.6 + k * .4), l + .001, w * size * (.6 + k * .4));
        o.updateMatrix(); flames.setMatrixAt(i, o.matrix); flames.setColorAt(i++, c.setRGB(...m.frame.flame[n]).multiplyScalar(Math.min(1, k * 1.6)));
      }
    }
    flames.count = i; flames.instanceMatrix.needsUpdate = flames.instanceColor.needsUpdate = true;
  }
  clear() { this.glow.list = []; this.solid.list = []; this.rings.list = []; this.panes.list = []; }

  tick(dt) {
    const { o, c } = this;
    for (const m of [this.glow, this.solid, this.rings, this.panes]) {
      m.list = m.list.filter(q => (q.t += dt) < q.life);
      let i = 0;
      for (const q of m.list) {
        if (q.t < 0) continue;
        if (q.v) { q.v.y -= q.g * dt; if (q.drag) q.v.multiplyScalar(Math.exp(-dt * q.drag));
        q.p.addScaledVector(q.v, dt);
        if (q.p.y < .08 && q.v.y < 0 && !q.whole) { q.p.y = .08; q.v.set(q.v.x * .5, -q.v.y * .35, q.v.z * .5); } }
        const k = 1 - q.t / q.life;
        o.position.copy(q.p);
        if (m === this.rings) {
          o.quaternion.setFromUnitVectors(Z, q.n); o.scale.setScalar(q.size * (q.into ? .25 + .75 * k * k : 1 - k ** 3)); c.copy(q.color).multiplyScalar(q.into ? Math.min(1, 2 * (1 - k)) * Math.min(1, k * 3) : k * k);
          o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); i++;
          continue;
        }
        if (m === this.panes) {
          o.quaternion.setFromUnitVectors(Z, q.n); o.scale.setScalar(q.size * Math.min(1, (1 - k) * 7)); c.copy(q.color).multiplyScalar(k * (.55 + .45 * Math.sin(q.t * 40)) * .8);
          o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); i++;
          continue;
        }
        if (m === this.glow) {
          const s = q.v.length();
          o.quaternion.setFromUnitVectors(Z, s > .01 ? q.v.clone().divideScalar(s) : Z);
          o.scale.set(q.size, q.size, q.fixed || q.size + s * q.len);
          c.copy(q.color).multiplyScalar(q.solidLight ? 1 : k);
        } else {
          q.turn.addScaledVector(q.spin, dt * (q.p.y > .1 ? 1 : .1)); o.rotation.set(q.turn.x, q.turn.y, q.turn.z);
          o.scale.setScalar(q.size * (q.whole ? 1 : Math.min(1, k * 4)));
          c.copy(q.color);
        }
        o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); i++;
      }
      m.count = i; m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true;
    }
  }
}
