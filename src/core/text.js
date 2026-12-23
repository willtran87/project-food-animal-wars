// Tooltip text generated from the same effect data the fight runs. {key} tokens become status icons in the UI.
import { ITEMS, CLASSES } from '../data/items.js';
import { glandFx } from './fight.js';

export const STATUS = {
  spice: ['Spice', 'Weapons deal +1 damage per stack.'],
  sizzle: ['Sizzle', 'All items trigger 2% faster per stack.'],
  lock: ['Lock-On', '+5% accuracy per stack.'],
  broth: ['Broth', 'Fuel spent by some machines and weapons.'],
  mend: ['Regrowth', 'Heals 1 hull per stack every 2s.'],
  barbs: ['Barbs', 'Melee attackers take 1 damage per stack, up to the damage they dealt.'],
  leech: ['Siphon', 'Melee hits heal 1 hull per stack, up to the damage dealt.'],
  ash: ['Ashblind', '-5% accuracy per stack.'],
  frost: ['Frost', 'All items trigger 2% slower per stack.'],
  rot: ['Rot', 'Takes 1 damage per stack every 2s. Ignores armor.'],
  armor: ['Armor', 'Absorbs 1 damage per point.'],
  charge: ['Charge', 'Weapons spend it to attack. Refills 1 per second.'],
  hull: ['Hull', 'At zero, the frame is disabled.'],
  stun: ['Stun', 'Pauses all item cooldowns.'],
};

export const TYPES = {
  melee: 'Melee weapon', ranged: 'Ranged weapon', bag: 'Rack', gadget: 'Gadget', shield: 'Shield', armor: 'Armor',
  helmet: 'Helmet', gloves: 'Gloves', boots: 'Boots', critter: 'Critter', food: 'Food', flask: 'Flask', gland: 'Gland', tuning: 'Tuning',
};
export const PLACES = { hands: 'one hand', back: 'back' };
export const pct = v => `${Math.round(v * 1000) / 10}%`;
const who = (of, n = 2) => ({ any: n > 1 ? 'items' : 'item', weapon: n > 1 ? 'weapons' : 'weapon', food: 'food', flask: n > 1 ? 'flasks' : 'flask', critter: n > 1 ? 'critters' : 'critter', melee: n > 1 ? 'melee weapons' : 'melee weapon', ranged: n > 1 ? 'ranged weapons' : 'ranged weapon' }[of || 'any'] || `${of} items`);

export const list = parts => parts.length < 2 ? parts.join('') : `${parts.slice(0, -1).join(', ')} and ${parts.at(-1)}`;

function amount(v) {
  if (typeof v !== 'object') return v;
  if (Array.isArray(v)) return v.join('–');
  const src = v.per === 'foeFrost' ? "your opponent's {frost}" : `your {${v.per}}`;
  return `${v.x}x ${src} (max ${v.max})`;
}

/** An amount and its unit, for amounts that count the stars. */
function each(v, unit) {
  if (v?.per === 'free') return `${v.x} ${unit} for each empty {star} rack slot`;
  if (v?.per === 'stars') return `${v.base ? `${v.base} ${unit}, and ` : ''}${v.x} more for each {star} ${who(v.of, 1)}`;
  return `${v} ${unit}`;
}

function action([k, x, y]) {
  switch (k) {
    case 'gain': return `gain ${amount(y)} {${x}}`;
    case 'suffer': return `take ${y} {${x}}`;
    case 'inflict': return `inflict ${amount(y)} {${x}}`;
    case 'hex': return `inflict ${x} random debuff${x > 1 ? 's' : ''}`;
    case 'random': return `gain ${x} random buff${x > 1 ? 's' : ''}`;
    case 'top': return `gain ${x} of the buff you have most of`;
    case 'bulk': return `gain ${x} maximum {hull}`;
    case 'convert': return `turn ${x} {hull} into ${y} {armor}`;
    case 'armor': return typeof x === 'object' ? `gain {armor} equal to ${amount(x)}` : `gain ${x} {armor}`;
    case 'heal': return `heal ${each(x, '{hull}')}`;
    case 'steal': return `steal ${x} {hull}`;
    case 'dmg': return typeof x === 'object' && !Array.isArray(x) ? `deal damage equal to ${amount(x)}` : `deal ${amount(x)} damage`;
    case 'hurt': return `lose ${x} {hull}`;
    case 'charge': return `restore ${x} {charge}`;
    case 'drain': return `drain ${x} {charge}`;
    case 'shred': return `destroy ${each(x, '{armor}')}`;
    case 'stun': return `{stun} for ${x}s`;
    case 'grow': return `this gains +${x} damage`;
    case 'hone': return `{star} weapons gain +${x} damage`;
    case 'dull': return `take back ${x} damage that each enemy weapon gained in battle`;
    case 'haste': return `this attacks ${pct(x)} faster`;
    case 'resist': return `resist the next ${x} debuff${x > 1 ? 's' : ''}`;
    case 'invuln': return `become untouchable for ${x}s`;
    case 'guard': return `take ${pct(x)} less damage for ${y}s`;
    case 'rushIn': return `items inside trigger ${pct(x)} faster for ${y}s`;
    case 'cleanse': return `cleanse ${x} debuff${x > 1 ? 's' : ''}${y ? `, healing ${y} {hull} for each` : ''}`;
    case 'purge': return `strip ${x} random buff`;
    case 'pilfer': return `take ${x} random buff from your opponent`;
    case 'again': return 'attack for free';
    case 'echo': return 'that weapon attacks again for free';
    case 'poke': return `trigger a random {star} ${who(x, 1)}`;
    case 'pokeAll': return `trigger every {star} ${who(x, 1)}`;
    default: return k;
  }
}

function mods(f) {
  const out = [];
  if (f.dmg) out.push(`+${f.dmg} damage`);
  if (f.dmgPct) out.push(`+${pct(f.dmgPct)} damage`);
  if (f.hull) out.push(`+${f.hull} {hull}`);
  if (f.acc) out.push(`+${pct(f.acc)} accuracy`);
  if (f.crit) out.push(`+${pct(f.crit)} crit chance`);
  if (f.critPer) out.push(`+${pct(Object.values(f.critPer)[0])} crit chance per {${Object.keys(f.critPer)[0]}}`);
  if (f.critDmg) out.push(`+${pct(f.critDmg)} crit damage`);
  if (f.dmgPer) out.push(`+1 damage per ${Math.round(1 / Object.values(f.dmgPer)[0])} {${Object.keys(f.dmgPer)[0]}}`);
  if (f.speed) out.push(`${pct(Math.abs(f.speed))} ${f.speed < 0 ? 'slower' : 'faster'}`);
  if (f.save) out.push(`${pct(f.save)} less {charge} used`);
  if (f.speedPer) out.push(`${pct(Object.values(f.speedPer)[0])} faster per {${Object.keys(f.speedPer)[0]}} (max ${pct(f.cap)})`);
  return list(out);
}

const SELF = {
  maxCharge: v => `+${v} maximum {charge}`, regen: v => `{charge} refills ${pct(v)} faster`, healing: v => `All healing +${pct(v)}`,
  hull: v => `+${pct(v)} {hull}`, stunResist: v => `Stuns are ${pct(v)} shorter`, overAim: () => 'Accuracy above 100% becomes crit chance',
};

function when(f, def) {
  const nth = f.nth;
  switch (f.on) {
    case 'start': return 'Battle start';
    case 'every': return `Every ${def.cd}s`;
    case 'hit': return nth ? `Every ${nth} hits` : 'On hit';
    case 'attack': return 'On attack';
    case 'crit': return 'On crit';
    case 'miss': return 'On miss';
    case 'struck': return f.by === 'melee' ? 'When hit in melee' : 'When hit by a weapon';
    case 'below': return `Hull drops below ${pct(f.pct)}`;
    case 'both': return `Both mechs are below ${pct(f.pct)} {hull}`;
    case 'starHit': return 'A {star} weapon hits';
    case 'starUsed': return `A {star} ${who(f.of, 1)} is used`;
    case 'star': return nth === 1 ? `A {star} ${who(f.of, 1)} triggers` : f.of === 'weapon' ? `Every ${nth} {star} weapon attacks` : `{star} items trigger ${nth} times`;
    case 'empty': return 'You run out of {charge}';
    case 'at': return `After ${f.t}s`;
    case 'healed': return `Every ${nth} {hull} healed`;
    case 'armored': return `Every ${nth} {armor} gained`;
    case 'inUsed': return `${who(f.of, 1)[0].toUpperCase()}${who(f.of, 1).slice(1)} inside is used`;
    case 'meltdown': return 'Meltdown begins';
    default: return f.on;
  }
}

const OPENS = {
  scrap: n => `gain ${n} scrap`, gland: () => 'grow a budding gland', find: n => `find a random item worth up to ${n} scrap`,
  melt: v => `melt ${v === 'all' ? 'this and the' : 'the'} {star} items into different gear of the same total value`,
  pack: v => `get gear worth ${pct(v - 1)} more, instead of scrap`,
};
const HATCH = {
  sale: v => `+${pct(v)} chance that an offer is half price`, salvage: v => `+${pct(v)} chance of salvage when the hatch opens`, limit: n => `you can own ${n} more piece of salvage`,
  lift: () => 'every restock moves one offer up a rarity', swap: v => `${pct(v)} chance of a swap offer with each restock`,
  racks: v => `${pct(v)} of offers become racks`, rackSale: v => `+${pct(v)} chance that a rack is half price`,
};
const STOCK = { gland: 'Glands are', all: 'Every pilot’s gear is', none: 'Your own pilot’s gear is no longer' };
const cap = t => t[0].toUpperCase() + t.slice(1);

export function line(f, def) {
  if (f.blind) return 'Holds a random tuning. You see which one after you buy it.';
  if (f.shop) return `When the hatch opens: ${list(Object.entries(f.shop).map(([k, v]) => OPENS[k](v)))}.`;
  if (f.hatch) return Object.entries(f.hatch).map(([k, v]) => `${cap(HATCH[k](v))}.`).join(' ');
  if (f.stock) return `${STOCK[f.stock] || `${CLASSES[f.stock].name} gear is`} offered in the hatch.`;
  if (f.self) return Object.entries(f.self).map(([k, v]) => SELF[k](v)).join('. ') + '.';
  if (f.boost) return `This triggers ${mods(f.boost)}.`;
  if (f.aura) {
    const t = { '*': `{star} ${who(f.of)}`, in: `Items inside`, all: `All your ${who(f.of)}` }[f.aura];
    return `${t[0].toUpperCase() + t.slice(1)}: ${mods(f)}.`;
  }
  if (f.per) return f.other ? `10% faster for each {star} food of another kind.` : `${mods(f)} for each {star} ${who(f.of, 1)}.`;
  const bits = [];
  if (f.prevent) bits.push(f.prevent > 900 ? 'dodge the attack' : `prevent ${f.prevent} damage`);
  bits.push(...(f.do || []).map(action));
  const cost = f.use ? `spend ${Object.entries(f.use).map(([k, v]) => `${v} {${k}}`).join(', ')} to ` : '';
  const chance = f.chance ? `${pct(f.chance)} chance to ` : '';
  return `${when(f, def)}: ${chance}${cost}${list(bits)}.${f.consume ? ' Used once.' : f.on === 'below' ? ' Once per battle.' : ''}`;
}

export function describe(id) {
  const def = ITEMS[id];
  if (def.gland) return [
    ...def.slot.weapon.map(f => ['In a weapon', line(f, def)]),
    ...def.slot.armor.map(f => ['In armor', line(f, def)]),
    ...def.slot.loose.map(f => ['In the rack', line(f, def)]),
  ];
  const cells = def.map.join('').split('#').length - 1;
  const out = def.type === 'bag' ? [['', `Adds ${cells} rack slot${cells > 1 ? 's' : ''}.`]] : [];
  if (def.type === 'bag' && def.cls) out.push(['On the mech', 'weapons and shields that touch this rack. Two in its hands, two on its back.']);
  if (def.twice) out.push(['', 'Attacks twice.']);
  if (def.pierce) out.push(['', def.pierce >= 1 ? 'Ignores armor.' : `Ignores ${pct(def.pierce)} of armor.`]);
  return out.concat(def.fx.map(f => ['', line(f, def)]));
}
export const describeSocket = (hostId, glandId) => glandFx(ITEMS[hostId], glandId).map(f => line(f, ITEMS[hostId]));
