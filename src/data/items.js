// Every item in the game. Footprint maps: '#' cell, '*' star slot, '+' diamond slot, '.' nothing.
//
// Effects are data, read by core/fight.js (rules) and core/text.js (tooltips), so a tooltip can
// never disagree with what the item does.
//   passive  {aura:'*'|'+'|'in'|'all', of:<filter>, dmg, speed, acc, crit, critDmg, save}   buffs other items
//            {per:'*', of:<filter>, dmg, speed, ...}                                         buffs itself per match
//            {self:{maxCharge, regen, healing, hull, ...}}                                   buffs the pilot
//   shop     {shop:{scrap|gland|find|melt|pack}}  happens when the shop opens               read by core/run.js,
//            {hatch:{sale, salvage, limit, lift, swap, racks, rackSale}}  changes the offers  only while racked
//            {stock:<class>|'all'|'none'|'gland'}  what else the hatch sells
//   trigger  {on:<event>, chance, nth, use:{broth:2}, do:[[action, ...args]], consume}
// Events: start every hit attack crit miss struck below both star starHit starUsed empty at healed armored inUsed meltdown
// Amounts: a number, [from, to], or {per:<buff>|'foeFrost'|'free'|'stars', of, base, x, max}. free: empty rack slots under its stars

export const RARITY = {
  c: { name: 'Common', order: 0 }, r: { name: 'Rare', order: 1 }, e: { name: 'Epic', order: 2 },
  l: { name: 'Legendary', order: 3 }, g: { name: 'Godly', order: 4 }, u: { name: 'Unique', order: 5 },
};

export const ITEMS = {};
const F1 = ['.*.', '*#*', '.*.'];
const F2 = ['.*.', '*#*', '*#*', '.*.'];
const food = { per: '*', of: 'food', other: true, speed: .1 };

function add(id, name, rarity, cost, type, map, extra = {}) {
  const melee = type === 'melee', ranged = type === 'ranged';
  ITEMS[id] = {
    id, name, rarity, cost, type, map, tags: [], fx: [], shop: true, cls: null, sockets: 0,
    weapon: melee || ranged, ...extra,
  };
}

// ---------------------------------------------------------------- racks (bags)
const bag = (id, name, r, cost, map, extra) => add(id, name, r, cost, 'bag', map, extra);
bag('crate', 'Mess Crate', 'c', 4, ['##', '##']);
bag('bandolier', 'Bandolier', 'r', 3, ['##'], { fx: [{ aura: 'in', of: 'any', speed: .1 }] });
bag('sling', 'Battery Sling', 'e', 5, ['#', '#', '#'], { fx: [{ self: { maxCharge: 1 } }] });
bag('ribcage', 'Rib Cage', 'e', 7, ['##', '##', '##'], { fx: [{ on: 'start', do: [['gain', 'barbs', 1]] }] });
bag('flaskrack', 'Flask Rack', 'l', 5, ['#', '#', '#', '#'], { fx: [{ on: 'inUsed', of: 'flask', do: [['random', 2]] }] });
bag('tin', 'Ration Tin', 'g', 2, ['#'], { fx: [{ on: 'start', do: [['armor', 15]] }] });
bag('shellrack', 'Shellback Rack', 'u', 6, ['###', '###'], { shop: false, cls: 'toast',
  fx: [{ on: 'below', pct: .5, do: [['rushIn', .4, 6], ['guard', .25, 6]] }] });
bag('quiver', 'Nightwing Harness', 'u', 6, ['###', '###'], { shop: false, cls: 'berry',
  fx: [{ aura: 'in', of: 'any', crit: .1, critPer: { lock: .02 } }] });
bag('bento', 'Bento Cradle', 'u', 6, ['###', '###'], { shop: false, cls: 'sushi',
  fx: [{ aura: 'in', of: 'any', speedPer: { broth: .02 }, cap: .3 }, { on: 'start', do: [['gain', 'broth', 3], ['gain', 'mend', 1]] }] });
bag('pantry', 'Pantry Locker', 'u', 6, ['####', '####'], { shop: false, cls: 'toast', cd: 3,
  fx: [{ aura: 'in', of: 'food', speed: .2 }, { on: 'every', do: [['armor', 2]] }] });
bag('belfry', 'Belfry Frame', 'u', 6, ['####', '####'], { shop: false, cls: 'berry',
  fx: [{ aura: 'in', of: 'weapon', speed: .12 }, { on: 'start', do: [['gain', 'leech', 1]] }] });
bag('icebox', 'Ice Locker', 'u', 6, ['####', '####'], { shop: false, cls: 'sushi',
  fx: [{ aura: 'in', of: 'weapon', save: .2 }, { on: 'start', do: [['inflict', 'frost', 4]] }] });

// ---------------------------------------------------------------- weapons
const wpn = (id, name, r, cost, type, map, dmg, charge, acc, cd, sockets, fx = [], extra = {}) =>
  add(id, name, r, cost, type, map, { dmg, charge, acc, cd, sockets, fx, ...extra });
wpn('fork', 'Ration Fork', 'c', 3, 'melee', ['#', '#'], [1, 3], 1, .9, 1.4, 1);
wpn('peashooter', 'Pea Shooter', 'c', 4, 'ranged', ['##'], [2, 3], .7, .85, 1.6, 1);
wpn('skillet', 'Slag Skillet', 'c', 4, 'melee', ['.**.', '*##*', '*#**', '.*..'], [5, 6], 2, .85, 2.2, 1,
  [{ on: 'hit', chance: .35, do: [['poke', 'food']] }]);
wpn('knife', 'Paring Shiv', 'r', 4, 'melee', ['*#*', '*#*'], [2, 5], 0, .95, 3.4, 1,
  [{ on: 'star', of: 'weapon', nth: 4, do: [['again']] }]);
wpn('saw', 'Arc Saw', 'r', 7, 'melee', ['##', '##'], [2, 3], .5, .95, .85, 1,
  [{ on: 'hit', do: [['shred', 3]] }], { tags: ['tech'] });
wpn('skewer', 'Kebab Skewer', 'r', 6, 'melee', ['*#*', '*#*', '*#*', '.#.'], [3, 7], 1, .85, 1.6, 1,
  [{ per: '*', of: 'food', dmg: 1 }]);
wpn('cleaver', 'Bone Cleaver', 'e', 8, 'melee', ['##', '##', '#.'], [10, 13], 2.2, .8, 2, 2,
  [{ on: 'hit', chance: .45, do: [['stun', .5]] }]);
wpn('cannon', 'Pulse Cannon', 'e', 8, 'ranged', ['###', '.#.'], [9, 12], 2.6, .8, 2.3, 2,
  [{ on: 'hit', do: [['drain', .3]] }], { tags: ['tech'] });
wpn('drill', 'Drill Lance', 'l', 9, 'melee', ['#', '#', '#', '#'], [5, 9], 1, .9, 1.4, 2,
  [{ on: 'hit', chance: .4, do: [['grow', 1]] }], { pierce: .5, tags: ['tech'] });
wpn('mortar', 'Bone Mortar', 'l', 12, 'ranged', ['##', '##', '##'], [20, 28], 4.5, .82, 3.4, 3,
  [{ on: 'hit', do: [['shred', 8], ['inflict', 'rot', 2]] }]);
wpn('gatling', 'Popcorn Gatling', 'l', 13, 'ranged', ['###', '###'], [2, 3], .3, .8, .48, 3,
  [{ on: 'hit', chance: .15, do: [['gain', 'sizzle', 1]] }], { tags: ['tech'] });
wpn('carrion', 'Carrion Engine', 'g', 14, 'melee', ['###', '###', '.#.'], [20, 28], 2.5, .9, 2.4, 4,
  [{ on: 'attack', do: [['hurt', 4]] }, { on: 'hit', do: [['gain', 'spice', 2], ['gain', 'leech', 1]] }], { tags: ['bio'] });

// fused weapons
// keep: also has to touch, but is not used up
const fused = (recipe, keep = []) => ({ shop: false, recipe, keep });
wpn('saber', 'Quartermaster Saber', 'e', 7, 'melee', ['*#*', '*#*', '*#*'], [2, 4], .7, .9, 1.4, 1,
  [{ aura: '*', of: 'weapon', dmg: 1 }], fused(['fork', 'whetstone']));
wpn('brand', 'Kiln Brand', 'e', 8, 'melee', ['#', '#', '#'], [3, 5], .8, .9, 1.4, 1,
  [{ on: 'hit', chance: .3, do: [['grow', 1], ['gain', 'sizzle', 1]] }], fused(['fork', 'kiln']));
wpn('sporelob', 'Spore Lobber', 'e', 8, 'ranged', ['##', '#.'], [2, 4], .7, .9, 1.5, 1,
  [{ on: 'hit', chance: .6, do: [['inflict', 'rot', 1]] }], { ...fused(['peashooter', 'spore']), tags: ['bio', 'toxic'] });
wpn('shockrail', 'Shock Rail', 'e', 9, 'ranged', ['####'], [5, 9], 1.3, .95, 1.8, 2,
  [{ on: 'hit', do: [['drain', .4]] }, { on: 'hit', chance: .25, do: [['stun', .4]] }], { ...fused(['peashooter', 'battery']), tags: ['tech'] });
wpn('flambe', 'Flambé Skillet', 'e', 8, 'melee', ['.**.', '*##*', '*#**', '.*..'], [7, 9], 2, .9, 2.1, 1,
  [{ on: 'hit', do: [['gain', 'sizzle', 1]] }, { on: 'hit', chance: .45, do: [['poke', 'food']] }], { ...fused(['skillet', 'pepper']), tags: ['hot'] });
wpn('siphon', 'Siphon Shiv', 'e', 9, 'melee', ['*#*', '*#*'], [3, 7], 0, .95, 3, 1,
  [{ on: 'star', of: 'weapon', nth: 4, do: [['again']] }, { on: 'hit', chance: .4, do: [['gain', 'leech', 1]] }, { on: 'hit', do: [['steal', 2]] }],
  { ...fused(['knife', 'leechpod']), tags: ['bio'] });
wpn('thunder', 'Thunder Cleaver', 'l', 15, 'melee', ['##', '##', '#.'], [14, 18], 2.1, .85, 1.9, 2,
  [{ on: 'hit', chance: .55, do: [['stun', .6]] }, { on: 'crit', do: [['charge', 1.5]] }], { ...fused(['cleaver', 'capacitor']), tags: ['tech'] });
wpn('cryocannon', 'Cryo Cannon', 'l', 15, 'ranged', ['###', '.#.'], [11, 15], 2.4, .85, 2.2, 2,
  [{ on: 'hit', do: [['drain', .3], ['inflict', 'frost', 3]] }], { ...fused(['cannon', 'coolant', 'coolant']), tags: ['tech', 'cold'] });
wpn('crackers', 'Crab Crackers', 'e', 7, 'melee', ['##'], [2, 4], .4, .9, .9, 1,
  [{ on: 'hit', nth: 4, do: [['gain', 'spice', 1]] }, { boost: { speedPer: { barbs: .05 }, cap: .6 } }], { ...fused(['mitts', 'urchin']), tags: ['bio'] });
wpn('glaive', 'Quartermaster Glaive', 'l', 15, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [5, 8], 1, .9, 1.4, 2,
  [{ aura: '*', of: 'weapon', dmg: 3 }], fused(['saber', 'whetstone', 'whetstone']));
wpn('carvers', 'Twin Carvers', 'l', 15, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [4, 6], 1, .95, 1.6, 2,
  [{ aura: '*', of: 'any', speed: .4 }], { ...fused(['saber', 'mitts', 'mitts']), twice: true });
wpn('rotbore', 'Rotbore Lance', 'l', 14, 'melee', ['*', '*', '*', '*', '#', '#', '#', '#'], [5, 9], 1, .9, 1.4, 2,
  [{ on: 'hit', do: [['inflict', 'rot', 3], ['shred', { per: 'free', x: 6 }], ['suffer', 'rot', 1]] }], { ...fused(['drill', 'marinade']), tags: ['tech', 'toxic'] });
wpn('filleter', 'Filleting Blade', 'g', 11, 'melee', ['#', '#', '#', '#'], [6, 9], 1.2, .92, 1.4, 3,
  [{ on: 'hit', do: [['dull', 1], ['grow', 1]] }], { ...fused(['saw', 'whetstone']), tags: ['tech'] });

// ---------------------------------------------------------------- armour, shields, worn gear
add('buckler', 'Pot-Lid Buckler', 'c', 4, 'shield', ['##', '##'], { sockets: 1,
  fx: [{ on: 'struck', chance: .3, prevent: 7, do: [['drain', .3]] }] });
add('urchinshield', 'Urchin Bulwark', 'e', 8, 'shield', ['##', '##'], { sockets: 1, ...fused(['buckler', 'urchin']),
  fx: [{ on: 'start', do: [['gain', 'barbs', 1]] }, { on: 'struck', chance: .3, prevent: 8, do: [['drain', .3], ['gain', 'barbs', 1]] }] });
add('plating', 'Hull Plating', 'r', 7, 'armor', ['##', '##', '##'], { sockets: 2,
  fx: [{ on: 'start', do: [['armor', 50], ['resist', 3]] }] });
add('ossuary', 'Ossuary Plate', 'l', 14, 'armor', ['##', '##', '##'], { sockets: 3, tags: ['bio'], ...fused(['plating', 'marrow']),
  fx: [{ on: 'start', do: [['armor', 78], ['resist', 4], ['gain', 'barbs', 2], ['gain', 'mend', 2]] }] });
add('colander', 'Riot Colander', 'r', 5, 'helmet', ['##'], { sockets: 1,
  fx: [{ on: 'start', do: [['armor', 14], ['resist', 2]] }, { self: { stunResist: .4 } }] });
add('mitts', "Welder's Mitts", 'r', 4, 'gloves', ['*##*'], { fx: [{ aura: '*', of: 'any', speed: .22 }] });
add('gauntlets', 'Overclock Gauntlets', 'l', 10, 'gloves', ['*##*'], { sockets: 1, tags: ['hot', 'tech'], ...fused(['mitts', 'kiln']),
  fx: [{ aura: '*', of: 'any', speed: .35 }, { on: 'start', do: [['gain', 'sizzle', 2]] }] });
add('warhelm', "Spotter's Helm", 'l', 13, 'helmet', ['*##*'], { sockets: 2, tags: ['tech'], ...fused(['colander', 'optic']),
  fx: [{ on: 'start', do: [['armor', 26], ['resist', 3], ['gain', 'lock', 3]] }, { self: { stunResist: .5 } }, { aura: '*', of: 'weapon', crit: .12 }] });
add('reactive', 'Reactive Plating', 'l', 14, 'armor', ['##', '##', '##'], { sockets: 2, cd: 3, tags: ['tech'], ...fused(['plating', 'coil']),
  fx: [{ on: 'start', do: [['armor', 60], ['resist', 4]] }, { on: 'every', do: [['armor', 8]] }] });
add('carapace', 'Crab Carapace', 'g', 12, 'armor', ['##', '##', '##'], { sockets: 3, tags: ['bio'],
  fx: [{ on: 'start', do: [['armor', 80], ['resist', 5]] }, { on: 'armored', nth: 40, do: [['gain', 'barbs', 1]] }] });
add('boots', 'Magboots', 'r', 5, 'boots', ['##'], { tags: ['tech'],
  fx: [{ on: 'below', pct: .7, do: [['armor', 20], ['cleanse', 3], ['charge', 2]] }] });
add('thrusters', 'Thruster Boots', 'e', 10, 'boots', ['##'], { tags: ['tech', 'hot'], ...fused(['boots', 'battery']),
  fx: [{ self: { regen: .12 } }, { on: 'below', pct: .7, do: [['armor', 30], ['cleanse', 4], ['charge', 3]] }] });

add('frostlid', 'Frosted Pot-Lid', 'e', 7, 'shield', ['##', '##'], { sockets: 1, tags: ['cold'], ...fused(['buckler', 'coolant']),
  fx: [{ on: 'struck', chance: .3, prevent: 10, do: [['drain', .9], ['inflict', 'frost', 1]] }] });
add('iceplate', 'Freezer Plating', 'e', 10, 'armor', ['##', '##', '##'], { sockets: 2, cd: 4.7, tags: ['cold', 'tech'], ...fused(['plating', 'coolant']),
  fx: [{ on: 'start', do: [['armor', 70], ['inflict', 'frost', 4]] }, { on: 'every', use: { sizzle: 1 }, do: [['inflict', 'frost', 2], ['armor', 10]] }] });
add('bloodplate', 'Black Pudding Plate', 'l', 15, 'armor', ['##', '##', '##'], { sockets: 2, cd: 2.8, tags: ['bio'], ...fused(['plating', 'pump']),
  fx: [{ on: 'start', do: [['convert', 50, 100], ['gain', 'leech', 5]] }, { on: 'every', do: [['convert', 10, 18]] }] });
add('stompers', 'Anchor Boots', 'l', 10, 'boots', ['##'], { tags: ['tech'], ...fused(['boots', 'ironbroth']),
  fx: [{ on: 'below', pct: .7, do: [['armor', 55], ['gain', 'lock', 1], ['gain', 'spice', 1], ['guard', .2, 4]] }] });
add('butchers', "Butcher's Gauntlets", 'l', 9, 'gloves', ['*##*'], { tags: ['tech'], ...fused(['mitts', 'ironbroth']),
  fx: [{ aura: '*', of: 'weapon', dmgPct: .2, speed: -.1 }, { on: 'starHit', of: 'weapon', do: [['armor', 7]] }] });

// ---------------------------------------------------------------- gadgets and grafts
const acc = (id, name, r, cost, map, fx, extra = {}) => add(id, name, r, cost, extra.type || 'gadget', map, { fx, ...extra });
acc('whetstone', 'Whetstone', 'c', 4, ['*', '#', '*'], [{ aura: '*', of: 'weapon', dmg: 1 }]);
acc('battery', 'Battery Cell', 'c', 4, ['#', '#'], [{ on: 'every', do: [['charge', .8]] }], { cd: 4, tags: ['tech'] });
acc('chip', 'Targeting Chip', 'c', 3, ['*#*'], [{ aura: '*', of: 'weapon', acc: .15, crit: .05 }], { tags: ['tech'] });
acc('coolant', 'Coolant Cell', 'c', 3, ['#', '#'], [{ on: 'start', do: [['inflict', 'frost', 3]] }], { tags: ['tech', 'cold'] });
acc('urchin', 'Sea Urchin', 'c', 3, ['#'], [{ on: 'start', do: [['gain', 'barbs', 1]] }], { tags: ['bio'] });
acc('sprig', 'Medic Moss', 'c', 4, ['#'], [{ on: 'start', do: [['gain', 'mend', 2]] }], { tags: ['bio'] });
acc('spore', 'Spore Canister', 'r', 5, ['#', '#'], [{ on: 'start', do: [['inflict', 'rot', 2]] }, { on: 'every', do: [['inflict', 'rot', 1]] }], { cd: 6, tags: ['bio', 'toxic'] });
acc('kiln', 'Kiln Core', 'r', 4, ['#', '#'], [{ on: 'start', do: [['gain', 'sizzle', 3]] }], { tags: ['hot', 'tech'] });
acc('wishbone', 'Lucky Wishbone', 'r', 4, ['#', '#'], [{ on: 'start', do: [['gain', 'lock', 2]] }], { tags: ['bio'] });
acc('censer', 'Ash Censer', 'r', 4, ['#', '#'], [{ on: 'start', do: [['inflict', 'ash', 3]] }], { tags: ['hot'] });
acc('brinicle', 'Brinicle', 'r', 7, ['#', '#'], [{ on: 'start', do: [['inflict', 'frost', 5], ['gain', 'barbs', 2]] }], { tags: ['bio', 'cold'], ...fused(['coolant', 'urchin']) });
acc('fermenter', 'Ferment Vat', 'e', 10, ['#', '#'], [{ on: 'start', do: [['inflict', 'rot', 4]] }, { on: 'every', do: [['inflict', 'rot', 1], ['cleanse', 1]] }],
  { cd: 4, tags: ['bio', 'toxic'], ...fused(['spore', 'kimchi']) });
acc('dice', 'Loaded Wishbone', 'e', 8, ['*#*', '*#*'], [{ on: 'start', do: [['gain', 'lock', 3]] }, { aura: '*', of: 'weapon', acc: .15, crit: .1 }], { tags: ['bio', 'tech'], ...fused(['chip', 'wishbone']) });
acc('coral', 'Coral Graft', 'e', 6, ['#.', '##'], [{ on: 'every', do: [['heal', 5]] }, { on: 'every', chance: .35, do: [['gain', 'mend', 1]] }], { cd: 4, tags: ['bio'] });
acc('coil', 'Barrier Coil', 'e', 6, ['##', '##'], [{ on: 'every', do: [['armor', 6]] }], { cd: 3, tags: ['tech'] });
acc('aegis', 'Aegis Dynamo', 'l', 12, ['##', '##'], [{ on: 'start', do: [['armor', 32]] }, { on: 'every', do: [['armor', 11], ['charge', .6]] }],
  { cd: 2.6, tags: ['tech'], ...fused(['coil', 'capacitor']) });
acc('capacitor', 'Capacitor Bank', 'e', 6, ['#', '#'], [{ self: { maxCharge: 1 } }, { on: 'at', t: 5, do: [['charge', 5]] }], { tags: ['tech'] });
acc('optic', 'Relay Optic', 'e', 7, ['*##*'], [{ on: 'start', do: [['gain', 'lock', 2]] }, { aura: '*', of: 'weapon', crit: .12 }], { tags: ['tech'] });
acc('pump', 'Blood Pump', 'l', 8, ['##', '##'], [{ on: 'start', do: [['gain', 'leech', 2]] }, { on: 'healed', nth: 25, do: [['gain', 'spice', 1]] }], { tags: ['bio'] });
acc('stitcher', 'Field Stitcher', 'e', 6, ['#', '#'], [{ on: 'every', do: [['cleanse', 2, 4]] }], { cd: 4, tags: ['tech'] });
acc('echo', 'Echo Spindle', 'l', 8, ['*#*', '*#*'], [{ on: 'star', of: 'weapon', nth: 3, do: [['echo']] }], { tags: ['tech'] });
acc('bell', 'Dinner Bell', 'l', 8, F2, [{ on: 'every', do: [['pokeAll', 'food'], ['pokeAll', 'critter']] }], { cd: 4.5 });
acc('fusion', 'Cold Fusion Cell', 'g', 11, ['#', '#'], [{ self: { maxCharge: 2, regen: .35 } }, { on: 'start', do: [['inflict', 'frost', 5]] }], { tags: ['tech', 'cold'] });
acc('heart', 'Reactor Heart', 'u', 10, ['##', '##'], [{ self: { maxCharge: 2, regen: .25 } }, { on: 'start', do: [['gain', 'spice', 1], ['gain', 'sizzle', 2]] }], { tags: ['tech', 'bio'] });
acc('blackbox', 'Black Box', 'u', 8, ['#', '#'], [{ on: 'meltdown', do: [['gain', 'spice', 5], ['armor', 60], ['cleanse', 10]] }], { tags: ['tech'] });

acc('boil', 'Rolling Boil', 'r', 8, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'starUsed', of: 'flask', do: [['heal', { per: 'stars', of: 'food', base: 10, x: 3 }]] }, { on: 'at', t: 15, do: [['gain', 'sizzle', 8], ['gain', 'mend', 8]] }],
  { tags: ['hot'], ...fused(['skillet', 'buckler']) });
acc('timer', 'Egg Timer', 'u', 8, ['*', '#'], [{ aura: '*', of: 'any', speed: .5 }], { tags: ['tech'] });
acc('mother', 'Sourdough Mother', 'u', 8, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'every', do: [['heal', 8], ['gain', 'spice', 1]] }, { per: '*', of: 'food', speed: .15 }], { type: 'critter', cd: 5, tags: ['bio'] });

// ---------------------------------------------------------------- gear that works on the shop, while it stands on a rack
acc('tipjar', 'Tip Jar', 'c', 3, ['*#*', '*#*'], [{ shop: { scrap: 1 } }, { per: '*', of: 'food', hull: 3 }]);
acc('punchcard', 'Mess Punch Card', 'r', 4, ['#'], [{ hatch: { lift: 1, swap: .1 } }]);
acc('mealpass', "Officer's Mess Card", 'e', 9, ['#'], [{ hatch: { lift: 1, swap: .25 } }, { hatch: { salvage: .3, limit: 1 } }, { on: 'start', do: [['resist', 4]] }], fused(['punchcard', 'punchcard']));
acc('cooler', 'Organ Cooler', 'r', 5, ['##'], [{ shop: { gland: 1 } }, { stock: 'gland' }], { tags: ['cold'] });
acc('magnet', 'Scrap Magnet', 'r', 6, ['*#*', '*#*'], [{ shop: { find: 3 } }, { aura: '*', of: 'weapon', acc: .1 }], { tags: ['tech'] });
acc('slop', 'Slop Pot', 'e', 6, ['****', '*##*', '****'], [{ shop: { melt: 'all' } }, { on: 'every', do: [['random', 1], ['cleanse', 1]] }], { cd: 4 });
acc('coupons', 'Ration Coupons', 'l', 7, ['#'], [{ hatch: { sale: .1 } }, { on: 'at', t: 5, do: [['random', 4]] }]);
acc('stew', 'Perpetual Stew', 'u', 6, ['****', '*##*', '*##*', '****'], [{ shop: { melt: 'stars' } }, { on: 'every', do: [['random', 1], ['cleanse', 1]] }], { cd: 2.5 });
acc('sealed', 'Sealed Rations', 'u', 8, ['##', '##'], [{ shop: { pack: 1.4 } }, { on: 'start', do: [['random', 5]] }]);
// patches: whose gear the hatch sells. The only salvage in the first three rounds
const patch = (id, name, whose, fx, extra) => acc(id, name, 'u', 5, ['#'], [{ stock: whose }, ...fx], { patch: whose, ...extra });
patch('patchtoast', 'Bulwark Patch', 'toast', [{ on: 'every', do: [['armor', 4]] }], { cd: 3 });
patch('patchberry', 'Nightwing Patch', 'berry', [{ on: 'every', do: [['gain', 'lock', 1]] }], { cd: 3 });
patch('patchsushi', 'Tidewalker Patch', 'sushi', [{ on: 'every', do: [['gain', 'broth', 1]] }], { cd: 3 });
patch('fleetpass', 'Fleet Pass', 'all', [{ on: 'at', t: 7, do: [['random', 6]] }]);
patch('straytag', 'Stray Tag', 'none', [{ shop: { find: 2 } }, { on: 'every', do: [['armor', 4]] }], { cd: 3 });

// ---------------------------------------------------------------- critters
acc('leechpod', 'Leech Pod', 'e', 5, ['#', '#'], [{ on: 'every', do: [['steal', 2]] }], { type: 'critter', cd: 3.2, tags: ['bio'] });
acc('messrat', 'Mess Rat', 'r', 5, ['##'], [{ on: 'every', chance: .7, do: [['hex', 1]] }], { type: 'critter', cd: 3.6, tags: ['bio'] });
acc('scrambler', 'Scrambler Parasite', 'l', 7, ['##'], [{ on: 'every', do: [['purge', 1], ['inflict', 'ash', 1]] }], { type: 'critter', cd: 3.8, tags: ['bio', 'tech'] });
acc('dumpling', 'Slime Dumpling', 'l', 7, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'star', of: 'any', nth: 5, do: [['heal', 8]] }], { type: 'critter', tags: ['bio'] });

acc('ratking', 'Rat King', 'l', 11, ['##', '##'], [{ on: 'every', do: [['hex', 2], ['dmg', 4]] }], { type: 'critter', cd: 3, tags: ['bio'], ...fused(['messrat', 'messrat']) });
acc('queen', 'Hornet Queen', 'g', 10, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'every', do: [['dmg', 7], ['inflict', 'rot', 1]] }, { per: '*', of: 'critter', speed: .3 }], { type: 'critter', cd: 2.4, tags: ['bio', 'toxic'] });
// what a slime dumpling grows into. They count what their neighbours do
const dumpling = (id, name, r, cost, nth, act, parts, extra = {}) =>
  acc(id, name, r, cost, ['.**.', '*##*', '*##*', '.**.'], [...(extra.also || []), { on: 'star', of: 'any', nth, do: act }], { type: 'critter', tags: ['bio'], ...fused(['dumpling', ...parts]), ...extra });
dumpling('bloodling', 'Blood Dumpling', 'l', 15, 6, [['steal', 10]], ['pump'], { also: [{ on: 'start', do: [['gain', 'leech', 3]] }] });
dumpling('ironling', 'Cast-Iron Dumpling', 'l', 14, 8, [['armor', 12], ['hone', 2]], ['saber'], { tags: ['bio', 'tech'] });
dumpling('mochi', 'Mochi Dumpling', 'l', 15, 6, [['heal', 35], ['top', 2]], ['truffle']);

// ---------------------------------------------------------------- food
const eat = (id, name, r, cost, map, cd, fx, extra = {}) => add(id, name, r, cost, 'food', map, { cd, fx: [...fx.map(f => ({ on: 'every', ...f })), food], ...extra });
eat('hardtack', 'Hardtack', 'c', 2, F1, 4, [{ do: [['armor', 3]] }]);
eat('peaches', 'Canned Peaches', 'c', 3, F2, 5, [{ do: [['heal', 4], ['charge', 1]] }]);
eat('paste', 'Nutrient Paste', 'c', 2, F1, 3.5, [{ do: [['gain', 'broth', 1]] }]);
eat('pepper', 'Ghost Pepper', 'r', 3, F1, 5, [{ do: [['gain', 'sizzle', 1]] }], { tags: ['hot'] });
eat('kimchi', 'War Kimchi', 'r', 4, F2, 5, [{ do: [['inflict', 'rot', 1], ['cleanse', 1]] }], { tags: ['toxic'] });
eat('mystery', 'Mystery Meat', 'r', 4, ['.**.', '*##*', '*#**', '.*..'], 4.5, [{ do: [['heal', 8]] }, { chance: .2, do: [['suffer', 'rot', 1]] }], { tags: ['bio'] });
eat('marrow', 'Marrow Bone', 'e', 5, F2, 6, [{ do: [['gain', 'spice', 1]] }], { tags: ['bio'] });
eat('honey', 'Royal Honeycomb', 'l', 7, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['gain', 'mend', 1], ['armor', 5]] }]);
eat('pudding', 'Field Pudding', 'r', 6, ['.**.', '*##*', '.**.'], 4.5, [{ do: [['heal', 5], ['armor', 4], ['charge', 1]] }], fused(['hardtack', 'peaches']));
eat('smoked', 'Smoked Pepper', 'e', 6, F1, 4.5, [{ do: [['gain', 'sizzle', 1]] }, { chance: .35, do: [['gain', 'spice', 1]] }], { tags: ['hot'], ...fused(['pepper'], ['kiln']) });
eat('truffle', 'Black Truffle', 'g', 8, F1, 4, [{ do: [['random', 2]] }]);
eat('cobbler', 'Royal Cobbler', 'g', 16, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['heal', 7], ['armor', 7], ['gain', 'mend', 1], ['charge', 1]] }], fused(['pudding', 'honey']));

// ---------------------------------------------------------------- flasks (one use)
const flask = (id, name, r, cost, map, fx, extra = {}) => add(id, name, r, cost, 'flask', map, { fx: fx.map(f => ({ ...f, consume: true })), ...extra });
flask('thermos', 'Soup Thermos', 'r', 4, ['#', '#'], [{ on: 'below', pct: .5, do: [['heal', 14], ['cleanse', 4]] }]);
flask('stock', 'Strong Stock', 'e', 8, ['#', '#'], [{ on: 'below', pct: .5, do: [['heal', 28], ['cleanse', 6], ['gain', 'mend', 3]] }], fused(['thermos', 'sprig']));
flask('hotsauce', 'Hot Sauce', 'c', 3, ['#', '#'], [{ on: 'empty', do: [['charge', 3], ['gain', 'sizzle', 2]] }], { tags: ['hot'] });
flask('ironbroth', 'Iron Broth', 'e', 5, ['#', '#'], [{ on: 'below', pct: .6, do: [['armor', 25], ['gain', 'broth', 4], ['resist', 3]] }]);
flask('marinade', 'Marinade Bomb', 'e', 5, ['#', '#'], [{ on: 'at', t: 5, do: [['inflict', 'rot', 4], ['dmg', 8]] }], { tags: ['toxic', 'hot'] });
flask('firewater', 'Firewater', 'e', 8, ['#', '#'], [{ on: 'empty', do: [['charge', 4], ['gain', 'sizzle', 3], ['heal', 12]] }], { tags: ['hot'], ...fused(['hotsauce', 'thermos']) });
flask('marrowbroth', 'Marrow Broth', 'l', 10, ['#', '#'], [{ on: 'below', pct: .6, do: [['armor', 40], ['gain', 'broth', 6], ['gain', 'mend', 2], ['resist', 4]] }], { tags: ['bio'], ...fused(['ironbroth'], ['marrow']) });
flask('tonic', 'Blood Tonic', 'l', 8, ['#', '#'], [{ on: 'both', pct: .8, do: [['gain', 'leech', 3], ['steal', 15]] }], { tags: ['bio'], ...fused(['stock'], ['pump']) });
flask('phoenix', 'Phoenix Broth', 'g', 9, ['#', '#'], [{ on: 'below', pct: .2, do: [['invuln', 1.2], ['heal', 60], ['cleanse', 10]] }], { tags: ['hot'] });

// ---------------------------------------------------------------- glands (sockets)
const TIER = ['Budding', 'Swollen', 'Grotesque'];
const gland = (key, name, fxAt) => TIER.forEach((t, i) => {
  const fx = fxAt(i);
  add(`${key}${i + 1}`, `${t} ${name} Gland`, 'crl'[i], [2, 4, 9][i], 'gland', ['#'],
    { tier: i + 1, gland: key, slot: fx, fx: fx.loose, tags: ['bio'], recipe: i ? [`${key}${i}`, `${key}${i}`] : null });
});
gland('blood', 'Blood', i => ({
  weapon: [{ on: 'hit', do: [['steal', [1, 2, 4][i]]] }],
  armor: [{ on: 'start', do: [['gain', 'mend', [1, 2, 4][i]]] }],
  loose: [{ on: 'at', t: 4, do: [['steal', [4, 9, 20][i]]] }],
}));
gland('rime', 'Rime', i => ({
  weapon: [{ on: 'hit', chance: [.2, .35, .65][i], do: [['inflict', 'frost', 1]] }],
  armor: [{ on: 'start', do: [['resist', [1, 3, 7][i]]] }],
  loose: [{ on: 'start', do: [['inflict', 'frost', [1, 3, 7][i]]] }],
}));
gland('adrenal', 'Adrenal', i => ({
  weapon: [{ boost: { speed: [.08, .16, .34][i] } }],
  armor: [{ self: { maxCharge: [.3, .6, 1.3][i] } }],
  loose: [{ self: { regen: [.05, .1, .22][i] } }],
}));
gland('venom', 'Venom', i => ({
  weapon: [{ on: 'hit', chance: [.2, .35, .65][i], do: [['inflict', 'rot', 1]] }],
  armor: [{ on: 'struck', chance: [.1, .2, .4][i], do: [['inflict', 'rot', 1]] }],
  loose: [{ on: 'start', do: [['inflict', 'rot', [1, 2, 5][i]]] }],
}));

// ---------------------------------------------------------------- Toast Tortoise
const T = { cls: 'toast' }, B = { cls: 'berry' }, S = { cls: 'sushi' };
eat('butter', 'Butter Pat', 'c', 2, F1, 4, [{ do: [['armor', 2]] }, { chance: .35, do: [['resist', 1]] }], T);
wpn('baguette', 'Baguette Bludgeon', 'c', 5, 'melee', ['#', '#', '#'], [3, 6], 1.4, .85, 1.7, 1, [{ on: 'hit', do: [['armor', 2]] }], T);
acc('crouton', 'Crouton Caltrops', 'r', 5, ['##'], [{ on: 'start', do: [['gain', 'barbs', 2]] }], T);
acc('jam', 'Jam Reservoir', 'r', 5, ['#', '#'], [{ on: 'armored', nth: 25, do: [['gain', 'barbs', 1], ['heal', 2]] }], { ...T, tags: ['bio'] });
wpn('toaster', 'Toaster Turret', 'e', 10, 'ranged', ['##', '##'], [6, 9], 1.4, .85, 1.8, 2, [{ on: 'hit', chance: .4, do: [['gain', 'sizzle', 1]] }], { ...T, tags: ['hot', 'tech'] });
add('mirror', 'Mirror Carapace', 'l', 10, 'shield', ['##', '##'], { ...T, sockets: 2, tags: ['bio'],
  fx: [{ on: 'struck', chance: .3, prevent: 14, do: [['dmg', 7]] }] });
wpn('crustmaul', 'Crust Maul', 'g', 14, 'melee', ['###', '.#.', '.#.'], [16, 22], 2.1, .9, 2.2, 3,
  [{ on: 'hit', do: [['armor', 8]] }, { on: 'hit', chance: .4, do: [['gain', 'barbs', 1]] }], T);
acc('crunch', 'Buttered Croutons', 'e', 8, ['##'], [{ on: 'start', do: [['gain', 'barbs', 3]] }, { on: 'every', do: [['armor', 5]] }], { ...T, cd: 4, ...fused(['butter', 'crouton']) });
dumpling('fondue', 'Fondue Dumpling', 'g', 9, 5, [['bulk', 18], ['random', 2]], ['butter'], { ...T, tags: ['bio', 'hot'] });

// ---------------------------------------------------------------- Berry Bat
wpn('blaster', 'Berry Blaster', 'c', 4, 'ranged', ['##'], [1, 4], .6, .9, 1.4, 1, [{ on: 'crit', do: [['inflict', 'rot', 1]] }], B);
acc('goggles', 'Night Goggles', 'r', 4, ['##'], [{ on: 'start', do: [['gain', 'lock', 3]] }], { ...B, type: 'helmet', sockets: 1, tags: ['tech'] });
wpn('bramble', 'Bramble Whip', 'r', 6, 'melee', ['#', '#', '#'], [2, 5], .8, .95, 1.3, 1, [{ on: 'crit', do: [['gain', 'leech', 1]] }], { ...B, tags: ['bio'] });
flask('elder', 'Elderberry Vial', 'r', 3, ['#'], [{ on: 'at', t: 3, do: [['gain', 'lock', 2], ['gain', 'spice', 1]] }], B);
wpn('talons', 'Razor Talons', 'e', 10, 'melee', ['##', '.#'], [3, 5], .6, .9, .95, 2, [{ on: 'crit', do: [['haste', .05]] }], { ...B, tags: ['bio'] });
acc('veil', 'Veil Drive', 'l', 9, ['#', '#'], [{ on: 'struck', chance: .16, prevent: 999, do: [] }, { on: 'below', pct: .4, do: [['invuln', 1.6]] }], { ...B, tags: ['tech'] });
wpn('shriek', 'Sonic Shrieker', 'g', 14, 'ranged', ['##', '##'], [10, 14], 1.7, .95, 1.8, 3,
  [{ on: 'crit', do: [['stun', .5]] }, { on: 'hit', do: [['inflict', 'ash', 1]] }], { ...B, tags: ['tech', 'bio'] });
acc('nighteye', 'Night Eye', 'l', 9, ['##'], [{ on: 'start', do: [['gain', 'lock', 5], ['gain', 'spice', 1]] }, { aura: 'all', of: 'weapon', critDmg: .25 }], { ...B, type: 'helmet', sockets: 1, tags: ['tech', 'bio'], ...fused(['goggles', 'elder']) });
wpn('spiker', 'Urchin Blaster', 'r', 7, 'ranged', ['##'], [2, 5], .6, .9, 1.3, 1, [{ on: 'hit', chance: .5, do: [['gain', 'barbs', 1]] }], { ...B, ...fused(['blaster', 'urchin']), tags: ['bio'] });
wpn('fourleaf', 'Fourleaf Blaster', 'e', 12, 'ranged', ['##'], [2, 5], .6, 1, 1.2, 1, [{ on: 'hit', chance: .9, do: [['gain', 'lock', 1]] }], { ...B, ...fused(['blaster', 'wishbone', 'wishbone']), tags: ['bio'] });
wpn('nightshade', 'Nightshade Blaster', 'l', 9, 'ranged', ['##'], [2, 5], .7, .9, 1.5, 1, [{ on: 'hit', chance: .7, do: [['inflict', 'rot', 2], ['hex', 1]] }], { ...B, ...fused(['blaster', 'marinade']), tags: ['bio', 'toxic'] });
acc('bloomsight', 'Elderflower Sight', 'l', 10, ['***', '*#*', '***'], [{ on: 'star', of: 'any', nth: 1, chance: .22, do: [['gain', 'lock', 1], ['gain', 'mend', 1]] }, { aura: '*', of: 'weapon', critPer: { mend: .02 } }], { ...B, tags: ['bio'], ...fused(['goggles', 'coral']) });
acc('gunner', 'Scrambler Gunner', 'e', 11, ['..*.', '.*#*', '*##*', '.**.'], [{ on: 'every', chance: .85, do: [['dmg', [3, 6]], ['pilfer', 1]] }, { per: '*', of: 'critter', speed: .15 }, { per: '*', of: 'food', speed: .15 }], { ...B, type: 'critter', cd: 2.6, tags: ['bio', 'tech'], ...fused(['scrambler', 'blaster']) });

// ---------------------------------------------------------------- Sushi Seal
eat('roe', 'Roe Cluster', 'c', 2, F1, 3.4, [{ do: [['gain', 'broth', 1]] }], S);
wpn('cryo', 'Cryo Nozzle', 'c', 5, 'ranged', ['##', '#.'], [2, 4], .7, .9, 1.5, 1, [{ on: 'hit', chance: .3, do: [['inflict', 'frost', 1]] }], { ...S, tags: ['cold', 'tech'] });
acc('wasabi', 'Wasabi Injector', 'r', 5, ['##'], [{ on: 'every', use: { broth: 2 }, do: [['dmg', 5], ['inflict', 'frost', 1]] }], { ...S, cd: 2.4, tags: ['cold'] });
add('kelp', 'Kelp Wrap', 'r', 6, 'armor', ['##', '##'], { ...S, sockets: 1, tags: ['bio'], fx: [{ on: 'start', do: [['armor', 26], ['gain', 'mend', 2]] }] });
wpn('swordfish', 'Swordfish Saber', 'e', 10, 'melee', ['#', '#', '#', '#'], [4, 7], 1, .9, 1.5, 2, [{ on: 'hit', use: { broth: 1 }, do: [['dmg', 5]] }], { ...S, tags: ['bio'] });
acc('phase', 'Phase Capacitor', 'e', 8, ['##'], [{ on: 'every', use: { broth: 3 }, do: [['armor', 14], ['charge', 1]] }], { ...S, cd: 2.6, tags: ['tech'] });
acc('miso', 'Miso Reactor', 'l', 10, ['##', '##'], [{ on: 'every', do: [['gain', 'broth', 1]] }, { on: 'every', use: { broth: 3 }, do: [['dmg', 9], ['heal', 5]] }], { ...S, cd: 2.2, tags: ['hot'] });
acc('hotroe', 'Wasabi Roe', 'e', 8, ['##'], [{ on: 'every', do: [['gain', 'broth', 1]] }, { on: 'every', use: { broth: 2 }, do: [['dmg', 7], ['inflict', 'frost', 1]] }], { ...S, cd: 2.4, tags: ['cold'], ...fused(['roe', 'wasabi']) });

// ---------------------------------------------------------------- neutral godly
wpn('siege', 'Siege Breaker', 'g', 15, 'ranged', ['####', '.##.'], [28, 36], 2.8, .9, 2.8, 4, [{ on: 'hit', chance: .3, do: [['stun', .6]] }], { pierce: .5, tags: ['tech'] });
add('bulkhead', 'Bulkhead Door', 'g', 11, 'shield', ['##', '##', '##'], { sockets: 3, tags: ['tech'],
  fx: [{ on: 'start', do: [['armor', 60]] }, { on: 'struck', chance: .3, prevent: 18, do: [['armor', 4]] }] });
acc('lattice', 'Lattice Crown', 'g', 10, ['##', '##'], [{ on: 'start', do: [['random', 4], ['resist', 4]] }, { on: 'every', do: [['random', 2]] }], { type: 'helmet', cd: 3.5, sockets: 2, tags: ['tech'] });
eat('kingham', 'Emperor Ham', 'g', 9, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['heal', 9], ['gain', 'spice', 1], ['charge', 1]] }]);

// ---------------------------------------------------------------- frame cores (sold in round 8, one to a mech)
const core = (cls, frame) => ({ cls, frame, shop: false, core: true });
acc('bastion', 'Bastion Keel', 'u', 10, ['##', '##'], [{ on: 'start', do: [['armor', 40], ['gain', 'barbs', 2]] }, { on: 'every', do: [['armor', { per: 'barbs', x: 1.5, max: 25 }]] }], { ...core('toast', 'Bastion'), cd: 2.5 });
acc('furnace', 'Furnace Core', 'u', 10, ['##', '##'], [{ on: 'every', do: [['gain', 'sizzle', 1]] }, { aura: 'all', of: 'weapon', dmgPer: { sizzle: .25 } }], { ...core('toast', 'Furnace'), cd: 2.5, tags: ['hot'] });
wpn('breacher', 'Breacher Ram', 'u', 10, 'melee', ['##', '##', '##'], [15, 20], 2, .95, 2.5, 3, [{ on: 'hit', do: [['stun', .3], ['grow', 2]] }], { ...core('toast', 'Breacher'), pierce: 1, tags: ['tech'] });
acc('razor', 'Razor Wings', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'weapon', crit: .25, critDmg: .5, speed: .2 }], core('berry', 'Razor'));
acc('signal', 'Signal Crown', 'u', 10, ['##', '##'], [{ on: 'start', do: [['gain', 'lock', 5]] }, { on: 'every', do: [['gain', 'lock', 1]] }, { self: { overAim: 1 } }], { ...core('berry', 'Signal'), cd: 4, tags: ['tech'] });
acc('shade', 'Shade Cloak', 'u', 10, ['##', '##'], [{ on: 'every', do: [['invuln', .8], ['gain', 'leech', 1], ['inflict', 'ash', 1]] }], { ...core('berry', 'Shade'), cd: 4 });
acc('mender', 'Mender Organ', 'u', 10, ['##', '##'], [{ self: { healing: .3 } }, { on: 'every', do: [['gain', 'mend', 1]] }, { on: 'healed', nth: 18, do: [['dmg', 8]] }], { ...core('sushi', 'Mender'), cd: 3, tags: ['bio'] });
acc('condenser', 'Condenser Tower', 'u', 10, ['##', '##'], [{ on: 'every', do: [['inflict', 'frost', 2], ['dmg', { per: 'foeFrost', x: .5, max: 18 }]] }], { ...core('sushi', 'Condenser'), cd: 2.5, tags: ['cold', 'tech'] });
wpn('splicer', 'Splicer Claw', 'u', 10, 'melee', ['##', '##'], [4, 8], .5, .95, 1.6, 3, [{ on: 'hit', do: [['pilfer', 1], ['steal', 2]] }], { ...core('sushi', 'Splicer'), tags: ['bio'] });

acc('proofer', 'Proofing Oven', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'food', speed: .35 }, { on: 'every', do: [['armor', 6], ['heal', 3]] }], { ...core('toast', 'Hearth'), cd: 2.5, tags: ['hot'] });
acc('anchor', 'Anchor Crust', 'u', 10, ['##', '##'], [{ self: { hull: .35, stunResist: .5 } }, { on: 'struck', chance: .35, prevent: 12, do: [] }], core('toast', 'Anchor'));
acc('brood', 'Brood Nest', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'critter', speed: .5 }, { on: 'every', do: [['steal', 6]] }], { ...core('berry', 'Brood'), cd: 2, tags: ['bio'] });
acc('spur', 'Overdrive Spur', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'weapon', speedPer: { lock: .04 }, cap: .6 }, { on: 'every', do: [['gain', 'lock', 1], ['charge', 1]] }], { ...core('berry', 'Overdrive'), cd: 3, tags: ['tech'] });
acc('cistern', 'Broth Cistern', 'u', 10, ['##', '##'], [{ on: 'start', do: [['gain', 'broth', 5]] }, { on: 'every', do: [['gain', 'broth', 1]] }, { on: 'every', use: { broth: 4 }, do: [['dmg', 20]] }], { ...core('sushi', 'Cistern'), cd: 1.7, tags: ['hot'] });
acc('riptide', 'Riptide Engine', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'any', speed: .15 }, { on: 'every', do: [['purge', 1], ['inflict', 'frost', 1]] }], { ...core('sushi', 'Riptide'), cd: 3, tags: ['cold', 'tech'] });

// ---------------------------------------------------------------- tunings (sold in rounds 3 and 10, one each time)
const tuning = (id, name, rounds, fx, extra = {}) => add(id, name, 'u', extra.cost || 5, 'tuning', ['#'], { shop: false, rounds, fx, ...extra });
tuning('frame3', 'House Special', [3], [{ self: { hull: .12, regen: .1 } }], { always: true });
tuning('frame10', 'Second Helping', [10], [{ self: { hull: .12 } }, { aura: 'all', of: 'weapon', dmg: 1 }], { always: true });
tuning('envelope', 'Sealed Envelope', [3, 10], [{ blind: true }], { cost: 3, always: true });
tuning('hotline', 'Hot Line', [3, 10], [{ aura: 'all', of: 'food', speed: .25 }]);
tuning('ironstomach', 'Iron Stomach', [3, 10], [{ self: { healing: .2 } }, { on: 'start', do: [['gain', 'mend', 2]] }]);
tuning('prickly', 'Prickly Crust', [3, 10], [{ on: 'start', do: [['gain', 'barbs', 1]] }, { on: 'every', do: [['gain', 'barbs', 1]] }], { cd: 4.5 });
tuning('knifework', 'Knife Work', [3, 10], [{ aura: 'all', of: 'melee', speed: .12, acc: .1 }]);
tuning('longreach', 'Long Reach', [3, 10], [{ aura: 'all', of: 'ranged', crit: .12, acc: .1 }]);
tuning('coldchain', 'Cold Chain', [3, 10], [{ on: 'start', do: [['inflict', 'frost', 2]] }, { on: 'every', do: [['inflict', 'frost', 1]] }], { cd: 5 });
tuning('overtime', 'Overtime Pay', [3], [{ shop: { scrap: 1 } }, { self: { maxCharge: 1 } }]);
tuning('rackdeal', 'Rack Contract', [3], [{ hatch: { racks: .12, rackSale: .4 } }, { on: 'start', do: [['armor', 6]] }]);
tuning('tasting', 'Tasting Menu', [3], [{ hatch: { salvage: .15, limit: 1 } }, { on: 'start', do: [['random', 2]] }]);
tuning('lastorders', 'Last Orders', [10], [{ on: 'meltdown', do: [['gain', 'spice', 4], ['armor', 50], ['cleanse', 5]] }]);
tuning('doublecrust', 'Double Crust', [3, 10], [{ on: 'armored', nth: 40, do: [['gain', 'barbs', 1], ['heal', 4]] }], T);
tuning('nightshift', 'Night Shift', [3, 10], [{ aura: 'all', of: 'weapon', critDmg: .4 }, { on: 'start', do: [['gain', 'lock', 2]] }, { on: 'every', do: [['gain', 'lock', 1]] }], { ...B, cd: 4 });
tuning('slowsimmer', 'Slow Simmer', [3, 10], [{ on: 'start', do: [['gain', 'broth', 3]] }, { on: 'every', do: [['gain', 'broth', 1]] }], { ...S, cd: 3.5 });

// packs: what a run can start with, as [item, x, y, rotation]. The first is the starting rack
export const CLASSES = {
  toast: { name: 'Toast Tortoise', frame: 'Bulwark', cores: ['bastion', 'furnace', 'breacher', 'proofer', 'anchor'],
    packs: [
      [['shellrack', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['fork', 3, 2, 0], ['butter', 4, 2, 0]],
      [['pantry', 3, 2, 0], ['crate', 1, 2, 0], ['skillet', 3, 2, 0], ['hardtack', 4, 3, 0]],
    ],
    blurb: 'Armor, barbs and heavy hits. Hardest to break, and hits back when cornered.' },
  berry: { name: 'Berry Bat', frame: 'Nightwing', cores: ['razor', 'signal', 'shade', 'brood', 'spur'],
    packs: [
      [['quiver', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['blaster', 3, 2, 0], ['chip', 5, 2, 0]],
      [['belfry', 3, 2, 0], ['crate', 1, 2, 0], ['fork', 3, 2, 0], ['sprig', 4, 2, 0]],
    ],
    blurb: 'Fast weapons and critical hits. Lock-On stacks turn a quick jab into an execution.' },
  sushi: { name: 'Sushi Seal', frame: 'Tidewalker', cores: ['mender', 'condenser', 'splicer', 'cistern', 'riptide'],
    packs: [
      [['bento', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['cryo', 3, 2, 0], ['roe', 4, 3, 0]],
      [['icebox', 3, 2, 0], ['crate', 1, 2, 0], ['cryo', 3, 2, 0], ['roe', 4, 3, 0], ['coolant', 5, 2, 0]],
    ],
    blurb: 'Brews broth to fire machines without charge, while frost and regrowth win the long fight.' },
};

/** parts are used up, keep only has to touch, all is both. */
export const RECIPES = Object.values(ITEMS).filter(d => d.recipe).map(d => ({ out: d.id, parts: d.recipe, keep: d.keep || [], all: [...d.recipe, ...(d.keep || [])] }));

export const matches = (def, of) => !of || of === 'any' ? def.type !== 'bag'
  : of === 'weapon' ? def.weapon : def.type === of || def.tags.includes(of);
