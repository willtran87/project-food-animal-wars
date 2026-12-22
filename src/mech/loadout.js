// Decides which packed gear is bolted onto the mech, and where. No DOM and no 3D, so it can be tested on its own.
import { ITEMS } from '../data/items.js';

/** What each weapon is mounted on. Sleeves are worn over the hand instead of held in it. */
const KINDS = {
  shoulder: ['cannon', 'gatling', 'mortar', 'sporelob', 'toaster', 'shriek', 'siege', 'cryocannon'],
  hand: ['baguette', 'blaster', 'bramble', 'cryo', 'swordfish', 'fork', 'peashooter', 'skillet', 'knife', 'saw', 'skewer', 'cleaver', 'carrion', 'saber', 'brand', 'shockrail', 'flambe', 'siphon', 'thunder', 'crustmaul'],
  sleeve: ['drill', 'talons', 'breacher', 'splicer'],
};
export const MODELS = Object.fromEntries(Object.entries(KINDS).flatMap(([kind, ids]) => ids.map(id => [id, kind])));
const LEFT = ['bramble', 'cryo']; // made for the left arm

const RANK = 'crelgu';
const weight = it => { const d = ITEMS[it.id]; return RANK.indexOf(d.rarity) * 100 + (d.dmg ? d.dmg[0] + d.dmg[1] : 0); };

/**
 * Biggest weapons first. A shield takes the left arm. Guns go on the shoulders and the rest in the hands; a lone gun moves to
 * the left shoulder when the right hand needs room to swing. A mech with more weapons than mounts switches between them:
 * the spare ones share the mount that is least busy.
 * Returns { slots: {shoulderR, shoulderL, handR, handL, shield}, of: Map(uid -> slot), racks: {slot: [items that take turns there]} }.
 */
export function mounts(items) {
  const slots = { shoulderR: null, shoulderL: null, handR: null, handL: null, shield: null }, of = new Map(), racks = {};
  const busy = slot => racks[slot].reduce((n, it) => n + 1 / ITEMS[it.id].cd, 0);
  const put = (it, where) => {
    const slot = where.find(s => !slots[s]) || where.reduce((a, b) => busy(b) < busy(a) ? b : a);
    slots[slot] ??= it; (racks[slot] ??= []).push(it); of.set(it.uid, slot);
  };
  const order = [...items].sort((a, b) => weight(b) - weight(a) || a.uid - b.uid);
  for (const it of order.filter(i => ITEMS[i.id].type === 'shield')) if (!slots.shield) { slots.shield = it; of.set(it.uid, 'shield'); }
  const arms = order.filter(i => ITEMS[i.id].weapon);
  for (const it of arms.filter(i => MODELS[i.id] !== 'shoulder')) put(it, slots.shield ? ['handR'] : LEFT.includes(it.id) ? ['handL', 'handR'] : ['handR', 'handL']);
  for (const it of arms.filter(i => MODELS[i.id] === 'shoulder')) put(it, slots.handR ? ['shoulderL', 'shoulderR'] : ['shoulderR', 'shoulderL']);
  return { slots, of, racks };
}

/**
 * A swing has to know its outcome before it lands: a miss is dodged, and a shield is raised in time. Marks swings with
 * `miss` or `block`, and the hits a worn shield stops with `block` and `stop`, the damage its own block took off.
 * What stops damage is told in `from` which weapon it stopped.
 * shields: uid of the shield each side wears, if any. Damage taken by armor also counts as stopped by the shield.
 */
export function foretell(events, shields) {
  events.forEach((e, i) => {
    if (e.k !== 'swing') return;
    const worn = shields[1 - e.side];
    let stop = 0;
    for (const n of events.slice(i + 1)) {
      if (n.k === 'prevent' && n.side !== e.side) n.from = e.uid;
      if (n.k === 'prevent' && n.side !== e.side && n.uid === worn) { n.block = true; stop += n.n; continue; }
      if (n.uid !== e.uid || n.by !== e.by) continue;
      if (n.k === 'swing') break;
      if (n.k === 'miss') { e.miss = true; break; }
      if (n.k !== 'hurt' || n.tag) continue;
      if (worn !== undefined && stop + n.soak > 0) { e.block = n.block = true; n.stop = stop; stop = 0; }
    }
  });
}
