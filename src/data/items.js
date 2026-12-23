// Every item in the game. Footprint maps: '#' cell, '*' star slot, '+' diamond slot, '~' cell it can put under current, '.' nothing.
// arcs: the paths of its arcs, each from one of its cells: '0,0:n n ne' starts at column 0, row 0 of the map and walks up, up, and up to the right.
//
// Effects are data, read by core/fight.js (rules) and core/text.js (tooltips), so a tooltip can
// never disagree with what the item does.
//   passive  {aura:'*'|'+'|'in'|'all', of:<filter>, dmg, speed, acc, crit, critDmg, save, luck, twin, ...}   buffs other items
//            {per:'*'|'+', of:<filter>, dmg, speed, ..., self}                               buffs itself or the pilot per match
//            {self:{maxCharge, regen, healing, hull, ...}, kit}                              buffs the pilot
//            {aura:'worn', of, exactly:n}  buffs what the mech wears, if that is exactly n   {flavour:true}  each copy has its own flavours (def.flavours of them)
//            {retag:<tag>, of}  changes the tags of its neighbours   {also:<tag>, of}  adds one   {lend:<id>, star, add:<effect>}  gives another item an effect
//            {lit:true} an aura that only works while an arc is on the item, or an effect that does; {lit:false} one that does not then
//   shop     {shop:{scrap|gland|find|melt|pack|prize|fee|age|smash|make|gift|burn}}  when the shop opens   read by core/run.js,
//            {hatch:{sale, salvage, limit, lift, swap, racks, rackSale, ...}}  changes the offers  only while racked
//            {stock:<class>|'all'|'none'|'gland'|'plate'|'critters'}  what else the hatch sells
//            {buy:{open|split|into|get|gland|crate|shelf}}  when you buy it     {hatches:{into, after}}  after some rounds on a rack
//            {manual:true}  gear does not fuse by itself     {winds:true}  selling it fuses everything that can be
//            {link:true} on the rail and the tickets: the star points to the next in the chain, see chain() in core/grid.js
//   trigger  {on:<event>, at:'+', chance, nth, use:{broth:2, charge:1}, cd, above, under, once, most:n, wait, do:[[action, ...args]], consume}
// Events: start every hit attack crit miss foeMiss struck below both empty at healed armored dealt gained spent reach ready meltdown inUsed
//         star starHit starCrit starDealt starUsed starArmor starBlock (what a neighbour does)
//         rage (the mech is cornered) fall (a hit would take it down) down (it did) slip (the attack would miss) inflicted starGained starSpent
//         served (a ticket, if: 'first'|'even'|'odd'|'unique' by its place on the rail) ticket (one was served) inAct (gear on this rack triggers) foeBelow caught (an arc comes to it)
// Conditions: rage (only while cornered), with / lack: [<what>, n] (at least / less than n of it), above, under, chancePer:{<buff>:x}
// Amounts: a number, [from, to], or {per:<buff>|'foe:frost'|'foe:debuffs'|'free'|'stars'|'dealt'|'missing'|'own'|'acts'|'first'|'held'|'grown'|'armor', of, base, x, max} or {per:{<buff>:x}, base}. free: empty rack slots under its stars

export const RARITY = {
  c: { name: 'Common', order: 0 }, r: { name: 'Rare', order: 1 }, e: { name: 'Epic', order: 2 },
  l: { name: 'Legendary', order: 3 }, g: { name: 'Godly', order: 4 }, u: { name: 'Unique', order: 5 },
};

export const ITEMS = {};
const F1 = ['.*.', '*#*', '.*.'];
const F2 = ['.*.', '*#*', '*#*', '.*.'];
const food = { per: '*', of: 'food', other: true, speed: .1 };
const RING = ['***', '*#*', '***'], CROSS = ['.*.', '*#*', '.*.'], BIG = ['.**.', '*##*', '*##*', '.**.'], FAN = ['..*', '.**', '#**', '.**', '..*'];
/** keep: also has to touch, but is not used up. */
const fused = (recipe, keep = []) => ({ shop: false, recipe, keep });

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
bag('prizecrate', 'Prize Crate', 'e', 9, ['##', '##'], { ...fused(['crate', 'cooler']), fx: [{ shop: { prize: 2 } }] });
bag('mysterydrop', 'Mystery Drop', 'u', 10, ['##', '##'], { shop: false, fx: [{ drop: true }] });
bag('shellrack', 'Shellback Rack', 'u', 6, ['###', '###'], { shop: false, cls: 'toast',
  fx: [{ on: 'rage', do: [['rushIn', .4, 'rage'], ['guard', .25, 'rage']] }] });
bag('quiver', 'Nightwing Harness', 'u', 6, ['###', '###'], { shop: false, cls: 'berry',
  fx: [{ aura: 'in', of: 'any', crit: .11, critPer: { lock: .02 } }] });
bag('bento', 'Bento Cradle', 'u', 6, ['###', '###'], { shop: false, cls: 'sushi',
  fx: [{ aura: 'in', of: 'any', speedPer: { broth: .02 }, cap: .3 }, { on: 'start', do: [['gain', 'broth', 3], ['gain', 'mend', 1]] }] });
bag('pantry', 'Pantry Locker', 'u', 6, ['####', '####'], { shop: false, cls: 'toast', cd: 3,
  fx: [{ aura: 'in', of: 'food', speed: .2 }, { on: 'every', do: [['armor', 3]] }] });
bag('belfry', 'Belfry Frame', 'u', 6, ['####', '####'], { shop: false, cls: 'berry',
  fx: [{ aura: 'in', of: 'weapon', speed: .14 }, { on: 'start', do: [['gain', 'leech', 1]] }] });
bag('icebox', 'Ice Locker', 'u', 6, ['####', '####'], { shop: false, cls: 'sushi',
  fx: [{ aura: 'in', of: 'weapon', save: .2 }, { on: 'start', do: [['inflict', 'frost', 4]] }] });
bag('bbqpit', 'Barbecue Pit', 'u', 6, ['###', '###', '###'], { shop: false, cls: 'gecko',
  fx: [{ shop: { make: 'spark', price: 1 } }, { on: 'start', do: [['gain', 'sizzle', { per: 'held', of: 'hot', x: 2, max: 10 }]] }] });
bag('offertray', 'Burnt Offering Tray', 'u', 6, ['##', '##'], { shop: false, cls: 'gecko',
  fx: [{ shop: { burn: 3 } }, { on: 'start', do: [['gain', 'spice', 2], ['gain', 'sizzle', 1]] }] });
bag('goodwill', 'Goodwill Pack', 'u', 6, ['###', '###'], { shop: false, cls: 'hare',
  fx: [{ stock: 'all' }, { shop: { make: 'common', price: 1 } }, { on: 'start', do: [['random', 2]] }] });
bag('repaircase', 'Field Repair Case', 'u', 6, ['###', '###'], { shop: false, cls: 'hare',
  fx: [{ hatch: { cord: .7 } }, { aura: 'in', of: 'made', speed: .25 }] });
bag('rootcrate', 'Rooting Crate', 'u', 6, ['##', '##'], { shop: false, cls: 'boar', cd: 2.2,
  fx: [{ on: 'every', do: [['stirIn', 'weapon', { dmgPct: .08, save: .05 }, 10]] }] });
bag('cellarvault', 'Cellar Vault', 'u', 6, ['####', '####'], { shop: false, cls: 'boar',
  fx: [{ on: 'inAct', of: 'any', chance: .4, do: [['inflict', 'rot', 1]] }] });
bag('geardrawer', 'Gear Drawer', 'u', 6, ['####', '####'], { shop: false, cls: 'eel',
  fx: [{ manual: true }, { shop: { gift: ['clockgear'] } }] });
bag('chargingdock', 'Charging Dock', 'u', 6, ['###', '###'], { shop: false, cls: 'eel',
  fx: [{ on: 'at', t: 5, do: [['resend', 1.5]] }] });

// ---------------------------------------------------------------- weapons
const wpn = (id, name, r, cost, type, map, dmg, charge, acc, cd, sockets, fx = [], extra = {}) =>
  add(id, name, r, cost, type, map, { dmg, charge, acc, cd, sockets, fx, ...extra });
wpn('fork', 'Ration Fork', 'c', 3, 'melee', ['#', '#'], [1, 3], 1, .9, 1.4, 1);
wpn('peashooter', 'Pea Shooter', 'c', 4, 'ranged', ['##'], [2, 3], .7, .85, 1.6, 1);
wpn('skillet', 'Slag Skillet', 'c', 4, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [5, 6], 2, .85, 2.2, 1,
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
wpn('mortar', 'Bone Mortar', 'l', 12, 'ranged', ['##', '##', '##'], [23, 32], 4.5, .82, 3.4, 3,
  [{ on: 'hit', do: [['shred', 8], ['inflict', 'rot', 2]] }]);
wpn('gatling', 'Popcorn Gatling', 'l', 13, 'ranged', ['###', '###'], [2, 3], .3, .8, .48, 3,
  [{ on: 'hit', chance: .15, do: [['gain', 'sizzle', 1]] }], { tags: ['tech'] });
wpn('carrion', 'Carrion Engine', 'g', 14, 'melee', ['###', '###', '.#.'], [15, 21], 2.5, .9, 2.4, 4,
  [{ on: 'attack', do: [['hurt', 4]] }, { on: 'hit', do: [['gain', 'spice', 2], ['gain', 'leech', 1]] }], { tags: ['bio'] });

// fused weapons
wpn('saber', 'Quartermaster Saber', 'e', 7, 'melee', ['*#*', '*#*', '*#*'], [2, 4], .7, .9, 1.4, 1,
  [{ aura: '*', of: 'weapon', dmg: 1 }], fused(['fork', 'whetstone']));
wpn('brand', 'Kiln Brand', 'e', 8, 'melee', ['#', '#', '#'], [3, 5], .8, .9, 1.4, 1,
  [{ on: 'hit', chance: .3, do: [['grow', 1], ['gain', 'sizzle', 1]] }], fused(['fork', 'kiln']));
wpn('sporelob', 'Spore Lobber', 'e', 8, 'ranged', ['##', '#.'], [2, 4], .7, .9, 1.5, 1,
  [{ on: 'hit', chance: .6, do: [['inflict', 'rot', 1]] }], { ...fused(['peashooter', 'spore']), tags: ['bio', 'toxic'] });
wpn('shockrail', 'Shock Rail', 'e', 9, 'ranged', ['####'], [5, 9], 1.3, .95, 1.8, 2,
  [{ on: 'hit', do: [['drain', .4]] }, { on: 'hit', chance: .25, do: [['stun', .4]] }], { ...fused(['peashooter', 'battery']), tags: ['tech'] });
wpn('flambe', 'Flambé Skillet', 'e', 8, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [7, 9], 2, .9, 2.1, 1,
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
wpn('glaive', 'Quartermaster Glaive', 'l', 15, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [7, 12], 1, .9, 1.4, 2,
  [{ aura: '*', of: 'weapon', dmg: 3 }], fused(['saber', 'whetstone', 'whetstone']));
wpn('carvers', 'Twin Carvers', 'l', 15, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [4, 6], 1, .95, 1.6, 2,
  [{ aura: '*', of: 'any', speed: .4 }], { ...fused(['saber', 'mitts', 'mitts']), twice: true });
wpn('rotbore', 'Rotbore Lance', 'l', 14, 'melee', ['*', '*', '*', '*', '#', '#', '#', '#'], [5, 9], 1, .9, 1.4, 2,
  [{ on: 'hit', do: [['inflict', 'rot', 3], ['shred', { per: 'free', x: 6 }], ['suffer', 'rot', 1]] }], { ...fused(['drill', 'marinade']), tags: ['tech', 'toxic'] });
wpn('filleter', 'Filleting Blade', 'g', 11, 'melee', ['#', '#', '#', '#'], [6, 9], 1.2, .92, 1.4, 3,
  [{ on: 'hit', do: [['dull', 1], ['grow', 1]] }], { ...fused(['saw', 'whetstone']), tags: ['tech'] });

// mops, ladles, lashes and what they become
wpn('mop', 'Galley Mop', 'c', 4, 'melee', ['#', '#', '#', '#'], [2, 5], 1.2, .9, 1.7, 1,
  [{ on: 'foeMiss', do: [['next', 2]] }, { on: 'hit', chance: .33, do: [['inflict', 'ash', 1]] }]);
wpn('lighter', 'Grill Lighter', 'r', 5, 'melee', ['#', '#'], [2, 4], 1, .9, 1.4, 1,
  [{ on: 'hit', chance: .25, do: [['grow', 1]] }], { ...fused(['fork', 'briquette']), tags: ['hot'] });
wpn('conch', 'Conch Club', 'r', 9, 'melee', ['*#*', '*#*'], [2, 4], 1, .9, 1.6, 1,
  [{ on: 'every', cd: 3.4, above: .7, do: [['gain', 'spice', 1]] }, { on: 'every', cd: 3.4, under: .7, do: [['heal', 8]] }, { per: '*', of: 'fresh', save: .15 }], { ...fused(['fork', 'coral']), tags: ['bio'] });
wpn('lash', 'Barbed Lash', 'e', 8, 'melee', ['#', '#', '#', '#'], [3, 6], 1.5, .85, 1.8, 2,
  [{ on: 'hit', do: [['gain', 'barbs', 1]] }, { boost: { dmgPer: { barbs: 1 } } }], { tags: ['bio'] });
wpn('bloodletter', 'Bloodletter', 'e', 7, 'melee', ['#', '#', '#'], [3, 6], 1, .9, 1.6, 1,
  [{ on: 'start', do: [['gain', 'leech', 1]] }, { on: 'hit', use: { mend: 1 }, do: [['gain', 'leech', 1]] }, { boost: { dmgPer: { leech: 1 } } }], { tags: ['bio'] });
wpn('ladle', 'Soup Ladle', 'e', 10, 'melee', ['#', '#', '#', '#'], [5, 8], 1, .9, 1.7, 1,
  [{ on: 'attack', use: { broth: 3 }, do: [['now', 6], ['grow', 2]] }], fused(['mop', 'brothcore']));
wpn('freezerfang', 'Freezer Fang', 'l', 10, 'melee', ['#', '#', '#'], [4, 7], 1, .9, 1.6, 2,
  [{ on: 'hit', chance: .45, do: [['inflict', 'frost', 1]] }, { on: 'reach', of: 'foe:frost', min: 20, do: [['gain', 'leech', 12]] }, { boost: { dmgPer: { leech: 1 } } }], { ...fused(['bloodletter', 'coolant']), tags: ['bio', 'cold'] });
wpn('brothdrinker', 'Brothdrinker', 'l', 13, 'melee', ['#', '#', '#'], [6, 8], .5, 1, 1.4, 1,
  [{ on: 'hit', do: [['gain', 'broth', 2]] }, { on: 'gained', of: 'broth', nth: 20, do: [['steal', 10]] }], { ...fused(['bloodletter', 'brothcore']), tags: ['bio'] });
wpn('everflame', 'Everflame Brand', 'l', 14, 'melee', ['*#*', '*#*', '.#.'], [5, 8], .7, 1, 1.4, 1,
  [{ on: 'hit', use: { broth: 1 }, do: [['grow', 1], ['hone', 1]] }], { ...fused(['brand', 'brothflask']), tags: ['hot'] });
wpn('venomladle', 'Venom Ladle', 'l', 15, 'melee', ['#', '#', '#', '#'], [8, 11], 1, .9, 1.7, 1,
  [{ on: 'hit', use: { broth: 4 }, do: [['grow', 2], ['inflict', 'rot', { per: 'dealt', x: .25 }]] }], { ...fused(['ladle', 'marinade']), tags: ['toxic'] });
wpn('ghostshiv', 'Ghost Shiv', 'l', 10, 'melee', ['*#*', '*#*'], [3, 6], 0, .95, 2.6, 1,
  [{ on: 'attack', use: { broth: 1 }, do: [['now', 6, 1]] }, { on: 'star', of: 'weapon', nth: 4, do: [['again']] }], fused(['knife'], ['brothcore']));
wpn('arccutter', 'Arc Cutter', 'g', 9, 'melee', ['#', '#', '#', '#'], [6, 9], 1, .95, 1.5, 2,
  [{ on: 'ready', use: { mend: 3 }, wait: 6, do: [['inflict', 'ash', 8, 6]] }, { boost: { dmgPer: { 'foe:ash': 1 } } }], { tags: ['tech'] });
wpn('oyster', 'Oyster Rapier', 'g', 12, 'melee', ['#', '#', '#', '#'], [8, 12], .8, .65, 1.4, 1,
  [{ on: 'hit', use: { lock: 3 }, do: [['grow', 3]] }, { on: 'miss', do: [['gain', 'lock', 3]] }], { tags: ['bio'] });
wpn('blackout', 'Blackout Cutter', 'g', 16, 'melee', ['#', '#', '#', '#'], [8, 12], 1, .95, 1.5, 2,
  [{ on: 'attack', use: { broth: 1 }, do: [['inflict', 'ash', 1]] }, { boost: { dmgPer: { 'foe:debuffs': .5 } } }], { ...fused(['arccutter', 'rancid']), tags: ['tech'] });
wpn('cathedral', 'Cathedral Lance', 'g', 19, 'melee', ['.*.', '.*.', '***', '.#.', '.#.', '.#.', '.#.'], [9, 13], .5, 1, 1.6, 2,
  [{ on: 'hit', do: [['shred', 10], ['cleanse', { per: 'free', of: 'fresh', x: 1 }]] }, { on: 'ready', use: { broth: 10 }, once: true, do: [['invuln', 2]] }], { ...fused(['drill', 'lattice']), pierce: .5, tags: ['tech'] });
wpn('layersaber', 'Layer Cake Saber', 'g', 17, 'melee', ['.*.', '*#*', '*#*', '*#*', '.*.'], [9, 13], 1, .9, 1.4, 2,
  [{ per: '*', of: 'brew', speed: .08 }, { per: '*', of: 'blood', sap: .15 }, { per: '*', of: 'hot', dmg: 1 }, { on: 'hit', do: [['heal', { per: 'stars', of: 'fresh', x: 2 }]] }], fused(['fork', 'lens']));
wpn('blackthorn', 'Blackthorn Fang', 'g', 15, 'melee', ['#', '#', '#'], [4, 8], 1.4, .9, 1.6, 2,
  [{ on: 'hit', use: { mend: 1 }, do: [['gain', 'leech', 1], ['gain', 'barbs', 1]] }, { boost: { dmgPer: { leech: 1, barbs: 1 } } }], { ...fused(['bloodletter', 'lash']), tags: ['bio'] });
wpn('artichoke', 'Artichoke Flail', 'g', 11, 'melee', ['##', '##', '.#'], [4, 7], 1.9, .85, 2.1, 2,
  [{ on: 'hit', do: [['gain', 'barbs', 1]] }, { on: 'hit', chance: .4, do: [['gain', 'spice', 1]] }, { on: 'gained', of: 'spice', nth: 1, do: [['bulk', 5]] }, { boost: { dmgPer: { barbs: 1 } } }], { ...fused(['lash', 'hotsauce']), tags: ['bio'] });
wpn('carvingstation', 'Carving Station', 'g', 30, 'melee', ['..+..', '..#..', '*###*', '..#..'], [8, 11], 1, 1, 1.4, 3,
  [{ aura: '+', of: 'weapon', dmg: 10 }, { aura: '*', of: 'any', speed: .65 }, { on: 'hit', do: [['grow', 1], ['haste', .04]] }], fused(['carvers', 'glaive']));
wpn('mutineer', "Mutineer's Knife", 'u', 7, 'melee', ['..*..', '.***.', '**#**', '**#**', '.***.', '..*..'], [2, 5], .4, .9, 1.4, 1,
  [{ aura: '*', of: 'melee', dmg: -2 }, { per: '*', of: 'melee', dmg: 4 }]);
wpn('gourd', 'Gourd Wrecker', 'u', 8, 'melee', BIG, [8, 12], 1.6, .9, 2.4, 2,
  [{ on: 'hit', chance: .4, do: [['stun', .5]] }, { on: 'meltdown', do: [['gain', 'sizzle', 10]] }, food], { tags: ['bio', 'food'] });
wpn('liondance', 'Lion Dance Blade', 'u', 9, 'melee', ['.**.', '*##*', '*##*', '*##*', '.**.'], [11, 16], 1.9, .85, 2, 2,
  [{ on: 'start', do: [['gain', 'sizzle', { per: 'stars', of: 'critter', x: 2 }], ['gain', 'lock', { per: 'stars', of: 'critter', x: 2 }]] }, { self: { shrugLock: .02 } }], { tags: ['hot'] });

// cans: thrown once in a battle, for free
const can = (id, name, r, cost, map, dmg, acc, cd, fx, tags = []) => wpn(id, name, r, cost, 'ranged', map, dmg, 0, acc, cd, 0, fx, { throw: true, tags: ['can', ...tags] });
can('can', 'Dented Can', 'c', 1, ['#'], [2, 4], .8, 2.5, [{ on: 'hit', do: [['shred', 4]] }]);
can('peabomb', 'Frozen Pea Bomb', 'u', 10, ['*', '#', '*'], [8, 10], .95, 3, [{ on: 'hit', do: [['inflict', 'frost', 3]] }, { on: 'starHit', of: 'weapon', do: [['inflict', 'frost', 1]] }], ['cold']);
can('expired', 'Expired Can', 'u', 8, ['*', '#', '*'], [1, 1], .9, 1.5, [{ on: 'hit', do: [['melt']] }, { aura: '*', of: 'weapon', critPer: { 'foe:melt': .08 } }], ['toxic']);
can('flashfry', 'Flashfry Can', 'u', 9, ['*', '#', '*'], [6, 8], .9, 3, [{ on: 'hit', do: [['gain', 'sizzle', 3]] }, { on: 'reach', of: 'sizzle', min: 10, do: [['hone', 8]] }], ['hot']);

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

add('cactus', 'Cactus Bulwark', 'g', 14, 'shield', ['##', '##'], { sockets: 1, tags: ['bio'], ...fused(['urchinshield', 'pricklypear']),
  fx: [{ on: 'start', do: [['gain', 'barbs', 2]] }, { on: 'struck', by: 'melee', chance: .3, prevent: 10, do: [['drain', .3], ['gain', 'barbs', 1], ['heal', 5]] }] });
add('moonlit', 'Moonlit Bulkhead', 'g', 17, 'shield', ['.**.', '*##*', '*##*', '*##*', '.**.'], { sockets: 2, tags: ['tech'], ...fused(['bulkhead', 'brothcore']),
  fx: [{ on: 'start', do: [['armor', 75]] }, { aura: '*', of: 'any', armorPct: .3 }, { on: 'starArmor', nth: 12, do: [['gain', 'broth', 1]] }, { on: 'struck', by: 'melee', chance: .3, prevent: 18 }] });
add('spoiledshell', 'Spoiled Carapace', 'g', 19, 'armor', ['.**.', '*##*', '*##*', '*##*', '.**.'], { sockets: 3, tags: ['bio'], ...fused(['carapace', 'rancid']),
  fx: [{ on: 'start', do: [['armor', 105], ['resist', 8]] }, { of: 'fresh', retag: 'spoiled' }, { per: '*', of: 'spoiled', self: { stick: .08 } }] });
add('pressurehelm', 'Pressure Cooker Helm', 'l', 12, 'helmet', ['##'], { sockets: 1, tags: ['hot', 'tech'], ...fused(['colander', 'rancid']),
  fx: [{ on: 'start', do: [['armor', 18], ['guard', .25, 5]] }, { self: { deny: .15 } }] });
add('crownroast', 'Crown Roast', 'g', 15, 'helmet', ['##', '##'], { sockets: 2, cd: 2.4, tags: ['bio'], ...fused(['lattice', 'cooler']),
  fx: [{ on: 'every', do: [['heal', 8], ['protect', 1]] }, { on: 'ready', use: { broth: 10 }, once: true, do: [['invuln', 2.5]] }] });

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

acc('caddy', 'Can Caddy', 'r', 3, ['.**.', '*##*', '*##*'], [{ aura: '*', of: 'can', reuse: 1 }]);
acc('crook', "Drover's Hook", 'r', 8, ['#*', '#*', '#*', '#*'], [{ aura: '*', of: 'weapon', dmg: 3 }, { self: { keepChance: .5 } }], fused(['mop', 'whetstone']));
acc('brothcore', 'Broth Core', 'e', 6, ['*.*', '.#.', '*.*'], [{ on: 'star', of: 'any', nth: 1, chance: .5, do: [['gain', 'broth', 1]] }, { on: 'spent', of: 'broth', nth: 35, once: true, do: [['random', 20]] }], { tags: ['tech'] });
acc('whistle', 'Steam Whistle', 'e', 6, ['....*', '###**', '....*'], [{ on: 'every', do: [['oneOf', [[['armor', 14]], [['charge', 2]], [['gain', 'lock', 2]]]]] }, { per: '*', of: 'loud', speed: .1 }], { cd: 4.7, tags: ['hot'] });
acc('flourgolem', 'Flour Golem', 'e', 7, ['##'], [{ on: 'start', do: [['truce', .25, 7], ['armor', 12], ['inflict', 'ash', 3], ['suffer', 'ash', 1]] }], fused(['caddy', 'censer']));
acc('brass', 'Mess Hall Brass', 'g', 7, ['....*', '###**', '....*'], [{ on: 'every', do: [['oneOf', [[['gain', 'spice', 1]], [['gain', 'broth', 3], ['purge', 2, 'broth', true]], [['drain', 1]]]]] }, { per: '*', of: 'loud', speed: .1 }], { cd: 3 });
acc('samovar', 'Wishing Samovar', 'g', 11, ['#', '#'], [{ on: 'every', do: [['least', ['lock', 'barbs', 'broth'], 1]] }, { on: 'reach', all: { lock: 7, barbs: 7, broth: 7 }, do: [['gain', 'spice', 5]] }], { cd: 1.6, tags: ['hot'] });
acc('stockpot', 'Stockpot Heart', 'g', 11, ['##', '##'], [{ on: 'every', do: [['gain', 'mend', 1]] }, { on: 'ready', use: { mend: 7 }, once: true, do: [['bulk', 100], ['gain', 'spice', 2]] }], { cd: 3, tags: ['bio'] });
acc('lens', 'Tasting Lens', 'g', 14, RING, [['brew', 'broth', 3], ['blood', 'leech', 1], ['hot', 'sizzle', 2], ['fresh', 'mend', 2]].map(([of, s, x]) => ({ on: 'start', do: [['gain', s, { per: 'stars', of, x }]] }))
  .concat([['cold', 'frost', 2], ['toxic', 'rot', 2]].map(([of, s, x]) => ({ on: 'start', do: [['inflict', s, { per: 'stars', of, x }]] }))), { tags: ['tech'] });
acc('spoiledheart', 'Spoiled Heart', 'g', 18, BIG, [{ on: 'every', do: [['pilfer', 2, 'mend']] }, { per: '*', of: 'spoiled', speed: .2 }], { cd: 4, tags: ['bio'], ...fused(['stockpot', 'rancid']) });
acc('sugar', 'Sugar Crystal', 'u', 6, ['.**.', '*##*', '.**.'], [{ on: 'start', do: [['gain', 'mend', { per: 'stars', of: 'fresh', base: 3, x: 2 }]] }, { on: 'at', t: 7, do: [['bulk', 25]] }]);
acc('second', 'Second Seating', 'u', 8, RING, [{ on: 'at', t: 12, do: [['restart']] }]);
acc('slowcooker', 'Slow Cooker', 'u', 8, ['#'], [{ self: { weaponSlow: .3 } }, { on: 'every', do: [['hurry', .5]] }], { cd: 1, tags: ['hot', 'tech'] });

// a cookie turns into one of these when you buy it
const fortune = (id, name, map, fx) => acc(id, name, 'r', 6, map, fx, { shop: false, tags: ['fortune'] });
acc('cookie', 'Fortune Cookie', 'r', 6, ['#'], [{ buy: { open: 'fortune' } }]);
fortune('fflasks', 'Fortune of Flasks', ['***', '***', '*#*', '***', '***'], [{ on: 'start', do: [['random', 3]] }, { on: 'starUsed', of: 'flask', chance: .7, do: [['repour', 2]] }]);
fortune('fshadows', 'Fortune of Shadows', CROSS, [{ on: 'dealt', nth: 22, do: [['hex', 1]] }, { on: 'star', of: 'any', nth: 1, chance: .3, do: [['dmg', 7]] }]);
fortune('fhaste', 'Fortune of Haste', ['*', '#'], [{ on: 'start', do: [['rushStars', 1, 2]] }, { self: { refund: .25 } }]);
fortune('fplenty', 'Fortune of Plenty', FAN, [{ aura: '*', of: 'food', speed: .4 }, { hatch: { refill: 1 } }]);
fortune('fchance', 'Fortune of Chance', RING, [{ aura: '*', of: 'any', luck: .15 }, { on: 'at', t: 5, do: [['top', 2]] }]);
fortune('flife', 'Fortune of Long Life', ['#'], [{ self: { plusHull: 20, healing: .2 } }]);
fortune('fskies', 'Fortune of Clear Skies', ['..*..', '.***.', '**#**', '.***.', '..*..'], [{ on: 'gained', of: 'mend', nth: 1, do: [['bulk', 3]] }, { on: 'star', of: 'any', nth: 1, chance: .1, do: [['gain', 'mend', 1]] }]);
fortune('firon', 'Fortune of Iron', ['*****', '**#**', '*****'], [{ on: 'start', do: [['armor', 30]] }, { on: 'starArmor', nth: 40, do: [['gain', 'spice', 1]] }]);
fortune('fbeasts', 'Fortune of Beasts', ['*', '#'], [{ on: 'at', t: 5, do: [['poke', 'critter'], ['gain', 'barbs', 2]] }, { self: { barbsRanged: 1 } }]);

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
acc('loosescrap', 'Loose Scrap', 'r', 6, ['#'], [{ idle: true }], { resale: true, ...fused(['tipjar'], ['cleaver']) });
acc('snowcone', 'Snow Cone Stand', 'e', 8, ['#', '#'], [{ buy: { split: ['cold', 'toxic'], from: 4, to: 6 } }], { tags: ['cold'] });
acc('contract', 'Supply Contract', 'u', 5, ['#'], [{ shop: { fee: 2 } }, { hatch: { sale: .1, forged: 1 } }]);
acc('servicestar', 'Service Star', 'u', 1, ['#'], [{ hatch: { salvage: .05 } }, { aura: 'all', of: 'weapon', save: .05 }, { award: true }], { shop: false });
// patches: whose gear the hatch sells. The only salvage in the first three rounds
const patch = (id, name, whose, fx, extra) => acc(id, name, 'u', 5, ['#'], [{ stock: whose }, ...fx], { patch: whose, ...extra });
patch('patchtoast', 'Bulwark Patch', 'toast', [{ on: 'every', do: [['armor', 4]] }], { cd: 3 });
patch('patchberry', 'Nightwing Patch', 'berry', [{ on: 'every', do: [['gain', 'lock', 1]] }], { cd: 3 });
patch('patchsushi', 'Tidewalker Patch', 'sushi', [{ on: 'every', do: [['gain', 'broth', 1]] }], { cd: 3 });
patch('patchgecko', 'Emberline Patch', 'gecko', [{ shop: { make: 'spark', price: 1, chance: .65 } }]);
patch('patchhare', 'Longhaul Patch', 'hare', [{ hatch: { cord: .4 } }]);
patch('patchboar', 'Rootbreaker Patch', 'boar', [{ on: 'every', do: [['hex', 1]] }], { cd: 3 });
patch('patcheel', 'Livewire Patch', 'eel', [{ shop: { gift: ['clockgear', 'lemoncell'] } }]);
patch('fleetpass', 'Fleet Pass', 'all', [{ on: 'at', t: 7, do: [['random', 6]] }]);
patch('straytag', 'Stray Tag', 'none', [{ shop: { find: 2 } }, { on: 'every', do: [['armor', 4]] }], { cd: 3 });

// ---------------------------------------------------------------- critters
acc('leechpod', 'Leech Pod', 'e', 5, ['#', '#'], [{ on: 'every', do: [['steal', 2]] }], { type: 'critter', cd: 3.2, tags: ['bio'] });
acc('messrat', 'Mess Rat', 'r', 5, ['##'], [{ on: 'every', chance: .7, do: [['hex', 1]] }], { type: 'critter', cd: 3.6, tags: ['bio'] });
acc('scrambler', 'Scrambler Parasite', 'l', 7, ['##'], [{ on: 'every', do: [['purge', 1], ['inflict', 'ash', 1]] }], { type: 'critter', cd: 3.8, tags: ['bio', 'tech'] });
acc('dumplet', 'Dumplet', 'c', 2, ['*#*'], [{ on: 'star', of: 'any', nth: 3, do: [['heal', 4]] }], { type: 'critter', tags: ['bio'] });
acc('dumpling', 'Slime Dumpling', 'r', 5, BIG, [{ on: 'star', of: 'any', nth: 5, do: [['heal', 8]] }], { type: 'critter', tags: ['bio'], ...fused(['dumplet', 'dumplet']) });
acc('popimp', 'Popcorn Imp', 'u', 6, ['##', '##'], [{ on: 'every', do: [['dmg', [3, 5]]] }, { boost: { speedPer: { broth: .03 }, cap: .6 } }], { type: 'critter', cd: 1.5, tags: ['bio', 'hot'] });
acc('devilegg', 'Devil Egg', 'l', 10, ['##', '##'], [{ on: 'start', do: [['gain', 'sizzle', 4], ['reflect', 3]] }, { hatches: { into: 'cockatrice', after: 2 } }], { type: 'critter', tags: ['bio', 'hot'] });
acc('cockatrice', 'Devil Cockatrice', 'g', 10, ['##', '##'], [{ on: 'every', do: [['dmg', [6, 9]]] }, { on: 'start', do: [['gain', 'sizzle', 5], ['reflect', 3]] }], { type: 'critter', cd: 2, tags: ['bio', 'hot'], shop: false, from: 'devilegg' });
acc('larder', 'Larder Golem', 'g', 15, ['##', '##'], [{ on: 'every', do: [['dmg', [7, 10]], ['gain', 'spice', 1]] }, { on: 'every', chance: .3, do: [['stun', .5]] }], { type: 'critter', cd: 2.6, tags: ['can'], ...fused(['stockpot', 'can', 'can', 'can', 'can']) });
acc('hermit', 'Hermit Crab', 'r', 10, ['##'], [{ on: 'every', do: [['cleanse', 6], ['heal', 16]] }, { self: { cleanseMore: .25 } }], { type: 'critter', cd: 8, tags: ['bio'], ...fused(['coral', 'thermos']) });
acc('magpie', 'Kitchen Magpie', 'l', 6, ['..*.', '##**', '##**', '..*.'], [{ on: 'every', do: [['stir', 'any', { speed: .05 }, 10], ['purge', 1, 'lock', true]] }], { type: 'critter', cd: 3, tags: ['bio'] });
acc('jackalope', 'Jackalope Roast', 'g', 12, BIG, [{ self: { regenPer: .007 } }, { on: 'every', do: [['top', 3]] }, { per: '*', of: 'critter', speed: .15 }], { type: 'critter', cd: 5, tags: ['bio'] });
acc('feastbird', 'Bird of Feasts', 'g', 20, ['...*.', '##***', '##***', '...*.'], [{ on: 'every', do: [['stir', 'any', { speed: .1, healPct: .1, twin: .1 }, 10]] }], { type: 'critter', cd: 2.7, tags: ['bio'], ...fused(['magpie', 'lens']) });
acc('potato', 'Couch Potato', 'u', 5, ['.**.', '*##*', '*##*'], [{ aura: '*', of: 'any', speed: -.3 }, { self: { hull: .1 } }, { per: '*', of: 'any', self: { hull: .15 } }, { on: 'at', t: 10, do: [['stir', 'any', { speed: .6 }, 1]] }], { type: 'critter', tags: ['bio'] });
acc('jelly', 'Jelly Cube', 'u', 8, ['.++.', '*##*', '*##*', '.++.'], [{ on: 'star', of: 'any', nth: 1, chance: .45, do: [['gain', 'mend', 1]] }, { on: 'star', at: '+', of: 'any', nth: 1, chance: .3, use: { mend: 1 }, do: [['dmg', 10]] }], { type: 'critter', tags: ['bio'] });
acc('thing', 'Thing in the Fridge', 'u', 10, ['##'], [{ self: { healHurt: .2 } }, { on: 'every', use: { any: 1 }, do: [['heal', 10]] }], { type: 'critter', cd: 3, tags: ['bio', 'cold'] });

acc('ratking', 'Rat King', 'l', 11, ['##', '##'], [{ on: 'every', do: [['hex', 2], ['dmg', 4]] }], { type: 'critter', cd: 3, tags: ['bio'], ...fused(['messrat', 'messrat']) });
acc('queen', 'Hornet Queen', 'g', 10, ['.**.', '*##*', '*##*', '.**.'], [{ on: 'every', do: [['dmg', 7], ['inflict', 'rot', 1]] }, { per: '*', of: 'critter', speed: .3 }], { type: 'critter', cd: 2.4, tags: ['bio', 'toxic'] });
// what a slime dumpling grows into. They count what their neighbours do
const dumpling = (id, name, r, cost, nth, act, parts, extra = {}) =>
  acc(id, name, r, cost, ['.**.', '*##*', '*##*', '.**.'], [...(extra.also || []), { on: 'star', of: 'any', nth, do: act }], { type: 'critter', tags: ['bio'], ...fused(['dumpling', ...parts]), ...extra });
dumpling('bloodling', 'Blood Dumpling', 'l', 15, 6, [['steal', 10]], ['pump'], { also: [{ on: 'start', do: [['gain', 'leech', 3]] }] });
dumpling('ironling', 'Cast-Iron Dumpling', 'l', 14, 8, [['armor', 12], ['hone', 2]], ['saber'], { tags: ['bio', 'tech'] });
dumpling('mochi', 'Mochi Dumpling', 'l', 15, 6, [['heal', 35], ['top', 2]], ['truffle']);
dumpling('steamling', 'Steam Dumpling', 'g', 16, 6, [['heal', 25], ['inflict', 'ash', 7, 3]], ['arccutter'], { tags: ['bio', 'hot'] });
dumpling('kingling', 'King Dumpling', 'g', 22, 6, [['heal', 35], ['protect', 3]], ['crownroast'], { map: ['.***.', '*###*', '*###*', '.***.'], sockets: 2, also: [{ on: 'star', of: 'any', nth: 6, use: { broth: 4 }, do: [['invuln', 1]] }] });

// ---------------------------------------------------------------- food
const eat = (id, name, r, cost, map, cd, fx, extra = {}) => add(id, name, r, cost, 'food', map, { cd, fx: [...fx.map(f => f.self ? f : { on: 'every', ...f }), food], ...extra });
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

eat('pricklypear', 'Prickly Pear', 'l', 6, F2, 2.9, [{ do: [['gain', 'barbs', 1], ['heal', 2]] }], { tags: ['bio'] });
eat('alaska', 'Baked Alaska', 'u', 6, BIG, 3, [{ do: [['inflict', 'frost', 1]] }, { self: { chill: .25 } }], { tags: ['cold'] });
eat('biscuit', 'Spiced Biscuit Man', 'u', 8, F2, 3, [{ self: { plusHull: 40 } }, { use: { lock: 1, sizzle: 1, broth: 1 }, do: [['gain', 'spice', 1], ['armor', 5], ['gain', 'mend', 1]] }], { tags: ['hot'] });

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

const refill = { do: [['gain', 'broth', 4], ['bulk', 18]] };
flask('brothflask', 'Broth Flask', 'e', 6, ['#', '#'], [{ on: 'spent', of: 'broth', nth: 1, ...refill }, { on: 'below', pct: .5, ...refill }], fused(['thermos', 'paste']));
flask('consomme', 'Clear Consommé', 'g', 7, ['#', '#'], [{ on: 'reach', of: 'debuffs', min: 10, do: [['cleanse', 10]] }]);
flask('storm', 'Bottled Storm', 'u', 7, ['.**.', '*##*', '.**.'], [{ on: 'at', t: [2, 7], do: [['dmg', 13], ['inflict', 'ash', 10, 5], ['hurryStars', 1]] }], { tags: ['tech'] });

// ---------------------------------------------------------------- glands (sockets)
const TIER = ['Budding', 'Swollen', 'Ripe', 'Grotesque', 'Monstrous'];
const gland = (key, name, fxAt) => TIER.forEach((t, i) => {
  const fx = fxAt(i);
  add(`${key}${i + 1}`, `${t} ${name} Gland`, 'crelg'[i], [2, 4, 7, 12, 20][i], 'gland', ['#'],
    { tier: i + 1, gland: key, slot: fx, fx: fx.loose, tags: ['bio'], recipe: i ? [`${key}${i}`, `${key}${i}`] : null });
});
gland('blood', 'Blood', i => ({
  weapon: [{ on: 'hit', do: [['steal', [1, 2, 3, 4, 7][i]]] }],
  armor: [{ on: 'start', do: [['gain', 'mend', [1, 2, 3, 4, 7][i]]] }],
  loose: [{ on: 'at', t: 4, do: [['steal', [4, 9, 14, 20, 35][i]]] }],
}));
gland('rime', 'Rime', i => ({
  weapon: [{ on: 'hit', chance: [.2, .35, .5, .65, 1][i], do: [['inflict', 'frost', 1]] }],
  armor: [{ on: 'start', do: [['resist', [1, 3, 5, 7, 12][i]]] }],
  loose: [{ on: 'start', do: [['inflict', 'frost', [1, 3, 5, 7, 12][i]]] }],
}));
gland('adrenal', 'Adrenal', i => ({
  weapon: [{ boost: { speed: [.08, .16, .24, .34, .55][i] } }],
  armor: [{ self: { maxCharge: [.3, .6, .9, 1.3, 2][i] } }],
  loose: [{ self: { regen: [.05, .1, .16, .22, .35][i] } }],
}));
gland('venom', 'Venom', i => ({
  weapon: [{ on: 'hit', chance: [.2, .35, .5, .65, 1][i], do: [['inflict', 'rot', 1]] }],
  armor: [{ on: 'struck', chance: [.1, .2, .3, .4, .6][i], do: [['inflict', 'rot', 1]] }],
  loose: [{ on: 'start', do: [['inflict', 'rot', [1, 2, 3, 5, 8][i]]] }],
}));
gland('nerve', 'Nerve', i => ({
  weapon: [{ on: 'hit', chance: [.2, .3, .4, .55, .85][i], do: [['hex', 1]] }],
  armor: [{ self: { shrug: [.1, .17, .25, .33, .5][i] } }],
  loose: [{ on: 'start', do: [['hex', [1, 2, 3, 5, 8][i]]] }],
}));
// one of a kind. The hatch sells these without a cooler
const stone = (id, name, r, cost, slot, extra) => add(id, name, r, cost, 'gland', ['#'], { gland: id, slot, fx: slot.loose, plain: true, ...extra });
stone('briquette', 'Charcoal Briquette', 'c', 2, { weapon: [{ on: 'start', do: [['next', 4]] }], armor: [{ on: 'start', do: [['armor', 6]] }], loose: [] });
stone('livecoal', 'Live Coal', 'r', 2, { weapon: [{ on: 'hit', chance: .15, do: [['gain', 'sizzle', 1]] }], armor: [{ on: 'start', do: [['resist', 2, 'frost']] }], loose: [{ on: 'start', do: [['gain', 'sizzle', 1]] }] },
  { ...fused(['briquette'], ['kiln']), tags: ['hot'] });
stone('rancid', 'Rancid Crystal', 'e', 7, { weapon: [{ on: 'hit', do: [['sour', 1]] }], armor: [{ self: { reflectChance: .1 } }], loose: [{ self: { openHex: 1 } }] });
stone('gus', 'Gallstone Gus', 'u', 10, { weapon: [{ on: 'hit', do: [['dmg', 5]] }], armor: [{ on: 'every', cd: 5, do: [['random', 1]] }], loose: [{ shop: { age: 1 } }] }, { tags: ['bio'] });

// ---------------------------------------------------------------- Toast Tortoise
const T = { cls: 'toast' }, B = { cls: 'berry' }, S = { cls: 'sushi' }, G = { cls: 'gecko' }, H = { cls: 'hare' }, O = { cls: 'boar' }, E = { cls: 'eel' };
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

// ---------------------------------------------------------------- Toast: smithing with the Bread Hammer, hounds and brands
const smithed = (...parts) => fused(parts, ['breadhammer']);
const ALONG = ['.**.', '*##*', '.**.'], WIDE = ['.***.', '*###*', '*###*', '.***.'], ALL4 = ['****', '*##*', '*##*', '****'];
wpn('breadhammer', 'Bread Hammer', 'r', 3, 'melee', ['#', '#'], [2, 4], .8, .95, 1.7, 1, [{ boost: { dmgPer: { spice: 1 } } }], T);
wpn('sausagechain', 'Sausage Chain', 'l', 8, 'melee', ['#', '#', '#', '#'], [4, 7], 1.4, .85, 1.7, 2,
  [{ on: 'hit', do: [['purge', 2]] }, { on: 'hit', rage: true, do: [['steal', 5]] }], { ...T, ...smithed('lash'), tags: ['bio'] });
wpn('halberd', 'Baguette Halberd', 'l', 18, 'melee', ['***', '*#*', '*#*', '.#.', '.#.'], [12, 16], 1.4, .85, 1.7, 3,
  [{ on: 'hit', do: [['grow', 1], ['shred', { per: 'free', x: 4 }]] }], { ...T, ...fused(['baguette', 'masteredge', 'drill']) });
wpn('spikedladle', 'Spiked Ladle', 'l', 15, 'melee', ['#', '#', '#', '#'], [10, 14], 1, .9, 1.5, 1,
  [{ on: 'attack', use: { broth: 3 }, do: [['gain', 'spice', 2], ['rage', [['gain', 'barbs', 5]]]] }], { ...T, ...fused(['ladle', 'crouton']) });
wpn('splitter', 'Loaf Splitter', 'g', 14, 'melee', ['*.*', '###', '###', '*#*'], [24, 32], 3.2, .95, 3.1, 4,
  [{ boost: { speedPer: { rage: .42 }, savePer: { rage: .5 } } }, { per: '*', of: 'made', dmg: 5 }], { ...T, ...smithed('crustmaul') });
add('scorchplate', 'Scorched Plating', 'e', 7, 'armor', ['##', '##', '##'], { ...T, sockets: 3, tags: ['hot'], ...smithed('plating'),
  fx: [{ on: 'start', do: [['armor', 45]] }, { on: 'rage', do: [['armor', 55]] }, { self: { rageTough: .08 } }] });
add('scorchmitts', 'Scorched Mitts', 'e', 4, 'gloves', ['*##*'], { ...T, tags: ['hot'], ...smithed('mitts'),
  fx: [{ aura: '*', of: 'any', speed: .22 }, { on: 'rage', do: [['rushStars', .4, 'rage']] }] });
add('scorchboots', 'Scorched Boots', 'e', 5, 'boots', ['##'], { ...T, sockets: 1, tags: ['hot', 'tech'], ...smithed('boots'),
  fx: [{ self: { regen: .12, shrug: .08 } }, { on: 'rage', do: [['cleanse', 3], ['gain', 'spice', 1], ['charge', 2], ['armor', 15]] }] });
const hound = (id, name, plated, cd, fx, speed) => acc(id, name, plated ? 'g' : 'l', 7, ALONG, [fx, ...(speed ? [{ per: '*', of: 'critter', speed }] : [])],
  { ...T, type: 'critter', cd, tags: plated ? ['bio', 'tech'] : ['bio'], ...(plated ? smithed(plated) : {}) });
const TREATS = [[['gain', 'lock', 1]], [['gain', 'mend', 1]], [['gain', 'spice', 1]]];
hound('ryehound', 'Rye Hound', null, 1.9, { on: 'every', do: [['dmg', { per: 'stars', of: 'critter', base: [3, 5], x: 2 }]] });
hound('pretzelhound', 'Pretzel Hound', null, 3.2, { on: 'every', do: [['oneOf', TREATS]] }, .1);
hound('briochehound', 'Brioche Hound', null, 4, { on: 'every', do: [['armor', 10], ['cleanse', 1, 0, 'frost']] }, .15);
hound('platedrye', 'Plated Rye Hound', 'ryehound', 1.8, { on: 'every', do: [['dmg', { per: 'stars', of: 'critter', base: [5, 7], x: 2 }, .5]] });
hound('platedpretzel', 'Plated Pretzel Hound', 'pretzelhound', 3, { on: 'every', do: [['oneOf', TREATS, 2]] }, .1);
hound('platedbrioche', 'Plated Brioche Hound', 'briochehound', 4, { on: 'every', do: [['armor', { per: 'acts', base: 14, x: 1 }], ['cleanse', 1, 0, 'frost']] }, .15);
const dimsum = (id, name, cost, act, last, extra) => acc(id, name, 'g', cost, ALL4, [{ on: 'star', of: 'any', nth: 7, do: [...act, ['armor', 25], ['gain', 'leech', 2], ['inflict', 'ash', 3], ['hone', 3]] }],
  { type: 'critter', tags: ['bio'], ...fused(['bloodling', 'steamling', 'ironling', last]), ...extra });
dimsum('goldencrust', 'Golden Crust Dim Sum', 54, [['bulk', 75], ['random', 5]], 'fondue', T);
const cockatrice = (id, name, cost, cd, fx, parts, extra) => acc(id, name, 'g', cost, WIDE, fx, { type: 'critter', cd, sockets: 1, tags: ['bio', 'hot'], ...fused(['cockatrice', ...parts]), ...extra });
cockatrice('armoredcock', 'Armored Cockatrice', 14, 2, [{ on: 'every', do: [['dmg', [7, 10]]] }, { on: 'start', do: [['reflect', 8]] }, { aura: '*', of: 'weapon', dmg: 2 }, { aura: '*', of: 'any', armorPct: .4 }], ['masteredge'], { ...T, tags: ['bio', 'hot', 'tech'] });
acc('honedstone', 'Honed Whetstone', 'r', 4, CROSS, [{ aura: '*', of: 'weapon', dmg: 1 }], { ...T, ...smithed('whetstone') });
acc('masteredge', 'Master Edge', 'e', 4, RING, [{ aura: '*', of: 'weapon', dmg: 2 }, { aura: '*', of: 'any', armorPct: .1 }], { ...T, ...smithed('honedstone') });
const brand = (id, name, slot) => stone(id, name, 'l', 4, slot, T);
brand('oxbrand', 'Ox Brand', { weapon: [{ boost: { dmgPct: .15, speed: -.05 } }], armor: [{ self: { plusHull: 25 } }], loose: [{ self: { plusHull: 12 } }, { on: 'rage', do: [['gain', 'spice', 2]] }] });
brand('rambrand', 'Ram Brand', { weapon: [{ on: 'hit', chance: .15, do: [['stun', .3]] }], armor: [{ on: 'rage', do: [['armor', 25]] }], loose: [{ on: 'start', do: [['gain', 'barbs', 2]] }] });
brand('kestrelbrand', 'Kestrel Brand', { weapon: [{ boost: { acc: .15, crit: .1 } }], armor: [{ on: 'struck', chance: .08, prevent: 999, do: [] }], loose: [{ on: 'start', do: [['gain', 'lock', 2]] }] });
brand('sharkbrand', 'Shark Brand', { weapon: [{ boost: { speedPer: { rage: .35 } } }, { on: 'hit', nth: 5, do: [['gain', 'leech', 1]] }], armor: [{ on: 'struck', by: 'melee', wait: 3, do: [['gain', 'leech', 1]] }], loose: [{ on: 'start', do: [['gain', 'leech', 1]] }] });

// ---------------------------------------------------------------- Berry: longbows, small woodland critters
wpn('brambleladle', 'Bramble Ladle', 'l', 14, 'melee', ['#', '#', '#', '#'], [8, 11], 1, .9, 1.5, 1,
  [{ on: 'attack', use: { broth: 3 }, do: [['now', 7], ['keen', 1, 1.6]] }], { ...B, ...fused(['ladle', 'goggles']), tags: ['bio'] });
const bow = (id, name, r, cost, dmg, fx, extra = {}) => wpn(id, name, r, cost, 'ranged', ['##.', '#**', '##.'], dmg, 1.2, .85, 1.9, 1, fx, { ...B, tags: ['bio'], ...extra });
bow('longbow', 'Thornwood Longbow', 'e', 6, [5, 8], [{ on: 'starHit', of: 'weapon', do: [['grow', 1, 7]] }]);
bow('urchinbow', 'Urchin Longbow', 'l', 9, [6, 9], [{ on: 'start', do: [['gain', 'barbs', 4]] }, { on: 'starHit', of: 'weapon', use: { barbs: 1 }, do: [['next', 9]] }], fused(['longbow', 'urchin']));
bow('fourleafbow', 'Fourleaf Longbow', 'l', 14, [10, 13], [{ on: 'start', do: [['gain', 'lock', 5]] }, { on: 'starCrit', of: 'weapon', do: [['double']] }], fused(['longbow', 'wishbone', 'wishbone']));
bow('nightshadebow', 'Nightshade Longbow', 'l', 11, [9, 12], [{ on: 'starDealt', of: 'weapon', nth: 5, do: [['load', 'rot', 1]] }], { ...fused(['longbow', 'marinade']), tags: ['bio', 'toxic'] });
acc('hedgehog', 'Chestnut Hedgehog', 'e', 6, ALONG, [{ on: 'every', do: [['dmg', { per: { barbs: .5 }, base: 4 }]] }, { on: 'below', pct: .7, do: [['gain', 'barbs', 3]] }, { per: '*', of: 'critter', speed: .15 }, { per: '*', of: 'food', speed: .15 }], { ...B, type: 'critter', cd: 5.4, tags: ['bio'] });
acc('roasthog', 'Roasted Hedgehog', 'g', 9, ALONG, [{ on: 'every', do: [['dmg', { per: { barbs: .5, spice: 1 }, base: 5 }]] }, { on: 'below', pct: .7, do: [['gain', 'barbs', 4], ['gain', 'spice', 2]] }, { per: '*', of: 'critter', speed: .15 }, { per: '*', of: 'food', speed: .15 }], { ...B, type: 'critter', cd: 5.4, tags: ['bio', 'hot'], ...fused(['hedgehog', 'hotsauce']) });
eat('beet', 'Candied Beet', 'r', 3, F2, 2.7, [{ do: [['cleanse', 1]] }, { with: ['lock', 4], chance: .55, do: [['gain', 'spice', 1]] }], B);
acc('moth', 'Frostberry Moth', 'l', 8, ['.**.', '*##*'], [{ on: 'every', with: ['foe:frost', 10], do: [['gain', 'spice', 1]] }, { on: 'every', lack: ['foe:frost', 10], do: [['inflict', 'frost', 1]] }, { per: '*', of: 'cold', speed: .1 }], { ...B, type: 'critter', cd: 1.7, tags: ['bio', 'cold'], ...fused(['beet', 'coolant', 'briquette']) });
dumpling('beetling', 'Beet Dumpling', 'e', 13, 6, [['cleanse', 4], ['gain', 'spice', 2, 8]], ['beet', 'beet'], B);
dimsum('wildberry', 'Wild Berry Dim Sum', 58, [['heal', 50], ['gain', 'spice', 3], ['cleanse', 4]], 'beetling', B);
stone('firefly', 'Firefly Gland', 'g', 8, { weapon: [{ on: 'hit', nth: 4, do: [['gain', 'lock', 1], ['gain', 'mend', 1]] }], armor: [{ aura: 'all', of: 'weapon', critPer: { lock: .03 } }], loose: [{ on: 'start', do: [['gain', 'lock', 3]] }, { on: 'at', t: 10, do: [['gain', 'mend', 6]] }] }, { ...B, tags: ['bio'] });
cockatrice('orchardcock', 'Orchard Cockatrice', 18, 2.1, [{ on: 'every', do: [['dmg', { per: { mend: .4 }, base: [3, 5] }], ['gain', 'mend', 1], ['gain', 'lock', 1]] }], ['firefly'], { ...B, tags: ['bio'] });
acc('luckyjar', 'Lucky Tip Jar', 'e', 11, ['*#*', '*#*'], [{ shop: { scrap: 1 } }, { on: 'start', do: [['gain', 'lock', 4]] }, { aura: '*', of: 'any', luck: .12 }], { ...B, ...fused(['tipjar', 'wishbone', 'wishbone']) });
acc('blueberrysight', 'Blueberry Sight', 'l', 10, RING, [{ on: 'starHit', of: 'weapon', chancePer: { lock: .1 }, do: [['gain', 'broth', 3]] }], { ...B, tags: ['bio', 'tech'], ...fused(['goggles', 'brothcore']) });

// ---------------------------------------------------------------- Sushi: stacking boxes, cookbooks, sachets, spirits
const jubako = (id, name, r, map, fx) => bag(id, name, r, 5, map, { ...S, fx });
jubako('jubakocare', 'Jubako of Care', 'c', ['..#', '###'], [{ aura: 'in', of: 'any', healPct: .2 }, { self: { plusHull: 5 } }]);
jubako('jubakoplenty', 'Jubako of Plenty', 'r', ['.##', '##.'], [{ aura: 'in', of: 'any', twin: .2 }]);
jubako('jubakospoil', 'Jubako of Spoilage', 'e', ['##.', '.##'], [{ aura: 'in', of: 'any', twinHex: .25 }]);
jubako('jubakothrift', 'Jubako of Thrift', 'l', ['.#.', '###'], [{ aura: 'in', of: 'any', thrift: .25 }]);
jubako('jubakopatience', 'Jubako of Patience', 'g', ['#..', '###'], [{ aura: 'in', of: 'any', last: .3 }]);
wpn('mochiladle', 'Mochi Ladle', 'l', 18, 'melee', ['#', '#', '#', '#'], [9, 12], 1, .9, 1.5, 1,
  [{ on: 'attack', use: { broth: 3 }, do: [['top', 4]] }, { boost: { dmgPer: { buffs: .25 } } }], { ...S, ...fused(['ladle', 'truffle']) });
wpn('nullknife', 'Null Sashimi Knife', 'g', 10, 'melee', ['#', '#', '#'], [7, 10], 1, .9, 1.5, 2,
  [{ on: 'hit', use: { lock: 1 }, do: [['grow', 2]] }, { on: 'hit', use: { mend: 1 }, do: [['purge', 3]] }], { ...S, ...fused(['sachetstock', 'sachetgarlic']), tags: ['bio'] });
add('itamae', 'Itamae Hat', 'e', 5, 'helmet', BIG, { ...S, sockets: 2, fx: [{ on: 'start', do: [['armor', { per: 'stars', of: 'common', x: 13 }], ['gain', 'broth', { per: 'stars', of: 'page', x: 4 }]] }] });
const spirit = (id, name, map, cd, fx, tags = []) => acc(id, name, 'l', 5, map, fx, { ...S, type: 'critter', cd, solo: 'spirit', tags: ['bio', ...tags] });
spirit('otter', 'Otter Spirit', ALONG, 5, [{ on: 'every', use: { broth: 1 }, do: [['bulk', { per: 'stars', of: 'fresh', base: 14, x: 2 }]] }], ['fresh']);
spirit('koi', 'Koi Spirit', BIG, 2.1, [{ aura: '*', of: 'weapon', crit: .25 }, { on: 'every', use: { broth: 1 }, do: [['gain', 'lock', 1]] }]);
spirit('heron', 'Heron Spirit', ALONG, 3.2, [{ aura: '*', of: 'any', twin: .17 }, { on: 'every', use: { broth: 1 }, do: [['random', 1]] }], ['brew']);
dimsum('deepsea', 'Deep Sea Dim Sum', 60, [['heal', 50], ['top', 4]], 'mochi', S);
cockatrice('mochicock', 'Mochi Cockatrice', 18, 2, [{ on: 'every', do: [['dmg', [7, 10]], ['envy', 2]] }, { per: '*', of: 'food', speed: .1 }], ['truffle'], { ...S, tags: ['bio'] });
const page = (id, name, r, cost, map, cd, fx, extra = {}) => acc(id, name, r, cost, map, fx, { ...S, cd, page: true, ...extra });
const BOOK = ['.*.', '*#*', '*#*', '.*.'], study = { per: '*', of: 'page', speed: .1 };
page('booksoup', 'Cookbook: First Soups', 'c', 4, BOOK, 5, [{ on: 'every', use: { broth: 1 }, do: [['bulk', { per: 'stars', of: 'page', base: 8, x: 3 }]] }, { hatch: { saleOf: { page: .1 } } }]);
page('bookseaweed', 'Cookbook: Seaweed', 'e', 6, BOOK, 2.5, [{ on: 'every', use: { mend: 1 }, do: [['gain', 'lock', 1], ['gain', 'barbs', 2]] }, study], { tags: ['bio'] });
page('bookink', 'Cookbook: Squid Ink', 'l', 6, BOOK, 2.6, [{ on: 'every', do: [['hurt', 8], ['gain', 'broth', 3], ['inflict', 'ash', 1]] }, study], { tags: ['toxic'] });
acc('chopsticks', 'Tasting Chopsticks', 'c', 4, ['#', '#'], [{ on: 'every', do: [['least', ['broth', 'lock', 'mend'], { broth: 2, lock: 1, mend: 1 }]] }], { ...S, cd: 3.3 });
acc('crossedsticks', 'Crossed Chopsticks', 'g', 10, ['#', '#'], [{ on: 'every', do: [['hurt', 5], ['dmg', 8], ['least', ['broth', 'lock', 'mend'], { broth: 3, lock: 2, mend: 2 }]] }], { ...S, cd: 2.9, tags: ['toxic'], ...fused(['chopsticks', 'bookink']) });
acc('mastersticks', "Master's Chopsticks", 'g', 18, ['#', '#'], [...['broth', 'lock', 'mend'].map(b => ({ on: 'every', with: [b, 20], use: { [b]: 5 }, do: [['gain', 'spice', 5]] })), { on: 'every', do: [['each', 1]] }], { ...S, cd: 4.5, ...fused(['chopsticks', 'lens']) });
page('sachetstock', 'Sachet: Clear Stock', 'e', 5, ['#', '#'], 2.4, [{ on: 'every', lack: ['debuffs', 1], do: [['heal', 8]] }, { on: 'every', with: ['debuffs', 1], do: [['cleanse', 1]] }], { uses: 5 });
page('sachetgarlic', 'Sachet: Black Garlic', 'g', 5, BOOK, 2.6, [{ on: 'every', do: [['stir', 'any', { speed: .12 }, 10], ['suffer', 'ash', 1]] }], { uses: 10, tags: ['toxic'] });
page('sachetice', 'Sachet: Shaved Ice', 'l', 5, ['#', '#'], 0, [{ on: 'fall', do: [['armor', { per: 'foe:frost', x: 3, max: 60 }], ['clear', 'frost']] }, { on: 'start', do: [['inflict', 'frost', 2]] }], { tags: ['cold'] });
acc('mirrorice', 'Mirror Ice', 'g', 10, ['#', '#'], [{ self: { reflectChance: .2 } }, { on: 'at', t: 6, do: [['armor', { per: 'missing', x: .5 }]] }, { on: 'start', do: [['inflict', 'frost', 3]] }], { ...S, tags: ['cold'], ...fused(['sachetice', 'sachetstock']) });
acc('pearl', 'Abyssal Pearl', 'g', 10, ['#'], [{ on: 'every', do: [['gain', 'leech', 1], ['steal', 5], ['haste', -.1]] }], { ...S, cd: 1.6, tags: ['cold', 'toxic'], ...fused(['sachetgarlic', 'sachetice']) });
acc('lotus', 'Frost Lotus', 'g', 13, ALONG, [{ on: 'star', of: 'weapon', nth: 1, chance: .3, use: { broth: 1 }, do: [['inflict', 'frost', 3]] }, { on: 'starBlock', of: 'any', do: [['gain', 'mend', 1], ['armor', 5]] }, { on: 'start', do: [['gain', 'broth', 4]] }], { ...S, tags: ['cold', 'bio'], ...fused(['phase', 'sachetice']) });
eat('lanternfish', 'Lantern Fish', 'l', 13, ALONG, 4, [{ do: [['gain', 'broth', 2], ['heal', 11]] }, { self: { keepChance: .2 } }], { ...S, tags: ['bio'], ...fused(['phase', 'sachetstock']) });
ITEMS.lanternfish.fx.push({ per: '*', of: 'fresh', self: { keepChance: .05 } });

// the Kaiten Belt and its plates: fight.js, serve()
acc('kaiten', 'Kaiten Belt', 'r', 4, ['*****', '*###*', '*****'], [{ on: 'every', do: [['serve']] }, { stock: 'plate' }, { buy: { get: ['tamago', 'kappa'] } }], { ...S, cd: 1.7, belt: true, tags: ['tech'] });
const plate = (id, name, r, cost, dish, served, cleared, host) => add(id, name, r, cost, 'plate', ['#'], { ...S, dish, served, cleared, ...(host && { host: { dish, do: host } }) });
plate('tamago', 'Tamago Plate', 'c', 1, 'gold', [['gain', 'mend', 2]], [['gain', 'lock', 1]]);
plate('ebi', 'Ebi Plate', 'r', 3, 'gold', [['rushBelt', .5, 3]], [['maxCharge', 1], ['charge', 1]]);
plate('hotate', 'Hotate Plate', 'r', 3, 'gold', [['cleanse', 10]], [['tonic', .25]]);
plate('ikura', 'Ikura Plate', 'e', 5, 'gold', [['armor', 25]], [['guard', .35, 3]]);
plate('uni', 'Uni Plate', 'l', 9, 'gold', [['gain', 'sizzle', { per: 'first', base: 2, x: 4 }]], [['hurryAll', 1]]);
plate('otoro', 'Otoro Plate', 'g', 5, 'gold', [['gain', 'spice', 1]], [], [['random', 1]]);
plate('kappa', 'Kappa Plate', 'c', 1, 'red', [['gain', 'broth', 3]], [['inflict', 'rot', 2]]);
plate('saba', 'Saba Plate', 'r', 3, 'red', [['gain', 'leech', 2]], [['drain', 2.5]]);
plate('tako', 'Tako Plate', 'r', 3, 'red', [['hex', 4]], [['cloy', .2]]);
plate('unagi', 'Unagi Plate', 'e', 5, 'red', [['gain', 'barbs', 3]], [['keen', .35, 3]]);
plate('fugu', 'Fugu Plate', 'l', 9, 'red', [['pilfer', { per: 'first', base: 1, x: 2 }]], [['stun', 1]]);
plate('maguro', 'Maguro Plate', 'g', 5, 'red', [['stirAll', 'weapon', { speed: .05 }]], [], [['purge', 1]]);

// ---------------------------------------------------------------- Chili Gecko: sparks, molten arms, eggs
const SPARKS = n => Array(n).fill('spark');
acc('spark', 'Pilot Spark', 'c', 1, ['#'], [{ on: 'start', do: [['gain', 'sizzle', 1]] }], { ...G, tags: ['hot'] });
wpn('moltenshiv', 'Molten Shiv', 'e', 6, 'melee', ['*#*', '*#*'], [3, 6], 0, .95, 3, 1,
  [{ on: 'hit', use: { sizzle: 1 }, do: [['grow', 2]] }, { on: 'star', of: 'weapon', nth: 4, do: [['again']] }], { ...G, ...fused(['knife', ...SPARKS(2)]), tags: ['hot'] });
const DRILL = ['*', '*', '*', '*', '#', '#', '#', '#'];
wpn('moltendrill', 'Molten Drill', 'e', 11, 'melee', DRILL, [7, 11], 1, .9, 1.5, 2,
  [{ on: 'slip', use: { sizzle: 1 }, do: [['sure'], ['now', 5]] }, { on: 'hit', do: [['shred', { per: 'free', x: 5 }]] }], { ...G, ...fused(['drill', ...SPARKS(2)]), pierce: .5, tags: ['hot', 'tech'] });
wpn('blazingdrill', 'Blazing Drill', 'l', 15, 'melee', DRILL, [8, 12], 1, .9, 1.4, 2,
  [{ on: 'slip', use: { sizzle: 2 }, do: [['sure'], ['grow', 3]] }, { on: 'hit', do: [['inflict', 'ash', 1], ['shred', 8]] }], { ...G, ...fused(['moltendrill', ...SPARKS(4)]), pierce: .5, tags: ['hot', 'tech'] });
wpn('flamesaber', 'Flame Saber', 'e', 9, 'melee', ['*#*', '*#*', '*#*'], [4, 7], .7, .9, 1.4, 1,
  [{ on: 'hit', chance: .6, do: [['gain', 'sizzle', 1]] }, { on: 'gained', of: 'sizzle', nth: 7, do: [['grow', 1], ['hone', 1]] }], { ...G, ...fused(['saber', ...SPARKS(2)]), tags: ['hot'] });
wpn('infernosaber', 'Inferno Saber', 'l', 17, 'melee', ['*#*', '*#*', '*#*'], [6, 10], .7, .9, 1.3, 2,
  [{ on: 'hit', do: [['gain', 'sizzle', 1]] }, { on: 'gained', of: 'sizzle', nth: 6, do: [['grow', 1], ['hone', 1]] }], { ...G, ...fused(['flamesaber', 'whetstone', 'whetstone']), tags: ['hot'] });
wpn('firelash', 'Fire Lash', 'l', 10, 'melee', ['#', '#', '#', '#'], [4, 8], 1.4, .85, 1.7, 2,
  [{ on: 'start', do: [['gain', 'barbs', 2]] }, { on: 'hit', use: { barbs: 1 }, do: [['gain', 'sizzle', 4], ['next', 8]] }], { ...G, ...fused(['lash', ...SPARKS(2)]), tags: ['bio', 'hot'] });
wpn('fireladle', 'Fire Ladle', 'l', 18, 'melee', ['#', '#', '#', '#'], [6, 8], 1, .9, 1.5, 1,
  [{ on: 'attack', use: { broth: 2, sizzle: 2 }, do: [['grow', 6]] }], { ...G, ...fused(['ladle', 'embereye']), tags: ['hot'] });
wpn('moltenmortar', 'Molten Mortar', 'g', 16, 'ranged', ['##', '##', '##'], [26, 35], 4.5, .85, 3.4, 3,
  [{ on: 'hit', use: { sizzle: 2 }, do: [['gain', 'spice', 4]] }, { on: 'reach', of: 'spice', min: 5, do: [['haste', .55], ['thrifty', .5]] }], { ...G, ...fused(['mortar', ...SPARKS(4)]), tags: ['hot'] });
const TALL = ['.**.', '*##*', '*##*', '*##*', '.**.'];
add('sunbulkhead', 'Sunbaked Bulkhead', 'g', 13, 'shield', TALL, { ...G, sockets: 3, tags: ['hot', 'tech'], ...fused(['bulkhead', ...SPARKS(2)]),
  fx: [{ on: 'start', do: [['armor', 60]] }, { on: 'starArmor', nth: 12, do: [['dmg', 4]] }, { on: 'struck', chance: .3, prevent: 18, do: [['gain', 'sizzle', 1]] }] });
add('suncarapace', 'Sunbaked Carapace', 'g', 14, 'armor', TALL, { ...G, sockets: 3, cd: 2.3, tags: ['hot', 'bio'], ...fused(['carapace', ...SPARKS(2)]),
  fx: [{ of: 'hot', also: 'fresh' }, { on: 'start', do: [['armor', 80], ['gain', 'sizzle', { per: 'stars', of: 'fresh', x: 1 }]] }, { on: 'every', do: [['cleanse', 1]] }] });
// the nest brings the eggs; without it only the Devil Egg is sold
const egg = (id, name, into, start) => acc(id, name, 'l', 10, ['##', '##'], [{ on: 'start', do: [start] }, { hatches: { into, after: 2 } }], { ...G, type: 'critter', egg: true, tags: ['bio'] });
const hatchling = (id, name, from, cd, start, every) => acc(id, name, 'g', 10, ['##', '##'], [...every, { on: 'start', do: [start] }], { ...G, type: 'critter', cd, tags: ['bio'], shop: false, from });
egg('centuryegg', 'Century Egg', 'centurycock', ['hex', 4]);
egg('teaegg', 'Tea Egg', 'teacock', ['gain', 'lock', 3]);
egg('brineegg', 'Brine Egg', 'brinecock', ['gain', 'broth', 6]);
hatchling('centurycock', 'Century Cockatrice', 'centuryegg', 2.2, ['hex', 4], [{ on: 'every', do: [['dmg', [6, 9]], ['purge', 1]] }]);
hatchling('teacock', 'Tea Cockatrice', 'teaegg', 1.8, ['gain', 'lock', 3], [{ on: 'every', do: [['dmg', [6, 9]], ['inflict', 'rot', 1]] }]);
hatchling('brinecock', 'Brine Cockatrice', 'brineegg', 2, ['gain', 'broth', 6], [{ on: 'every', do: [['dmg', [7, 10]]] }, { on: 'every', use: { broth: 1 }, do: [['armor', 10], ['random', 1]] }]);
cockatrice('charcoalcock', 'Charcoal Cockatrice', 18, 2, [{ on: 'every', do: [['dmg', { per: 'grown', x: 1, base: [9, 13] }]] }, { on: 'start', do: [['gain', 'sizzle', 5]] }, { on: 'gained', of: 'sizzle', nth: 8, do: [['grow', 2], ['aceStars', 1]] }], ['embereye'], G);
const phoenix = (id, name, r, cost, cd, dmg, back, extra) => acc(id, name, r, cost, ['###', '###'], [{ on: 'every', do: [['dmg', dmg], ['hurt', 5]] }, { on: 'down', with: ['sizzle', 1], once: true, do: [['revive', { per: 'sizzle', x: 6 }], ['burnAll', 'sizzle'], ...back] }], { ...G, type: 'critter', cd, tags: ['bio', 'hot'], ...extra });
phoenix('rotisserie', 'Rotisserie Phoenix', 'l', 10, 2, [9, 13], []);
phoenix('ragingrotisserie', 'Raging Rotisserie', 'g', 14, 1.8, [14, 19], [['gain', 'spice', 5]], fused(['rotisserie', ...SPARKS(4)]));
acc('rocketcrab', 'Rocket Crab', 'e', 12, ['##'], [{ on: 'every', do: [['gain', 'sizzle', 2], ['cleanse', 6], ['heal', 14], ['haste', .25]] }, { self: { cleanseMore: .25 } }], { ...G, type: 'critter', cd: 7.5, tags: ['bio', 'hot'], ...fused(['hermit', ...SPARKS(2)]) });
dumpling('chililing', 'Chili Dumpling', 'e', 10, 6, [['heal', 16], ['gain', 'sizzle', 2]], ['pepper'], { ...G, tags: ['bio', 'hot'] });
dimsum('firecracker', 'Firecracker Dim Sum', 55, [['heal', 40], ['gain', 'sizzle', 4]], 'chililing', { ...G, tags: ['bio', 'hot'] });
acc('embereye', 'Ember Eye', 'e', 8, ['#'], [{ on: 'reach', of: 'sizzle', min: 15, do: [['ace', 3]] }, { on: 'every', do: [['purge', 1, 'barbs', true], ['gain', 'sizzle', 1]] }], { ...G, cd: 3.8, tags: ['hot'] });
page('bookcold', 'Cookbook: Cold Cuts', 'r', 6, BOOK, 3.2, [{ on: 'every', use: { broth: 2 }, do: [['inflict', 'frost', 3]] }, { on: 'every', chance: .1, do: [['poke', 'sachet']] }], { ...G, tags: ['cold'] });
page('sachetchips', 'Sachet: Ice Chips', 'r', 4, BOOK, 3, [{ on: 'every', do: [['dmg', 5], ['inflict', 'frost', 4, 3]] }, { per: '*', of: 'cold', extra: 1 }], { ...G, uses: 3, tags: ['cold'] });

// ---------------------------------------------------------------- Hare: cords that tie two into one, swaps, onion rings
/** What an onion ring can taste of: its name and how much of that buff it gives at battle start. */
export const FLAVOURS = { lock: ['Sesame', 3], mend: ['Herb', 3], barbs: ['Peppercorn', 3], broth: ['Broth', 4], sizzle: ['Chili', 3], spice: ['Paprika', 3] };
/** The effect of a ring with these flavours. With more than one, the first counts twice. */
export const flavourFx = fl => ({ on: 'start', do: fl.map((k, i) => ['gain', k, FLAVOURS[k][1] * (i || fl.length < 2 ? 1 : 2)]) });
acc('cord', 'Trussing Cord', 'c', 2, CROSS, [{ on: 'star', of: 'any', nth: 1, chance: .2, do: [['bulk', 2]] }], H);
acc('braidcord', 'Braided Cord', 'r', 4, ['*##+'], [{ on: 'star', of: 'any', nth: 1, do: [['rushEnd', .1, 6, 5]] }], fused(['cord', 'cord']));
add('quartershield', "Quartermaster's Shield", 'r', 10, 'shield', BIG, { sockets: 2, ...fused(['cord', 'buckler', 'whetstone']),
  fx: [{ aura: '*', of: 'weapon', dmg: 2 }, { on: 'struck', chance: .3, prevent: 7, do: [['drain', .3]] }] });
wpn('longdrill', 'Very Long Drill', 'g', 20, 'melee', ['*', '*', '*', '*', '#', '#', '#', '#', '#'], [13, 19], 1.6, .9, 1.8, 3,
  [{ on: 'hit', do: [['shred', { per: 'free', x: 12 }]] }, { self: { expose: .05 } }], { ...H, ...fused(['cord', 'drill', 'drill']), pierce: .5, tags: ['tech'] });
wpn('shears', 'Kitchen Shears', 'g', 23, 'melee', ['##', '##', '##'], [14, 20], 1.4, .75, 1.5, 3,
  [{ on: 'ready', use: { mend: 3 }, wait: 5, do: [['inflict', 'ash', 10, 5], ['suffer', 'ash', 10, 5]] }, { on: 'miss', do: [['gain', 'lock', 3], ['grow', 3]] }], { ...H, ...fused(['cord', 'arccutter', 'oyster']), tags: ['tech', 'bio'] });
wpn('magpieladle', 'Magpie Ladle', 'g', 18, 'melee', ['*#*', '*#*', '.#.', '.#.'], [9, 13], 1, .9, 1.5, 2,
  [{ on: 'attack', use: { broth: 3 }, do: [['grow', 2], ['stir', 'any', { speed: .06 }, 10]] }], { ...H, ...fused(['cord', 'ladle', 'magpie']), tags: ['bio'] });
wpn('returnrib', 'Returning Rib', 'r', 8, 'ranged', ['##', '#.'], [4, 7], 1, .9, 1.6, 1,
  [{ on: 'hit', do: [['thrifty', .2]] }, { on: 'hit', chance: .5, do: [['pilfer', 1]] }], { ...H, ...fused(['cord', 'fork', 'peaches']), tags: ['bio'] });
wpn('returnshiv', 'Returning Shiv', 'e', 12, 'ranged', ['.**.', '*##*', '*#..', '.*..'], [5, 8], 1, .9, 1.4, 1,
  [{ on: 'hit', do: [['thrifty', .2]] }, { on: 'hit', chance: .7, do: [['pilfer', 1]] }, { on: 'star', of: 'weapon', nth: 4, do: [['again']] }], { ...H, ...fused(['returnrib', 'knife']), tags: ['bio'] });
wpn('thorncannon', 'Blackthorn Cannon', 'g', 29, 'ranged', ['####', '####'], [26, 36], 4, .85, 3.4, 4,
  [{ on: 'hit', do: [['gain', 'leech', 3], ['gain', 'barbs', 3]] }, { on: 'reach', of: 'spice', min: 5, do: [['haste', .7], ['thrifty', .5]] }], { ...H, ...fused(['cord', 'mortar', 'blackthorn']), tags: ['bio'] });
add('heartwall', 'Heartwood Bulkhead', 'g', 24, 'shield', TALL, { ...H, sockets: 3, tags: ['bio'], ...fused(['cord', 'bulkhead', 'stockpot']),
  fx: [{ on: 'start', do: [['armor', 60]] }, { aura: '*', of: 'any', armorPct: .3, healPct: .3, twin: .2 }, { on: 'struck', chance: .3, prevent: 18, do: [] }] });
add('quartercoat', "Quartermaster's Coat", 'e', 13, 'armor', ['##', '##', '##'], { ...H, sockets: 3, fx: [{ on: 'start', do: [['armor', 70], ['resist', 6]] }, { hatch: { swap: .35 } }] });
acc('greensling', 'Greens Dumpling', 'e', 10, BIG, [{ on: 'star', of: 'any', nth: 6, with: ['lock', 5], do: [['gain', 'mend', 3]] }, { on: 'star', of: 'any', nth: 6, lack: ['lock', 5], do: [['gain', 'lock', 3]] }], { ...H, type: 'critter', tags: ['bio'], ...fused(['dumpling', 'greens']) });
dimsum('travellersum', "Traveller's Dim Sum", 55, [['heal', 40], ['gain', 'mend', 2], ['gain', 'lock', 2]], 'greensling', H);
acc('ridercock', 'Cockatrice Rider', 'g', 19, WIDE, [{ on: 'every', do: [['dmg', [9, 13]], ['heal', 7]] }, { on: 'start', do: [['gain', 'sizzle', 5], ['reflect', 4]] }, { on: 'star', of: 'any', nth: 5, do: [['redo']] }],
  { ...H, type: 'critter', cd: 1.9, sockets: 1, tags: ['bio', 'hot'], ...fused(['cord', 'dumpling', 'cockatrice']) });
acc('onionring', 'Onion Ring', 'l', 7, ['#'], [{ flavour: true }], { ...H, flavours: 1 });
acc('goldring', 'Golden Onion Ring', 'g', 14, ['#'], [{ flavour: true }], { ...H, flavours: 3, ...fused(['onionring', 'onionring']) });
acc('richesjar', 'Jar of Riches', 'e', 10, ['*#*', '*#*'], [{ stock: 'gland' }, { shop: { scrap: 1, gland: 2 } }, { per: '*', of: 'grafted', hull: 3 }], { ...H, tags: ['cold'], ...fused(['cord', 'tipjar', 'cooler']) });
acc('supplydrop', 'Supply Drop', 'e', 7, ['#'], [{ buy: { crate: 10 } }], H);
eat('greens', 'Field Greens', 'r', 3, F2, 6, [{ with: ['lock', 5], do: [['gain', 'mend', 2]] }, { lack: ['lock', 5], do: [['gain', 'lock', 2]] }], H);
eat('giantgreens', 'Giant Greens', 'g', 10, TALL, 6, [{ do: [['gain', 'lock', 3], ['gain', 'mend', 2]] }, { on: 'gained', of: 'mend', nth: 1, do: [['regen', .01]] }], { ...H, ...fused(['greens'], ['hotsauce']) });

// ---------------------------------------------------------------- Boar: rot and debuffs, stronger flasks, and a rail that serves tickets in order
wpn('sickle', 'Harvest Sickle', 'l', 12, 'melee', ['.**.', '*##*', '*#*.', '*#*.', '.*..'], [8, 12], 1.4, .9, 2, 2,
  [{ aura: '*', of: 'any', ripe: 1 }, { on: 'reach', of: 'foe:rot', min: 25, do: [['sharp', .65]] }], { ...O, tags: ['bio', 'toxic'] });
wpn('warsickle', 'War Sickle', 'g', 16, 'melee', ['.**.', '*##*', '*#*.', '*#*.', '.*..'], [10, 15], 1.4, .9, 1.9, 2,
  [{ aura: '*', of: 'any', ripe: 1 }, { on: 'hit', with: ['foe:rot', 5], do: [['wither', 'rot', 5], ['gain', 'spice', 1], ['dmg', 5]] }], { ...O, ...fused(['sickle', 'whetstone']), tags: ['bio', 'toxic'] });
wpn('illladle', 'Ladle of Ill Health', 'g', 17, 'melee', ['#', '#', '#', '#'], [7, 11], 1, .9, 1.9, 2,
  [{ on: 'attack', do: [['heal', 14]] }, { on: 'attack', use: { broth: 4 }, do: [['mirror', 2]] }], { ...O, ...fused(['ladle', 'hexflask']), tags: ['toxic'] });
acc('toad', 'Truffle Toad', 'e', 6, RING, [{ on: 'starGained', of: 'any', nth: 10, do: [['heal', 18]] }, { on: 'starSpent', of: 'any', nth: 10, do: [['gain', 'lock', 2], ['gain', 'mend', 1]] }], { ...O, type: 'critter', tags: ['bio'] });
acc('toadking', 'Toad King', 'g', 16, ALL4, [{ on: 'starGained', of: 'any', nth: 10, do: [['cleanse', 1, 0, 'ash'], ['heal', 20]] }, { on: 'starSpent', of: 'any', nth: 30, do: [['invuln', 2]] }], { ...O, type: 'critter', sockets: 2, tags: ['bio'], ...fused(['toad', 'lattice']) });
dumpling('shroomling', 'Mushroom Dumpling', 'e', 15, 5, [['heal', 10], ['inflict', 'rot', 4]], ['kimchi', 'kimchi'], { ...O, tags: ['bio', 'toxic'] });
dimsum('blacktruffle', 'Black Truffle Dim Sum', 60, [['heal', 40], ['inflict', 'rot', 5]], 'shroomling', { ...O, tags: ['bio', 'toxic'] });
acc('crow', 'Carrion Crow', 'g', 13, ['...*.', '##***', '##***', '...*.'], [{ on: 'every', do: [['stir', 'any', { speed: .06, twinHex: .06 }, 10]] }], { ...O, type: 'critter', cd: 3, tags: ['bio'], ...fused(['magpie', 'hexflask']) });
cockatrice('fatcock', 'Fat Cockatrice', 15, 2.3, [{ on: 'every', do: [['dmg', [10, 14]], ['gain', 'sizzle', 1]] }, { on: 'every', with: ['sizzle', 12], chance: .3, do: [['stun', .5]] }, { on: 'start', do: [['gain', 'sizzle', 5], ['reflect', 3]] }], ['tsambuca'], O);
cockatrice('frozencock', 'Frozen Cockatrice', 14, 2.1, [{ on: 'every', do: [['dmg', [8, 12]], ['inflict', 'frost', 1]] }, { on: 'reach', of: 'foe:frost', min: 10, do: [['armor', 90], ['thicken', .2]] }], ['twellington'], { ...O, also: 'gecko', tags: ['bio', 'cold'] });
acc('badluck', 'Bad Luck Charm', 'e', 7, ['#', '#'], [{ on: 'start', do: [['gain', 'lock', 3]] }, { on: 'every', use: { lock: 1 }, do: [['top', 3]] }], { ...O, cd: 2.1, tags: ['bio'] });
acc('weepjar', 'Weeping Jar', 'l', 7, F2, [{ on: 'every', do: [['stripEach', 1]] }, { per: '*', of: 'spoiled', speed: .1 }], { ...O, cd: 4.7, tags: ['bio'] });
acc('inklotus', 'Ink Lotus', 'g', 9, ['##', '##'], [{ on: 'every', do: [['gain', 'broth', 4], ['purge', 3]] }, { on: 'every', use: { lock: 1 }, do: [['charge', 1]] }], { ...S, also: 'boar', cd: 3, tags: ['bio'], ...fused(['trisotto', 'paste', 'paste']) });
eat('deathcap', 'Deathcap Stew', 'g', 11, BIG, 3.1, [{ do: [['inflict', 'rot', 3], ['cloy', .1]] }], { ...O, tags: ['toxic'], ...fused(['kimchi', 'hexflask']) });
// flasks. Beside the Coven Kettle each kind has a Double
const HEXED = ['.**.', '*##*', '.**.'], hexed = x => [{ on: 'foeBelow', pct: .5, do: [['dmg', { per: 'hexed', x }]] }];
flask('hexflask', 'Hex Flask', 'g', 7, HEXED, hexed(.4), { ...O, tags: ['toxic'] });
const double = (id, name, r, cost, from, map, fx, tags) => flask(id, name, r, cost, map, fx, { ...O, tags, ...fused([from], ['covenkettle']) });
double('hexflask2', 'Double Hex Flask', 'g', 14, 'hexflask', HEXED, [...hexed(.8), { on: 'below', pct: .25, do: hexed(.8)[0].do }], ['toxic']);
double('consomme2', 'Double Consommé', 'g', 14, 'consomme', ['#', '#'], [{ on: 'reach', of: 'debuffs', min: 10, do: [['cleanse', 10], ['random', 8]] }], []);
const refill2 = { do: [['gain', 'broth', 9], ['bulk', 25]] };
double('brothflask2', 'Double Broth Flask', 'l', 9, 'brothflask', ['#', '#'], [{ on: 'spent', of: 'broth', nth: 1, ...refill2 }, { on: 'below', pct: .5, ...refill2 }], []);
double('marinade2', 'Double Marinade', 'l', 10, 'marinade', ['#', '#'], [{ on: 'at', t: 5, do: [['inflict', 'rot', 8], ['dmg', 14]] }], ['toxic', 'hot']);
double('tonic2', 'Double Blood Tonic', 'g', 8, 'tonic', ['#', '#'], [{ on: 'both', pct: .8, do: [['gain', 'leech', 5], ['thirst', .35, 4]] }], ['bio']);
// the rail and its tickets. You can own only one rail; buying it puts a ticket in its place in the hatch
const T3 = ['*', '#', '#'], ticket = (id, name, r, cost, fx) => add(id, `Ticket: ${name}`, r, cost, 'ticket', T3, { ...O, link: true, fx: fx.map(f => ({ on: 'served', ...f })) });
acc('orderrail', 'Order Rail', 'r', 3, ['##*'], [{ stock: 'ticket' }, { on: 'start', do: [['gain', 'lock', 2]] }, { on: 'every', do: [['call']] }], { ...O, cd: 1.3, link: true, rail: true, solo: 'rail', tags: ['tech'] });
ticket('ttable', 'Table for Two', 'c', 3, [{ do: [['steal', 7]] }, { if: 'even', do: [['gain', 'mend', 2], ['tonic', .06]] }]);
ticket('trush', 'Rush Order', 'e', 1, [{ do: [['hasteRail', .5]] }, { if: 'first', do: [['gain', 'spice', 1]] }]);
ticket('tsteak', 'Rare Steak', 'r', 3, [{ do: [['ace', 1]] }, { if: 'odd', do: [['gain', 'lock', 2], ['gain', 'barbs', 3]] }]);
ticket('tsentback', 'Sent Back', 'r', 3, [{ do: [['reflect', 3]] }, { if: 'unique', do: [['pilfer', 3]] }]);
ticket('twellington', 'Beef Wellington', 'e', 4, [{ do: [['armor', { per: 'before', base: 12, x: 6 }]] }, { do: [['thicken', .1]] }]);
ticket('tsambuca', 'Flaming Sambuca', 'l', 5, [{ do: [['dmg', { per: 'before', base: 12, x: 4 }]] }, { do: [['sear', .08]] }]);
ticket('tsurprise', "Chef's Surprise", 'g', 4, [{ do: [['random', 7]] }, { do: [['calm', { per: 'pairs', x: 1 }]] }]);
ticket('trisotto', 'Black Risotto', 'g', 5, [{ do: [['gain', 'broth', { per: 'before', x: 4 }]] }, { do: [['purge', 3]] }]);

// ---------------------------------------------------------------- Eel: arcs that walk through the racks, and gear that is pushed closer to triggering
const ARC = ['arc', { speed: [.1, .05] }]; // what the plain ones do to the gear under them
acc('lemoncell', 'Lemon Cell', 'c', 2, ['#'], [{ on: 'start', do: [ARC] }], { ...E, arcs: ['0,0:n n n n'], tags: ['tech'] });
acc('clockgear', 'Clock Gear', 'r', 2, RING, [{ winds: true }, { on: 'start', do: [['armor', { per: 'stars', of: 'made', x: 5 }]] }], { ...E, tags: ['tech'] });
acc('fusewire', 'Fuse Wire', 'r', 2, ['#'], [{ on: 'caught', lack: ['sizzle', 20], do: [['gain', 'sizzle', 3]] }], { ...E, tags: ['hot', 'tech'] });
acc('coppercoil', 'Copper Coil', 'e', 3, ['#'], [{ on: 'caught', most: 10, do: [['pilfer', 2]] }, { buy: { shelf: 'lemoncell' } }], { ...E, tags: ['tech'] });
acc('arcsplitter', 'Arc Splitter', 'e', 4, ['#'], [{ on: 'caught', once: true, do: [['arc', { twin: [.1, .05] }]] }, { on: 'at', t: 5, use: { sizzle: 3 }, do: [['gain', 'lock', 5], ['armor', 30]] }], { ...E, arcs: ['0,0:e n n e e s', '0,0:w s s w w n'], tags: ['tech'] });
acc('pangenerator', 'Pan Generator', 'r', 6, ['#', '#'], [{ on: 'start', do: [ARC] }, { on: 'every', use: { charge: .8 }, do: [ARC] }], { ...E, cd: 4.5, arcs: ['0,0:n nw n ne e'], ...fused(['skillet', 'lemoncell']), tags: ['hot', 'tech'] });
acc('floodlight', 'Floodlight', 'e', 11, ['*****', '.***.', '..*..', '..#..', '..#..'], [{ on: 'at', t: 5, do: [['inflict', 'ash', 8, 8]] }, { aura: '*', lit: true, of: 'any', speed: .45 }], { ...E, ...fused(['brand', 'coppercoil']), tags: ['hot', 'tech'] });
acc('breakfast', 'Breakfast Machine', 'g', 8, ['###*'], [{ aura: '*', of: 'any', speed: -.1 }, { on: 'below', pct: .7, do: [['push', 2, 3], ['heal', 12], ['arc', { twin: [.5, .1] }]] }], { ...E, arcs: ['1,0:n n ne e e', '1,0:s s se e e'], ...fused(['thermos', 'arcsplitter']), tags: ['hot', 'tech'] });
acc('feedingmachine', 'Feeding Machine', 'g', 6, ['##', '#*'], [{ aura: '*', of: 'food', speed: 1 }, { aura: '*', lit: true, of: 'food', speed: .5 }, { aura: 'all', lit: true, of: 'food', speed: .3 }], { ...E, ...fused(['mitts', 'fusewire']), tags: ['tech'] });
acc('stinkbomb', 'Stink Bomb', 'l', 8, ['#'], [{ on: 'at', t: 10, do: [['inflict', 'rot', 20], ['suffer', 'rot', 12]] }, { on: 'caught', do: [['sooner', 1.5]] }], { ...E, ...fused(['fusewire', 'can', 'marinade']), tags: ['toxic', 'tech'] });
acc('springrack', 'Spring Rack', 'l', 7, ['**', '**', '##', '##'], [{ aura: '*', of: 'any', speed: -.1 }, { on: 'at', t: 7.2, do: [['hurryStars', 2.5], ['stir', 'any', { speed: .45 }, 1]] }, { on: 'caught', do: [['sooner', 1]] }], { ...E, ...fused(['buckler', 'coppercoil']), tags: ['tech'] });
eat('potatoslice', 'Potato Slice', 'r', 2, F1, 5, [{ lack: ['charge', 2.5], do: [['charge', .5]] }], E);
eat('potatocrisp', 'Potato Crisp', 'e', 2, F1, 5, [{ with: ['charge', 2.5], do: [['gain', 'mend', 1]] }, { lack: ['charge', 2.5], do: [['charge', .5]] }], { ...E, ...fused(['potatoslice'], ['kiln']) });
eat('electricpeaches', 'Electric Peaches', 'r', 3, F2, 5, [{ use: { broth: 2 }, do: [['heal', 10], ['charge', 2]] }], { ...E, ...fused(['peaches'], ['citrine']), tags: ['tech'] });
wpn('wrench', "Plumber's Wrench", 'e', 9, 'melee', ['*', '#', '#', '+'], [4, 7], 1, .9, 1.6, 2, [{ on: 'hit', do: [['stir', 'any', { twin: .1 }, 10], ['stirEnd', 'any', { crit: .1 }, 10]] }], { ...E, ...fused(['saber', 'clockgear']), tags: ['tech'] });
wpn('chainsaw', 'Arc Chainsaw', 'l', 10, 'melee', ['##', '##'], [3, 5], .5, .95, .85, 2, [{ on: 'hit', do: [['shred', 4]] }, { on: 'hit', lit: false, do: [['gnaw', .05]] }, { on: 'hit', lit: true, do: [['gnaw', .05, true]] }], { ...E, ...fused(['saw', 'coppercoil']), tags: ['tech'] });
wpn('stormladle', 'Storm Ladle', 'l', 12, 'melee', ['#', '#', '#', '#'], [6, 9], 1, .9, 1.6, 2, [{ on: 'attack', use: { broth: 3 }, do: [['grow', 2]] }, { on: 'attack', nth: 3, do: [['arc', { dmg: [3, 1] }, { of: 'weapon', every: 1.5 }]] }], { ...E, arcs: ['0,0:e se ne se s sw'], ...fused(['ladle', 'lemoncell']), tags: ['tech'] });
wpn('leftovers', 'Leftover Launcher', 'g', 11, 'ranged', ['###', '###'], [3, 27], 1.2, .7, 2.5, 2, [{ on: 'hit', most: 5, use: { sizzle: 1 }, do: [['gain', 'lock', 2], ['armor', 25], ['stun', .6], ['daze', .3]] }], { ...E, ...fused(['brass', 'arcsplitter']), tags: ['tech'] });
const CRYSTAL = { hatch: { crystals: .12 } };
acc('poweredshell', 'Powered Carapace', 'g', 14, ['.**.', '*##*', '*##*', '*##*', '.**.'], [{ on: 'start', do: [['armor', 65]] }, { on: 'every', use: { broth: 4 }, do: [['cleanse', 2], ['armor', 25]] }, { per: '*', of: 'brew', speed: .1 }, CRYSTAL], { ...E, type: 'armor', cd: 2.2, sockets: 3, ...fused(['carapace', 'citrine']), tags: ['bio', 'tech'] });
acc('wiredcolander', 'Wired Colander', 'l', 8, ALONG, [{ on: 'start', do: [['guard', .25, 4], ['gain', 'broth', 2]] }, { on: 'caught', do: [['gain', 'broth', 1]] }, { aura: '*', of: 'brew', twin: .15 }, { self: { calmChance: .2, stunResist: .2 } }, CRYSTAL], { ...E, type: 'helmet', sockets: 1, ...fused(['colander', 'citrine']), tags: ['tech'] });
acc('arcboots', 'Arc Boots', 'l', 8, ['.**.', '****', '.##.'], [{ on: 'below', pct: .7, use: { broth: 2 }, do: [['gain', 'lock', 3], ['gain', 'spice', 2], ['armor', 30], ['rushStars', .3, 3]] }, CRYSTAL], { ...E, type: 'boots', sockets: 1, ...fused(['boots', 'citrine']), tags: ['tech'] });
dumpling('potatodumpling', 'Potato Dumpling', 'l', 9, 6, [], ['potatocrisp'], { ...E, fx: [{ on: 'star', of: 'any', nth: 6, with: ['charge', 2.5], do: [['gain', 'mend', 2]] }, { on: 'star', of: 'any', nth: 6, lack: ['charge', 2.5], do: [['charge', 1.7]] }] });
dimsum('sparkling', 'Sparkling Dim Sum', 54, [['heal', 40], ['charge', 2], ['gain', 'mend', 1]], 'potatodumpling', { ...E, tags: ['bio', 'tech'] });
acc('clockmoth', 'Clockwork Moth', 'l', 8, ['*##*', '.**.'], [{ on: 'every', use: { charge: 1.5 }, do: [['gain', 'leech', 3]] }, { on: 'every', with: ['lock', 10], use: { lock: 1 }, do: [['gain', 'leech', 3]] }, { aura: '*', lit: true, of: 'weapon', sap: .2 }], { ...E, type: 'critter', cd: 3, ...fused(['pump'], ['clockgear']), tags: ['tech'] });
acc('scrounger', 'Scrounger Bot', 'l', 6, ['##', '##'], [{ shop: { find: 7 } }, { on: 'every', do: [['gain', 'lock', 1], ['gain', 'sizzle', 1], ['tire', .5]] }, { on: 'caught', do: [['rest']] }], { ...E, type: 'critter', cd: 1.9, ...fused(['magnet'], ['fusewire']), tags: ['hot', 'tech'] });
cockatrice('thundercock', 'Thunder Cockatrice', 12, 1.9, [{ on: 'every', do: [['dmg', [8, 12]]] }, { on: 'every', nth: 3, do: [['flash', 2, .2]] }], ['lemoncell'], { ...E, map: ['....~~', '###~~~', '###~~~', '....~~'], tags: ['bio', 'hot', 'tech'] });
acc('autochef', 'Auto-Chef', 'g', 45, ['.***.', '*###*', '*###*', '*###*', '.***.'], [{ on: 'every', do: [['dmg', [16, 22]]] }, { on: 'every', use: { broth: 3 }, do: [['inflict', 'ash', 5, 2], ['cleanse', 4]] }, { on: 'every', chance: .45, use: { broth: 1 }, do: [['stun', .5]] }, { on: 'below', pct: .7, do: [['armor', 120], ['guard', .25, 6], ['rushStars', .3, 6]] }],
  { ...E, type: 'critter', cd: 2.2, sockets: 4, ...fused(['poweredshell', 'wiredcolander', 'arcboots', 'thunder']), tags: ['hot', 'tech'] });
// the four parts of the Stock Cube Block. What one of them has pushed takes far less from the others
const cube = (id, name, fx) => acc(id, name, 'u', 2, ['*', '#'], [fx], { ...E, shop: false });
cube('beefcube', 'Beef Stock Cube', { on: 'gained', of: 'buffs', nth: 7, most: 10, do: [['push', .2], ['random', 1]] });
cube('fishcube', 'Fish Stock Cube', { on: 'foeBelow', pct: .5, do: [['push', 1.5], ['cloy', .35]] });
cube('goldcube', 'Golden Stock Cube', { on: 'below', pct: .5, do: [['push', 2], ['heal', { per: { mend: 4 }, base: 30 }]] });
cube('vegcube', 'Vegetable Stock Cube', { on: 'at', t: 8, do: [['pushPart', .75], ['gain', 'barbs', 10]] });

// ---------------------------------------------------------------- neutral godly
wpn('siege', 'Siege Breaker', 'g', 15, 'ranged', ['####', '.##.'], [28, 36], 2.8, .9, 2.8, 4, [{ on: 'hit', chance: .3, do: [['stun', .6]] }], { pierce: .5, tags: ['tech'] });
add('bulkhead', 'Bulkhead Door', 'g', 11, 'shield', ['##', '##', '##'], { sockets: 3, tags: ['tech'],
  fx: [{ on: 'start', do: [['armor', 60]] }, { on: 'struck', chance: .3, prevent: 18, do: [['armor', 4]] }] });
acc('lattice', 'Lattice Crown', 'g', 10, ['##', '##'], [{ on: 'start', do: [['random', 4], ['resist', 4]] }, { on: 'every', do: [['random', 2]] }], { type: 'helmet', cd: 3.5, sockets: 2, tags: ['tech'] });
eat('kingham', 'Emperor Ham', 'g', 9, ['.**.', '*##*', '*##*', '.**.'], 4, [{ do: [['heal', 9], ['gain', 'spice', 1], ['charge', 1]] }]);

// ---------------------------------------------------------------- frame cores (sold in round 8, one to a mech)
const core = (cls, frame) => ({ cls, frame, shop: false, core: true });
acc('bastion', 'Bastion Keel', 'u', 10, ['##', '##'], [{ on: 'start', do: [['armor', 45], ['gain', 'barbs', 3]] }, { on: 'every', do: [['armor', { per: 'barbs', x: 1.5, max: 25 }]] }], { ...core('toast', 'Bastion'), cd: 2.5 });
acc('furnace', 'Furnace Core', 'u', 10, ['##', '##'], [{ on: 'every', do: [['gain', 'sizzle', 1]] }, { aura: 'all', of: 'weapon', dmgPer: { sizzle: .5 } }], { ...core('toast', 'Furnace'), cd: 1.9, tags: ['hot'] });
wpn('breacher', 'Breacher Ram', 'u', 10, 'melee', ['##', '##', '##'], [21, 28], 2, .95, 2.5, 3, [{ on: 'hit', do: [['stun', .4], ['grow', 3]] }], { ...core('toast', 'Breacher'), pierce: 1, tags: ['tech'] });
acc('razor', 'Razor Wings', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'weapon', crit: .3, critDmg: .5, speed: .25 }], core('berry', 'Razor'));
acc('signal', 'Signal Crown', 'u', 10, ['##', '##'], [{ on: 'start', do: [['gain', 'lock', 8]] }, { on: 'every', do: [['gain', 'lock', 1]] }, { self: { overAim: 1 } }], { ...core('berry', 'Signal'), cd: 2.8, tags: ['tech'] });
acc('shade', 'Shade Cloak', 'u', 10, ['##', '##'], [{ on: 'every', do: [['invuln', .9], ['gain', 'leech', 2], ['inflict', 'ash', 1]] }], { ...core('berry', 'Shade'), cd: 3.7 });
acc('mender', 'Mender Organ', 'u', 10, ['##', '##'], [{ self: { healing: .15 } }, { on: 'every', do: [['gain', 'mend', 1]] }, { on: 'healed', nth: 25, do: [['dmg', 7]] }], { ...core('sushi', 'Mender'), cd: 3, tags: ['bio'] });
acc('condenser', 'Condenser Tower', 'u', 10, ['##', '##'], [{ on: 'every', do: [['inflict', 'frost', 2], ['dmg', { per: 'foe:frost', x: .5, max: 18 }]] }], { ...core('sushi', 'Condenser'), cd: 2.5, tags: ['cold', 'tech'] });
wpn('splicer', 'Splicer Claw', 'u', 10, 'melee', ['##', '##'], [3, 5], .7, .95, 2.2, 3, [{ on: 'hit', do: [['pilfer', 1], ['steal', 2]] }], { ...core('sushi', 'Splicer'), tags: ['bio'] });

acc('proofer', 'Proofing Oven', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'food', speed: .4 }, { on: 'every', do: [['armor', 9], ['heal', 8]] }], { ...core('toast', 'Hearth'), cd: 2.5, tags: ['hot'] });
acc('anchor', 'Anchor Crust', 'u', 10, ['##', '##'], [{ self: { hull: .4, stunResist: .5 } }, { on: 'struck', chance: .35, prevent: 15, do: [] }], core('toast', 'Anchor'));
acc('brood', 'Brood Nest', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'critter', speed: .6 }, { on: 'every', do: [['steal', 9]] }], { ...core('berry', 'Brood'), cd: 2, tags: ['bio'] });
acc('spur', 'Overdrive Spur', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'weapon', speedPer: { lock: .05 }, cap: .6 }, { on: 'every', do: [['gain', 'lock', 2], ['charge', 1]] }], { ...core('berry', 'Overdrive'), cd: 2.6, tags: ['tech'] });
acc('cistern', 'Broth Cistern', 'u', 10, ['##', '##'], [{ on: 'start', do: [['gain', 'broth', 5]] }, { on: 'every', do: [['gain', 'broth', 1]] }, { on: 'every', use: { broth: 4 }, do: [['dmg', 20]] }], { ...core('sushi', 'Cistern'), cd: 1.7, tags: ['hot'] });
acc('riptide', 'Riptide Engine', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'any', speed: .15 }, { on: 'every', do: [['purge', 1], ['inflict', 'frost', 1]] }], { ...core('sushi', 'Riptide'), cd: 3, tags: ['cold', 'tech'] });

acc('smokebanner', 'Smoke Banner', 'u', 10, ['##'], [{ self: { keepChance: .3, stick: .3 } }, { on: 'every', do: [['gain', 'sizzle', 1], ['inflict', 'ash', 1]] }], { ...core('gecko', 'Smokescreen'), cd: 2.2, tags: ['hot'] });
acc('pilotlight', 'Pilot Light', 'u', 10, ['#', '#'], [{ self: { wounded: .7 } }, { on: 'down', once: true, do: [['revive', .7], ['invuln', 2], ['gain', 'sizzle', 6]] }], { ...core('gecko', 'Relight'), tags: ['hot'] });
acc('cocknest', 'Cockatrice Nest', 'u', 10, ALL4, [{ hatch: { eggs: .12, sooner: 1 } }, { stock: 'egg' }, { aura: '*', of: 'cockatrice', speed: .4 }, { on: 'start', do: [['gain', 'lock', 4], ['gain', 'mend', 5], ['gain', 'broth', 8], ['gain', 'sizzle', 5]] }], { ...core('gecko', 'Broodfire'), tags: ['bio'] });
acc('backdraft', 'Backdraft', 'u', 10, ALONG, [{ on: 'every', use: { broth: 1 }, do: [['gain', 'sizzle', 2]] }, { on: 'every', with: ['sizzle', 12], do: [['dmg', 6]] }, { per: '*', of: 'hot', speed: .1 }, { on: 'start', do: [['gain', 'broth', 6]] }], { ...core('gecko', 'Backdraft'), cd: 2.2, tags: ['hot', 'tech'] });
acc('freezerburn', 'Freezer Burn', 'u', 10, F2, [{ on: 'start', do: [['armor', { per: 'stars', of: 'cold', x: 18 }], ['gain', 'sizzle', 4]] }, { on: 'gained', of: 'sizzle', nth: 3, do: [['inflict', 'frost', 2]] }, { on: 'inflicted', of: 'frost', nth: 5, do: [['gain', 'sizzle', 1]] }], { ...core('gecko', 'Freezer Burn'), tags: ['hot', 'cold'] });

acc('marketscale', 'Market Scale', 'u', 10, ['##', '##'], [{ hatch: { swap: .4 } }, { on: 'every', do: [['tilt', ['sizzle', 3], ['mend', 4]]] }], { ...core('hare', 'Trader'), cd: 2.4, tags: ['tech'] });
acc('banjo', 'Campfire Banjo', 'u', 10, ['.***.', '*###*', '.***.'], [{ on: 'star', of: 'loud', nth: 1, do: [['hurryQuiet', .5]] }, { on: 'every', do: [['random', 3]] }], { ...core('hare', 'Troubadour'), cd: 2.2 });
acc('prospecthat', "Prospector's Hat", 'u', 10, ['##', '##'], [{ hatch: { salvage: .6, limit: 3 } }, { on: 'start', do: [['gain', 'spice', 2], ['armor', { per: 'own', of: 'salvage', x: 10 }]] }], core('hare', 'Prospector'));
acc('aspic', 'Quicksilver Aspic', 'u', 10, ['##', '##'], [{ aura: 'all', of: 'weapon', plate: .5 }, { on: 'every', do: [['dmg', { per: 'armor', x: .25, max: 40 }]] }], { ...core('hare', 'Quicksilver'), type: 'critter', cd: 3.5, tags: ['bio', 'tech'] });
acc('snapper', 'Old Snapper', 'u', 10, ALONG, [{ aura: '*', of: 'shield', stop: 1 }, { on: 'start', do: [['truce', .35, 8], ['armor', 50]] }, { on: 'every', do: [['armor', 10]] }], { ...core('hare', 'Slowpoke'), type: 'critter', cd: 2.5, tags: ['bio'] });

acc('covenkettle', 'Coven Kettle', 'u', 10, ['##', '##'], [{ doubles: true }, { on: 'every', do: [['oneOf', [[['heal', 24]], [['gain', 'broth', 7]], [['armor', 18]]]]] }], { ...core('boar', 'Coven'), cd: 2.3, tags: ['hot'] });
acc('grinjar', 'Grinning Jar', 'u', 10, ['#', '#'], [{ on: 'every', do: [['melt']] }, { self: { share: .35 } }], { ...core('boar', 'Grinner'), cd: 2.5, tags: ['bio'] });
acc('midnightsnack', 'Midnight Snack', 'u', 10, RING, [{ on: 'start', do: [['gain', 'leech', 5]] }, { aura: '*', of: 'weapon', sap: .3, plus: { of: 'blood', sap: .1 } }], { ...core('boar', 'Midnight'), tags: ['bio'] });
acc('trufflesnake', 'Truffle Snake', 'u', 10, ['##', '##'], [{ self: { stickRot: .04 } }, { on: 'start', do: [['inflict', 'rot', 4]] }, { on: 'every', do: [['inflict', 'rot', 1]] }], { ...core('boar', 'Serpent'), type: 'critter', cd: 1.7, tags: ['bio', 'toxic'] });
wpn('hexknife', 'Hexed Paring Knife', 'u', 10, 'melee', ['.*.', '*#*', '*#*', '.*.'], [5, 8], .5, .95, 1.3, 2, [{ on: 'hit', do: [['hex', 2]] }, { boost: { critPer: { 'foe:debuffs': .01 } } }, { aura: '*', of: 'weapon', critPer: { 'foe:debuffs': .01 } }], { ...core('boar', 'Hex'), tags: ['bio'] });

acc('cubeblock', 'Stock Cube Block', 'u', 10, ['##', '##'], [{ buy: { into: ['beefcube', 'fishcube', 'goldcube', 'vegcube'] } }], core('eel', 'Stockpot'));
acc('testkitchen', 'Test Kitchen', 'u', 10, ['.***.', '*###*', '.***.'], [['sizzle', 4, 'hot'], ['barbs', 7, 'bio', 'sizzle', 4], ['mend', 8, 'fresh', 'barbs', 6], ['leech', 10, 'blood', 'mend', 8], ['spice', 11, 'tech', 'leech', 10]]
  .map(([k, base, of, from, n], i) => ({ on: 'at', t: [2, 4, 6, 8, 12][i], ...(from && { use: { [from]: n } }), do: [['gain', k, { per: 'stars', of, base, x: 1 }]] })), { ...core('eel', 'Chemist'), tags: ['hot', 'tech'] });
acc('citrine', 'Citrine Crystal', 'u', 10, ['#'], [{ on: 'start', do: [['arc', {}, { reach: ['broth', 2, 'brew', 3] }]] }, { on: 'every', do: [['arc', {}, { reach: ['broth', 2, 'brew', 3] }]] }, { on: 'every', use: { broth: 4 }, do: [['dmg', [15, 20]]] }, CRYSTAL], { ...core('eel', 'Citrine'), cd: 3, arcs: ['0,0:n n', '0,0:e e e', '0,0:s s', '0,0:w w w'], tags: ['tech'] });
acc('arctower', 'Arc Tower', 'u', 10, ['.*.', '*#*', '*#*', '*#*', '.*.'], [{ on: 'every', do: [['dmg', [9, 13]], ['store', 3]] }, { on: 'caught', do: [['store', 3]] }, { on: 'at', t: 4, do: [['unleash', 3]] }, { hatch: { saleOf: { tech: .4 } } }], { ...core('eel', 'Stormcaller'), cd: 2, tags: ['tech'] });
acc('juicersuit', 'Juicer Suit', 'u', 10, ['##', '##', '##'], [{ self: { regen: -1 } }, { on: 'start', do: [['armor', 160]] }, { on: 'healed', nth: 10, do: [['charge', 1]] }, { on: 'armored', nth: 10, do: [['charge', .7]] }, { on: 'caught', do: [['armor', 5]] }, { on: 'every', with: ['charge', 4], use: { charge: 1 }, do: [['gain', 'spice', 2]] }, { on: 'every', lack: ['charge', 4], do: [['armor', 40]] }],
  { ...core('eel', 'Juicer'), type: 'armor', cd: 3, sockets: 6, tags: ['tech'] });

// ---------------------------------------------------------------- tunings (sold in rounds 3 and 10, one each time)
const tuning = (id, name, rounds, fx, extra = {}) => add(id, name, 'u', extra.cost || 5, 'tuning', ['#'], { shop: false, rounds, fx, ...extra }); // extra.map: with stars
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
tuning('fullload', 'Full Load', [3], [{ lend: 'bandolier', add: { aura: 'in', of: 'any', speed: .07 } }, { lend: 'sling', add: { self: { regen: .07 } } }, { lend: 'flaskrack', add: { on: 'inUsed', of: 'flask', do: [['random', 1]] } }]);
tuning('redkitchen', 'Red Kitchen', [3, 10], [{ self: { healHurt: .15 } }, { on: 'every', do: [['gain', 'leech', 1]] }, { per: '*', of: 'blood', speed: .3 }], { cd: 4, map: CROSS });
tuning('freshdaily', 'Fresh Daily', [3, 10], [{ hatch: { saleOf: { fresh: .15 } } }, { on: 'every', do: [['gain', 'mend', { per: 'stars', of: 'fresh', x: 1 }]] }], { cd: 6, map: RING });
tuning('deepscrounge', 'Deep Scrounge', [3], [{ hatch: { dig: 3 } }, { on: 'start', do: [['inflict', 'ash', 2]] }], { needs: 'magnet' });
tuning('seconds', 'Seconds for Everyone', [3, 10], [{ aura: '*', of: 'any', twin: .2 }, { on: 'every', do: [['random', 1]] }], { cd: 6, map: RING });
tuning('encore', 'Encore Service', [3, 10], [{ on: 'every', do: [['restart', 1]] }, { per: '*', of: 'opener', speed: .3 }], { cd: 14, map: RING });
tuning('seasoned', 'Seasoned Steel', [3, 10], [{ aura: '*', of: 'weapon', repeat: .25 }, { on: 'every', do: [['top', 1]] }], { cd: 5.2, map: CROSS });
tuning('comfort', 'Comfort Food', [3, 10], [{ self: { bulkPct: .2 } }, { self: { overheal: 1 } }, { on: 'every', do: [['heal', 7]] }], { cd: 7 });
tuning('chefskiss', "Chef's Kiss", [3, 10], [{ aura: '*', of: 'any', luck: .35 }, { on: 'every', do: [['gain', 'lock', 1]] }], { cd: 3.5, map: ['#*'] });
tuning('fullkit', 'Full Kit', [3, 10], [{ aura: '*', of: 'any', armorPct: .35 }, { kit: ['armor', 'helmet', 'boots'], self: { tough: .12 } }], { map: RING });
tuning('basicissue', 'Basic Issue', [3], [{ aura: '*', of: 'basic', dmgPct: 1 }, { on: 'start', do: [['armor', { per: 'stars', of: 'basic', x: 15 }]] }], { map: ['.*.', '***', '*#*', '.*.'] });
tuning('openbar', 'Open Bar', [3, 10], [{ on: 'every', do: [['pour']] }, { per: '*', of: 'flask', distinct: true, speed: .7 }], { cd: 12, map: ['*.*', '*#*', '*.*'] });
tuning('dumplingweek', 'Dumpling Week', [3], [{ buy: { get: 'dumplet' } }, { hatch: { dumplets: .12 } }, { on: 'every', do: [['nudge', 'dumpling']] }], { cd: 3 });
tuning('organdonor', 'Organ Donor', [3], [{ buy: { gland: 1 } }, { hatch: { donor: .75 } }]);
tuning('stockmaster', 'Stock Master', [3, 10], [{ lend: 'brothcore', add: { on: 'spent', of: 'broth', nth: 35, once: true, do: [['random', 20]] } }, { on: 'every', do: [['gain', 'broth', 3]] }, { per: '*', of: 'brew', speed: .25 }], { cd: 4.5, map: CROSS });
tuning('smashjar', 'Smash the Jar', [3], [{ shop: { smash: .3 } }]);
tuning('graveyard', 'Graveyard Shift', [3, 10], [{ self: { soon: 6 } }, { lend: 'reactive', star: true, add: { on: 'every', do: [['inflict', 'ash', 2]] } }, { lend: 'moonlit', star: true, add: { on: 'start', do: [['gain', 'broth', 2]] } }], { map: ['**.', '*#*', '.**'] });
tuning('haggler', 'Haggler', [3], [{ hatch: { swap: .3, swapUp: 1 } }, { on: 'every', use: { mend: 2 }, do: [['pilfer', 1]] }], { cd: 5.2 });
tuning('shielddrill', 'Shield Drill', [3, 10], [{ aura: '*', of: 'shield', block: .3 }, { aura: '*', of: 'armor', speed: .6 }], { map: RING });
tuning('stalebread', 'Stale Bread', [3, 10], [{ lend: 'hardtack', star: true, add: { on: 'every', do: [['armor', 5]] } }, { on: 'starArmor', nth: 13, do: [['inflict', 'rot', 1]] }], { map: RING });
tuning('sharpening', 'Sharpening Course', [3, 10], [{ buy: { get: 'whetstone' } }, { aura: '*', of: 'forged', dmg: 1, save: .4 }], { map: ['..*..', '**#**', '..*..'] });
tuning('whisperer', 'Critter Whisperer', [3], [{ stock: 'critters' }, { hatch: { saleOf: { critter: .25 } } }, { on: 'every', do: [['stir', 'critter', { speed: .05 }, 10]] }], { cd: 3, map: FAN });
tuning('cando', 'Can Do', [3, 10], [{ aura: 'all', of: 'can', plate: .65 }, { self: { plated: .1 } }]);
tuning('longsimmer', 'Long Simmer', [3, 10], [{ on: 'start', do: [['gain', 'sizzle', 5]] }, { aura: '*', of: 'any', last: .55 }], { map: RING });
tuning('doublecrust', 'Double Crust', [3, 10], [{ on: 'armored', nth: 40, do: [['gain', 'barbs', 1], ['heal', 4]] }], T);
tuning('nightshift', 'Night Shift', [3, 10], [{ aura: 'all', of: 'weapon', critDmg: .4 }, { on: 'start', do: [['gain', 'lock', 2]] }, { on: 'every', do: [['gain', 'lock', 1]] }], { ...B, cd: 4 });
tuning('slowsimmer', 'Slow Simmer', [3, 10], [{ on: 'start', do: [['gain', 'broth', 3]] }, { on: 'every', do: [['gain', 'broth', 1]] }], { ...S, cd: 3.5 });

tuning('secondwind', 'Second Wind', [3, 10], [{ self: { secondWind: 1 } }, { on: 'rage', do: [['rushStars', .15, 'rage'], ['heal', 10]] }], { ...T, map: RING });
tuning('scorchedearth', 'Scorched Earth', [3, 10], [{ on: 'every', cd: .7, rage: true, do: [['gain', 'sizzle', 1]] }, { set: ['scorchplate', 'scorchmitts', 'scorchboots'], self: { rageLong: 3 } }, { on: 'start', do: [['armor', 8]] }], { ...T, tags: ['hot'] });
tuning('quietfocus', 'Quiet Focus', [3, 10], [{ on: 'start', do: [['gain', 'lock', 2], ['gain', 'spice', 1]] }, { aura: '*', of: 'any', speedPer: { spice: .02 }, cap: 1 }, { aura: '*', of: 'any', healPer: { lock: .02 }, cap: 1 }], { ...B, also: 'toast', map: ['.***.', '*.#.*', '.***.'] });
tuning('beltmaster', 'Belt Master', [3, 10], [{ self: { beltLoop: 1 } }, { self: { beltFirst: 1 } }], { ...S, needs: 'kaiten' });
tuning('omakase', 'Omakase', [3, 10], [{ on: 'at', t: 10, do: [['gain', 'lock', { per: 'own', of: 'fresh', x: 2 }], ['inflict', 'frost', { per: 'own', of: 'cold', x: 2 }], ['gain', 'sizzle', { per: 'own', of: 'hot', x: 2 }], ['gain', 'broth', { per: 'own', of: 'brew', x: 3 }], ['gain', 'leech', { per: 'own', of: 'blood', x: 1 }]] }], S);

tuning('keepburning', 'Keep It Burning', [3, 10], [{ lend: 'flamesaber', add: { boost: { save: .4 } } }, { lend: 'infernosaber', add: { boost: { save: .4 } } }, { on: 'at', t: 7, do: [['gain', 'sizzle', { per: 'own', of: 'spark', x: 1 }]] }], { ...G, tags: ['hot'] });
tuning('highnoon', 'High Noon', [3, 10], [{ on: 'at', t: 10, do: [['cleanse', 20]] }, { on: 'starBlock', of: 'sunbulkhead', chance: .3, do: [['gain', 'sizzle', 1]] }, { aura: '*', of: 'suncarapace', speed: .3 }], { ...G, map: RING, tags: ['hot'] });
tuning('hotcrust', 'Hot Crust', [3, 10], [{ on: 'start', do: [['gain', 'barbs', 4], ['gain', 'sizzle', 2]] }, { on: 'starGained', what: 'barbs', of: 'thorny', nth: 5, do: [['gain', 'sizzle', 2]] }], { ...T, also: 'gecko', map: RING, tags: ['hot'] });

tuning('bothhands', 'Both Hands Full', [3, 10], [{ aura: 'worn', of: 'weapon', exactly: 2, speed: .2, save: .3 }], H);
tuning('promotion', 'Field Promotion', [3, 10], [{ on: 'every', do: [['bulk', 10], ['charge', 1], ['gain', 'broth', 1], ['gain', 'lock', 1], ['haste', .1]] }], { ...H, cd: 5.3 });
tuning('sleight', 'Sleight of Hand', [3, 10], [{ on: 'at', t: 3, do: [['cash', 5, 2]] }, { on: 'at', t: 6, do: [['pilfer', 4]] }], { ...S, also: 'hare' });

tuning('headpass', 'Head of the Pass', [3, 10], [{ on: 'ticket', do: [['gain', 'mend', 3]] }, { self: { fifth: 1 } }], { ...O, needs: 'orderrail' });
tuning('rottenbanquet', 'Rotten Banquet', [3, 10], [{ on: 'every', once: true, do: [['curse', 20], ['gain', 'leech', 12]] }, { per: '*', of: 'spoiled', speed: .35 }], { ...O, cd: 17, map: RING });
tuning('mushcellar', 'Mushroom Cellar', [3, 10], [{ shop: { sprout: { of: 'toxicfood', n: 2, id: 'kimchi' } } }, { on: 'start', do: [['inflict', 'rot', 2]] }], { ...O, tags: ['toxic'] });
tuning('toxicprecision', 'Toxic Precision', [3, 10], [{ self: { rotCrit: .05 } }, { on: 'starDealt', of: 'weapon', nth: 5, chance: .25, do: [['inflict', 'rot', 1]] }], { ...B, also: 'boar', map: RING, tags: ['toxic'] });
tuning('badbroth', 'Bad Broth', [3, 10], [{ on: 'every', use: { broth: 1 }, do: [['worst', 4]] }], { ...S, also: 'boar', cd: 2.5 });

tuning('highvoltage', 'High Voltage', [3, 10], [{ on: 'every', do: [['dmg', { per: 'acts', base: 10, x: 7 }], ['inflict', 'ash', 3]] }, { on: 'caught', most: 10, do: [['haste', .15]] }], { ...E, cd: 7.5, tags: ['tech'] });
tuning('freeenergy', 'Free Energy', [3, 10], [{ self: { spare: 2 } }, { on: 'every', do: [['recoup', .3]] }, { per: '*', of: 'tech', speed: .3 }], { ...E, cd: 8, map: CROSS, tags: ['tech'] });
tuning('heatexchange', 'Heat Exchange', [3, 10], [{ on: 'every', with: ['sizzle', 20], use: { charge: .7 }, do: [['random', 5]] }, { on: 'every', lack: ['sizzle', 20], use: { charge: .7 }, do: [['gain', 'sizzle', 4]] }, { per: '*', of: 'food', speed: .25 }], { ...G, also: 'eel', cd: 4.7, map: ['***#***'], tags: ['hot'] });
tuning('spinwheel', 'Spin the Wheel', [3, 10], [{ on: 'every', do: [['spin', [['sizzle', 2], ['lock', 3], ['mend', 2], ['broth', 4]]]] }], { ...H, also: 'eel', cd: 3.8 });

// ---------------------------------------------------------------- more tags, by what the food or the graft is
const TAGGED = {
  fresh: 'lemoncell electricpeaches juicersuit consomme2 greens giantgreens greensling beet beetling wildberry orchardcock firefly luckyjar bookseaweed sachetstock lanternfish lotus sprig peaches honey coral kelp cobbler mender stock consomme conch crownroast sugar arccutter cathedral pricklypear',
  brew: 'stormladle citrine electricpeaches cubeblock beefcube fishcube goldcube vegcube illladle covenkettle inklotus trisotto brothflask2 consomme2 badbroth magpieladle brineegg brinecock teaegg teacock fireladle backdraft spikedladle brambleladle mochiladle booksoup sachetstock blueberrysight deepsea lanternfish paste roe miso cistern ironbroth marrowbroth thermos stock hotroe wasabi phase phoenix boil slop stew swordfish brothcore ladle venomladle ghostshiv brothdrinker everflame samovar stockpot brothflask consomme popimp blackout moonlit',
  blood: 'clockmoth sparkling warsickle tonic2 ttable tsteak midnightsnack thorncannon sausagechain sharkbrand pearl goldencrust leechpod siphon pump tonic bloodling bloodplate carrion bramble splicer bloodletter freezerfang brothdrinker blackthorn blood1 blood2 blood3 blood4 blood5',
  spoiled: 'stinkbomb deathcap hexflask hexflask2 marinade2 illladle shroomling blacktruffle crow weepjar grinjar tsentback trufflesnake centuryegg centurycock nightshadebow sachetgarlic bookink crossedsticks spore fermenter kimchi scrambler messrat ratking sporelob nightshade rotbore marinade shade blackout rancid spoiledheart spoiledshell expired pressurehelm thing',
  loud: 'leftovers banjo bell timer shriek whistle brass',
  dumpling: 'potatodumpling sparkling shroomling blacktruffle greensling travellersum chililing firecracker beetling goldencrust wildberry deepsea dumplet dumpling bloodling ironling mochi fondue steamling kingling',
};
for (const tag in TAGGED) for (const id of TAGGED[tag].split(' ')) ITEMS[id].tags = [...ITEMS[id].tags, tag];

// packs: what a run can start with, as [item, x, y, rotation]. The first is the starting rack; the last pack is left to chance
export const CLASSES = {
  toast: { name: 'Toast Tortoise', frame: 'Bulwark', cores: ['bastion', 'furnace', 'breacher', 'proofer', 'anchor'],
    packs: [
      [['shellrack', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['fork', 3, 2, 0], ['butter', 4, 2, 0]],
      [['pantry', 3, 2, 0], ['crate', 1, 2, 0], ['skillet', 3, 2, 1], ['hardtack', 6, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Armor, barbs and heavy hits. Hardest to break, and hits back when cornered.' },
  berry: { name: 'Berry Bat', frame: 'Nightwing', cores: ['razor', 'signal', 'shade', 'brood', 'spur'],
    packs: [
      [['quiver', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['blaster', 3, 2, 0], ['chip', 5, 2, 0]],
      [['belfry', 3, 2, 0], ['crate', 1, 2, 0], ['fork', 3, 2, 0], ['sprig', 4, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Fast weapons and critical hits. Lock-On stacks turn a quick jab into an execution.' },
  sushi: { name: 'Sushi Seal', frame: 'Tidewalker', cores: ['mender', 'condenser', 'splicer', 'cistern', 'riptide'],
    packs: [
      [['bento', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['cryo', 3, 2, 0], ['roe', 4, 3, 0]],
      [['icebox', 3, 2, 0], ['crate', 1, 2, 0], ['cryo', 3, 2, 0], ['roe', 4, 3, 0], ['coolant', 5, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Brews broth to fire machines without charge, while frost and regrowth win the long fight.' },
  gecko: { name: 'Chili Gecko', frame: 'Emberline', cores: ['smokebanner', 'pilotlight', 'cocknest', 'backdraft', 'freezerburn'],
    packs: [
      [['bbqpit', 3, 2, 0], ['crate', 1, 2, 0], ['fork', 3, 2, 0], ['spark', 4, 2, 0], ['spark', 5, 2, 0], ['pepper', 4, 3, 0], ['hardtack', 5, 3, 0]],
      [['offertray', 4, 2, 0], ['crate', 2, 2, 0], ['crate', 6, 2, 0], ['peashooter', 4, 2, 0], ['spark', 4, 3, 0], ['pepper', 6, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Piles up Sizzle until everything fires faster, sets plain weapons alight, and raises cockatrices.' },
  hare: { name: 'Ration Hare', frame: 'Longhaul', cores: ['marketscale', 'banjo', 'prospecthat', 'aspic', 'snapper'],
    packs: [
      [['goodwill', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['fork', 3, 2, 0], ['cord', 4, 2, 0], ['greens', 5, 2, 0]],
      [['repaircase', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['fork', 3, 2, 0], ['cord', 4, 2, 0], ['peaches', 5, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Lives off swaps and salvage, and ties two weapons into one with Trussing Cord.' },
  boar: { name: 'Truffle Boar', frame: 'Rootbreaker', cores: ['covenkettle', 'grinjar', 'midnightsnack', 'trufflesnake', 'hexknife'],
    packs: [
      [['rootcrate', 4, 2, 0], ['crate', 2, 2, 0], ['crate', 6, 2, 0], ['fork', 4, 2, 0], ['kimchi', 5, 2, 0], ['hardtack', 2, 2, 0]],
      [['cellarvault', 3, 2, 0], ['crate', 1, 2, 0], ['fork', 3, 2, 0], ['kimchi', 4, 2, 0], ['paste', 5, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Rots its opponent from within, doubles its flasks, and serves tickets one after another.' },
  eel: { name: 'Citrus Eel', frame: 'Livewire', cores: ['cubeblock', 'testkitchen', 'citrine', 'arctower', 'juicersuit'],
    packs: [
      [['geardrawer', 3, 2, 0], ['crate', 1, 2, 0], ['fork', 3, 2, 0], ['lemoncell', 5, 3, 3], ['clockgear', 4, 2, 0], ['sprig', 2, 2, 0], ['hardtack', 5, 2, 0]],
      [['chargingdock', 3, 2, 0], ['crate', 1, 2, 0], ['crate', 6, 2, 0], ['peashooter', 3, 3, 0], ['lemoncell', 5, 3, 3], ['potatoslice', 2, 3, 0], ['sprig', 6, 2, 0]],
      [['mysterydrop', 3, 2, 0]],
    ],
    blurb: 'Sends arcs through its racks that speed up whatever they pass. Turn a cell, and the power goes elsewhere.' },
};

/** parts are used up, keep only has to touch, all is both. */
export const RECIPES = Object.values(ITEMS).filter(d => d.recipe).map(d => ({ out: d.id, parts: d.recipe, keep: d.keep || [], all: [...d.recipe, ...(d.keep || [])] }));

/** Kinds of gear that are neither a type nor a tag. */
const KINDS = {
  any: d => d.type !== 'bag', weapon: d => d.weapon, basic: d => d.type === 'melee' && d.rarity === 'c', forged: d => d.weapon && !!d.recipe,
  opener: d => !!d.flavours || d.fx.some(f => f.on === 'start'), salvage: d => d.shop && d.rarity === 'u', common: d => d.rarity === 'c' && d.type !== 'bag', made: d => !!d.recipe && d.type !== 'gland' && d.type !== 'bag', page: d => !!d.page, sachet: d => !!d.page && !!d.uses,
  toxicfood: d => d.type === 'food' && d.tags.includes('toxic'),
  egg: d => d.fx.some(f => f.hatches), cockatrice: d => d.id.endsWith('cock') || d.id === 'cockatrice', thorny: d => /"gain","barbs"/.test(JSON.stringify(d.fx)),
};
export const matches = (def, of = 'any') => KINDS[of] ? !!KINDS[of](def) : def.type === of || def.id === of || def.tags.includes(of);
