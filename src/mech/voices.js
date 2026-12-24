// Which sound of src/ui/sound.js each weapon makes when it goes off. What is not listed here fires shells, or cuts through the air.
const VOICES = {
  lob: ['mortar', 'moltenmortar', 'sporelob', 'toaster', 'leftovers'],
  bolt: ['shockrail', 'blaster', 'spiker', 'fourleaf', 'nightshade', 'shriek'],
  frost: ['cryo', 'cryocannon'],
  bow: ['longbow', 'urchinbow', 'fourleafbow', 'nightshadebow'],
  toss: ['can', 'peabomb', 'expired', 'flashfry', 'returnrib', 'returnshiv'],
  motor: ['saw', 'drill', 'rotbore', 'chainsaw', 'moltendrill', 'blazingdrill', 'longdrill', 'carrion'],
};
export const NAMED = Object.values(VOICES).flat();
const OF = Object.fromEntries(Object.entries(VOICES).flatMap(([voice, ids]) => ids.map(id => [id, voice])));
export const voice = (id, melee) => OF[id] || (melee ? 'swing' : 'shot');
/** From 0 for a weapon that goes off all the time to 1 for one that takes four seconds. */
export const heft = secs => Math.max(0, Math.min(1, (secs - .6) / 3.4));
