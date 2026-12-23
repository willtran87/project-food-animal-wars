// Tooltip text generated from the same effect data the fight runs. {key} tokens become status icons in the UI.
import { ITEMS, CLASSES, FLAVOURS, flavourFx } from '../data/items.js';
import { isStart } from './grid.js';
import { glandFx, CHILLED, CORNER } from './fight.js';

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
  helmet: 'Helmet', gloves: 'Gloves', boots: 'Boots', critter: 'Critter', food: 'Food', flask: 'Flask', gland: 'Gland', tuning: 'Tuning', plate: 'Belt plate', ticket: 'Order ticket',
};
export const PLACES = { hands: 'one hand', back: 'back' };
export const pct = v => `${Math.round(v * 1000) / 10}%`;
/** What an item can be marked with, besides its type. Gear can ask for these on its stars. */
export const TAGS = {
  hot: 'Hot', cold: 'Cold', toxic: 'Toxic', fresh: 'Fresh', brew: 'Brew', blood: 'Blood', spoiled: 'Spoiled', loud: 'Loud', bio: 'Bio', tech: 'Tech',
  can: 'Can', dumpling: 'Dumpling', fortune: 'Fortune', food: 'Food',
};
export const tagsOf = def => Object.keys(TAGS).filter(t => def.tags.includes(t)).map(t => TAGS[t]);
const NOUNS = {
  any: ['item', 'items'], weapon: ['weapon', 'weapons'], food: ['food', 'food'], flask: ['flask', 'flasks'], critter: ['critter', 'critters'], melee: ['melee weapon', 'melee weapons'], ranged: ['ranged weapon', 'ranged weapons'],
  shield: ['shield', 'shields'], armor: ['piece of armor', 'armor'], can: ['can', 'cans'], dumpling: ['dumpling', 'dumplings'], basic: ['Common melee weapon', 'Common melee weapons'], forged: ['fused weapon', 'fused weapons'],
  plate: ['plate', 'plates'], ticket: ['ticket', 'tickets'], toxicfood: ['Toxic food', 'Toxic foods'], common: ['Common item', 'Common items'], made: ['fused item', 'fused items'], page: ['cookbook or sachet', 'cookbooks and sachets'],
  opener: ['item with a battle start effect', 'items with a battle start effect'], cockatrice: ['cockatrice', 'cockatrices'], sachet: ['sachet', 'sachets'], thorny: ['item that gives {barbs}', 'items that give {barbs}'],
  grafted: ['item with a gland', 'items with a gland'], salvage: ['piece of salvage', 'pieces of salvage'],
};
const who = (of = 'any', n = 2) => NOUNS[of]?.[n > 1 ? 1 : 0] || (TAGS[of] ? `${TAGS[of]} item${n > 1 ? 's' : ''}` : `${ITEMS[of].name}${n > 1 ? 's' : ''}`);
/** What an effect calls the slots it looks at. */
const slot = f => ([f.at, f.aura, f.per].includes('+') ? '{dia}' : '{star}');
/** The name of a stack, an opponent's stack or a count of them, as in "+1 damage per ...". */
const pile = k => k === 'buffs' ? 'buff' : k === 'debuffs' ? 'debuff' : k === 'melt' ? 'point of Meltdown damage' : k.startsWith('foe:') ? `${pile(k.slice(4))} on your opponent` : `{${k}}`;

export const list = parts => parts.length < 2 ? parts.join('') : `${parts.slice(0, -1).join(', ')} and ${parts.at(-1)}`;

function amount(v) {
  if (typeof v !== 'object') return v;
  if (Array.isArray(v)) return v.join('–');
  const src = v.per.startsWith('foe:') ? `your opponent’s {${v.per.slice(4)}}` : `your {${v.per}}`;
  return `${v.x < 1 ? `${pct(v.x)} of` : `${v.x}x`} ${src} (max ${v.max})`;
}

const PLACE = { first: 'if it is the first', even: 'if an even number came before it', odd: 'if an odd number came before it', unique: 'if no ticket is on the rail twice' };
/** An amount and its unit, for amounts that count something. */
function each(v, unit) {
  if (v?.per === 'own') return `${v.x} ${unit} for each ${who(v.of, 1)} you have`;
  if (v?.per === 'held') return `${v.x} ${unit} for each ${who(v.of, 1)} inside${v.max ? ` (max ${v.max})` : ''}`;
  if (v?.per === 'before') return v.base ? `${v.base} ${unit}, and ${v.x} more for each ticket before it` : `${v.x} ${unit} for each ticket before it`;
  if (v?.per === 'pairs') return `${v.x} ${unit} for each pair of the same ticket before it`;
  if (v?.per === 'hexed') return `${v.x} ${unit} for each debuff on your opponent, for each {star} item`;
  if (v?.per === 'grown') return `${amount(v.base)} ${unit}, and as much more as this has gained`;
  if (v?.per === 'acts') return `${v.base} ${unit} (+${v.x} each time)`;
  if (v?.per === 'first') return `${v.base + v.x} ${unit} the first time, ${v.base} after that`;
  if (v?.per === 'missing') return `${unit} worth ${pct(v.x)} of the {hull} you have lost`;
  if (typeof v?.per === 'object') return `${amount(v.base)} ${unit} (${list(Object.entries(v.per).map(([k, n]) => `+${n} per {${k}}`))})`;
  if (v?.per === 'free') return `${v.x} ${unit} for each empty {star} rack slot${v.of ? ` or {star} ${who(v.of, 1)}` : ''}`;
  if (v?.per === 'stars') return v.base ? `${amount(v.base)} ${unit}, and ${v.x} more for each {star} ${who(v.of, 1)}` : `${v.x} ${unit} for each {star} ${who(v.of, 1)}`;
  if (v?.per === 'dealt') return `1 ${unit} per ${Math.round(1 / v.x)} damage dealt`;
  return `${amount(v)} ${unit}`;
}

/** What an arc does to the gear under it: {speed: [.1, .05]} is 10%, and 5% more for each further cell. */
const ride = gives => list(Object.entries(gives).map(([k, [now, more]]) => `${mods({ [k]: now })}, and ${k === 'dmg' ? more : pct(more)} more for each further cell`));
const during = secs => secs === 'rage' ? ' until it ends' : ` for ${secs}s`;
const BUFF = n => `buff${n > 1 ? 's' : ''}`;
const either = parts => parts.length < 2 ? parts.join('') : `${parts.slice(0, -1).join('; ')}; or ${parts.at(-1)}`;
function action([k, x, y, z]) {
  switch (k) {
    case 'arc': return `send ${y?.reach ? 'an arc down each path' : 'an arc'}${y?.every ? `, a cell every ${y.every}s` : ''}${Object.keys(x || {}).length ? `. ${cap(who(y?.of, 1))} under it: ${ride(x)}` : ''}${y?.reach ? `. Each item it comes to gives ${y.reach[1]} {${y.reach[0]}}, or ${y.reach[3]} if it is ${TAGS[y.reach[2]]}` : ''}`;
    case 'resend': return `everything inside that sends arcs sends them once more, ${pct(x - 1)} faster`;
    case 'flash': return `put the cells in front of it under current for ${x}s. Items there trigger ${pct(y)} faster for each of their cells`;
    case 'store': return 'store an arc';
    case 'unleash': return `each stored arc moves one item ${x}s closer to triggering, {star} items first, every item only once. Later arcs do so at once`;
    case 'sooner': return `this goes off ${x}s sooner`;
    case 'push': return `the {star} item moves ${x}s${y ? `, or ${x + y}s if it is not a weapon,` : ''} closer to triggering${y ? '' : ' (a fifth of that if other gear has pushed it)'}`;
    case 'pushPart': return `the {star} item moves ${pct(x)} of its cooldown closer to triggering (a fifth of that if other gear has pushed it)`;
    case 'stirEnd': return `the {dia} ${who(x, 1)} gets ${mods(y)}${z > 1 ? ` (up to ${z} times)` : ''}`;
    case 'gnaw': return y ? `take ${pct(x)} of your opponent’s buffs` : `strip ${pct(x)} of your opponent’s buffs`;
    case 'tire': return `this takes ${x}s longer from then on`;
    case 'rest': return 'this is as quick as at the start again';
    case 'spin': return `gain ${either(x.map(([b, n]) => `${n} {${b}}`)).replaceAll(';', ',')}, by chance. Twice as much if it is the same as the last time`;
    case 'daze': return `{stun} yourself for ${x}s`;
    case 'recoup': return `get back ${pct(x)} of the buffs and {charge} you spent since the last time`;
    case 'gain': return `gain ${each(y, `{${x}}`)}${z ? ` for ${z}s` : ''}`;
    case 'each': return `gain ${x} of every buff`;
    case 'suffer': return `take ${y} {${x}}${z ? ` for ${z}s` : ''}`;
    case 'regen': return `{charge} refills ${pct(x)} faster`;
    case 'cash': return `spend up to ${x} {charge} and gain ${y} random buffs for each`;
    case 'tilt': return `gain ${x[1]} {${x[0]}} if fewer items stand to the left of this, ${y[1]} {${y[0]}} if fewer stand to the right, or both in balance`;
    case 'rushEnd': return `the {dia} item triggers ${pct(x)} faster for ${y}s (max ${pct(x * z)})`;
    case 'hurryQuiet': return `a random item that is not Loud moves ${x}s closer to triggering`;
    case 'redo': return 'this triggers again';
    case 'inflict': return `inflict ${each(y, `{${x}}`)}${z ? ` for ${z}s` : ''}`;
    case 'least': if (typeof y === 'object') return `gain ${x.map(b => `${y[b]} {${b}}`).join(', ').replace(/, (?=[^,]*$)/, ' or ')}, whichever you have least of`;
      return `gain ${y} ${list(x.map(b => `{${b}}`)).replace(' and ', ' or ')}, whichever you have least of`;
    case 'rage': return `${list(x.map(action))} while Cornered`;
    case 'oneOf': return `${y === 2 ? 'two of these, by chance' : 'one of these'}: ${either(x.map(a => list(a.map(action))))}`;
    case 'now': return `${y ? 'ignore {armor} and ' : ''}deal +${x} damage with this attack`;
    case 'next': return `deal +${x} damage with the next hit`;
    case 'sure': return 'hit after all';
    case 'thrifty': return `this uses ${pct(x)} less {charge}`;
    case 'ace': return x > 1 ? `your next ${x} hits crit` : 'your next hit crits';
    case 'aceStars': return `the next hit of every {star} weapon crits`;
    case 'revive': return `come back with ${typeof x === 'number' ? `${pct(x)} of your {hull}` : `${x.x} {hull} for each {${x.per}}`}`;
    case 'burnAll': return `spend all your {${x}}`;
    case 'melt': return 'your opponent takes the next Meltdown damage early';
    case 'reflect': return `reflect the next ${x} debuffs`;
    case 'protect': return `protect ${x} ${BUFF(x)} from being stripped`;
    case 'truce': return `both sides take ${pct(x)} less damage for ${y}s`;
    case 'sour': return `your opponent cannot heal for ${x}s`;
    case 'rushStars': return `{star} items trigger ${pct(x)} faster${during(y)}`;
    case 'rushBelt': return `the belt runs ${pct(x)} faster for ${y}s`;
    case 'stir': return `{star} ${who(x)} get ${mods(y)}${z > 1 ? ` (up to ${z} times)` : ''}`;
    case 'stirAll': return `all your ${who(x)} get ${mods(y)}`;
    case 'hurryAll': return `all your items move ${x}s closer to triggering`;
    case 'curse': return `inflict ${x} debuffs, each a random one`;
    case 'worst': return `inflict ${x} of the debuff your opponent has least of`;
    case 'wither': return `take ${y} {${x}} off your opponent`;
    case 'stripEach': return `strip ${x} of every buff your opponent has`;
    case 'call': return 'serve the next ticket';
    case 'hasteRail': return `tickets come ${pct(x)} faster`;
    case 'thicken': return `take ${pct(x)} less damage from items that are not weapons`;
    case 'sear': return `your items that are not weapons deal ${pct(x)} more damage`;
    case 'calm': return `resist ${each(x, 'crit')}`;
    case 'mirror': return `let all your healing hit your opponent too for ${x}s`;
    case 'thirst': return `your weapons steal ${pct(x)} of their damage for ${y}s`;
    case 'sharp': return `this gets +${pct(x)} crit chance`;
    case 'stirIn': return `${who(x)} inside get ${mods(y)}${z > 1 ? ` (up to ${z} times)` : ''}`;
    case 'serve': return 'serve the next {star} plate';
    case 'maxCharge': return `+${x} maximum {charge}`;
    case 'tonic': return `your healing +${pct(x)}`;
    case 'cloy': return `your opponent’s healing -${pct(x)}`;
    case 'clear': return `remove all {${x}} from your opponent`;
    case 'envy': return `strip ${x} of the buff you have most of, and gain ${x} of it`;
    case 'hurry': return `your slowest item moves ${x}s closer to triggering`;
    case 'hurryStars': return `{star} items move ${x}s closer to triggering`;
    case 'nudge': return `all your ${who(x)} count one more trigger`;
    case 'restart': return x ? 'repeat the battle start effects of a random {star} item' : '{star} items repeat their battle start effects';
    case 'pour': return 'the effect of a random flask';
    case 'repour': return `it works again ${x}s later`;
    case 'hex': return `inflict ${x} random debuff${x > 1 ? 's' : ''}`;
    case 'random': return `gain ${x} random ${BUFF(x)}`;
    case 'top': return `gain ${x} of the buff you have most of`;
    case 'bulk': return `gain ${each(x, 'maximum {hull}')}`;
    case 'convert': return `turn ${x} {hull} into ${y} {armor}`;
    case 'armor': return x?.max && !x.base ? `gain {armor} equal to ${amount(x)}` : `gain ${each(x, '{armor}')}`;
    case 'heal': return `heal ${each(x, '{hull}')}`;
    case 'steal': return `steal ${x} {hull}`;
    case 'dmg': return `${x?.max && !x.base ? `deal damage equal to ${amount(x)}` : `deal ${each(x, 'damage')}`}${y ? `, ${y < 1 ? `ignoring ${pct(y)} of` : 'ignoring'} {armor}` : ''}`;
    case 'hurt': return `lose ${x} {hull}`;
    case 'charge': return `restore ${x} {charge}`;
    case 'drain': return `drain ${x} {charge}`;
    case 'shred': return `destroy ${each(x, '{armor}')}`;
    case 'stun': return `{stun} for ${x}s`;
    case 'grow': return `add ${x} damage to this${y ? ` (up to ${y})` : ''}`;
    case 'double': return 'the next attack fires twice';
    case 'load': return `the next hit inflicts ${y} more {${x}}`;
    case 'keen': return x < 1 ? `+${pct(x)} crit chance for ${y}s` : `all your attacks crit for ${y}s`;
    case 'hone': return `add ${x} damage to {star} weapons`;
    case 'dull': return `take back ${x} damage that each enemy weapon gained in battle`;
    case 'haste': return `make this ${pct(Math.abs(x))} ${x < 0 ? 'slower' : 'faster'}`;
    case 'resist': return `resist the next ${x} ${y ? `{${y}}` : `debuff${x > 1 ? 's' : ''}`}`;
    case 'invuln': return `become untouchable for ${x}s`;
    case 'guard': return `take ${pct(x)} less damage${during(y)}`;
    case 'rushIn': return `items inside trigger ${pct(x)} faster${during(y)}`;
    case 'cleanse': return z ? `cleanse ${x} {${z}}` : `cleanse ${each(x, `debuff${x > 1 ? 's' : ''}`)}${y ? `, healing ${y} {hull} for each` : ''}`;
    case 'purge': return y ? `strip ${x} {${y}}` : `strip ${x} random ${BUFF(x)}`;
    case 'pilfer': if (x.per) return `take ${x.base + x.x} random buffs from your opponent the first time, ${x.base} after that`;
      return `take ${x} random ${BUFF(x)} from your opponent${y ? `, {${y}} first` : ''}`;
    case 'again': return 'attack for free';
    case 'echo': return 'that weapon attacks again for free';
    case 'poke': return `trigger a random {star} ${who(x, 1)}`;
    case 'pokeAll': return `trigger every {star} ${who(x, 1)}`;
    default: return k;
  }
}

function mods(f) {
  const out = [];
  if (f.dmg) out.push(`${f.dmg > 0 ? '+' : ''}${f.dmg} damage`);
  if (f.dmgPct) out.push(`+${pct(f.dmgPct)} damage`);
  if (f.hull) out.push(`+${f.hull} {hull}`);
  if (f.acc) out.push(`+${pct(f.acc)} accuracy`);
  if (f.crit) out.push(`+${pct(f.crit)} crit chance`);
  if (f.critPer) out.push(...Object.entries(f.critPer).map(([k, v]) => `+${pct(v)} crit chance per ${pile(k)}`));
  if (f.critDmg) out.push(`+${pct(f.critDmg)} crit damage`);
  if (f.dmgPer) out.push(...Object.entries(f.dmgPer).map(([k, v]) => v < 1 && !k.startsWith('foe') ? `+1 damage per ${Math.round(1 / v)} ${pile(k)}${k.startsWith('buff') ? 's' : ''}` : `+${v} damage per ${pile(k)}`));
  if (f.speed) out.push(`${pct(Math.abs(f.speed))} ${f.speed < 0 ? 'slower' : 'faster'}`);
  if (f.save) out.push(`${pct(f.save)} less {charge} used`);
  if (f.luck) out.push(`chance effects are ${pct(f.luck)} more likely`);
  if (f.twin) out.push(`${pct(f.twin)} chance to double a buff`);
  if (f.repeat) out.push(`${pct(f.repeat)} chance that on-hit effects happen twice`);
  if (f.sap) out.push(`heals ${pct(f.sap)} of its damage`);
  if (f.armorPct) out.push(`+${pct(f.armorPct)} {armor} given`);
  if (f.healPct) out.push(`+${pct(f.healPct)} healing`);
  if (f.last) out.push(`timed effects last ${pct(f.last)} longer`);
  if (f.block) out.push(`+${pct(f.block)} chance to block`);
  if (f.plate) out.push(`${pct(f.plate)} of their damage becomes {armor}`);
  if (f.reuse) out.push('can be thrown again and again');
  if (f.stop) out.push(f.stop === 1 ? 'block twice as much damage' : `block ${pct(f.stop)} more damage`);
  if (f.extra) out.push(`+${f.extra} use${f.extra > 1 ? 's' : ''}`);
  if (f.twinHex) out.push(`${pct(f.twinHex)} chance to double a debuff`);
  if (f.ripe) out.push(f.ripe === 1 ? 'inflict twice as much {rot}' : `inflict ${pct(f.ripe)} more {rot}`);
  if (f.thrift) out.push(`you get back ${pct(f.thrift)} of the buffs they spend`);
  if (f.savePer) out.push(`${pct(f.savePer.rage)} less {charge} used`);
  if (f.healPer) out.push(...Object.entries(f.healPer).map(([k, v]) => `+${pct(v)} healing per ${pile(k)} (max ${pct(f.cap)})`));
  if (f.speedPer?.rage) out.push(`${pct(f.speedPer.rage)} faster while Cornered`);
  else if (f.speedPer) out.push(`${pct(Object.values(f.speedPer)[0])} faster per {${Object.keys(f.speedPer)[0]}} (max ${pct(f.cap)})`);
  return list(out);
}

const SELF = {
  maxCharge: v => `+${v} maximum {charge}`, regen: v => v <= -1 ? 'Your {charge} no longer refills by itself' : `{charge} refills ${pct(v)} faster`,
  spare: v => `+${v} maximum {charge}, empty at battle start`, calmChance: v => `${pct(v)} chance to resist a crit`, healing: v => `All healing +${pct(v)}`,
  hull: v => `+${pct(v)} {hull}`, stunResist: v => `Stuns are ${pct(v)} shorter`, overAim: () => 'Accuracy above 100% becomes crit chance',
  plusHull: v => `+${v} {hull}`, bulkPct: v => `Gear gives ${pct(v)} more {hull}`, overheal: () => 'Healing above full raises your maximum {hull}',
  healHurt: v => `${pct(v)} of your healing also hits your opponent`, regenPer: v => `{charge} refills ${pct(v)} faster for each buff you have`,
  keepChance: v => `${pct(v)} chance to keep a buff that would be stripped`, refund: v => `You get back ${pct(v)} of the buffs you spend`,
  shrug: v => `${pct(v)} chance to resist a debuff`, shrugLock: v => `${pct(v)} chance per {lock} to resist a debuff`, reflectChance: v => `${pct(v)} chance to reflect a debuff`,
  deny: v => `Your opponent gains a buff: ${pct(v)} chance to cancel it`, stick: v => `${pct(v)} chance that your opponent fails to cleanse a debuff`,
  cleanseMore: v => `Your cleansing has a ${pct(v)} chance to remove one more`, openHex: v => `+${v} to every debuff you inflict at battle start`,
  chill: v => `Your items deal ${pct(v)} more damage at ${CHILLED} {frost} on your opponent. Weapon hits do not count`,
  barbsRanged: () => 'Your {barbs} also hurt ranged attackers', weaponSlow: v => `All weapons on both sides are ${pct(v)} slower`,
  rageLong: v => `Cornered lasts ${v}s longer`, rageTough: v => `While Cornered, take ${pct(v)} less damage`, secondWind: () => 'Half a second after Cornered ends, it starts once more',
  share: v => `${pct(v)} chance that a debuff you get lands on your opponent too`, stickRot: v => `${pct(v)} chance per {lock} that your opponent fails to cleanse {rot}`,
  rotCrit: v => `Your opponent’s {rot} can crit: ${pct(v)} chance per {lock}`, fifth: () => 'The fifth ticket is served twice',
  expose: v => `Your opponent takes ${pct(v)} more damage`,
  wounded: v => `You start the battle with only ${pct(1 - v)} of your {hull}`,
  beltLoop: () => 'When one plate is left on a Kaiten Belt, all the others come back', beltFirst: () => 'The first plate it serves counts twice',
  tough: v => `Take ${pct(v)} less damage`, plated: v => `While you have {armor}, take ${pct(v)} less damage`, soon: v => `Meltdown starts ${v}s sooner`,
};

function when(f, def) {
  const nth = f.nth;
  switch (f.on) {
    case 'start': return 'Battle start';
    case 'caught': return 'An arc comes to this';
    case 'every': return nth ? `Every ${nth}${nth === 3 ? 'rd' : 'th'} time this triggers` : `Every ${f.cd || def.cd}s`;
    case 'hit': return nth ? `Every ${nth} hits` : 'On hit';
    case 'attack': return nth ? `Every ${nth} attacks` : 'On attack';
    case 'crit': return 'On crit';
    case 'miss': return 'On miss';
    case 'foeMiss': return 'Your opponent misses';
    case 'struck': return f.by === 'melee' ? 'When hit in melee' : 'When hit by a weapon';
    case 'below': return `Hull drops below ${pct(f.pct)}`;
    case 'rage': return 'When Cornered';
    case 'fall': return 'Before a hit would take you down';
    case 'down': return 'When you go down';
    case 'slip': return 'When this would miss';
    case 'both': return `Both mechs are below ${pct(f.pct)} {hull}`;
    case 'starHit': return 'A {star} weapon hits';
    case 'starCrit': return 'A {star} weapon crits';
    case 'starDealt': return `Every ${nth} damage from {star} weapons`;
    case 'starBlock': return 'A {star} item blocks damage';
    case 'starUsed': return `A {star} ${who(f.of, 1)} is used`;
    case 'star': return nth === 1 ? `A ${slot(f)} ${who(f.of, 1)} triggers` : f.of === 'weapon' ? `Every ${nth} {star} weapon attacks` : `{star} items trigger ${nth} times`;
    case 'starGained': return !f.what ? `Every ${nth} buffs from {star} items` : `Every ${nth} {${f.what}} from {star} items`;
    case 'starArmor': return `Every ${nth} {armor} from {star} items`;
    case 'empty': return 'You run out of {charge}';
    case 'at': return Array.isArray(f.t) ? `Some time between ${f.t.join('s and ')}s` : `After ${f.t}s`;
    case 'healed': return `Every ${nth} {hull} healed`;
    case 'armored': return `Every ${nth} {armor} gained`;
    case 'dealt': return `Every ${nth} damage from items`;
    case 'gained': return f.of === 'buffs' ? `Every ${nth} buffs gained` : nth === 1 ? `Each {${f.of}} gained` : `Every ${nth} {${f.of}} gained`;
    case 'inflicted': return `Every ${nth} {${f.of}} inflicted`;
    case 'spent': return nth === 1 ? `You spend {${f.of}}` : `After ${nth} {${f.of}} spent`;
    case 'reach': return f.all ? `At ${list(Object.entries(f.all).map(([b, n]) => `${n} {${b}}`))}` : f.of === 'debuffs' ? `You carry ${f.min} debuffs` : `At ${f.min} ${pile(f.of)}`;
    case 'ready': return 'As soon as you can';
    case 'served': return f.if ? `Served, ${PLACE[f.if]}` : 'Served';
    case 'ticket': return 'A ticket is served';
    case 'inAct': return `${f.of === 'any' ? 'An item' : cap(who(f.of, 1))} inside triggers`;
    case 'foeBelow': return `Your opponent drops below ${pct(f.pct)} {hull}`;
    case 'starSpent': return `Every ${nth} buffs spent by {star} items`;
    case 'inUsed': return `${who(f.of, 1)[0].toUpperCase()}${who(f.of, 1).slice(1)} inside is used`;
    case 'meltdown': return 'Meltdown begins';
    default: return f.on;
  }
}

const OPENS = {
  scrap: n => `gain ${n} scrap`, gland: n => n > 1 ? `grow ${n} budding glands` : 'grow a budding gland', find: n => `find a random item worth up to ${n} scrap`,
  melt: v => `melt ${v === 'all' ? 'this and the' : 'the'} {star} items into different gear of the same total value`,
  pack: v => `get gear worth ${pct(v - 1)} more, instead of scrap`,
  prize: n => `grow a budding gland if ${n} Godly or Unique items stand on this`, fee: n => `pay ${n} scrap`, age: n => `it sells for ${n} scrap more`,
  gift: ids => `find a ${list(ids.map(id => ITEMS[id].name)).replace(' and ', ' or a ')}`,
  make: (id, f) => `${f.chance ? `${pct(f.chance)} chance to ` : ''}pay ${f.price} scrap for a ${ITEMS[id]?.name || 'random Common item'}`,
  burn: n => `everything that stands wholly on this burns into one item worth up to ${n} scrap more. Weapons, shields and gear with fusing off stay`,
  sprout: ({ of, n, id }) => `grow a ${ITEMS[id].name} if ${n} ${who(of, n)} are on your racks`,
  smash: v => `each Tip Jar has a ${pct(v)} chance to break and leave gear behind`,
};
const BUY = {
  open: () => 'it opens and becomes a random fortune', gland: () => 'comes with a budding gland', get: ids => `comes with ${list([ids].flat().map(id => `a ${ITEMS[id].name}`))}`,
  into: ids => `comes apart into ${list(ids.map(id => `a ${ITEMS[id].name}`))}`, shelf: id => `a ${ITEMS[id].name} takes its place in the hatch`,
  crate: n => `it opens and leaves gear worth ${n} scrap, now and then with a piece of salvage`,
  split: (tags, f) => `splits into two random ${tags.map(t => TAGS[t]).join(' or ')} items worth ${f.from} to ${f.to} scrap each`,
};
const HATCH = {
  sale: v => `+${pct(v)} chance that an offer is half price`, salvage: v => `+${pct(v)} chance of salvage when the hatch opens`, limit: n => `you can own ${n} more ${who('salvage', n)}`,
  lift: () => 'every restock moves one offer up a rarity', swap: v => `${pct(v)} chance of a swap offer with each restock`,
  racks: v => `${pct(v)} of offers become racks`, rackSale: v => `+${pct(v)} chance that a rack is half price`,
  saleOf: v => list(Object.entries(v).map(([of, n]) => `+${pct(n)} chance that ${`a ${who(of, 1)}`} is half price`)),
  dig: n => `Scrap Magnets find gear worth up to ${n} scrap more`, forged: () => 'fused gear is offered too', refill: () => 'when you buy food, another food takes its place',
  donor: v => `when you buy a gadget, ${pct(v)} chance that a fortune takes its place`, swapUp: n => `swaps give up to ${n} scrap more`, dumplets: v => `${pct(v)} of offers become Dumplets`,
  eggs: v => `${pct(v)} of offers become eggs`, crystals: v => `${pct(v)} of offers become Citrine Crystals`, sooner: () => 'eggs hatch a round sooner', cord: v => `when you buy a ${ITEMS.cord.name}, ${pct(v)} chance that another takes its place`,
};
const STOCK = { gland: 'Glands are', egg: 'All eggs are', ticket: 'Tickets are', all: 'Every pilot’s gear is', plate: 'Plates are', none: 'Your own pilot’s gear is no longer', critters: 'Every pilot’s critters are' };
const cap = t => t.replace(/^[a-z]/, c => c.toUpperCase());

export function line(f, def) {
  if (f.flavour) return def.flavours > 1 ? `Tastes of ${def.flavours} things at once, and of the first one twice. Keeps the flavours of the rings it is made from.` : `Comes in one of ${Object.keys(FLAVOURS).length} flavours, and you see which after you buy it. Battle start: gain ${list(Object.entries(FLAVOURS).map(([k, [, n]]) => `${n} {${k}}`)).replace(/ and (?=[^,]*$)/, ' or ')}.`;
  if (f.doubles) return `${cap(list(Object.values(ITEMS).filter(d => d.keep?.includes(def.id)).map(d => `a ${ITEMS[d.recipe[0]].name}`)).replace(' and ', ' or '))} that touches this becomes a Double one after the next battle.`;
  if (f.manual) return 'Your gear does not fuse after battle. Sell a Clock Gear to fuse everything that can be, right away.';
  if (f.winds) return 'Sell it: everything that can fuse does so right away. Brings no scrap.';
  if (f.idle) return 'Does nothing in battle. Sells for its full price.';
  if (f.drop) return 'A starting pack. It swaps itself for random racks and gear before the first shop.';
  if (f.award) return 'Your reward for starting a run after ten wins.';
  if (f.hatches) return `Hatches after ${f.hatches.after} rounds on your racks into a ${ITEMS[f.hatches.into].name}.`;
  if (f.buy) return `When bought: ${Object.entries(f.buy).filter(([k]) => BUY[k]).map(([k, v]) => BUY[k](v, f.buy)).join(', ')}.`;
  if (f.also) return `{star} ${who(f.of)} also count as ${TAGS[f.also]}.`;
  if (f.retag) return `{star} ${who(f.of)} become ${TAGS[f.retag]}.`;
  if (f.lend) return `${f.star ? '{star} ' : 'Your '}${ITEMS[f.lend].name}${f.star ? '' : 's'}: ${line(f.add, ITEMS[f.lend]).replace(/^Items inside: /, 'items inside are ')}`;
  if (f.blind) return 'Holds a random tuning. You see which one after you buy it.';
  if (f.shop) return `When the hatch opens: ${list(Object.entries(f.shop).filter(([k]) => OPENS[k]).map(([k, v]) => OPENS[k](v, f.shop)))}.`;
  if (f.hatch) return Object.entries(f.hatch).map(([k, v]) => `${cap(HATCH[k](v))}.`).join(' ');
  if (f.stock) return `${STOCK[f.stock] || `${CLASSES[f.stock].name} gear is`} offered in the hatch.`;
  if (f.self) {
    const t = Object.entries(f.self).map(([k, v]) => SELF[k](v)).join('. ');
    if (f.set) return `With ${list(f.set.map(id => ITEMS[id].name))}: ${t}.`;
    return f.kit ? `With exactly one ${list(f.kit.map(k => ({ boots: 'pair of boots' }[k] || k)))}: ${t[0].toLowerCase() + t.slice(1)}.` : f.per ? `${t} for each ${slot(f)} ${who(f.of, 1)}.` : `${t}.`;
  }
  if (f.boost) return Object.keys(f.boost).every(k => ['speed', 'speedPer', 'cap'].includes(k)) ? `This triggers ${mods(f.boost)}.` : `${cap(mods(f.boost))}.`;
  if (f.aura === 'worn') return `With exactly ${f.exactly} ${who(f.of)} on the mech: ${mods(f)}.`;
  if (f.aura) {
    const t = { '*': `{star} ${who(f.of)}`, '+': `The {dia} ${who(f.of, 1)}`, in: f.of === 'any' ? 'Items inside' : `${who(f.of)} inside`, all: `All your ${who(f.of)}` }[f.aura];
    return `${f.lit ? 'While an arc is on this, ' + t.replace(/^(All|The|Items)/, w => w.toLowerCase()) : t[0].toUpperCase() + t.slice(1)}: ${mods(f)}${f.plus ? `, and ${pct(f.plus.sap)} more for each {star} ${who(f.plus.of, 1)}` : ''}.`;
  }
  if (f.per) return f.other ? `10% faster for each {star} food of another kind.` : `${cap(mods(f))} for each ${f.distinct ? 'different ' : ''}${slot(f)} ${who(f.of, 1)}.`;
  const bits = [];
  if (f.prevent) bits.push(f.prevent > 900 ? 'dodge the attack' : `prevent ${f.prevent} damage`);
  bits.push(...(f.do || []).map(action));
  const ends = during('rage'); // said once, if it is true of everything
  if (bits.every(b => b.endsWith(ends))) bits.forEach((b, i) => { if (i < bits.length - 1) bits[i] = b.slice(0, -ends.length); });
  const cost = f.use ? `spend ${list(Object.entries(f.use).map(([k, v]) => k === 'any' ? `${v} random ${BUFF(v)}` : `${v} {${k}}`))} to ` : '';
  const [need, limit] = f.with || f.lack || [], state = !need ? '' : need === 'debuffs' ? `, if you have ${f.with ? 'any' : 'no'} debuffs` : `, ${f.with ? 'with at least' : 'below'} ${limit} ${pile(need)}`;
  const chance = f.chancePer ? `${list(Object.entries(f.chancePer).map(([k, v]) => `${pct(v)} chance per ${pile(k)}`))} to ` : f.chance ? `${pct(f.chance)} chance ${f.do?.[0]?.[0] === 'repour' ? 'that ' : 'to '}` : '';
  const only = f.above ? `, above ${pct(f.above)} {hull}` : f.under ? `, below ${pct(f.under)} {hull}` : '';
  const lit = f.lit === undefined ? '' : f.lit ? ', while an arc is on this' : ', without an arc on this', most = f.most && !f.consume ? ` Up to ${f.most} times per battle.` : '';
  return `${f.rage ? `While Cornered, ${when(f, def).replace(/^[A-Z]/, c => c.toLowerCase())}` : when(f, def)}${only}${state}${lit}: ${chance}${cost}${list(bits)}.${f.consume ? ' Used once.' : f.on === 'below' || f.on === 'reach' || f.once ? ' Once per battle.' : ''}${most}`;
}

/** it: the copy to describe, for gear that comes in flavours. */
export function describe(id, it) {
  const def = ITEMS[id];
  if (def.gland) return [
    ...def.slot.weapon.map(f => ['In a weapon', line(f, def)]),
    ...def.slot.armor.map(f => ['In armor', line(f, def)]),
    ...def.slot.loose.map(f => ['In the rack', line(f, def)]),
    ...(def.slot.loose.length ? [] : [['In the rack', 'Nothing, until it is lit.']]),
  ];
  const cells = def.map.join('').split('#').length - 1;
  const out = def.type === 'bag' ? [['', `Adds ${cells} rack slot${cells > 1 ? 's' : ''}.`]] : [];
  if (isStart(def)) out.push(['On the mech', 'weapons and shields that touch this rack. Two in its hands, two on its back.']);
  if (def.dish) {
    const all = acts => `${cap(list(acts.map(action)))}.`;
    out.push(['', `A ${def.dish} plate for the Kaiten Belt.`], ['Served', all(def.served)], ['Cleared', def.cleared.length ? all(def.cleared) : 'Nothing.']);
    if (def.host) out.push(['On the belt', `Every ${def.host.dish} plate served: ${list(def.host.do.map(action))}.`]);
  }
  if (def.belt) out.push(['', 'Gold and red plates take turns. When the colour changes, the plate before is cleared: it does its second effect and is gone for this battle.']);
  if (def.rail) out.push(['', 'Its {star} points to the first ticket, and the {star} of each ticket to the next. Every ticket is served once per battle.']);
  if (def.solo) out.push(['', `You can own only one${def.solo === 'spirit' ? ' spirit' : ''}.`]);
  if (def.throw) out.push(['', 'Thrown once per battle.']);
  if (def.twice) out.push(['', 'Attacks twice.']);
  if (def.pierce) out.push(['', def.pierce >= 1 ? 'Ignores armor.' : `Ignores ${pct(def.pierce)} of armor.`]);
  out.push(...def.fx.map(f => f.flavour && it?.fl ? [list(it.fl.map(k => FLAVOURS[k][0])), line(flavourFx(it.fl), def)] : ['', line(f, def)]));
  if (def.uses) out.push(['', `${def.uses} uses per battle.`]);
  if (/"rage/.test(JSON.stringify(def.fx))) out.push(['Cornered', `the first time your {hull} drops below 50%, for ${CORNER}s.`]);
  return out;
}
export const describeSocket = (hostId, glandId) => glandFx(ITEMS[hostId], glandId).map(f => line(f, ITEMS[hostId]));
