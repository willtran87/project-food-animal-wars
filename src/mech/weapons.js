// How each weapon is handled: the way the arm moves with it, where its business end is, and what turns or slides on it.
// Plain numbers without 3D, so it can be tested on its own.

// Arm poses for close-range weapons, as directions in the mech's own space for the right arm: upper arm, forearm, weapon.
// carry, then wound up as the cooldown fills, then struck.
// shoulder: how the hand nearest the camera carries it instead, clear of the health bars. stops: a block cuts the blow short.
export const MOVES = {
  swing: { shoulder: [-.42, .6, -.72], stops: true, carry: [[-.7, -.7, .15], [-.2, .05, .95], [-.3, .87, .32]], wound: [[-.8, .45, -.25], [-.2, .95, .1], [-.3, .5, -.85]], struck: [[-.15, -.25, .95], [.22, -.45, .87], [.15, -.3, .95]] },
  slash: { carry: [[-.75, -.7, .05], [-.3, -.5, .8], [-.12, -.3, .95]], wound: [[-.75, -.25, -.6], [-.72, .3, -.4], [-.82, .16, -.5]], struck: [[-.1, -.3, .95], [.35, -.35, .87], [.5, -.42, .75]] },
  // instead of a swing, when there is a gun on that shoulder: low and from the side, clear of the gun
  sweep: { stops: true, carry: [[-.72, -.7, .05], [-.35, -.3, .88], [-.4, .1, .91]], wound: [[-.8, -.45, -.4], [-.86, -.1, -.3], [-.86, .12, -.5]], struck: [[-.1, -.3, .95], [.3, -.35, .89], [.4, -.3, .87]] },
  thrust: { shoulder: [-.38, -.3, .87], carry: [[-.72, -.68, .12], [-.22, -.1, .97], [-.2, .42, .88]], wound: [[-.74, -.3, -.6], [-.24, .12, .96], [-.04, .1, 1]], struck: [[-.12, -.2, .97], [.16, -.08, .98], [.14, -.05, .99]] },
  // sleeves: weapon and forearm are one line
  ram: { carry: [[-.8, -.6, -.1], [-.1, -.08, 1], [-.1, -.08, 1]], wound: [[-.72, -.25, -.7], [-.08, .06, 1], [-.08, .06, 1]], struck: [[-.2, -.2, .95], [.12, -.04, 1], [.12, -.04, 1]] },
  claw: { carry: [[-.8, -.6, -.05], [-.24, -.3, .93], [-.24, -.3, .93]], wound: [[-.82, .1, -.55], [-.62, .62, .48], [-.62, .62, .48]], struck: [[-.12, -.35, .93], [.42, -.4, .82], [.42, -.4, .82]] },
};
// Guns held in the hand: upper arm and forearm hanging, then raised. The gun itself points outwards and down, then at the opponent.
const RIFLE = { low: [[-.62, -.78, .1], [-.42, -.72, .55], [-.5, -.52, .69]], up: [[-.72, -.6, -.35], [-.1, -.22, .97]] };
// A longbow: held out upright at arm's length, away from the body, then turned at the opponent.
const BOW = { low: [[-.7, -.68, .2], [-.5, -.4, .77], [-.46, -.2, .86]], up: [[-.72, -.6, -.1], [-.12, -.16, .98]] };
const NOZZLE = { worn: true, low: [[-.55, -.8, .1], [-.35, -.62, .7]], up: [[-.66, -.7, .1], [-.1, -.1, 1]] }; // worn: the forearm ends inside it, so gun and forearm are one line
// Thrown: wound up beside the head, then whipped forward over the shoulder until the hand is empty.
const THROW = { low: [[-.62, -.78, .1], [-.42, -.6, .68], [-.3, .1, .95]], up: [[-.84, -.22, -.2], [-.34, .78, .5], [-.1, .9, -.3]], toss: [[-.2, .1, .97], [.12, -.22, .97], [.1, -.55, .83]] };

// The same throw, for what comes back: caught at arm's length.
const RETURN = { low: [[-.62, -.78, .1], [-.42, -.6, .68], [-.3, .35, .89]], up: [[-.84, -.4, -.1], [-.42, .35, .84], [-.42, .4, .82]], toss: [[-.2, .02, .98], [.12, -.1, .99], [.1, -.1, .99]] };

/**
 * tip: the business end, as a node ('' is the weapon itself) and a place on it.
 * move and gap: for blows, how the arm moves and how far from its target the mech stops when it lunges.
 * held: for guns in the hand, and for what is thrown out of it. slide: how far the part called barrel is thrown back by a shot, and in which direction.
 * flight: seconds a shot is in the air, if it is not a straight one. back: seconds it takes to come back to the hand that threw it. spin: axis its wheel turns around. fires: burners, as [x, y, z, size].
 */
export const WEAPONS = {
  cannon: { tip: ['barrel', 0, 0, 4.6] },
  gatling: { tip: ['gatlingSpin', 0, .3, 4.95], spin: 'z' },
  mortar: { tip: ['barrel', 0, 1.95, 2.81], slide: [0, -.45, -.78], flight: .42 },
  moltenmortar: { tip: ['barrel', 0, 1.95, 2.81], slide: [0, -.45, -.78], flight: .42 },
  sporelob: { tip: ['barrel', 0, .3, 3.85], slide: [0, 0, -.45], flight: .34 },
  toaster: { tip: ['barrel', 0, .14, 2.2], slide: [0, 0, -1.3], flight: .2 },
  shriek: { tip: ['barrel', 0, 0, 3.2], slide: [0, 0, -.3] },
  siege: { tip: ['barrel', 0, .12, 6.3], slide: [0, 0, -1.4] },
  cryocannon: { tip: ['barrel', 0, 0, 4.95] },
  blaster: { tip: ['', 0, .46, 5.1], held: RIFLE },
  spiker: { tip: ['', 0, .46, 5.1], held: RIFLE },
  fourleaf: { tip: ['', 0, .46, 5.1], held: RIFLE },
  nightshade: { tip: ['', 0, .46, 5.1], held: RIFLE },
  peashooter: { tip: ['barrel', 0, .5, 5], held: RIFLE, slide: [0, 0, -.45] },
  shockrail: { tip: ['barrel', 0, .52, 6], held: RIFLE, slide: [0, 0, -.35] },
  cryo: { tip: ['', 0, 0, 4.2], held: NOZZLE },
  baguette: { tip: ['', 0, 0, 5.6], move: 'swing', gap: 9.4 },
  cleaver: { tip: ['', 0, -.8, 4.2], move: 'swing', gap: 8.8 },
  thunder: { tip: ['', 0, -.8, 4.2], move: 'swing', gap: 8.8 },
  skillet: { tip: ['', 0, 0, 4.4], move: 'swing', gap: 8.8 },
  flambe: { tip: ['', 0, 0, 4.4], move: 'swing', gap: 8.8, fires: [0, 1, 2, 3, 4].map(i => [-.3, .8 * Math.cos(i * 1.2566), 3.28 - .8 * Math.sin(i * 1.2566), .34]) },
  crustmaul: { tip: ['', 0, -1.3, 4.1], move: 'swing', gap: 8.8 },
  carrion: { tip: ['', 0, -.6, 4.6], move: 'swing', gap: 8.8, spin: 'x' },
  bramble: { tip: ['', 0, -.2, 5], move: 'slash', gap: 8.9 },
  saber: { tip: ['', 0, .8, 5.3], move: 'slash', gap: 9.2 },
  glaive: { tip: ['', 0, .8, 6], move: 'slash', gap: 9.9 },
  carvers: { tip: ['', 0, 0, 5.4], move: 'slash', gap: 9.2 },
  filleter: { tip: ['', 0, .5, 6.3], move: 'slash', gap: 10 },
  knife: { tip: ['', 0, 0, 4.7], move: 'slash', gap: 8.6 },
  swordfish: { tip: ['', 0, 0, 5.6], move: 'thrust', gap: 8.9 },
  siphon: { tip: ['', 0, 0, 4.7], move: 'thrust', gap: 8.2 },
  fork: { tip: ['', 0, 0, 5.1], move: 'thrust', gap: 8.5 },
  skewer: { tip: ['', 0, 0, 6.1], move: 'thrust', gap: 9.4 },
  brand: { tip: ['', 0, 0, 4.7], move: 'thrust', gap: 8.2, fires: [[0, 1.1, 1.12, .16], [0, 1.1, 1.86, .16]] },
  saw: { tip: ['', 0, 0, 4.7], move: 'thrust', gap: 8.2, spin: 'x' },
  drill: { tip: ['drillBit', 0, 0, 5.4], move: 'ram', gap: 10.3, spin: 'z' },
  rotbore: { tip: ['rotboreSpin', 0, 0, 5.9], move: 'ram', gap: 10.7, spin: 'z' },
  crackers: { tip: ['', 0, 0, 5], move: 'ram', gap: 9.8 },
  breacher: { tip: ['', 0, 0, 5], move: 'ram', gap: 9.8 },
  splicer: { tip: ['', 0, 0, 4.7], move: 'ram', gap: 9.5 },
  talons: { tip: ['', 0, 0, 4.8], move: 'claw', gap: 9 },
  mop: { tip: ['', 0, 0, 6.2], move: 'swing', gap: 10 },
  conch: { tip: ['', 0, 0, 4.7], move: 'swing', gap: 8.9 },
  ladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  venomladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  artichoke: { tip: ['', 0, -.8, 5.6], move: 'swing', gap: 9.5 },
  gourd: { tip: ['', 0, -.6, 4.1], move: 'swing', gap: 8.8 },
  lash: { tip: ['', 0, 0, 6.3], move: 'slash', gap: 10.1 },
  bloodletter: { tip: ['', 0, .2, 4.9], move: 'slash', gap: 8.8 },
  freezerfang: { tip: ['', 0, .2, 4.9], move: 'slash', gap: 8.8 },
  brothdrinker: { tip: ['', 0, .2, 4.9], move: 'slash', gap: 8.8 },
  blackthorn: { tip: ['', 0, .2, 4.9], move: 'slash', gap: 8.8 },
  everflame: { tip: ['', 0, 0, 4.6], move: 'slash', gap: 9, fires: [[0, 0, 3.1, .5], [0, .1, 3.9, .4], [0, 0, 4.7, .28]] },
  ghostshiv: { tip: ['', 0, 0, 4.8], move: 'slash', gap: 8.7 },
  arccutter: { tip: ['', 0, .3, 5.9], move: 'slash', gap: 9.8 },
  blackout: { tip: ['', 0, .3, 5.9], move: 'slash', gap: 9.8 },
  layersaber: { tip: ['', 0, .2, 5.6], move: 'slash', gap: 9.5 },
  carvingstation: { tip: ['', 0, 0, 6.9], move: 'slash', gap: 10.9 },
  mutineer: { tip: ['', 0, 0, 4.5], move: 'slash', gap: 8.5 },
  liondance: { tip: ['', 0, .4, 5.9], move: 'slash', gap: 9.7 },
  lighter: { tip: ['', 0, 0, 5.3], move: 'thrust', gap: 8.7, fires: [[0, 0, 5.4, .26]] },
  oyster: { tip: ['', 0, 0, 6.3], move: 'thrust', gap: 9.7 },
  cathedral: { tip: ['', 0, 0, 6.4], move: 'thrust', gap: 9.8 },
  breadhammer: { tip: ['', 0, -1.9, 3.35], move: 'swing', gap: 8 },
  splitter: { tip: ['', 0, -2, 4.1], move: 'swing', gap: 8.8 },
  sausagechain: { tip: ['', 0, 0, 6], move: 'slash', gap: 9.9 },
  halberd: { tip: ['', 0, -.6, 5], move: 'slash', gap: 9.4 },
  nullknife: { tip: ['', 0, 0, 5.3], move: 'slash', gap: 9.2 },
  spikedladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  brambleladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  mochiladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  moltenshiv: { tip: ['', 0, 0, 4.6], move: 'slash', gap: 8.5 },
  flamesaber: { tip: ['', 0, .8, 5.5], move: 'slash', gap: 9.4, fires: [[0, .7, 4, .13], [0, 1.1, 5.3, .16]] },
  infernosaber: { tip: ['', 0, .9, 5.7], move: 'slash', gap: 9.6, fires: [[0, .7, 3.4, .14], [0, .95, 4.5, .17], [0, 1.2, 5.5, .2]] },
  firelash: { tip: ['', 0, .5, 6.4], move: 'slash', gap: 10.1, fires: [[0, .6, 6, .22]] },
  fireladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5, fires: [[0, .7, 4.95, .34], [.36, .6, 4.6, .2], [-.36, .6, 5.3, .2]] },
  moltendrill: { tip: ['moltendrillSpin', 0, 0, 5.6], move: 'ram', gap: 10.4, spin: 'z' },
  blazingdrill: { tip: ['blazingdrillSpin', 0, 0, 5.9], move: 'ram', gap: 10.7, spin: 'z' },
  ...Object.fromEntries(['longbow', 'urchinbow', 'fourleafbow', 'nightshadebow'].map(id => [id, { tip: ['', 0, .14, 2.2], held: BOW, slide: [0, 0, .7] }])),
  longdrill: { tip: ['longdrillSpin', 0, 0, 8.1], move: 'ram', gap: 12.8, spin: 'z' },
  shears: { tip: ['', 0, 0, 5.2], move: 'thrust', gap: 8.7 },
  magpieladle: { tip: ['', 0, -.3, 5.8], move: 'swing', gap: 9.6 },
  hexknife: { tip: ['', 0, -.1, 4.2], move: 'slash', gap: 8.3 },
  sickle: { tip: ['', 0, -1.6, 4.9], move: 'swing', gap: 9, keel: true }, warsickle: { tip: ['', 0, -1.6, 4.9], move: 'swing', gap: 9, keel: true }, // keel: the hook never lies on its side
  illladle: { tip: ['', 0, -.3, 5.8], move: 'swing', gap: 9.6 },
  wrench: { tip: ['', 0, -1, 5.1], move: 'swing', gap: 9.2 },
  chainsaw: { tip: ['', 0, 0, 5.8], move: 'thrust', gap: 9.2, spin: 'x' },
  stormladle: { tip: ['', 0, -.3, 5.6], move: 'swing', gap: 9.5 },
  leftovers: { tip: ['barrel', 0, 0, 4.2], slide: [0, 0, -.7], flight: .3 },
  returnrib: { tip: ['', 0, -1.1, 2], held: RETURN, flight: .26, back: .4 },
  returnshiv: { tip: ['', 0, -1.1, 2], held: RETURN, flight: .24, back: .34 },
  thorncannon: { tip: ['barrel', 0, .06, 5.6], slide: [0, 0, -1] },
  can: { tip: ['', 0, 0, 1.6], held: THROW, flight: .36 },
  peabomb: { tip: ['', 0, 0, 1.6], held: THROW, flight: .36 },
  expired: { tip: ['', 0, 0, 1.6], held: THROW, flight: .36 },
  flashfry: { tip: ['', 0, 0, 1.6], held: THROW, flight: .36 },
};
