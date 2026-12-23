// A live mech: loads the rigged model, plants its feet, and layers breathing, aiming, recoil, melee and damage on top.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { FRAMES } from './frames.js';
import { MODELS } from '../core/arms.js';
import { Tracks } from './tracks.js';
import { dropProxies, shadowProxy } from './shadows.js';
import { MOVES, WEAPONS } from './weapons.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const ease = t => t * t * (3 - 2 * t);
const loader = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath(new URL('../../vendor/three/draco/', import.meta.url).href));

export const loadMech = async url => (await loader.loadAsync(url)).scene;
/** The textures for bare metal and hoses, which only the mechs' own files hold. */
export function bare(root) {
  const out = {};
  root.traverse(o => { if (o.isMesh && ['mech.metal', 'mech.hose'].includes(o.material.name)) out[o.material.name] ??= Object.fromEntries(['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'].map(k => [k, o.material[k]]).filter(([, t]) => t)); });
  return out;
}
/** Give a weapon from the armoury the metal that its own file leaves out. */
export const clad = (root, metal) => root.traverse(o => { if (o.isMesh) for (const k in metal[o.material.name]) o.material[k] ??= metal[o.material.name][k]; });

// Shaders are what a first visit waits for, so all the mechs share three: painted parts, glowing parts and shadows.
// Differences between materials and sides are uniforms, and noise comes from a small texture.
const noise = (() => {
  const S = 32, d = new Uint8Array(S ** 3);
  let s = 77;
  for (let i = 0; i < d.length; i++) d[i] = (s = (s * 48271) % 2147483647) >> 8;
  const t = new THREE.Data3DTexture(d, S, S, S);
  t.format = THREE.RedFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true;
  return { value: t };
})();
const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
white.needsUpdate = true;
const NOISE = `varying vec3 vObj; uniform highp sampler3D uNoise;
  float n3(vec3 x){ vec3 f = fract(x); return texture(uNoise, (floor(x) + f*f*(3.-2.*f) + .5) / 32.).r; }`;
const after = (src, chunk, add) => src.replace(`#include <${chunk}>`, `#include <${chunk}>\n${add}`);

const MELT = { butter: [[.70, .10, .001], [1, .27, .008], [.9, .46, .07]], juice: [[.22, .001, .012], [.9, .012, .075], [.9, .16, .26]], coolant: [[.0, .10, .13], [.005, .50, .55], [.2, .8, .75]], spore: [[.04, .16, .0], [.22, .62, .01], [.6, .85, .15]], heat: [[.5, .05, .001], [1.7, .42, .02], [1.6, 1, .25]], chilioil: [[.32, .03, .0], [.95, .16, .003], [.9, .42, .05]], volt: [[.03, .14, .7], [.3, .85, 2], [1.2, 1.5, 1.8]] }; // shade, body, veins
const GOO = { butter: [.5, .12, .004], juice: [.2, .004, .02], coolant: [.0, .16, .18], spore: [.06, .2, .0], heat: [.4, .06, .0], chilioil: [.4, .04, .0], volt: [.03, .12, .4] }; // their surface colour
/** Molten butter and berry juice: slow veins of light that run along the pipes and darken at the rim. Lamps use the same shader with melt 0. */
function molten(mat, clock, melt, [low, body, vein] = MELT.butter) {
  mat.customProgramCacheKey = () => 'molten';
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNoise: noise, uTime: clock.time, uHeat: clock.heat, uMelt: { value: melt }, uLow: { value: low }, uBody: { value: body }, uVein: { value: vein } });
    s.vertexShader = after(after(s.vertexShader, 'common', 'varying vec3 vObj;'), 'begin_vertex', 'vObj = position;');
    s.fragmentShader = after(after(s.fragmentShader, 'common', NOISE + ' uniform float uTime, uHeat, uMelt; uniform vec3 uLow, uBody, uVein;'), 'emissivemap_fragment', `
      vec3 q = vObj * 4.5 + vec3(0., uTime * .55, 0.);
      float m = n3(q + 1.7 * n3(q * .7 - uTime * .2)) * .65 + n3(q * 2.7 + uTime * .3) * .35;
      float rim = pow(clamp(dot(normalize(vNormal), normalize(vViewPosition)), 0., 1.), .8);
      float w = n3(q * vec3(1.5) + 2.2 * m), vein = pow(1. - abs(2. * w - 1.), 7.);
      vec3 hot = mix(uLow, uBody, smoothstep(.2, .7, m)) + uVein * vein * .8;
      totalEmissiveRadiance = mix(totalEmissiveRadiance, hot * (.2 + .8 * rim) * uHeat, uMelt);`);
  };
}

/** For the viewer, where there is no battle wear: only the frame's lower limit for how smooth a surface can be. */
function matte(mat, dull) {
  mat.customProgramCacheKey = () => 'matte' + dull;
  mat.onBeforeCompile = s => { s.fragmentShader = after(s.fragmentShader, 'roughnessmap_fragment', `roughnessFactor = max(roughnessFactor, ${dull.toFixed(2)});`); };
}

/** Battle wear on top of the baked paint: frost, mould, soot and a hit flash. The opponent's paint is swapped to graphite and red. */
function wear(mat, fx, foe, tint, frame, body) {
  mat.customProgramCacheKey = () => 'wear';
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNoise: noise, uFoe: { value: +foe }, uTint: { value: tint }, uBread: { value: +(mat.name === 'mech.bread') }, uPale: { value: frame.pale }, uDull: { value: frame.dull ?? 0 }, uLit: { value: mat.name === 'mech.bread' ? frame.lit : 0 }, uPlate: { value: frame.enemy.plate }, uTrim: { value: frame.enemy.trim }, uFood: { value: frame.enemy.food }, uWash: { value: body && mat.name === 'mech.armour' && frame.enemy.wash || [1, 1, 1] } });
    for (const k in fx) s.uniforms['u' + k] = fx[k];
    s.vertexShader = after(after(s.vertexShader, 'common', 'varying vec3 vObj; varying float vUp;'), 'begin_vertex', 'vObj = position; vUp = normalize(mat3(modelMatrix) * objectNormal).y;');
    let f = after(s.fragmentShader, 'common', NOISE + ' varying float vUp; uniform float uFrost, uRot, uSoot, uFlash, uFoe, uBread, uPale, uLit, uDull; uniform vec3 uTint, uPlate, uTrim, uFood, uWash;');
    f = after(f, 'color_fragment', `
      vec3 c = diffuseColor.rgb;
      float lum = dot(c, vec3(.3, .59, .11)), teal = smoothstep(.0, .03, max((c.g + c.b) * .5, c.b) - c.r), pale = smoothstep(.1, .3, c.b / max(c.r, .01)) * smoothstep(.08 * uPale, .3 * uPale, lum); // the frame's second colour, and its light plates
      vec3 repaint = mix(mix(c * uWash, c * uPlate, pale), lum * uTrim, teal);
      c = mix(c, mix(repaint, c * uFood, uBread), uFoe);
      float coarse = n3(vObj * 1.6) * .62 + n3(vObj * 5.1) * .38;
      float soot = uSoot * smoothstep(.62 - uSoot * .3, .8 - uSoot * .25, coarse);
      c *= 1. - soot * .85;
      float mould = uRot * mix(.35, 1., uBread) * smoothstep(.72 - uRot * .42, .8 - uRot * .4, n3(vObj * 1.3 + 9.) * .75 + n3(vObj * 6.) * .25);
      c = mix(c, mix(vec3(.05, .10, .03), vec3(.30, .40, .24), n3(vObj * 15.)), mould);
      float ice = smoothstep(1.02 - uFrost, 1.2 - uFrost, coarse * .7 + max(vUp, 0.) * .38) * .9;
      diffuseColor.rgb = mix(c, vec3(.34, .48, .59) * (.75 + .5 * n3(vObj * 22.)), ice);`);
    f = after(f, 'roughnessmap_fragment', 'roughnessFactor = mix(mix(max(roughnessFactor, uDull), .5, ice * .7), .95, max(soot, mould));');
    f = after(f, 'metalnessmap_fragment', 'metalnessFactor *= 1. - max(ice, max(soot, mould));');
    s.fragmentShader = after(f, 'emissivemap_fragment', 'totalEmissiveRadiance += diffuseColor.rgb * uLit * (1. - soot) + uFlash * uTint * (.12 + .5 * pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.));');
  };
}

const hitTime = g => g.quick ? [.2, .42] : [.12 / g.len, .255 / g.len]; // when the arm lands and when it lets go, as parts of the move
/** The turn that brings z to `along` and x as close as possible to `across`. */
function basis(along, across) {
  const z = along.normalize(), x = across.addScaledVector(z, -across.dot(z)).normalize();
  return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, z.clone().cross(x), z));
}
/** 0 to 1 and back: up by `a`, held until `b`, gone at 1. */
const pulse = (t, a, b) => t >= 1 ? 0 : t < a ? ease(t / a) : t < b ? 1 : 1 - ease((t - b) / (1 - b));
/** How far up a pulse can start again without a jump, as a part of its way up. */
const restart = (t, [a, b]) => t < b ? Math.min(t / a, 1) : (1 - t) / (1 - b);

export class Mech {
  constructor(scene, model, opt = {}) {
    this.scene = scene;
    const F = this.frame = FRAMES[opt.frame ?? 'toast'];
    this.model = model;
    this.n = {};
    this.clock = { time: { value: 0 }, heat: { value: 1.5 } };
    this.fx = { Frost: { value: 0 }, Rot: { value: 0 }, Soot: { value: 0 }, Flash: { value: 0 } };
    this.shieldFx = { ...this.fx, Flash: { value: 0 } }; // the shield lights up by itself when it stops a blow
    this.paint = opt.paint; this.mats = new Map(); this.lamps = [];
    model.traverse(o => { if (o.name && !o.isMesh) this.n[o.name] ??= o; });
    if (this.n.link) this.tracks = new Tracks(this.n.base, this.n.link, this.n.wheel, F.track);
    if (this.paint) { const own = new Map(); this.dress(this.n.shield, own, this.shieldFx, [.5, .8, 1.2]); for (const m of own.values()) this.mats.set(m, m); }
    this.dress(model);
    scene.add(model);
    model.updateWorldMatrix(true, true);
    // rest pose
    this.rest = {};
    for (const [k, o] of Object.entries(this.n)) this.rest[k] = { p: o.position.clone(), q: o.quaternion.clone() };
    const w = k => this.n[k].getWorldPosition(V());
    const wide = opt.wide ?? F.wide * 1.5;
    this.legs = ['L', 'R', 'HL', 'HR'].filter(s => this.n['thigh' + s]).map(s => {
      const a = w('thigh' + s), b = w('shin' + s), c = w('foot' + s);
      const h = c.clone().add(V(Math.sign(c.x) * wide, 0, 0));
      return { s, home: h, at: h.clone().applyAxisAngle(V(0, 1, 0), opt.yaw ?? 0), from: h.clone(), to: h.clone(), t: 1, yaw: opt.yaw ?? 0, fromYaw: 0, toYaw: 0, l1: a.distanceTo(b), l2: b.distanceTo(c), ab: b.clone().sub(a).normalize(), bc: c.clone().sub(b).normalize(), hip: a };
    });
    this.four = this.legs.length > 2;
    this.feet = this.legs.length ? this.legs : F.touch.flatMap(([x, z]) => [x, -x].map(x => ({ home: V(x, 0, z), at: V(x, 0, z).applyAxisAngle(V(0, 1, 0), opt.yaw ?? 0) }))); // where it touches the floor, or hovers over it
    this.guns = this.n.cannon ? [{ id: 'cannon', holder: this.n.cannon, barrel: this.n.barrel, rest: this.rest.barrel.p, recoil: 0, wind: 0 }] : [];
    this.hands = []; this.gear = {}; this.slide = V(); this.room = 6; this.knock = 0;
    this.skates = !!opt.skates; this.drift = V(); this.way = V(); this.vel = V(); this.rate = 3; this.ramp = 1; this.burn = 0; this.air = 0; this.hop = { t: 1, len: 1, h: 0 }; // boosting around the arena
    this.jets = []; this.stun = 0; this.target = null; this.slump = opt.slump ?? 1; this.near = opt.near; this.twist = 0;
    this.pos = V(); this.yaw = opt.yaw ?? 0; this.speed = 0; this.turn = 0;
    this.goal = { speed: 0, turn: 0 };
    this.aim = { yaw: opt.aimYaw ?? 0, pitch: 0 }; this.aimGoal = { yaw: opt.aimYaw ?? 0, pitch: 0 };
    this.t = Math.random() * 9;
    this.kick = 0; this.dash = 0; this.hit = 0; this.guard = 0; this.guardGoal = 0; this.squat = 0; this.drop = 0; this.dead = 0; this.brace = 0;
    this.wall = V(...F.wall); // middle of the raised shield, seen from the mech's feet
    this.onStep = opt.onStep || (() => {});
    this.light = opt.light || new THREE.PointLight(F.glow, 26, 9, 1.8);
    this.spread = opt.skates ? 0 : 1; // how far the wings are open
    for (const [part, at, dir, size] of F.jets) for (const m of at[0] ? [1, -1] : [1]) {
      const jet = new THREE.Object3D(), node = this.n[part] || this.n[part + (m > 0 ? 'L' : 'R')];
      jet.position.set(at[0] * m, at[1], at[2]); jet.quaternion.setFromUnitVectors(V(0, 1, 0), V(dir[0] * m, dir[1], dir[2]).normalize());
      scene.add(jet); jet.updateMatrixWorld(); node.attach(jet);
      this.jets.push({ jet, size });
    }
    this.shine();
  }

  /** One stand-in casts the shadow of all the pieces, see shadows.js. */
  shade() { dropProxies(this.proxies ?? []); this.proxies = shadowProxy(this.model); }

  /** Take the reactor light. */
  shine() { this.light.color.set(this.frame.glow); this.light.position.set(0, .9, 3.2); this.n.torso.add(this.light); }

  /** Shadows, molten butter and battle wear. With `paint` set, this mech gets its own copies of the materials. */
  dress(root, mats = this.mats, fx = this.fx, tint = [1, .42, .12], body = true) {
    root.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      const src = o.material;
      if (!mats.has(src)) {
        const m = this.paint ? src.clone() : src;
        mats.set(src, m);
        for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
        const goo = m.name.slice(5);
        if (goo in GOO) { m.color.setRGB(...GOO[goo]); m.roughness = this.paint ? .5 : .18; molten(m, this.clock, 1, goo === 'butter' && this.frame.roe || MELT[goo]); }
        else if (m.name === 'mech.lamp') { m.emissive.setRGB(...this.frame.lamp ?? [1, .3, .03]); m.emissiveIntensity = 3; this.lamps.push(m); molten(m, this.clock, 0); }
        else {
          for (const k of ['aoMap', 'roughnessMap', 'metalnessMap']) m[k] ??= white; // the hoses have no such maps; a blank one lets them share the shader
          if (this.paint) wear(m, fx, this.paint === 'foe', tint, this.frame, body);
          else if (this.frame.dull) matte(m, this.frame.dull);
        }
      }
      o.material = mats.get(src);
    });
  }

  /** Drop this mech's own copy of a material. */
  forget(src) { const m = this.mats.get(src); this.mats.delete(src); this.lamps = this.lamps.filter(l => l !== m); if (m !== src) m?.dispose(); }

  /** Bolt on what the pack holds. kit: weapon models by item id. slots: see loadout.js. */
  equip(kit, slots) {
    for (const g of Object.values(this.gear)) g.holder.removeFromParent();
    this.gear = {};
    this.n.shield.visible = !!slots.shield;
    for (const s of ['L', 'R']) if (this.n['pod' + s]) this.n['pod' + s].visible = !slots['shoulder' + s]; // a gun takes the place of the rockets
    for (const slot of ['shoulderR', 'shoulderL', 'handR', 'handL']) if (slots[slot]) this.gear[slot] = this.mount(kit, slot, slots[slot].id);
    const on = part => Object.keys(this.gear).filter(slot => slot.startsWith(part)).map(slot => this.gear[slot]);
    this.guns = on('shoulder'); this.hands = on('hand');
    for (const g of this.hands) if (g.move === MOVES.swing && this.gear['shoulder' + g.slot.at(-1)]) g.move = MOVES.sweep;
    this.shade();
  }
  mount(kit, slot, id) {
    const left = slot.endsWith('L'), gun = slot.startsWith('shoulder'), F = this.frame, m = left ? -1 : 1, W = WEAPONS[id], kind = MODELS[id];
    const holder = new THREE.Group(), flip = new THREE.Group(), model = kit[id].clone(true);
    flip.scale.setScalar(F.size[id] ?? F.size[kind] ?? 1); flip.scale.x *= m; model.position.set(0, 0, 0); model.quaternion.identity();
    holder.add(flip); flip.add(model);
    const g = { id, slot, side: m, holder, model, W, move: MOVES[W.move], held: W.held, up: this.skates ? 1 : 0, aimed: 0, recoil: 0, wind: 0, t: 1, from: 0, wound: 0, press: 0, close: 0, whip: 0, away: 0, spent: false, len: .5, rate: 0, barrel: model.getObjectByName('barrel'), spin: model.getObjectByName(id + 'Spin') || model.getObjectByName(id + 'Bit') };
    if (g.barrel) g.rest = g.barrel.position.clone();
    if (gun) { const [x, y, z] = F.gun; holder.position.set(-x * m, y, z); this.n.torso.add(holder); }
    else { const [x, y, z] = kind === 'sleeve' ? F.wrist : F.grip; holder.position.set(-x * m, y, z); this.n['fore' + slot.at(-1)].add(holder); }
    g.fires = (W.fires || []).map(([x, y, z, size]) => { const at = new THREE.Object3D(); at.position.set(x, y, z); model.add(at); return { at, size }; });
    this.dress(model, undefined, undefined, undefined, false);
    return g;
  }

  /** Back to standing, undamaged. */
  reset() {
    Object.assign(this, { bow: false, kick: 0, dash: 0, hit: 0, guard: 0, guardGoal: 0, brace: 0, squat: 0, drop: 0, dead: 0, knock: 0, stun: 0, twist: 0 });
    for (const v of [this.slide, this.drift, this.way, this.vel]) v.set(0, 0, 0);
    this.burn = 0; this.ramp = 1; this.air = 0; this.hop.t = 1;
    for (const k in this.fx) this.fx[k].value = 0;
    this.shieldFx.Flash.value = 0;
  }

  /** World position of the business end of a weapon, or of the chest. */
  tip(slot) {
    const g = this.gear[slot];
    if (!g) return this.chest;
    const [node, ...at] = g.W.tip;
    return (node && g.model.getObjectByName(node) || g.model).localToWorld(V(...at));
  }
  /** Where a weapon is held or mounted. */
  root(slot) { return this.gear[slot] ? this.gear[slot].holder.getWorldPosition(V()) : this.chest; }
  /** The spot on the floor it stands on, or flies over. */
  get ground() { return V(this.pos.x + this.slide.x, 0, this.pos.z + this.slide.z); }
  get chest() { return this.n.torso.localToWorld(V(...this.frame.chest)); }
  /** The gun that `fire` uses when it is not told which. */
  get rifle() { return this.guns[0] || this.hands.find(g => g.held); }
  get muzzle() { return this.n.barrel ? this.n.barrel.localToWorld(V(0, 0, 4.75)) : this.tip(this.rifle.slot); }
  get forward() { return V(0, 0, 1).transformDirection((this.n.barrel || this.rifle.model).matrixWorld); }
  /** Mouth of a rocket tube, or nothing if both pods have made room for guns. */
  tube() {
    const pods = this.frame.pods && ['L', 'R'].filter(s => this.n['pod' + s].visible);
    if (!pods?.length) return null;
    const s = pods[Math.floor(Math.random() * pods.length)], { tube: [x, y, z], step: [a, b] } = this.frame.pods, any = () => Math.floor(Math.random() * 3) - 1;
    return this.n['pod' + s].localToWorld(V((x + a * any()) * (s === 'L' ? 1 : -1), y + b * any(), z));
  }

  fire(slot, k = 1) {
    const g = slot ? this.gear[slot] : this.rifle;
    if (g) { g.recoil = 1; g.rate = 1; g.aimed = 1.2; }
    this.kick = Math.max(this.kick, k);
  }
  /**
   * Boost in and strike. gap: time until this weapon strikes again; the move is over by then. quick: no time to boost back in
   * between, so the mech stays close and only the arm moves. A blow on top of another goes on from where the arm is.
   */
  strike(slot, quick, short = 0, gap = 0) {
    const g = this.gear[slot], up = g.t < 1 && g.quick === quick ? restart(g.t, hitTime(g)) : 0;
    Object.assign(g, { wound: g.wind, len: quick ? .24 : clamp((gap || 9) * .92, .6, .85), quick, short });
    g.t = g.from = up * hitTime(g)[0];
    if (quick) g.press = gap * 1.25; else this.burn = 1.3;
  }
  /** Boost to a spot, as an offset from home. rate: how hard; above 5 is a dodge. leap: height, for a jump on the thrusters. */
  go(x, z, rate = 3, leap = 0) {
    if (leap && this.hop.t >= 1) { this.hop = { t: 0, len: .55 + leap * .22, h: leap }; this.burn = 1.4; }
    this.burn = Math.max(this.burn, clamp(Math.hypot(x - this.drift.x, z - this.drift.z) / 4, .35, 1) * (rate > 5 ? 1.35 : 1));
    this.way.set(x, 0, z); this.rate = rate; this.ramp = rate > 5 ? .6 : 0; this.squat = Math.max(this.squat, .5);
  }
  stagger(k = 1) { this.hit = k; }
  /** The weapon bounces off a shield. */
  bounce(slot) { const g = this.gear[slot]; if (g?.t < 1) g.t = Math.max(g.t, hitTime(g)[1] + .07); this.knock = Math.max(this.knock, .7); this.hit = Math.max(this.hit, .3); }
  /** A point on the outside of the shield. */
  get face() { return this.n.shield.localToWorld(V(...this.frame.face)); }

  /** Move one leg so its foot lands on `leg.at`, keeping the knee bending the way it was built. */
  solve(leg) {
    const n = this.n, hip = n['thigh' + leg.s].getWorldPosition(V()), d = leg.at.clone().add(this.slide).sub(hip);
    const L = clamp(d.length(), Math.abs(leg.l1 - leg.l2) + .05, leg.l1 + leg.l2 - .02), dir = d.normalize();
    const bodyQ = n.root.getWorldQuaternion(new THREE.Quaternion());
    const pole = leg.ab.clone().applyQuaternion(bodyQ);
    pole.addScaledVector(dir, -pole.dot(dir)).normalize();
    const c = clamp((leg.l1 ** 2 + L * L - leg.l2 ** 2) / (2 * leg.l1 * L), -1, 1);
    const knee = hip.clone().addScaledVector(dir, leg.l1 * c).addScaledVector(pole, leg.l1 * Math.sqrt(1 - c * c));
    const ankle = hip.clone().addScaledVector(dir, L);
    const turn = (o, rest, now) => {
      const q = new THREE.Quaternion().setFromUnitVectors(rest.clone().applyQuaternion(bodyQ), now.normalize()).multiply(bodyQ);
      o.quaternion.copy(o.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(q));
      o.updateWorldMatrix(false, false);
    };
    turn(n['thigh' + leg.s], leg.ab, knee.clone().sub(hip));
    turn(n['shin' + leg.s], leg.bc, ankle.clone().sub(knee));
    const f = n['foot' + leg.s], fq = new THREE.Quaternion().setFromEuler(new THREE.Euler(leg.tilt || 0, leg.yaw, 0, 'YXZ'));
    f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(fq));
  }

  step(dt) {
    const go = V(Math.sin(this.yaw), 0, Math.cos(this.yaw)), up = V(0, 1, 0);
    this.speed = lerp(this.speed, this.goal.speed, 1 - Math.exp(-dt * 1.6));
    this.turn = lerp(this.turn, this.goal.turn, 1 - Math.exp(-dt * 1.6));
    this.yaw += this.turn * dt;
    this.pos.addScaledVector(go, this.speed * dt);
    const dur = this.four ? .5 : .78, busy = this.legs.some(l => l.t < 1); // four legs trot: the two that stand crosswise move together
    const crosswise = l => this.four && l && this.legs[3 - this.legs.indexOf(l)];
    const want = l => l.home.clone().applyAxisAngle(up, this.yaw).add(this.pos).addScaledVector(go, this.speed * dur * .72);
    let next = null, worst = .55;
    for (const l of this.legs) {
      const e = want(l).distanceTo(l.at) + Math.abs(this.yaw - l.yaw) * 2.5;
      if (e > worst && l !== this.lastLeg && l !== crosswise(this.lastLeg)) { worst = e; next = l; }
    }
    if (!busy && !next) for (const l of this.legs) if (want(l).distanceTo(l.at) + Math.abs(this.yaw - l.yaw) * 2.5 > .9) next = l;
    if (!busy && next) { for (const l of [next, crosswise(next)]) if (l) Object.assign(l, { t: 0, from: l.at.clone(), fromYaw: l.yaw }); this.lastLeg = next; }
    for (const l of this.legs) {
      if (l.t >= 1) { l.tilt = 0; continue; }
      l.t = Math.min(1, l.t + dt / dur);
      l.to = want(l); l.toYaw = this.yaw;
      const k = ease(clamp((l.t - .08) / .8, 0, 1));
      l.at.lerpVectors(l.from, l.to, k);
      l.at.y = l.home.y + Math.sin(Math.PI * Math.min(1, l.t / .92)) ** 1.3 * (this.four ? .7 : 1.05);
      l.yaw = lerp(l.fromYaw, l.toYaw, k);
      l.tilt = Math.sin(Math.PI * 2 * l.t) * -.16;
      if (l.t === 1) { l.at.y = l.home.y; this.squat = 1; this.onStep(l.at.clone()); }
    }
  }

  /** In battle the mech rides its thrusters: the feet stay under it, trail a little behind and lift slightly at speed. */
  ride() {
    const speed = this.vel.length(), fwd = this.vel.x * Math.sin(this.yaw) + this.vel.z * Math.cos(this.yaw);
    for (const [n, l] of this.feet.entries()) {
      const i = n % 2;
      l.at.copy(l.home).applyAxisAngle(V(0, 1, 0), this.yaw).add(this.pos).addScaledVector(this.vel, -(i ? .055 : .03) * Math.min(1, 14 / (speed + .01)));
      const hang = Math.min(1, this.air * .7);
      l.at.y = l.home.y + Math.min(.2, speed * .018) * (1 - hang) - hang * (i ? .5 : .1); l.yaw = this.yaw; l.tilt = clamp(fwd * .012, -.14, .14) + hang * (i ? .5 : .28); l.t = 1;
    }
  }

  /** Movement on thrusters: drifting between spots, lunging at the target and back, and being shoved by heavy hits. */
  boost(dt) {
    this.ramp = Math.min(1, this.ramp + dt * 7);
    const was = this.slide.clone().setY(0);
    this.drift.lerp(this.way, 1 - Math.exp(-dt * this.rate * this.ramp));
    const to = this.target ? this.target.clone().sub(this.pos).sub(this.drift).setY(0) : V(0, 0, 1), dist = to.length();
    to.normalize();
    let dash = 0, reach = 0, twist = 0;
    for (const g of this.hands) {
      if (g.held) continue;
      g.t = Math.min(1, g.t + dt / g.len);
      g.press = Math.max(0, g.press - dt); g.close = lerp(g.close, g.press ? 1 : 0, 1 - Math.exp(-dt * 9));
      const k = Math.max(g.close, g.quick ? 0 : pulse(g.t, ...hitTime(g))), far = clamp(dist - g.W.gap - (g.short || 0), g.short ? -3 : 0, 9); // a shield keeps the attacker at a distance
      if (Math.abs(k * far) > Math.abs(dash * reach)) { dash = k; reach = far; }
      twist += g.side * (pulse(g.t, ...hitTime(g)) * .42 - g.wind * .3 * (g.t >= 1 ? 1 : 0));
    }
    this.dash = dash * (1 - this.dead);
    this.twist = lerp(this.twist, twist, 1 - Math.exp(-dt * 16));
    if (!this.target) return;
    this.lunge = Math.min(this.dash * reach, this.room);
    this.slide.copy(to).multiplyScalar(this.lunge - this.knock).add(this.drift);
    const hop = this.hop, was1 = hop.t;
    hop.t = Math.min(1, hop.t + dt / hop.len);
    this.air = hop.t < 1 ? hop.h * Math.sin(Math.PI * hop.t) ** .75 * (1 - this.dead) : 0; // quick off the floor, a moment of hover, a hard landing
    if (hop.t < .7) this.burn = Math.max(this.burn, .9);
    if (hop.t === 1 && was1 < 1) { this.squat = 1.6; this.onLand?.(hop.h); }
    if (dt) this.vel.lerp(was.sub(this.slide).divideScalar(-dt), 1 - Math.exp(-dt * 11));
    this.slide.y = this.air;
  }

  /** What only some mechs have: a tail that swings behind, ears that fold in the wind, a hull on tracks, a turning ring, and sparks. */
  trail(dt, set, lean, damp) {
    const n = this.n, F = this.frame, t = this.t, on = 1 - this.dead, sin = Math.sin(this.yaw), cos = Math.cos(this.yaw);
    const ahead = this.skates ? this.vel.x * sin + this.vel.z * cos : this.speed, aside = this.vel.x * cos - this.vel.z * sin, spin = dt ? clamp((this.yaw - (this.faced ?? this.yaw)) / dt, -4, 4) : 0;
    if (dt) this.faced = this.yaw;
    this.whip = lerp(this.whip || 0, clamp(aside * .035 - spin * .12, -.4, .4), 1 - damp(4));
    this.wind = lerp(this.wind || 0, clamp(this.burn * .5 + Math.abs(ahead) * .03 + this.air * .2, 0, 1), 1 - damp(5));
    F.tail?.forEach((limp, i) => set('tail' + 'ABCD'[i], (Math.cos(t * .8 - i * .9) * .03 * (1 + i * .4) - this.kick * .05 + this.wind * .07) * on + limp * this.dead, (Math.sin(t * 1.15 - i * .95) * .07 * (1 + i * .35) + this.whip * (.6 + i * .15)) * on));
    for (const m of [1, -1]) set(m > 0 ? 'mastL' : 'mastR', -this.wind * .5 - this.hit * .25 - Math.max(0, Math.sin(t * .83 + m)) ** 24 * .2 - this.dead * .5, 0, m * (Math.sin(t * .6 + m) * .03 - this.dead * .25));
    if (this.tracks) {
      this.steer = lerp(this.steer || 0, clamp(aside * .05, -.4, .4) * (ahead < -1 ? -1 : 1) * on, 1 - damp(3)); // the hull turns the way it drives, under a body that keeps facing its opponent
      set('base', lean.x * .3 - this.kick * .02, this.steer, lean.z * .3);
      n.base.position.set(0, -this.squat * .06, -this.kick * .16 - this.hit * .2);
      this.tracks.drive((ahead - spin * this.tracks.x) * dt, (ahead + spin * this.tracks.x) * dt);
    }
    if (n.ring) { this.reel = (this.reel || 0) + dt * (.3 + this.wind * 1.4 + this.kick) * on; set('ring', 0, this.reel); }
    if (n.spark && (this.flick = (this.flick || 0) - dt) < 0) { // sparks jump between the pins, more of them when it strains
      this.flick = .05 + Math.random() * .16;
      for (const k of ['spark', 'zapL', 'zapR']) n[k].visible = Math.random() < (.3 + this.burn * .4 + this.kick * .5 + this.hit * .5) * on - .05;
    }
  }

  tick(dt) {
    const n = this.n, r = this.rest, t = this.t += dt;
    this.clock.time.value = t;
    const damp = k => Math.exp(-dt * k);
    this.knock *= damp(3.4); this.fx.Flash.value *= damp(9); this.kick *= damp(4.2); this.hit *= damp(3); this.squat *= damp(5);
    this.brace *= damp(6); this.shieldFx.Flash.value *= damp(7);
    this.guard = lerp(this.guard, this.guardGoal, 1 - damp(!this.skates ? 5 : this.guardGoal > this.guard ? 28 : 4)); // up in time for the blow, down at leisure
    this.dead = lerp(this.dead, this.drop, 1 - damp(2.2));
    this.aim.yaw = lerp(this.aim.yaw, this.aimGoal.yaw, 1 - damp(3)); this.aim.pitch = lerp(this.aim.pitch, this.aimGoal.pitch, 1 - damp(3));
    this.burn *= damp(2.6);
    if (this.skates) { this.boost(dt); this.ride(); } else this.step(dt);
    const sin = Math.sin(this.yaw), cos = Math.cos(this.yaw), lean = { x: clamp((this.vel.x * sin + this.vel.z * cos) * .02, -.2, .2), z: -clamp((this.vel.x * cos - this.vel.z * sin) * .024, -.24, .24) }; // into the turn
    const swing = this.four || !this.legs.length ? 0 : this.legs[0].t < 1 ? 1 : this.legs[1].t < 1 ? -1 : 0;
    this.sway = lerp(this.sway || 0, swing, 1 - damp(4));
    const breath = Math.sin(t * 1.35), slow = Math.sin(t * .47), F = this.frame, give = F.give ?? 1;
    n.root.position.copy(this.pos).add(this.slide);
    n.root.quaternion.setFromAxisAngle(V(0, 1, 0), this.yaw);
    const set = (k, x = 0, y = 0, z = 0) => n[k] && n[k].quaternion.setFromEuler(new THREE.Euler(x, y, z, 'YXZ')).premultiply(r[k].q);
    const shake = this.hit * Math.sin(t * 38) * .02;
    n.hips.position.copy(r.hips.p).add(V(-this.sway * .32 + shake, breath * (F.hover ?? .035) - give * (this.squat * .16 + this.guard * .42 + this.dash * .3 + Math.min(.35, this.burn * .3)) - this.dead * (F.fall ?? 1.35) * this.slump - Math.abs(this.sway) * .1, -this.kick * .22 - this.hit * .3));
    set('hips', this.speed * .03 * give + this.guard * .03 + lean.x * give + this.dead * (F.tilt ?? 0), 0, this.sway * .035 + lean.z * give + this.dead * (F.tilt ?? 0) * .6);
    this.trail(dt, set, lean, damp);
    set('torso', breath * .008 - this.kick * .075 - this.hit * .13 + this.guard * .1 + this.dead * .3 * this.slump + this.stun * .12 + this.squat * .02, slow * .03 + this.kick * .07 - this.guard * .3 + this.twist, -this.sway * .045 + this.dead * .1);
    set('dome', -this.kick * .015 - breath * .004);
    set('head', slow * .03 + this.guard * .1 + this.dead * .4 + this.stun * .35, Math.sin(t * .31) * .22 * (1 - this.dead) + this.aim.yaw * .35);
    for (const s of ['L', 'R']) {
      const m = s === 'L' ? 1 : -1, g = s === 'L' ? 0 : this.guard * .3; // the shield arm has its own guard pose below
      set('pad' + s, breath * .01, 0, m * (breath * .012 + this.squat * .025 - g * .08));
      set('arm' + s, -breath * .02 - g * .5 + this.sway * m * .1 + this.dead * .2, -m * g * .75, m * (.26 + .02 * breath) * (1 - this.dead));
      set('fore' + s, breath * .025 - g * .55 + this.dead * .3 - .1, -m * g * .5, -m * .1);
    }
    set('shield');
    if (n.wingUL) { // wings: folded back at rest, thrown open by the thrusters, limp when the power is gone
      this.spread = lerp(this.spread, this.skates ? clamp(this.burn * .8 + this.air * .5 + this.vel.length() * .03 + this.kick * .3, 0, 1) : this.folded ? 0 : 1, 1 - damp(this.skates ? 7 : 3));
      const open = this.spread * (1 - this.dead), beat = Math.sin(t * 1.35 + .6) * .03 + this.hit * Math.sin(t * 30) * .02 - this.squat * .06;
      for (const [k, back, fold, lift, droop] of [['U', .62, .5, .22, .55], ['D', .8, .55, -.1, .35]]) for (const m of [1, -1]) {
        set(`wing${k}${m > 0 ? 'L' : 'R'}`, 0, m * (back * (1 - open) + .1), m * (lift * (1 - open * .5) + beat - this.dead * droop));
        set(`tip${k}${m > 0 ? 'L' : 'R'}`, 0, m * fold * (1 - open), m * (beat * 1.6 - (1 - open) * .16 - this.dead * droop * .8));
      }
    }
    for (const g of this.guns) {
      g.recoil *= damp(g.recoil > .5 ? 9 : 3.2);
      let yaw = this.aim.yaw, pitch = this.aim.pitch;
      if (this.target) { // converge on the opponent
        const d = n.torso.worldToLocal(this.target.clone()).sub(g.holder.position);
        yaw = Math.atan2(d.x, d.z); pitch = -Math.atan2(d.y, Math.hypot(d.x, d.z));
      }
      const down = Math.max(this.dead * .45, this.stun * .3);
      g.holder.quaternion.setFromEuler(new THREE.Euler(pitch * (1 - down) + breath * .008 - this.kick * .05 + down, yaw, 0, 'YXZ'));
      if (g.barrel) g.barrel.position.copy(g.rest).addScaledVector(V(...g.W?.slide ?? [0, 0, -1.05]), g.recoil);
      if (g.id === 'gatling') { g.rate = Math.max(g.rate * damp(1.6), g.wind * .35 * (1 - this.dead)); g.spin.rotation.z += g.rate * dt * 24; }
    }
    this.clock.heat.value = (1.1 + breath * .12 + this.kick * 2.6 + this.hit * 1.4 + (this.heat || 0) * 1.5) * (1 - this.dead * .8);
    this.light.intensity = 2.2 * this.clock.heat.value;
    for (const m of this.lamps) m.emissiveIntensity = 3 * (1 - this.dead * .9) * ((this.hit > .25 || this.stun > .3) && Math.sin(t * 60) > 0 ? .25 : 1);
    n.root.updateWorldMatrix(false, true);
    const Q = () => new THREE.Quaternion(), body = n.root.getWorldQuaternion(Q());
    const turn = (o, world, k) => { o.quaternion.slerp(o.parent.getWorldQuaternion(Q()).invert().multiply(world), k); o.updateWorldMatrix(false, true); };
    const point = (from, to) => body.clone().multiply(Q().setFromUnitVectors(from.clone().normalize(), to.clone().normalize()));
    const upright = to => body.clone().multiply(basis(to, V(1, 0, 0)));
    const fist = side => V(...this.frame.fore).multiply(V(side, 1, 1));
    if (n.shield?.visible) { // the shield arm: carried ready, then raised in front of the body. The shield goes where the hand or forearm goes
      const G = this.frame.guard, k = this.guard, hold = 1 - Math.max(this.dead * .85, this.stun * .4), low = this.gear.shoulderL && G.low, mix = i => { const [a, b] = low?.[i] || G[i]; return V(...a).lerp(V(...b), k); }, t = mix('turn'), arm = mix('arm');
      arm.z -= this.brace * .5 * k; // a blow pushes it back
      const front = Q().setFromEuler(new THREE.Euler(t.x - this.brace * .3, t.y * (this.near === 'R' ? -1 : 1) + clamp(this.aim.yaw, -.9, .6) * (this.skates ? .15 : 1) * k, t.z + this.brace * .08, 'YXZ')); // in battle it stays turned a little to the camera, so that its front shows
      turn(n.armL, point(r.foreL.p, arm), hold);
      turn(n.foreL, body.clone().multiply(basis(mix('fore'), V(1, 0, 0).applyQuaternion(front))).multiply(basis(fist(1), V(...G.row)).invert()), hold);
      if (!G.worn) turn(n.shield, body.clone().multiply(front), hold);
    }
    for (const g of this.hands) if (g.held) { // a rifle: hangs low, comes up to aim, and jumps back when it fires
      const s = g.slot.at(-1), hold = 1 - Math.max(this.dead * .85, this.stun * .4), { low, up } = g.held;
      g.recoil *= damp(9); g.aimed = Math.max(0, g.aimed - dt); g.up = lerp(g.up, this.skates && !this.bow && !g.spent || g.aimed > 0 ? 1 : 0, 1 - damp(g.aimed ? 14 : 3));
      const dir = i => { const v = V(...low[i]).lerp(V(...up[i]), g.up); v.x *= g.side; v.y += g.recoil * .16; return v.normalize().applyAxisAngle(V(0, 1, 0), this.aim.yaw * g.up * .8); };
      turn(n['arm' + s], point(r['fore' + s].p, dir(0)), hold);
      turn(n['fore' + s], point(fist(-g.side), dir(1)), hold);
      const aimed = o => this.target ? this.target.clone().sub(o.getWorldPosition(V())).applyQuaternion(body.clone().invert()).normalize() : V(0, -this.aim.pitch, 1).applyAxisAngle(V(0, 1, 0), this.aim.yaw);
      if (g.held.toss) { // the can leaves the hand, and there is another one in it a moment later or never again
        g.away = Math.max(0, g.away - dt); g.model.visible = !g.away && !g.spent;
        const whip = g.aimed > .8;
        g.whip = lerp(g.whip, whip ? 1 : 0, 1 - damp(whip ? 30 : 5));
        const way = i => { const v = V(...low[i]).lerp(V(...up[i]), g.up).lerp(V(...g.held.toss[i]), g.whip); v.x *= g.side; return v.normalize().applyAxisAngle(V(0, 1, 0), this.aim.yaw * g.up * .8); };
        turn(n['arm' + s], point(r['fore' + s].p, way(0)), hold);
        turn(n['fore' + s], point(fist(-g.side), way(1)), hold);
        g.holder.quaternion.copy(g.holder.parent.getWorldQuaternion(Q()).invert().multiply(point(V(0, 0, 1), way(2))));
        g.holder.updateWorldMatrix(false, true);
        continue;
      }
      if (g.held.worn) {
        turn(n['fore' + s], point(fist(-g.side), dir(1).lerp(aimed(n['fore' + s]).add(V(0, g.recoil * .08, 0)), g.up)), hold);
        g.holder.quaternion.copy(basis(fist(-g.side), V(...this.frame.guard.row).multiply(V(1, -g.side, -g.side))));
        g.model.position.z = -g.recoil * .35;
        g.holder.updateWorldMatrix(false, true);
        continue;
      }
      const line = aimed(g.holder), v = V(...low[2]);
      v.x *= g.side;
      g.holder.quaternion.copy(g.holder.parent.getWorldQuaternion(Q()).invert().multiply(point(V(0, 0, 1), v.lerp(line, g.up).add(V(0, g.recoil * .05 - this.dead * .5, 0)))));
      g.model.position.z = -g.recoil * .5;
      if (g.barrel) g.barrel.position.copy(g.rest).addScaledVector(V(...g.W.slide), g.recoil);
      g.holder.updateWorldMatrix(false, true);
    } else {
      const p = g.move, s = g.slot.at(-1), [hit, off] = hitTime(g), k = pulse(g.t, hit, off) * (g.short && p.stops ? .42 : 1), w = g.t < hit ? g.wound * (hit - g.t) / (hit - g.from) : g.wind, hold = 1 - Math.max(this.dead * .85, this.stun * .4); // a club stops at the shield
      const dir = i => {
        const v = V(...(i === 2 && s === this.near && p.shoulder || p.carry[i])).lerp(V(...p.wound[i]), w).lerp(V(...p.struck[i]), k).normalize();
        v.x *= g.side;
        return v.applyAxisAngle(V(0, 1, 0), this.aim.yaw * (.4 + .6 * k)); // swing at the opponent, not straight ahead
      };
      turn(n['arm' + s], point(r['fore' + s].p, dir(0)), hold);
      turn(n['fore' + s], point(fist(-g.side), dir(1)), hold);
      g.holder.quaternion.copy(g.holder.parent.getWorldQuaternion(Q()).invert().multiply(g.W.keel ? upright(dir(2)) : point(V(0, 0, 1), dir(2))));
      if (g.spin) g.spin.rotation[g.W.spin] += dt * (3 + 22 * w + 40 * k) * (1 - this.dead);
      g.holder.updateWorldMatrix(false, true);
    }
    for (const l of this.legs) this.solve(l);
    n.root.updateWorldMatrix(false, true);
    if (this.guard > .97 && this.brace < .05) this.wall = n.root.worldToLocal(this.face);
  }
}
