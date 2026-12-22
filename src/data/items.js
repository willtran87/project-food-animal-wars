// Every item in the game. Footprint maps: '#' cell, '*' star slot, '+' diamond slot, '.' nothing.
//
// Effects are data, read by core/fight.js (rules) and core/text.js (tooltips), so a tooltip can
// never disagree with what the item does.
//   passive  {aura:'*'|'+'|'in'|'all', of:<filter>, dmg, speed, acc, crit, critDmg, save}   buffs other items
//            {per:'*', of:<filter>, dmg, speed, ...}                                         buffs itself per match
//            {self:{maxCharge, regen, healing, ...}}                                         buffs the pilot
//   trigger  {on:<event>, chance, nth, use:{broth:2}, do:[[action, ...args]], consume}
// Events: start every hit attack crit miss struck below star empty at healed armored enemyMiss inUsed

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
  fx: [{ on: 'below', pct: .5, do: [['rushIn', .3, 5], ['guard', .2, 5]] }] });
bag('quiver', 'Nightwing Harness', 'u', 6, ['###', '###'], { shop: false, cls: 'berry',
  fx: [{ aura: 'in', of: 'any', crit: .1, critPer: { lock: .02 } }] });
bag('bento', 'Bento Cradle', 'u', 6, ['###', '###'], { shop: false, cls: 'sushi',
  fx: [{ aura: 'in', of: 'any', speedPer: { broth: .02 }, cap: .3 }, { on: 'start', do: [['gain', 'broth', 2]] }] });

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
wpn('skewer', 'Kebab Skewer', 'r', 6, 'melee', ['*#*', '*#*', '*#*', '.#.'], [3, 6], 1, .85, 1.6, 1,
  [{ per: '*', of: 'food', dmg: 1 }]);
wpn('cleaver', 'Bone Cleaver', 'r', 8, 'melee', ['##', '##', '#.'], [10, 13], 2.2, .8, 2, 2,
  [{ on: 'hit', chance: .45, do: [['stun', .5]] }]);
wpn('cannon', 'Pulse Cannon', 'r', 8, 'ranged', ['###', '.#.'], [9, 12], 2.6, .8, 2.3, 2,
  [{ on: 'hit', do: [['drain', .3]] }], { tags: ['tech'] });
wpn('drill', 'Drill Lance', 'e', 10, 'melee', ['#', '#', '#', '#'], [5, 8], 1, .9, 1.4, 2,
  [{ on: 'hit', chance: .4, do: [['grow', 1]] }], { pierce: .5, tags: ['tech'] });
wpn('mortar', 'Bone Mortar', 'l', 14, 'ranged', ['##', '##', '##'], [20, 28], 4.5, .75, 3.4, 3,
  [{ on: 'hit', do: [['shred', 8], ['inflict', 'rot', 2]] }]);
wpn('gatling', 'Popcorn Gatling', 'l', 15, 'ranged', ['###', '###'], [2, 3], .3, .8, .48, 3,
  [{ on: 'hit', chance: .15, do: [['gain', 'sizzle', 1]] }], { tags: ['tech'] });
wpn('carrion', 'Carrion Engine', 'g', 18, 'melee', ['###', '###', '.#.'], [20, 28], 2.5, .9, 2.4, 4,
  [{ on: 'attack', do: [['hurt', 4]] }, { on: 'hit', do: [['gain', 'spice', 2], ['gain', 'leech', 1]] }], { tags: ['bio'] });

// fused weapons
const fused = (recipe) => ({ shop: false, recipe });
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

// ---------------------------------------------------------------- armour, shields, worn gear
add('buckler', 'Pot-Lid Buckler', 'c', 4, 'shield', ['##', '##'], { sockets: 1,
  fx: [{ on: 'struck', chance: .3, prevent: 7, do: [['drain', .3]] }] });
add('urchinshield', 'Urchin Bulwark', 'e', 8, 'shield', ['##', '##'], { sockets: 1, ...fused(['buckler', 'urchin']),
  fx: [{ on: 'start', do: [['gain', 'barbs', 1]] }, { on: 'struck', chance: .3, prevent: 8, do: [['drain', .3], ['gain', 'barbs', 1]] }] });
add('plating', 'Hull Plating', 'r', 7, 'armor', ['##', '##', '##'], { sockets: 2,
  fx: [{ on: 'start', do: [['armor', 45], ['resist', 3]] }] });
add('ossuary', 'Ossuary Plate', 'l', 14, 'armor', ['##', '##', '##'], { sockets: 3, tags: ['bio'], ...fused(['plating', 'marrow']),
  fx: [{ on: 'start', do: [['armor', 70], ['resist', 4], ['gain', 'barbs', 2], ['gain', 'mend', 2]] }] });
add('colander', 'Riot Colander', 'r', 5, 'helmet', ['##'], { sockets: 1,
  fx: [{ on: 'start', do: [['armor', 14], ['resist', 2]] }, { self: { stunResist: .4 } }] });
add('mitts', "Welder's Mitts", 'r', 4, 'gloves', ['*##*'], { fx: [{ aura: '*', of: 'any', speed: .2 }] });
add('gauntlets', 'Overclock Gauntlets', 'l', 10, 'gloves', ['*##*'], { sockets: 1, tags: ['hot', 'tech'], ...fused(['mitts', 'kiln']),
  fx: [{ aura: '*', of: 'any', speed: .35 }, { on: 'start', do: [['gain', 'sizzle', 2]] }] });
add('boots', 'Magboots', 'r', 5, 'boots', ['##'], { tags: ['tech'],
  fx: [{ on: 'below', pct: .7, do: [['armor', 20], ['cleanse', 3], ['charge', 2]] }] });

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
acc('censer', 'Ash Censer', 'r', 4, ['#', '#'], [{ on: 'start', do: [['inflict', 'ash', 2]] }], { tags: ['hot'] });
acc('tipjar', 'Tip Jar', 'r', 3, ['#'], [{ shop: { scrap: 1 } }]);
acc('coral', 'Coral Graft', 'r', 6, ['#.', '##'], [{ on: 'every', do: [['heal', 5]] }, { on: 'every', chance: .25, do: [['gain', 'mend', 1]] }], { cd: 4, tags: ['bio'] });
acc('coil', 'Barrier Coil', 'r', 6, ['##', '##'], [{ on: 'every', do: [['armor', 6]] }], { cd: 3, tags: ['tech'] });
acc('aegis', 'Aegis Dynamo', 'l', 12, ['##', '##'], [{ on: 'start', do: [['armor', 32]] }, { on: 'every', do: [['armor', 11], ['charge', .6]] }],
  { cd: 2.6, tags: ['tech'], ...fused(['coil', 'capacitor']) });
acc('capacitor', 'Capacitor Bank', 'e', 6, ['#', '#'], [{ self: { maxCharge: 1 } }, { on: 'at', t: 5, do: [['charge', 3]] }], { tags: ['tech'] });
acc('optic', 'Relay Optic', 'e', 7, ['*##*'], [{ on: 'start', do: [['gain', 'lock', 2]] }, { aura: '*', of: 'weapon', crit: .12 }], { tags: ['tech'] });
acc('pump', 'Blood Pump', 'e', 8, ['##', '##'], [{ on: 'start', do: [['gain', 'leech', 2]] }, { on: 'healed', nth: 25, do: [['gain', 'spice', 1]] }], { tags: ['bio'] });
acc('stitcher', 'Field Stitcher', 'e', 6, ['#', '#'], [{ on: 'every', do: [['cleanse', 2, 4]] }], { cd: 4, tags: ['tech'] });
acc('echo', 'Echo Spindle', 'l', 9, ['*#*', '*#*'], [{ on: 'star', of: 'weapon', nth: 4, do: [['echo']] }], { tags: ['tech'] });
acc('bell', 'Dinner Bell', 'l', 9, F2, [{ on: 'every', do: [['pokeAll', 'food'], ['pokeAll', 'critter']] }], { cd: 4.5 });
acc('heart', 'Reactor Heart', 'u', 10, ['##', '##'], [{ self: { maxCharge: 2, regen: .25 } }, { on: 'start', do: [['gain', 'spice', 1], ['gain', 'sizzle', 2]] }], { tags: ['tech', 'bio'] });
acc('blackbox', 'Black Box', 'u', 8, ['#', '#'], [{ on: 'meltdown', do: [['gain', 'spice', 5], ['armor', 60], ['cleanse', 10]] }], { tags: ['tech'] });

// ---------------------------------------------------------------- critters
acc('leechpod', 'Leech Pod', 'r', 5, ['#', '#'], [{ on: 'every', do: [['steal', 2]] }], { type: 'critter', cd: 3.2, tags: ['bio'] });
acc('messrat', 'Mess Rat', 'r', 5, ['##'], [{ on: 'every', chance: .7, do: [['hex', 1]] }], { type: 'critter', cd: 3.6, tags: ['bio'] });
acc('scrambler', 'Scrambler Parasite', 'e', 7, ['##'], [{ on: 'every', do: [['purge', 1], ['inflict', 'ash', 1]] }], { type: 'critter', cd: 3.8, tags: ['bio', 'tech'] });
acc('dumpling', 'Slime Dumpling', 'e', 7, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'star', of: 'any', nth: 5, do: [['heal', 8]] }], { type: 'critter', tags: ['bio'] });

// ---------------------------------------------------------------- food
const eat = (id, name, r, cost, map, cd, fx, extra = {}) => add(id, name, r, cost, 'food', map, { cd, fx: [...fx.map(f => ({ on: 'every', ...f })), food], ...extra });
eat('hardtack', 'Hardtack', 'c', 2, F1, 4, [{ do: [['armor', 3]] }]);
eat('peaches', 'Canned Peaches', 'c', 3, F2, 5, [{ do: [['heal', 4], ['charge', 1]] }]);
eat('paste', 'Nutrient Paste', 'r', 2, F1, 3.5, [{ do: [['gain', 'broth', 1]] }]);
eat('pepper', 'Ghost Pepper', 'r', 3, F1, 5, [{ do: [['gain', 'sizzle', 1]] }], { tags: ['hot'] });
eat('kimchi', 'War Kimchi', 'r', 4, F2, 5, [{ do: [['inflict', 'rot', 1], ['cleanse', 1]] }], { tags: ['toxic'] });
eat('mystery', 'Mystery Meat', 'r', 4, ['.**.', '*##*', '*#**', '.*..'], 4.5, [{ do: [['heal', 8]] }, { chance: .2, do: [['suffer', 'rot', 1]] }], { tags: ['bio'] });
eat('marrow', 'Marrow Bone', 'e', 5, F2, 6, [{ do: [['gain', 'spice', 1]] }], { tags: ['bio'] });
eat('honey', 'Royal Honeycomb', 'l', 8, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['gain', 'mend', 1], ['armor', 5]] }]);

// ---------------------------------------------------------------- flasks (one use)
const flask = (id, name, r, cost, map, fx, extra = {}) => add(id, name, r, cost, 'flask', map, { fx: fx.map(f => ({ ...f, consume: true })), ...extra });
flask('thermos', 'Soup Thermos', 'r', 4, ['#', '#'], [{ on: 'below', pct: .5, do: [['heal', 14], ['cleanse', 4]] }]);
flask('stock', 'Strong Stock', 'e', 8, ['#', '#'], [{ on: 'below', pct: .5, do: [['heal', 28], ['cleanse', 6], ['gain', 'mend', 3]] }], fused(['thermos', 'sprig']));
flask('hotsauce', 'Hot Sauce', 'r', 3, ['#', '#'], [{ on: 'empty', do: [['charge', 3], ['gain', 'sizzle', 2]] }], { tags: ['hot'] });
flask('ironbroth', 'Iron Broth', 'e', 5, ['#', '#'], [{ on: 'below', pct: .6, do: [['armor', 25], ['gain', 'broth', 4], ['resist', 3]] }]);
flask('marinade', 'Marinade Bomb', 'e', 5, ['#', '#'], [{ on: 'at', t: 5, do: [['inflict', 'rot', 4], ['dmg', 8]] }], { tags: ['toxic', 'hot'] });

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
add('mirror', 'Mirror Carapace', 'l', 12, 'shield', ['##', '##'], { ...T, sockets: 2, tags: ['bio'],
  fx: [{ on: 'struck', chance: .3, prevent: 14, do: [['dmg', 7]] }] });
wpn('crustmaul', 'Crust Maul', 'g', 17, 'melee', ['###', '.#.', '.#.'], [16, 22], 2.1, .9, 2.2, 3,
  [{ on: 'hit', do: [['armor', 8]] }, { on: 'hit', chance: .4, do: [['gain', 'barbs', 1]] }], T);

// ---------------------------------------------------------------- Berry Bat
wpn('blaster', 'Berry Blaster', 'c', 4, 'ranged', ['##'], [1, 4], .6, .9, 1.4, 1, [{ on: 'crit', do: [['inflict', 'rot', 1]] }], B);
acc('goggles', 'Night Goggles', 'r', 4, ['##'], [{ on: 'start', do: [['gain', 'lock', 3]] }], { ...B, type: 'helmet', sockets: 1, tags: ['tech'] });
wpn('bramble', 'Bramble Whip', 'r', 6, 'melee', ['#', '#', '#'], [2, 5], .8, .95, 1.3, 1, [{ on: 'crit', do: [['gain', 'leech', 1]] }], { ...B, tags: ['bio'] });
flask('elder', 'Elderberry Vial', 'r', 3, ['#'], [{ on: 'at', t: 3, do: [['gain', 'lock', 2], ['gain', 'spice', 1]] }], B);
wpn('talons', 'Razor Talons', 'e', 10, 'melee', ['##', '.#'], [3, 5], .6, .9, .95, 2, [{ on: 'crit', do: [['haste', .05]] }], { ...B, tags: ['bio'] });
acc('veil', 'Veil Drive', 'l', 9, ['#', '#'], [{ on: 'struck', chance: .16, prevent: 999, do: [] }, { on: 'below', pct: .4, do: [['invuln', 1.6]] }], { ...B, tags: ['tech'] });
wpn('shriek', 'Sonic Shrieker', 'g', 17, 'ranged', ['##', '##'], [10, 15], 1.7, .95, 1.8, 3,
  [{ on: 'crit', do: [['stun', .5]] }, { on: 'hit', do: [['inflict', 'ash', 1]] }], { ...B, tags: ['tech', 'bio'] });

// ---------------------------------------------------------------- Sushi Seal
eat('roe', 'Roe Cluster', 'c', 2, F1, 3.4, [{ do: [['gain', 'broth', 1]] }], S);
wpn('cryo', 'Cryo Nozzle', 'c', 5, 'ranged', ['##', '#.'], [2, 4], .7, .9, 1.5, 1, [{ on: 'hit', chance: .3, do: [['inflict', 'frost', 1]] }], { ...S, tags: ['cold', 'tech'] });
acc('wasabi', 'Wasabi Injector', 'r', 5, ['##'], [{ on: 'every', use: { broth: 2 }, do: [['dmg', 5], ['inflict', 'frost', 1]] }], { ...S, cd: 2.4, tags: ['cold'] });
add('kelp', 'Kelp Wrap', 'r', 6, 'armor', ['##', '##'], { ...S, sockets: 1, tags: ['bio'], fx: [{ on: 'start', do: [['armor', 22], ['gain', 'mend', 2]] }] });
wpn('swordfish', 'Swordfish Saber', 'e', 10, 'melee', ['#', '#', '#', '#'], [4, 7], 1, .9, 1.5, 2, [{ on: 'hit', use: { broth: 1 }, do: [['dmg', 5]] }], { ...S, tags: ['bio'] });
acc('phase', 'Phase Capacitor', 'e', 8, ['##'], [{ on: 'every', use: { broth: 3 }, do: [['armor', 12], ['charge', 1]] }], { ...S, cd: 2.6, tags: ['tech'] });
acc('miso', 'Miso Reactor', 'l', 12, ['##', '##'], [{ on: 'every', do: [['gain', 'broth', 1]] }, { on: 'every', use: { broth: 3 }, do: [['dmg', 10], ['heal', 5]] }], { ...S, cd: 2.2, tags: ['hot'] });

// ---------------------------------------------------------------- neutral godly
wpn('siege', 'Siege Breaker', 'g', 19, 'ranged', ['####', '.##.'], [28, 36], 2.8, .9, 2.8, 4, [{ on: 'hit', chance: .3, do: [['stun', .6]] }], { pierce: .5, tags: ['tech'] });
add('bulkhead', 'Bulkhead Door', 'g', 14, 'shield', ['##', '##', '##'], { sockets: 3, tags: ['tech'],
  fx: [{ on: 'start', do: [['armor', 60]] }, { on: 'struck', chance: .3, prevent: 18, do: [['armor', 4]] }] });
acc('lattice', 'Lattice Crown', 'g', 12, ['##', '##'], [{ on: 'start', do: [['random', 4], ['resist', 4]] }, { on: 'every', do: [['random', 2]] }], { type: 'helmet', cd: 3.5, sockets: 2, tags: ['tech'] });
eat('kingham', 'Emperor Ham', 'g', 11, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['heal', 9], ['gain', 'spice', 1], ['charge', 1]] }]);

// ---------------------------------------------------------------- frame cores (round 8, choose one)
const core = (cls, frame) => ({ cls, frame, shop: false, core: true });
acc('bastion', 'Bastion Keel', 'u', 14, ['##', '##'], [{ on: 'start', do: [['armor', 40], ['gain', 'barbs', 2]] }, { on: 'every', do: [['armor', { per: 'barbs', x: 1.5, max: 25 }]] }], { ...core('toast', 'Bastion'), cd: 2.5 });
acc('furnace', 'Furnace Core', 'u', 14, ['##', '##'], [{ on: 'every', do: [['gain', 'sizzle', 1]] }, { aura: 'all', of: 'weapon', dmgPer: { sizzle: .25 } }], { ...core('toast', 'Furnace'), cd: 2.5, tags: ['hot'] });
wpn('breacher', 'Breacher Ram', 'u', 14, 'melee', ['##', '##', '##'], [13, 18], 2, .95, 2.5, 3, [{ on: 'hit', do: [['stun', .3], ['grow', 2]] }], { ...core('toast', 'Breacher'), pierce: 1, tags: ['tech'] });
acc('razor', 'Razor Wings', 'u', 14, ['##', '##'], [{ aura: 'all', of: 'weapon', crit: .2, critDmg: .5, speed: .15 }], core('berry', 'Razor'));
acc('signal', 'Signal Crown', 'u', 14, ['##', '##'], [{ on: 'start', do: [['gain', 'lock', 5]] }, { on: 'every', do: [['gain', 'lock', 1]] }, { self: { overAim: 1 } }], { ...core('berry', 'Signal'), cd: 4, tags: ['tech'] });
acc('shade', 'Shade Cloak', 'u', 14, ['##', '##'], [{ on: 'every', do: [['invuln', .8], ['gain', 'leech', 1], ['inflict', 'ash', 1]] }], { ...core('berry', 'Shade'), cd: 4.5 });
acc('mender', 'Mender Organ', 'u', 14, ['##', '##'], [{ self: { healing: .3 } }, { on: 'every', do: [['gain', 'mend', 1]] }, { on: 'healed', nth: 15, do: [['dmg', 8]] }], { ...core('sushi', 'Mender'), cd: 3, tags: ['bio'] });
acc('condenser', 'Condenser Tower', 'u', 14, ['##', '##'], [{ on: 'every', do: [['inflict', 'frost', 2], ['dmg', { per: 'foeFrost', x: .5, max: 18 }]] }], { ...core('sushi', 'Condenser'), cd: 2.5, tags: ['cold', 'tech'] });
wpn('splicer', 'Splicer Claw', 'u', 14, 'melee', ['##', '##'], [4, 8], .5, .95, 1.6, 3, [{ on: 'hit', do: [['pilfer', 1], ['steal', 2]] }], { ...core('sushi', 'Splicer'), tags: ['bio'] });

export const CLASSES = {
  toast: { name: 'Toast Tortoise', frame: 'Bulwark', bag: 'shellrack', cores: ['bastion', 'furnace', 'breacher'],
    blurb: 'Armor, barbs and heavy hits. Hardest to break, and hits back when cornered.' },
  berry: { name: 'Berry Bat', frame: 'Nightwing', bag: 'quiver', cores: ['razor', 'signal', 'shade'],
    blurb: 'Fast weapons and critical hits. Lock-On stacks turn a quick jab into an execution.' },
  sushi: { name: 'Sushi Seal', frame: 'Tidewalker', bag: 'bento', cores: ['mender', 'condenser', 'splicer'],
    blurb: 'Brews broth to fire machines without charge, while frost and regrowth win the long fight.' },
};

export const RECIPES = Object.values(ITEMS).filter(d => d.recipe).map(d => ({ out: d.id, parts: d.recipe }));

export const matches = (def, of) => !of || of === 'any' ? def.type !== 'bag'
  : of === 'weapon' ? def.weapon : def.type === of || def.tags.includes(of);
