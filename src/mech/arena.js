// Two mechs facing each other. It knows how blows look; the fight itself is decided in core/fight.js.
import * as THREE from 'three';
import { Hangar } from './hangar.js';
import { Mech, bare, clad, loadMech } from './mech.js';
import { Particles } from './fx.js';
import { createView } from './render.js';
import { MODELS } from '../core/arms.js';
import { mounts } from './loadout.js';
import { WEAPONS } from './weapons.js';
import { SHOTS, LANDS, shell, HOT, WHITE, SICK, ARC, CORN } from './shots.js';
import { FRAMES } from './frames.js';
import { DRONES } from './roster.js';
import { Drone } from './drones.js';
import { twin, weld } from './weld.js';
import { fill, outline } from './framing.js';

const V = (...a) => new THREE.Vector3(...a);
const RGB = (r, g, b) => new THREE.Color(r, g, b);
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const APART = 7.5, TURN = 1.18, VIEW = 47 / 2 * Math.PI / 180; // half the distance between the mechs, and how far each turns from the camera towards the other; half the camera's height of view
const BACK = 24.6; // how far back the camera can go before it is among the hangar's columns
const SETTLE = .8; // seconds until a mech has taken its stance
const SUPPORT = .16; // seconds that support fire is in the air
const COLD = RGB(2.4, 3.6, 5), ICE = RGB(.7, 1.05, 1.5), GLINT = RGB(3.2, 2.7, 1.9), GREEN = RGB(1.1, 3.2, .5), WASABI = RGB(2.6, 5.2, .7);
const gearFile = id => `gear/${id}`; // every weapon and drone has a model file of its own

const WARM = ['sporelob', 'siphon', 'cryo']; // between them these use every kind of material

export class Arena {
  /** frames: the mechs to have ready at the start, one for each side. place: where they meet, a key of PLACES. view, maps: from render.js, if they were made in advance. */
  constructor(frames = ['toast', 'toast'], place = 'hangar', view = createView(42), maps) {
    this.files = {}; this.kit = {}; this.crew = [{}, {}]; this.mechs = []; this.drones = [[], []]; this.thrown = []; this.queue = Promise.resolve();
    for (const n of [...frames.map(f => FRAMES[f].file), ...WARM.map(gearFile)]) this.file(n); // these download while the hangar is built
    this.view = view;
    this.scene = this.view.scene; this.camera = this.view.camera;
    this.hangar = new Hangar(this.scene, this.view.renderer, { place, battle: true, maps });
    this.fx = new Particles(this.scene);
    this.foeGlow = this.hangar.glow.clone(); this.scene.add(this.foeGlow); // all lights exist before the first shader is built, or they would all be built again
    this.shake = 0; this.push = 0; this.roll = 0; this.ko = null; this.live = false; this.freeze = 0; this.melt = 0; this.meltGoal = 0; this.t = 0; this.intro = 0; this.focus = V();
    this.calm = false; // set for people who ask for less motion
    this.ready = this.load(frames);
  }
  file(name) { return this.files[name] ??= loadMech(`assets/mechs/${name}.glb`).catch(e => { delete this.files[name]; throw e; }); } // a failed download can be tried again

  async load(frames) {
    const early = this.view.warm();
    early.then(() => performance.mark('hangar shaders'));
    await this.prepare(frames, WARM);
    performance.mark('models');
    // one of everything, so that every shader is built before the first fight
    for (const m of this.mechs) m.equip(this.kit, { shoulderR: { id: WARM[0] }, handR: { id: WARM[1] }, handL: { id: WARM[2] }, shield: {} });
    this.hangar.shot(V(0, -9, 0), V(0, 0, 1), false);
    this.fx.sparks(V(0, -9, 0), V(0, 1, 0), 1, HOT); this.fx.bits(V(0, -9, 0), V(0, 1, 0), 1, CORN); this.fx.tick(.001);
    const shaders = Promise.all([early, this.view.warm()]);
    shaders.then(() => performance.mark('shaders'));
    for (const m of this.mechs) await this.view.upload(m.model);
    performance.mark('textures');
    await shaders;
    this.fx.clear();
  }

  /** Get mechs and weapons ready, downloading what is missing. frames: one for each side. ids: weapons that may be mounted, and drones. place: where they will meet. Calls wait for each other. */
  prepare(frames, ids, place) { return this.queue = this.queue.catch(() => {}).then(() => this.stage(frames, [...new Set(ids)].filter(id => MODELS[id] || DRONES[id]), place)); }
  async stage(frames, gear, place) {
    const names = [...frames.map(f => FRAMES[f].file), ...gear.map(gearFile)], fresh = [];
    const files = await Promise.all(names.map(n => this.file(n)));
    this.metal ??= bare(files[0]);
    for (const [i, id] of gear.entries()) if (!this.kit[id]) {
      const root = files[frames.length + i], o = root.getObjectByName(id);
      clad(root, this.metal);
      o.removeFromParent(); this.kit[id] = DRONES[id] ? weld(o) : o; fresh.push(o);
    }
    for (const [i, f] of frames.entries()) if (!this.crew[i][f]) { this.crew[i][f] = this.recruit(files[i].clone(true), f, i); fresh.push(this.crew[i][f].model); }
    if (place) this.hangar.visit(place);
    if (this.staged) {
      const trial = gear.filter(id => DRONES[id] && fresh.includes(this.kit[id])).map(id => this.painted(this.crew[0][frames[0]], id)); // under the floor for a moment, so that their shaders are built now
      for (const o of trial) o.position.y = -60;
      await Promise.all([this.view.warm(), trial.length && this.view.warmShadow(trial[0])]);
      await this.view.settle();
      const acts = trial[0]?.children.filter(o => o.isSkinnedMesh) ?? [];
      if (!this.rehearsed) for (const o of acts) { // one material at a time, so that the page keeps up
        for (const q of trial) q.traverse(m => { if (m.isMesh) { m.visible = m === o; m.frustumCulled = false; } });
        this.hangar.reflect(this.camera); this.view.rehearse(); this.rehearsed = true;
        await new Promise(requestAnimationFrame);
      }
      for (const o of trial) { o.removeFromParent(); o.userData.skeleton.dispose(); }
      for (const o of fresh) await this.view.upload(o);
    }
    this.staged = true;
    this.cast(frames);
    this.retire(gear);
  }
  /** Weapons and drones that nobody packs any more give their memory back. */
  retire(gear) {
    const shared = new Set(Object.values(this.metal).flatMap(m => Object.values(m)));
    for (const id in this.kit) if (!gear.includes(id)) {
      this.drones = this.drones.map(l => l.filter(d => d.id !== id || d.leave()));
      this.kit[id].traverse(o => {
        if (!o.isMesh) return;
        o.geometry.dispose();
        for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap']) if (o.material[k] && !shared.has(o.material[k])) o.material[k].dispose();
        for (const side of this.crew) for (const m of Object.values(side)) m.forget(o.material);
      });
      delete this.kit[id]; delete this.files[gearFile(id)];
    }
  }
  /** Only the chosen mech of each side is on stage. */
  cast(frames) {
    frames.forEach((f, i) => {
      for (const m of Object.values(this.crew[i])) m.model.visible = m === this.crew[i][f];
      this.mechs[i] = this.crew[i][f]; this.mechs[i].shine();
    });
  }
  recruit(model, frame, i) {
    const s = i ? 1 : -1;
    const q = new Mech(this.scene, model, { frame, paint: i ? 'foe' : 'own', near: i ? 'L' : 'R', yaw: -s * TURN, wide: FRAMES[frame].wide, skates: true, slump: 1.7, light: i ? this.foeGlow : this.hangar.glow, onStep: p => this.hangar.dust(p) });
    q.pos.set(s * APART, 0, -1.2);
    for (const l of q.feet) l.at.add(q.pos);
    q.aim.yaw = q.aimGoal.yaw = -s * (Math.PI / 2 - TURN);
    q.onLand = h => { this.skid(q, V(0, 1, .2), .5 + h * .25); for (const l of q.feet) this.hangar.dust(l.at.clone().add(q.slide)); this.shake = Math.max(this.shake, .16 * h); };
    q.target = V(-s * APART, 6.4, -1.2);
    q.bits = q.frame.bits[i ? 'foe' : 'own'].map(c => RGB(...c));
    return q;
  }

  resize(scale) {
    // the 1600x900 stage always shows the same part of the arena, whatever the window's shape
    this.camera.fov = 2 * Math.atan(Math.tan(VIEW) * innerHeight / (900 * scale)) * 180 / Math.PI;
    this.view.resize();
  }

  /** Dress a mech and stand it back up. items: the gear it wears. escort: the items that come along as drones. */
  setPack(side, items, escort = []) {
    const m = this.mechs[side], plan = mounts(items), key = JSON.stringify(Object.values(plan.slots).map(i => i?.id));
    m.reset();
    m.yaw = (side ? -1 : 1) * TURN; m.next = .15 + side * .5; m.dodged = 0;
    this.ko = null; this.live = false; this.push = 0; this.freeze = 0; this.shot = null;
    m.plan = plan;
    if (m.wears !== key) { m.wears = key; m.equip(this.kit, plan.slots); this.fx.sparks(m.chest, V(0, 1, 0), 30, HOT, { speed: 9 }); this.hangar.puff(m.chest, { size: 3, grow: 1.4, life: .7, alpha: .22 }); }
    this.meltGoal = 0; this.block = [0, 0];
    this.launch(side, escort);
    for (const q of this.thrown) this.scene.remove(q.p);
    this.thrown = [];
  }
  /** Put a mech's drones in their places. Those in the air and those on the ground each fill their own. */
  launch(side, items) {
    const m = this.mechs[side], taken = [0, 0];
    for (const d of this.drones[side]) d.leave();
    this.drones[side] = items.map(({ id, uid }) => {
      const d = new Drone(this, side, id, this.painted(m, id), taken[+DRONES[id].low]++);
      d.uid = uid;
      return d;
    });
  }
  /** A copy of a drone's model on stage, in the colours of its mech. */
  painted(m, id) {
    const model = twin(this.kit[id]);
    model.position.set(0, 0, 0); model.quaternion.identity(); this.scene.add(model);
    m.dress(model, undefined, m.droneFx ??= { ...m.fx, Flash: { value: 0 } }, undefined, false);
    return model;
  }
  /** The drone that an item brought along, if it did. */
  drone(side, uid) { return this.drones[side]?.find(d => d.uid === uid); }
  /** Where on the mech an item is. Nothing for a weapon that the mech does not wear. */
  slot(side, uid) { return this.mechs[side].plan.of.get(uid); }

  // ---------------------------------------------------------------- what the fight reports
  /** Cooldowns, health and status effects, read straight from the fight each frame. */
  sync(fight, dt) {
    fight.sides.forEach((s, i) => {
      const m = this.mechs[i], ease = 1 - Math.exp(-dt * 5), fx = m.fx, hp = Math.max(0, s.hp) / s.maxHp;
      for (const slot in m.gear) {
        const g = m.gear[slot], u = s.by.get(m.plan.slots[slot].uid), full = u.cd ? u.p : 0;
        g.spent = u.gone;
        g.wind = m.dead > .2 || s.stun > 0 ? g.wind * (1 - ease) : clamp((full - .4) / .5, 0, 1);
      }
      fx.Frost.value = lerp(fx.Frost.value, Math.min(.6, s.st.frost * .09), ease);
      fx.Rot.value = lerp(fx.Rot.value, Math.min(1, s.st.rot * .11), ease);
      fx.Soot.value = lerp(fx.Soot.value, clamp(1.05 - hp * 1.25, 0, 1), ease);
      m.heat = lerp(m.heat || 0, Math.min(1, s.st.sizzle * .09), ease);
      m.stun = lerp(m.stun, s.stun > 0 ? 1 : 0, 1 - Math.exp(-dt * 12));
      this.block[i] = Math.max(0, this.block[i] - dt);
      m.guardGoal = m.plan.slots.shield && !m.drop ? this.block[i] > 0 ? 1 : .35 : 0;
      if (dt && !m.drop) {
        if (hp < .5 && Math.random() < dt * 7 * (1 - hp)) this.hangar.puff(m.chest.add(V(Math.random() * 3 - 1.5, 1.5, -1)), { color: 0x2a2624, size: .8, grow: 4, life: 1.8, alpha: .3 * (1 - hp), v: V(0, 2.4, 0) });
        if (s.stun > 0 && Math.random() < dt * 30) this.fx.sparks(m.chest.add(V(Math.random() * 5 - 2.5, Math.random() * 3 - 1, 0)), V(0, 1, 0), 3, ARC, { speed: 6, life: .2, spread: 1.4 });
        if (s.st.sizzle > 0 && Math.random() < dt * Math.min(14, 2 + s.st.sizzle)) this.fx.motes(m.chest, 1, HOT, 2.4);
        if (s.invuln > 0) { fx.Flash.value = .6; }
      }
    });
  }

  // ---------------------------------------------------------------- footwork
  /** Both mechs circle each other: a spot is an angle around the middle and a distance from it. */
  spot(side, angle, far) { const s = side ? 1 : -1; return [s * (far * Math.cos(angle) - APART), far * Math.sin(angle) * -s - .4]; }
  roam(m, side, dt) {
    if (!this.live || this.calm || m.drop || m.stun > .3 || (m.next -= dt) > 0) return;
    m.angle = (m.angle > 0 ? -1 : 1) * (.22 + Math.random() * .4); // to the other flank
    const quick = m.frame.agile;
    m.next = (.95 + Math.random() * 1.1) / quick;
    m.go(...this.spot(side, m.angle, 6.4 + Math.random() * 2.2), 2.7 * quick, Math.random() < .42 * quick ? 1.2 + Math.random() * 1.1 : 0);
  }
  /** A shot is about to miss: burst sideways out of its way. */
  dodge(side) {
    const m = this.mechs[side];
    if (this.calm || m.drop || m.stun > .3 || this.t - m.dodged < .45) return;
    m.dodged = this.t; m.next = Math.max(m.next, .8);
    const z = m.drift.z > -1 ? -1 : 1;
    m.go(m.drift.x, clamp(m.drift.z + z * 4.4, -5, 3.4), 8, Math.random() < .35 ? 1.4 : 0);
    this.skid(m, V(0, .25, -z), 1);
  }
  /** Sparks, dust and smoke from both feet. */
  skid(m, dir, k) {
    for (const l of m.feet) {
      const p = l.at.clone().add(m.slide).setY(.2 + m.air);
      if (this.hangar.site.skid) { this.wash(p, dir, k); continue; }
      this.fx.sparks(p, dir, Math.round(12 * k), HOT, { speed: 13, spread: .5, life: .32 });
      this.hangar.puff(p, { size: 1.2, grow: 2.6, life: .8, alpha: .18 * k, v: dir.clone().multiplyScalar(4) });
    }
  }

  /** The same on ground that gives no sparks: water, ash or ice. */
  wash(p, dir, k) {
    const { site } = this.hangar;
    if (p.y > 1.5) return;
    site.skid(p, dir, k);
    if (site.drops) this.fx.sparks(p, dir.clone().setY(.9), Math.round(9 * k), RGB(...site.drops), { speed: 10, spread: .6, life: .5, g: 20 });
  }

  /** An item goes off. Returns seconds until the blow lands. */
  attack(side, uid, { melee, miss, block, quick, gap }) {
    const m = this.mechs[side], foe = this.mechs[1 - side], slot = this.slot(side, uid);
    const g = m.gear[slot];
    for (const d of this.drones[side]) d.join();
    if (block) this.block[1 - side] = .6; // the shield comes up while the blow is on its way
    if (melee && g) {
      m.strike(slot, quick, block ? 1.5 : 0, this.calm ? 0 : gap);
      if (!quick && !this.calm) this.skid(m, m.pos.clone().add(m.slide).sub(m.target).setY(.5).normalize(), .8);
      if (miss) this.dodge(1 - side);
      return .1;
    }
    const from = g ? m.tip(slot) : this.offstage(side), to = block ? foe.n.root.localToWorld(foe.wall.clone()) : foe.chest, wide = block ? .4 : 1;
    to.add(V((Math.random() - .5) * 1.2 * wide, (Math.random() - .4) * 2.2 * wide, (Math.random() - .5) * 2.4 * wide));
    const dir = to.clone().sub(from).normalize();
    if (miss) this.dodge(1 - side);
    if (miss) to.addScaledVector(dir, 14).add(V(0, 3 + Math.random() * 2, (Math.random() - .5) * 8));
    if (g) (SHOTS[g.id] || shell)(this, m, g, slot, from, to, dir);
    else this.support(from, to, melee);
    return .1;
  }
  /** Throw the thing itself: it leaves the hand and tumbles over to the opponent. Some come back, in a wide curve, to wherever the hand is by then. */
  toss(g, from, to, time, high) {
    const o = g.model.clone(), p = new THREE.Group(), k = g.holder.getWorldScale(V()).x * g.holder.children[0].scale.y;
    o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.layers.set(0); } }); // on the mech, stand-ins draw and cast for it
    o.visible = true; o.position.set(-g.W.tip[1], -g.W.tip[2], -g.W.tip[3]); p.add(o); p.scale.setScalar(k); p.position.copy(from); g.holder.getWorldQuaternion(p.quaternion);
    this.scene.add(p); g.away = g.W.back ? time + g.W.back : .5;
    this.thrown.push({ p, from: from.clone(), to: to.clone(), t: 0, time, high, axis: V(to.z - from.z, 0, from.x - to.x).normalize().negate(), g, back: g.W.back || 0 });
  }
  fly(dt) {
    for (const q of this.thrown) {
      const home = (q.t += dt) > q.time && q.back, k = home ? Math.max(0, 1 - (q.t - q.time) / q.back) : Math.min(1, q.t / q.time);
      q.p.position.lerpVectors(home ? q.g.holder.getWorldPosition(V()) : q.from, q.to, k).add(V(0, q.high * 4 * k * (1 - k), 0));
      if (q.back) { // out on the near side, home on the far side, whirling flat
        q.p.position.addScaledVector(q.axis, (home ? 2.6 : -1.6) * Math.sin(Math.PI * k));
        q.p.rotateX(dt * 24);
      } else q.p.rotateOnWorldAxis(q.axis, dt * 17);
      if (q.t >= q.time + q.back) this.scene.remove(q.p);
    }
    this.thrown = this.thrown.filter(q => q.t < q.time + q.back);
  }
  /** Support fire comes from behind the mech, outside the picture. */
  offstage(side) { const s = side ? 1 : -1; return this.mechs[side].chest.add(V(s * (15 + Math.random() * 4), 8 + Math.random() * 5, -7 + Math.random() * 5)); }
  /** A weapon that the mech does not wear: a streak over its shoulder, with a trail that hangs for a moment. */
  support(from, to, melee) {
    const c = melee ? COLD : HOT;
    this.fx.tracer(from, to, c, .2, 3.4, SUPPORT);
    for (let i = 3; i < 15; i++) this.hangar.puff(from.clone().lerp(to, i / 15), { color: melee ? 0xa9bcc6 : 0xc4ab92, size: .3 + i * .02, grow: 2.2, life: .3 + i * .03, alpha: .2 });
  }
  /** Damage from something that is no weapon: rockets, if the mech has any. Returns seconds until they land. */
  rockets(side, share, block) {
    const m = this.mechs[side], foe = this.mechs[1 - side], n = clamp(Math.round(share * 40), 1, 3);
    if (!m.tube()) return .1;
    for (let i = 0; i < n; i++) {
      const from = m.tube(), to = (block ? foe.face : foe.chest).add(V((Math.random() - .5) * 1.4, (Math.random() - .3) * 2, (Math.random() - .5) * 1.6)), top = from.clone().lerp(to, .5).add(V(0, 1.6 + Math.random(), 0)), late = i * .05;
      this.fx.tracer(from, top, WASABI, .24, 1.5, .11, late); this.fx.tracer(top, to, WASABI, .24, 1.5, .11, late + .11); // up and over
      for (let k = 1; k < 7; k++) this.hangar.puff(from.clone().lerp(top, Math.min(1, k / 3)).lerp(to, Math.max(0, k / 3 - 1)), { color: 0xb8bfae, size: .35, grow: 2.4, life: .4 + k * .07, alpha: .16 });
      this.hangar.puff(from, { color: RGB(1.6, 3.2, .5), size: .8, grow: 1.6, life: .12, alpha: 1, add: true });
      this.light(from, 45);
    }
    m.kick = Math.max(m.kick, .1);
    return .22;
  }
  /** Seconds until a shot lands. */
  flight(side, uid) { const g = this.mechs[side].gear[this.slot(side, uid)]; return g ? WEAPONS[g.id].flight ?? .1 : SUPPORT; }
  light(p, k) { this.hangar.flash.position.copy(p); this.hangar.flash.intensity = Math.max(this.hangar.flash.intensity, k); }

  /** The outside of a mech's shield. */
  face(side) { return this.mechs[side].face; }

  /** Damage arrives. share: part of the mech's full hull this blow would have taken. What a worn shield or its armor stops lands on the shield. */
  impact(side, { n = 0, soak = 0, stop = 0, block, crit, tag, type, by, uid, id }, share) {
    const m = this.mechs[side], foe = this.mechs[1 - side], front = foe.chest.sub(m.chest).setY(0).normalize();
    if (tag === 'rot') { this.fx.motes(m.chest, 8, SICK, 2); return; }
    if (tag === 'melt') { this.fx.motes(m.chest, 14, HOT, 3); m.fx.Flash.value = Math.max(m.fx.Flash.value, .5); return; }
    const k = clamp(share * 5 + (crit ? .5 : 0), .12, 1.4), hurt = n || !block ? k * (block ? n / (n + soak + stop) : 1) : 0;
    if (block) this.blocked(side, k, front, type === 'melee' ? this.slot(by, uid) : null);
    if (hurt) {
      const p = m.chest.addScaledVector(front, .4).add(V(0, (Math.random() - .5) * 2, (Math.random() - .5) * 1.6));
      if (soak && !block) this.fx.sparks(p, front.clone().setY(.35), 6 + 16 * k, COLD, { speed: 13, life: .35 });
      if (n) {
        this.fx.sparks(p, front.clone().setY(.4), 8 + 26 * hurt, HOT, { speed: 13 + 6 * hurt });
        this.fx.bits(p, front.clone().setY(.8), Math.round(3 + 14 * hurt), m.bits, { speed: 7 + 5 * hurt, size: .24 + .22 * hurt });
      }
      this.hangar.puff(p, { color: n ? RGB(5, 2.2, .6) : RGB(1.6, 2.6, 4), size: 1 + 1.6 * hurt, grow: 1.6, life: .13, alpha: 1, add: true });
      if (hurt > .4) this.hangar.puff(p, { color: 0x6a6058, size: 1.2, grow: 3, life: .9, alpha: .22, v: front.clone().multiplyScalar(2) });
      LANDS[id]?.(this, p, front.clone().setY(.5), hurt);
      this.light(p, 60 + 160 * hurt);
      m.fx.Flash.value = Math.max(m.fx.Flash.value, .35 * hurt);
      m.stagger(Math.max(m.hit, .35 * hurt));
    }
    m.knock = Math.min(1.2, m.knock + .4 * k);
    if (k > .3) for (const d of this.drones[side]) d.jolt(k);
    if (k > .55 && !this.calm && !m.drop) { // a heavy blow: skid back, and the camera leans in
      m.go(clamp(m.drift.x - front.x * 2.4 * k, -2.2, 2.2), clamp(m.drift.z - front.z * 2.4 * k, -5, 3.4), 5); m.next = Math.max(m.next, .7); m.burn = .3;
      this.skid(m, front.clone().setY(.4), k);
      if (this.t - (this.pushed || 0) > 1.8) { this.pushed = this.t; this.push = Math.min(1, .5 + k * .4); this.pushSide = side; this.freeze = .06; }
    }
    this.shake = Math.max(this.shake, .55 * k + (crit ? .35 : 0));
  }
  /** The shield takes a blow: a burst along its face, a shock ring, and shots that glance off. club: the slot of a weapon that bounces. */
  blocked(side, k, front, club) {
    const m = this.mechs[side], p = m.face, eye = this.camera.position.clone().sub(p).normalize();
    this.block[side] = Math.max(this.block[side], .5);
    m.brace = Math.min(1, Math.max(m.brace, .35 + .6 * k)); m.squat = Math.max(m.squat, .6 * k);
    m.shieldFx.Flash.value = Math.max(m.shieldFx.Flash.value, .22 + .4 * k);
    this.fx.splash(p, front, Math.round(10 + 16 * k), GLINT, { speed: 11 + 7 * k, life: .32 });
    this.fx.splash(p, front, Math.round(6 + 10 * k), ICE, { speed: 7, life: .5 });
    this.fx.ring(p, front.clone().add(eye).normalize(), ICE, 1.3 + 2 * k, .16 + .1 * k);
    this.hangar.puff(p, { color: RGB(1.1, 1.7, 2.5), size: .8 + .6 * k, grow: 1.5, life: .07, alpha: 1, add: true });
    this.light(p, 35 + 80 * k);
    if (club) this.mechs[1 - side].bounce(club);
    else for (let i = 0; i < 2; i++) this.fx.tracer(p, p.clone().addScaledVector(front, 2 + Math.random() * 4).add(V(0, 5 + Math.random() * 5, (Math.random() - .5) * 12)), WHITE, .07 + .08 * k, 1.1, .16);
  }
  /** Something other than a shield stops the damage. */
  prevented(side) { const m = this.mechs[side]; this.fx.sparks(m.chest.add(V(side ? -1 : 1, 0, 0)), V(side ? -1 : 1, .5, .3), 20, WHITE, { speed: 12, life: .3 }); }
  cornered(side) { // the reactor runs hot: a burst now, embers for as long as it lasts
    const m = this.mechs[side], p = m.chest;
    this.fx.ring(p, V(0, 1, 0), HOT, 3.4, .35); this.fx.sparks(p, V(0, 1, 0), 26, HOT, { speed: 13, spread: 1.2, life: .5 });
    this.light(p, 140); this.vent(side); this.shake = Math.max(this.shake, .4);
  }
  embers(side) { this.fx.motes(this.mechs[side].chest, 2, HOT, 2.6); }
  healed(side) { this.fx.motes(this.mechs[side].chest, 7, GREEN, 2.4); }
  pulse(side, k = .25) { const m = this.mechs[side]; m.kick = Math.max(m.kick, k * .4); }
  vent(side) { const m = this.mechs[side]; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) this.hangar.steam(m.n.torso.localToWorld(V(s * 1.8, 1.8, .4)), V(s * 1.6, 1 + i * .5, .6)); }
  fall(side) {
    const m = this.mechs[side], p = m.chest;
    m.drop = 1; this.shake = 1.1; this.light(p, 260); this.live = false;
    this.ko = { side, t: 0, both: !!this.ko }; m.go(side ? 2.5 : -2.5, m.drift.z * .5, 2); m.burn = 0;
    this.fx.sparks(p, V(0, 1, .3), 70, HOT, { speed: 19, spread: 1.3, life: .9 }); this.fx.bits(p, V(0, 1, 0), 70, m.bits, { speed: 12, size: .36, spread: 1.2, life: 2.4 });
    this.hangar.puff(p, { color: RGB(3.4, 1.4, .35), size: 3.6, grow: 1.5, life: .14, alpha: 1, add: true });
    for (let i = 0; i < 9; i++) this.hangar.puff(p.clone().add(V(Math.random() * 4 - 2, Math.random() * 2, Math.random() * 3)), { color: 0x2c2725, size: 1.8, grow: 3, life: 2 + Math.random() * 2, alpha: .4, v: V(Math.random() * 3 - 1.5, 1.5 + Math.random() * 2, 0) });
  }

  // ---------------------------------------------------------------- picture
  /** dt runs with the fight's speed; real is the wall clock, for the camera. */
  tick(dt, real) {
    this.t += real; this.intro = this.calm ? 1 : Math.min(1, this.intro + real / 1.6);
    const [a, b] = this.mechs;
    this.freeze = Math.max(0, this.freeze - real);
    if (this.ko) { this.ko.t += real; if (!this.calm) dt *= this.ko.t < .16 ? 1 : lerp(.22, 1, clamp((this.ko.t - .75) / .5, 0, 1)); } // the knockout plays slowly
    else if (this.freeze) dt *= .08;
    a.target.copy(b.pos).add(b.slide).setY(6.4 + b.air); b.target.copy(a.pos).add(a.slide).setY(6.4 + a.air);
    const apart = Math.hypot(a.pos.x + a.drift.x - b.pos.x - b.drift.x, a.drift.z - b.drift.z);
    a.room = Math.max(.6, apart - 8.8 - (b.lunge || 0)); b.room = Math.max(.6, apart - 8.8 - (a.lunge || 0));
    this.mechs.forEach((m, i) => {
      const s = i ? 1 : -1, d = m.target.clone().sub(m.pos).sub(m.drift), won = this.ko && !m.drop && this.ko.t > 1.1 && !this.calm, down = m.drop && !this.calm; // the wreck is spun round to face the camera
      if (dt) this.roam(m, i, dt);
      m.yaw = lerp(m.yaw, won || down ? -s * (down ? .85 : .5) : Math.atan2(d.x, d.z) + s * (Math.PI / 2 - TURN), 1 - Math.exp(-(down ? real : dt) * (won ? 3 : down ? 3.5 : 7)));
      m.tick(dt);
      const v = m.vel.length();
      if (dt && v > 4 && m.air < .3) for (const l of m.feet) if (Math.random() < dt * v * 1.6) { // floor spray while boosting
        const p = l.at.clone().add(m.slide).setY(.15), back = m.vel.clone().multiplyScalar(-1 / v).setY(.35);
        if (this.hangar.site.skid) { this.wash(p, back, .3); continue; }
        this.fx.sparks(p, back, 2, HOT, { speed: v * .7, spread: .45, life: .25 });
        this.hangar.puff(p, { size: .9, grow: 3, life: .8, alpha: .1, v: back.multiplyScalar(2.5) });
      }
    });
    const drones = this.drones.flat();
    for (const d of drones) d.tick(dt, this.calm);
    this.fx.jets([...this.mechs, ...drones.flatMap(d => d.burners)]);
    this.fly(dt); this.hangar.tick(dt, this.calm); this.fx.tick(dt);
    this.melt = lerp(this.melt, this.meltGoal, 1 - Math.exp(-real * 1.2));
    this.hangar.melt(this.melt);
    this.frame(real);
    this.shake *= Math.exp(-real * 6);
    if (!this.calm) this.camera.position.add(V(Math.random() - .5, Math.random() - .5, 0).multiplyScalar(this.shake * .3));
    this.camera.lookAt(this.focus); this.camera.rotateZ(this.roll); this.camera.updateMatrixWorld();
    this.hangar.reflect(this.camera);
    this.view.composer.render(real);
  }
  /** What the bars, buttons and racks leave free, see fill() in framing.js. The battle screen knows. */
  room = { up: 330, down: 370, side: 780, feet: 470 };
  /** Finds the picture that both mechs fill, seen from `pos` towards `look`. They are measured while they take their stance; then it stays, so that the picture does not breathe with every swing. */
  compose(pos, look, far, real) {
    if (this.live && this.shot?.age > SETTLE) return; // on a slow start the fight may begin before they stand
    const eye = this.eye ??= new THREE.PerspectiveCamera(), unit = 450 / Math.tan(VIEW) / far, points = [], p = V();
    eye.position.copy(pos); eye.lookAt(look); eye.updateMatrixWorld();
    const see = o => {
      if (!o.visible) return;
      if (o.isMesh && !o.isStandIn && !o.material.transparent) for (const q of outline(o.geometry)) { p.set(...q).applyMatrix4(o.matrixWorld); const low = p.y < 3; p.applyMatrix4(eye.matrixWorldInverse); points.push({ x: -p.x / p.z * unit, y: -p.y / p.z * unit, low }); }
      o.children.forEach(see);
    };
    for (const m of this.mechs) see(m.model);
    if (!points.length) return;
    const { zoom, lift } = fill(points, this.room), next = { zoom, lift: lift / zoom / unit * pos.distanceTo(look) }, k = this.shot && !this.calm ? 1 - Math.exp(-real * 5) : 1;
    this.shot = { zoom: lerp(this.shot?.zoom ?? 1, next.zoom, k), lift: lerp(this.shot?.lift ?? 0, next.lift, k), age: (this.shot?.age ?? 0) + real };
  }
  /** Camera work: keep both mechs in view, lean in on heavy hits, then the knockout and the winner. */
  frame(real) {
    const e = 1 - (1 - this.intro) ** 3, sway = this.calm ? 0 : 1, at = this.camera.position, [a, b] = this.mechs, where = m => m.pos.clone().add(m.drift);
    const tall = Math.max(a.frame.tall, b.frame.tall), mid = where(a).add(where(b)).multiplyScalar(.5), wide = Math.abs(where(b).x - where(a).x), near = Math.max(where(a).z, where(b).z);
    const pos = V(mid.x * .5 + Math.sin(this.t * .21) * .7 * sway - (1 - e) * 7, 4.2 + Math.sin(this.t * .17) * .25 * sway - (1 - e) * 2, 24 + tall * 1.1 - (1 - e) * 6 + (wide - 2 * APART) * .6 + Math.max(0, near + 1.2) * .45);
    const look = V(mid.x * .6 - (1 - e) * 3, 3.8 + tall * .3 + Math.max(a.air, b.air) * .35, -1);
    let ease = 3.2, roll = 0;
    const far = Math.max(1, (pos.z + 1.2) / (BACK + 1.2)); pos.z = Math.min(pos.z, BACK); // against the hangar wall, widen the lens instead
    this.compose(V(0, 4.2, pos.z), V(0, look.y, -1), far, real);
    const shot = this.ko && !this.calm || !this.shot ? { zoom: 1, lift: 0 } : this.shot;
    look.y -= shot.lift; // the lower it looks, the higher they stand
    this.push *= Math.exp(-real * 2.8);
    if (this.ko && !this.calm) {
      const { side, t, both } = this.ko, s = side ? 1 : -1, won = this.mechs[1 - side];
      if (both || won.drop) pos.z -= Math.min(4, t * 1.6);
      else if (t < 1.35) { const p = where(this.mechs[side]); pos.set(p.x - s * 5, 2.6, p.z + 16.5 - t * 1.6); look.set(p.x - s * .6, 4.6 - t * .8, p.z); ease = 9; roll = s * .035; } // low, close, on the one going down
      else { // the winner steps out of the wreck's way and faces the camera
        if (!this.ko.bow) { this.ko.bow = won.bow = true; won.go(-s * 3.5, 1.2, 2.6); }
        const x = won.pos.x + won.way.x, z = won.pos.z + won.way.z;
        pos.set(x + s * 5, 2.5, z + 17.5); look.set(x - s * .9, 3.9, z); ease = 2.8;
      }
    } else if (this.push > .02) { const p = this.mechs[this.pushSide].chest; pos.lerp(p.clone().add(V(0, -.5, 9)), this.push * .34); look.lerp(p, this.push * .4); ease = 13; roll = (this.pushSide ? -1 : 1) * .02 * this.push; }
    if (!this.seen || this.calm) { this.seen = { pos: pos.clone(), look: look.clone() }; this.ease = ease; this.roll = 0; }
    this.ease = lerp(this.ease, ease, 1 - Math.exp(-real * (ease > this.ease ? 30 : 5)));
    const k = 1 - Math.exp(-real * this.ease);
    at.copy(this.seen.pos.lerp(pos, k)); this.focus.copy(this.seen.look.lerp(look, k)); this.roll = lerp(this.roll, roll, k);
    this.camera.zoom = lerp(this.camera.zoom, shot.zoom / far, k); this.camera.updateProjectionMatrix();
  }
  /** Where a point in the arena appears, in window pixels. */
  project(p) { const q = p.clone().project(this.camera); return { x: (q.x + 1) / 2 * innerWidth, y: (1 - q.y) / 2 * innerHeight }; }
}
