// What a mech wears: up to two things in its hands and two weapons on its back. grid.js says which gear that is.
import { ITEMS } from '../data/items.js';

/** Where each weapon goes. Sleeves are worn over the hand instead of held in it. */
const KINDS = {
  shoulder: ['cannon', 'gatling', 'mortar', 'sporelob', 'toaster', 'shriek', 'siege', 'cryocannon', 'moltenmortar', 'thorncannon', 'leftovers'],
  hand: ['baguette', 'blaster', 'bramble', 'cryo', 'swordfish', 'fork', 'peashooter', 'skillet', 'knife', 'saw', 'skewer', 'cleaver', 'carrion', 'saber', 'brand', 'shockrail', 'flambe', 'siphon', 'thunder', 'crustmaul', 'glaive', 'carvers', 'filleter', 'spiker', 'fourleaf', 'nightshade',
    'mop', 'lighter', 'conch', 'lash', 'bloodletter', 'ladle', 'freezerfang', 'brothdrinker', 'everflame', 'venomladle', 'ghostshiv', 'arccutter', 'oyster', 'blackout', 'cathedral',
    'layersaber', 'blackthorn', 'artichoke', 'carvingstation', 'mutineer', 'gourd', 'liondance', 'breadhammer', 'sausagechain', 'halberd', 'spikedladle', 'splitter', 'brambleladle', 'longbow', 'urchinbow', 'fourleafbow', 'nightshadebow', 'mochiladle', 'nullknife', 'moltenshiv', 'flamesaber', 'infernosaber', 'firelash', 'fireladle', 'shears', 'magpieladle', 'sickle', 'warsickle', 'illladle', 'hexknife', 'returnrib', 'returnshiv', 'can', 'peabomb', 'expired', 'flashfry', 'wrench', 'chainsaw', 'stormladle'],
  sleeve: ['drill', 'talons', 'breacher', 'splicer', 'crackers', 'rotbore', 'moltendrill', 'blazingdrill', 'longdrill'],
};
export const MODELS = Object.fromEntries(Object.entries(KINDS).flatMap(([kind, ids]) => ids.map(id => [id, kind])));

export const LIMIT = 2;
/** 'hands' for hand weapons and shields, 'back' for back weapons, nothing for anything else. */
export const placeOf = id => ITEMS[id].type === 'shield' ? 'hands' : { shoulder: 'back', hand: 'hands', sleeve: 'hands' }[MODELS[id]];
export const carried = (items, place) => items.filter(it => placeOf(it.id) === place);

const RANK = 'crelgu';
/** Biggest and rarest first. */
export const byWeight = (a, b) => weight(b) - weight(a) || a.uid - b.uid;
const weight = it => { const d = ITEMS[it.id]; return RANK.indexOf(d.rarity) * 100 + (d.dmg ? d.dmg[0] + d.dmg[1] : 0); };
/** What has to come off so that the rest can be worn. The biggest stay. */
export const surplus = items => ['hands', 'back'].flatMap(p => carried(items, p).sort(byWeight).slice(LIMIT));
