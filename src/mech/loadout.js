// Decides where on the mech each piece of worn gear goes. No DOM and no 3D, so it can be tested on its own.
import { ITEMS } from '../data/items.js';
import { MODELS, byWeight } from '../core/arms.js';

const LEFT = ['bramble', 'cryo']; // made for the left arm

/**
 * Biggest weapons first. A shield takes the left arm. Guns go on the shoulders and the rest in the hands; a lone gun moves to
 * the left shoulder when the right hand needs room to swing. core/grid.js sees to it that there is never more than a mech can wear.
 * Returns { slots: {shoulderR, shoulderL, handR, handL, shield}, of: Map(uid -> slot) }.
 */
export function mounts(items) {
  const slots = { shoulderR: null, shoulderL: null, handR: null, handL: null, shield: null }, of = new Map();
  const put = (it, where) => { const slot = where.find(s => !slots[s]); if (slot) { slots[slot] = it; of.set(it.uid, slot); } };
  const order = [...items].sort(byWeight), are = kinds => order.filter(it => kinds.includes(MODELS[it.id]));
  for (const it of order) if (ITEMS[it.id].type === 'shield') put(it, ['shield']);
  for (const it of are(['hand', 'sleeve'])) put(it, slots.shield ? ['handR'] : LEFT.includes(it.id) ? ['handL', 'handR'] : ['handR', 'handL']);
  for (const it of are(['shoulder'])) put(it, slots.handR ? ['shoulderL', 'shoulderR'] : ['shoulderR', 'shoulderL']);
  return { slots, of };
}

/**
 * A swing has to know its outcome before it lands: a miss is dodged, and a shield is raised in time. Marks swings with
 * `miss` or `block`, and the hits a worn shield stops with `block` and `stop`, the damage its own block took off.
 * What stops damage is told in `from` which weapon it stopped.
 * shields: uids of the shields each mech wears. It raises its one shield for all of them, and for damage taken by armor.
 */
export function foretell(events, shields) {
  events.forEach((e, i) => {
    if (e.k !== 'swing') return;
    const worn = shields[1 - e.side];
    let stop = 0;
    for (const n of events.slice(i + 1)) {
      if (n.k === 'prevent' && n.side !== e.side) n.from = e.uid;
      if (n.k === 'prevent' && n.side !== e.side && worn.includes(n.uid)) { n.block = true; stop += n.n; continue; }
      if (n.uid !== e.uid || n.by !== e.by) continue;
      if (n.k === 'swing') break;
      if (n.k === 'miss') { e.miss = true; break; }
      if (n.k !== 'hurt' || n.tag) continue;
      if (worn.length && stop + n.soak > 0) { e.block = n.block = true; n.stop = stop; stop = 0; }
    }
  });
}
