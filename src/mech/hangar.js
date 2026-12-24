// What surrounds the mechs: the lights, one-shot effects, and the place itself, which can change between battles. Each place is built in places/ on its first visit.
import * as THREE from 'three';
import { Haze } from './haze.js';
import { hangar } from './places/hangar.js';
import { canteen } from './places/canteen.js';
import { docks } from './places/docks.js';
import { carnival } from './places/carnival.js';
import { nursery } from './places/nursery.js';
import { scar } from './places/scar.js';

const BUILD = { hangar, canteen, docks, carnival, nursery, scar };
const EMBER = { key: new THREE.Color(1, .3, .16), sky: new THREE.Color(1, .2, .1), fog: new THREE.Color(.12, .022, .012) }; // the meltdown

function puff() {
  const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.35, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

const RIM = [[0xe2e8ea, 560, 13, 17, -12], [0xe6eaea, 400, -15, 13, -12]], SKY = [0xb9bebf, 0x1d1a17, .5]; // for places that bring no light of their own. A lamp: colour, strength and position
const VIEWER = { key: [0xffe9cf, 580, -11, 17, 14], rim: RIM, sky: SKY }, BATTLE = { ...VIEWER, key: [0xffe9cf, 900, -3, 17, 20] };

export class Hangar {
  /** maps: what reflections() in render.js made. battle: lit for two mechs seen from the side, with dim lamps, so that nothing in the background looks like a shot. */
  constructor(scene, renderer, { place = 'hangar', battle = false, maps = new THREE.PMREMGenerator(renderer) } = {}) {
    this.scene = scene; this.renderer = renderer; this.battle = battle; this.maps = maps;
    this.t = 0; this.live = []; this.sites = {}; this.tex = puff();
    this.haze = new Haze(this.tex); scene.add(this.haze.mesh);
    scene.background = new THREE.Color(); scene.fog = new THREE.FogExp2(0, .02); // the same kind of fog everywhere, or every shader would be built again
    this.lights();
    this.visit(place);
  }

  /** Move to another place. Returns whether it had to be built, in which case its shaders are new too. */
  visit(name) {
    if (this.place === name) return false;
    const fresh = !this.sites[name], site = this.site = this.sites[this.place = name] ??= this.raise(name), { key, rim, sky } = { ...(this.battle ? BATTLE : VIEWER), ...site.light };
    for (const s of Object.values(this.sites)) {
      s.group.visible = s === site;
      if (s !== site) s.group.traverse(o => { if (o.isReflector) o.getRenderTarget().dispose(); }); // the picture of its reflections is made again on the next visit
    }
    for (const [l, [color, k, ...at]] of [[this.key, key], [this.rim[0], rim[0]], [this.rim[1], rim[1]]]) { l.color.set(color); l.intensity = k; l.position.set(...at); }
    this.sky.color.set(sky[0]); this.sky.groundColor.set(sky[1]); this.sky.intensity = sky[2];
    this.scene.environment = site.env; this.scene.environmentIntensity = this.battle ? .55 : .42;
    this.scene.fog.density = site.dense;
    this.tone = { key: this.key.color.clone(), sky: this.sky.color.clone(), fog: new THREE.Color(site.fog) };
    this.melt(0);
    return fresh;
  }
  raise(name) {
    const site = BUILD[name]({ tex: this.tex, dim: this.battle ? .2 : 1, puff: (p, o) => this.puff(p, o) });
    site.env = this.maps.fromScene(site.room).texture; // reflections in metal and wet surfaces come from the place itself
    site.room.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); site.room = null;
    this.scene.add(site.group);
    site.haze = []; site.group.traverse(o => { if (this.haze.takes(o)) site.haze.push(o); });
    site.mirrors = []; site.group.traverse(o => { if (o.isReflector) { site.mirrors.push(o); o.reflect = o.onBeforeRender; o.onBeforeRender = () => {}; o.renderOrder = -1; /* the floor lies under all that is see-through: dust is drawn over its reflections */ } });
    return site;
  }
  /** Draw what the floor reflects. Call it before each frame: from inside the frame, where three.js would do it, the two sets of lights make it check every shader twice. */
  reflect(camera) {
    const haze = [...this.site.haze, ...this.live.flatMap(e => e.s && this.haze.takes(e.s) ? [e.s] : [])];
    if (this.site.mirrors.length) this.haze.update(haze, camera, true);
    for (const o of this.site.mirrors) { o.updateWorldMatrix(true, false); o.reflect(this.renderer, this.scene, camera); }
    this.haze.update(haze, camera); // and in the order of the frame itself, which comes next
  }
  /** How far the meltdown has turned everything red. */
  melt(k) {
    this.key.color.copy(this.tone.key).lerp(EMBER.key, k * .75); this.sky.color.copy(this.tone.sky).lerp(EMBER.sky, k * .8);
    this.scene.fog.color.copy(this.tone.fog).lerp(EMBER.fog, k * .85); this.scene.background.copy(this.scene.fog.color);
    this.site.melt?.(k);
  }

  lights() {
    const spot = (a, shadow) => { // colour, strength and position come from the place
      const l = new THREE.SpotLight(0xffffff, 1, 70, a, .55, 1.6);
      l.target.position.set(0, 4, 0);
      if (shadow) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 4; l.shadow.camera.far = 45; l.shadow.bias = -.0004; l.shadow.normalBias = .03; }
      this.scene.add(l, l.target);
      return l;
    };
    this.key = spot(.62, true);
    this.rim = [spot(.6, true), spot(.6, false)];
    // muzzle flash and reactor glow exist from the start: adding a light later would rebuild every shader
    this.flash = new THREE.PointLight(0xffa040, 0, 40, 1.5);
    this.glow = new THREE.PointLight(0xff8a1e, 0, 9, 1.8);
    this.scene.add(this.flash, this.glow);
    this.sky = new THREE.HemisphereLight();
    this.scene.add(this.sky);
  }

  /** A sprite that grows, drifts and fades. */
  puff(p, { color = 0xb9b2a6, size = 1, grow = 3, life = 1.4, alpha = .3, v = new THREE.Vector3(), add = false, g = 0 } = {}) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.tex, color, opacity: alpha, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, rotation: Math.random() * 6 }));
    s.position.copy(p); s.scale.setScalar(size);
    this.scene.add(s);
    this.live.push({ s, t: 0, life, size, grow, alpha, v, g });
  }

  steam(p, v) { this.puff(p, { color: 0xd8d2c8, size: .3, grow: 5, life: 1.9, alpha: .13, v }); }

  dust(p) {
    if (this.site.step) return this.site.step(p);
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

  /** calm: for people who ask for less motion. */
  tick(dt, calm = false) {
    this.t += dt; this.site.tick(dt, this.t, calm);
    this.flash.intensity *= Math.exp(-dt * 16);
    this.live = this.live.filter(e => {
      e.t += dt;
      const k = e.t / e.life, o = e.s || e.m;
      if (k >= 1) { this.scene.remove(o); o.material.dispose(); return false; }
      e.v.y -= (e.g || 0) * dt; o.position.addScaledVector(e.v, dt);
      if (e.s) { e.v.multiplyScalar(Math.exp(-dt * 2.4)); o.scale.setScalar(e.size * (1 + e.grow * Math.sqrt(k))); o.material.opacity = e.alpha * (1 - k) ** 1.5; }
      return true;
    });
  }
}
