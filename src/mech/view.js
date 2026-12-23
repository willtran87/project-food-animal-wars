// Live test page for one mech: orbit it, walk it, fire it. mech.html shows Toast, and mech.html?mech= with berry, sushi, gecko, hare, boar or eel the others. Add &light for the model that battles use.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Hangar } from './hangar.js';
import { Mech, bare, clad, loadMech } from './mech.js';
import { createView } from './render.js';
import { FRAMES } from './frames.js';

const V = (...a) => new THREE.Vector3(...a);
const query = new URLSearchParams(location.search), who = query.get('mech') in FRAMES ? query.get('mech') : 'toast', light = query.has('light');
const DEMO = { // what the hands hold, and what they hold beside a shield; Toast's detailed model has its cannon built in
  toast: light && { hue: 'hot', open: { shoulderL: 'cannon' }, closed: { shoulderL: 'cannon' } },
  berry: { hue: 'juice', open: { handR: 'blaster', handL: 'bramble' }, closed: { handR: 'blaster' } },
  sushi: { hue: 'cold', open: { handL: 'cryo', handR: 'swordfish' }, closed: { handR: 'cryo' } },
  gecko: { hue: 'hot', gear: true, open: { handR: 'brand', shoulderL: 'cannon' }, closed: { handR: 'brand', shoulderL: 'cannon' } },
  hare: { hue: 'hot', gear: true, open: { handR: 'peashooter', handL: 'knife' }, closed: { handR: 'peashooter' } },
  boar: { hue: 'hot', gear: true, open: { handR: 'drill', shoulderL: 'mortar' }, closed: { handR: 'drill', shoulderL: 'mortar' } },
  eel: { hue: 'cold', gear: true, open: { handR: 'wrench', shoulderL: 'leftovers' }, closed: { handR: 'chainsaw', shoulderL: 'leftovers' } },
}[who]; // gear: these come from the armoury instead of the mech's own file, as all weapons do for the light models
if (DEMO && light) DEMO.gear = true;
const model = loadMech(`assets/mechs/${light ? FRAMES[who].file : who}.glb`); // downloads and unpacks while the hangar is built
const { renderer, scene, camera, composer, resize, warm, upload, progress } = createView();
const loaded = progress(() => document.getElementById('boot'));
document.body.prepend(renderer.domElement);
performance.mark('start');
const hangar = new Hangar(scene, renderer);
performance.mark('hangar');
addEventListener('resize', () => resize()); resize();

const orbit = new OrbitControls(camera, renderer.domElement);
Object.assign(orbit, { enableDamping: true, minDistance: 6, maxDistance: 24, maxPolarAngle: 1.62, enablePan: false, autoRotate: false, autoRotateSpeed: .5 });

const VIEWS = {
  Concept: { p: V(-8.8, 1.7, 21.8), t: V(-.1, 4.55, 0) }, Battle: { p: V(-19, 4.6, 13.5), t: V(-.4, 4.4, 0) }, Chest: { p: V(-3, 6.2, 11), t: V(.2, 6.4, 0) }, Back: { p: V(10, 7.5, -19.5), t: V(0, 4.6, 0) },
};
if (who === 'berry') Object.assign(VIEWS, { Concept: { p: V(-3.5, 1.5, 22.5), t: V(0, 5, 0) }, Chest: { p: V(-2, 7.6, 10.5), t: V(0, 7.7, 0) } });
if (who === 'sushi') Object.assign(VIEWS, { Concept: { p: V(-7.5, 1.6, 21.6), t: V(0, 4.9, 0) }, Chest: { p: V(-2.6, 7.6, 11), t: V(0, 7.5, 0) } });
if (who === 'gecko') Object.assign(VIEWS, { Concept: { p: V(-9.5, 1.7, 20.5), t: V(0, 4.7, 0) }, Chest: { p: V(-3, 7, 11), t: V(.2, 7, 0) }, Back: { p: V(11, 7, -19), t: V(0, 4.8, -1.5) } });
if (who === 'hare') Object.assign(VIEWS, { Concept: { p: V(-7.5, 1.6, 23.5), t: V(0, 5.8, 0) }, Chest: { p: V(-3, 8.4, 11), t: V(.2, 8, 0) }, Back: { p: V(10, 9, -20.5), t: V(0, 5.6, 0) } });
if (who === 'boar') Object.assign(VIEWS, { Concept: { p: V(-10.5, 2.2, 21), t: V(0, 4, .6) }, Chest: { p: V(-3.4, 6, 12), t: V(.2, 5.4, 0) }, Back: { p: V(10.5, 7.5, -19), t: V(0, 4, 0) } });
if (who === 'eel') Object.assign(VIEWS, { Concept: { p: V(-8.5, 2, 21.5), t: V(0, 5, 0) }, Chest: { p: V(-3, 7.4, 11), t: V(.2, 7, 0) }, Back: { p: V(11, 7, -19.5), t: V(0, 4.8, -1) } });
let mech, view = 'Concept', pull = null, shake = 0, walking = false;
const focus = V(), off = V();
function look(name, cut) {
  view = name;
  [...views.children].forEach(b => b.setAttribute('aria-pressed', b.textContent === name));
  const v = VIEWS[name];
  if (cut) { camera.position.copy(v.p).add(focus); orbit.target.copy(v.t).add(focus); } else pull = { k: 0, p: camera.position.clone().sub(focus), t: orbit.target.clone().sub(focus), v };
}
for (const [k, f] of Object.entries(FRAMES)) document.getElementById('mechs').append(Object.assign(document.createElement('a'), { textContent: f.name, href: `mech.html?mech=${k}`, ariaCurrent: k === who ? 'page' : null }));
const views = document.getElementById('views'), bar = document.getElementById('bar');
const button = (to, label, on) => { const b = Object.assign(document.createElement('button'), { textContent: label, onclick: () => on(b) }); to.append(b); return b; };
for (const n in VIEWS) button(views, n, () => look(n));
renderer.domElement.addEventListener('pointerdown', () => { pull = null; });

function fire() {
  mech.fire(); shake = 1;
  hangar.shot(mech.muzzle, mech.forward, true, DEMO?.hue);
}
const press = (b, on) => b.setAttribute('aria-pressed', on);

const early = warm();
early.then(() => performance.mark('hangar shaders'));
model.then(() => performance.mark('model'));
const kit = {}, gear = shield => mech.equip(kit, { ...Object.fromEntries(Object.entries(DEMO[shield ? 'closed' : 'open']).map(([slot, id]) => [slot, { id }])), shield: shield ? {} : null });
if (DEMO) for (const id of new Set(Object.values(DEMO.open))) {
  const from = DEMO.gear ? await loadMech(`assets/mechs/gear/${id}.glb`) : await model;
  if (DEMO.gear) clad(from, bare(await model));
  (kit[id] = from.getObjectByName(id)).removeFromParent();
}
mech = new Mech(scene, await model, { frame: who, light: hangar.glow, aimYaw: -.62, onStep: p => { hangar.dust(p); shake = Math.max(shake, .35); } });
button(bar, 'Walk', b => { walking = !walking; mech.goal.speed = walking ? 2.3 : 0; mech.goal.turn = walking ? .46 : 0; press(b, walking); });
button(bar, 'Fire', fire);
if (DEMO) {
  gear(false);
  button(bar, 'Shield', b => { mech.guardGoal = mech.guardGoal ? 0 : 1; gear(!!mech.guardGoal); press(b, !!mech.guardGoal); });
  if (mech.n.wingUL) button(bar, 'Fold wings', b => { mech.folded = !mech.folded; press(b, mech.folded); });
} else button(bar, 'Guard', b => { mech.guardGoal = mech.guardGoal ? 0 : 1; press(b, !!mech.guardGoal); });
button(bar, 'Aim forward', b => { const on = mech.aimGoal.yaw !== 0; mech.aimGoal.yaw = on ? 0 : -.62; press(b, on); });
button(bar, 'Take a hit', () => { mech.stagger(); shake = .7; const p = mech.n.torso.getWorldPosition(V()); hangar.puff(p.add(V(0, 1.5, 1.8).applyAxisAngle(V(0, 1, 0), mech.yaw)), { color: new THREE.Color(5, 2.4, .7), size: 2, grow: 2, life: .2, alpha: 1, add: true }); });
button(bar, 'Shut down', b => { mech.drop = mech.drop ? 0 : 1; press(b, !!mech.drop); });
look('Concept', true);

const clock = new THREE.Timer();
let steam = 0;
function frame(dt) {
  mech.tick(dt); hangar.tick(dt);
  steam += dt;
  if (steam > .16 && mech.dead < .5) {
    steam = 0;
    const s = Math.random() < .5 ? -1 : 1;
    hangar.steam(mech.n.torso.localToWorld(V(s * (1.2 + Math.random()), 1.6 + Math.random(), 1.1 - Math.random() * 3)), V(s * .4, 1.1, .3));
  }
  // follow the mech while keeping the user's own angle
  off.copy(mech.pos).sub(focus); focus.copy(mech.pos); camera.position.add(off); orbit.target.add(off);
  if (pull) {
    pull.k = Math.min(1, pull.k + dt / 1.1);
    const k = pull.k * pull.k * (3 - 2 * pull.k);
    camera.position.lerpVectors(pull.p, pull.v.p, k).add(focus); orbit.target.lerpVectors(pull.t, pull.v.t, k).add(focus);
    if (pull.k === 1) pull = null;
  }
  orbit.update();
  shake *= Math.exp(-dt * 5);
  const j = V((Math.random() - .5), (Math.random() - .5), 0).multiplyScalar(shake * .16);
  // pull the camera in along its own line of sight before it would pass through the hangar wall
  const free = camera.position.clone(), back = free.clone().sub(orbit.target), t = orbit.target;
  const a = back.x ** 2 + back.z ** 2, b = 2 * (t.x * back.x + t.z * back.z), c = t.x ** 2 + t.z ** 2 - 23.6 ** 2, D = b * b - 4 * a * c;
  if (D > 0 && a > 0) camera.position.copy(t).addScaledVector(back, Math.min(1, Math.max(.25, (-b + Math.sqrt(D)) / (2 * a))));
  camera.position.add(j); camera.updateMatrixWorld();
  hangar.reflect(camera);
  composer.render(dt);
  camera.position.copy(free);
}
const shaders = Promise.all([early, warm()]);
await upload(mech.model);
await shaders;
performance.mark('shaders and textures');
frame(0);
performance.mark('first frame');
renderer.setAnimationLoop(t => { clock.update(t); frame(Math.min(clock.getDelta(), .05)); });
if (query.has('debug')) Object.assign(window, { mech, hangar, scene, camera, renderer, orbit, fire, look, frame });
loaded(); document.getElementById('boot').remove();
document.documentElement.dataset.ready = 1;
