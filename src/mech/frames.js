// What differs from one mech to the next: where things sit on its body, how it moves, and the colours of its insides.
// Positions are in the built pose, in metres; x is the mech's left. Entries for one side are mirrored for the other.
// tall: 1 if it reaches so high that the camera has to take in more to keep it below the health bars.
// lamp: colour of its lamps. dull: how smooth its surfaces can be at most, so that flat steel doesn't flare white under the spotlights (roughness, 0 is a mirror). roe: colours of the glow that is butter on Toast. pods: rocket pods on the shoulders, seen from their own pivot; they fire for items that do damage without being a weapon.
// gecko, hare, boar and eel can be seen in the viewer; their pilots, items and packs are still to come, so the game does not use them yet.
export const FRAMES = {
  toast: {
    name: 'Toast', foe: 'Burnt Toast', file: 'toast-battle',
    gun: [5.3, 2.75, -.9], // shoulder weapons, seen from the torso's pivot
    grip: [.74, -1.91, 1.6], wrist: [.57, -1.47, 1.23], size: {}, // where the hand holds a weapon and where a sleeve sits, seen from the elbow; size: of single weapons or a whole kind
    fore: [.6, -1.55, 1.3], // elbow to fist
    chest: [0, 1.2, 1.9], face: [0, .4, 1.75], wall: [1.8, 6.3, 5.4], // face: outside of the shield; wall: the same, raised, seen from the feet
    // The shield arm, carried and raised: directions of upper arm and forearm, and how the shield is turned (pitch, yaw, roll).
    // row: the line of the knuckles, which keeps to the shield's bar. worn: the shield is part of the forearm instead of held in the hand.
    guard: { arm: [[.5, -.8, .33], [-.1, -.5, .86]], fore: [[.15, -.3, .94], [-.5, .06, .86]], turn: [[.04, .3, -.06], [-.08, .2, .06]], row: [.868, .471, .162],
      low: { arm: [[.3, -.95, .2], [-.1, -1, .25]], fore: [[0, -.45, .9], [-.35, -.4, .85]] } }, // low: with a gun on the same shoulder, which has to fire over the shield
    jets: [['torso', [1.05, 5.75, -2.5], [0, -.79, -.62], 1], ['shin', [4.15, 2.05, -1.15], [.1, -.96, -.26], .62]], // node, place, direction, size
    flame: [[.5, .12, .015], [.9, .3, .05], [2.2, 1.3, .6]], glow: 0xff8a1e, wide: .3, tall: 0, agile: 1, lit: 0, // lit: how much the food glows by itself
    pale: 1, enemy: { plate: [.17, .22, .36], trim: [3.3, .5, .2], food: [.4, .3, .27] }, // repaint for the opponent: light plates (pale: how light those are), second colour, food, and wash: what the rest of its paint is multiplied by
    bits: { own: [[.62, .36, .1], [.16, .06, .02], [.75, .5, .18], [.3, .12, .04]], foe: [[.16, .06, .02], [.3, .12, .04], [.5, .4, .25], [.05, .045, .04]] },
  },
  berry: {
    name: 'Berry', foe: 'Sour Berry', file: 'berry-battle',
    gun: [3.3, 2.75, -.05],
    grip: [.469, -1.73, .929], wrist: [.42, -1.34, .74], size: { sleeve: .8, shoulder: .85, baguette: .9, crustmaul: .85, carrion: .9, skewer: .9 },
    fore: [.45, -1.45, .8],
    chest: [0, 1.2, 1.1], face: [-.11, .97, .78], wall: [1.3, 7.5, 2.7],
    guard: { arm: [[.5, -.8, .3], [-.25, -.12, .95]], fore: [[.1, -.88, .45], [-.16, -.95, .4]], turn: [[0, .4, 0], [0, .35, 0]], row: [.966, .222, -.141], worn: true },
    jets: [['torso', [.4, 7.27, -1.38], [0, -.914, -.407], .62], ['shin', [2.72, 1.42, -.58], [0, -.985, -.17], .5], ['tipU', [7.05, 8.5, -.75], [0, -.98, -.15], .34], ['tipD', [6.27, 5.67, -.97], [0, -.98, -.15], .3]],
    flame: [[.42, .02, .07], [.9, .07, .16], [2.3, 1, .8]], glow: 0xff2a58, wide: .12, tall: 1, agile: 1.35, lit: .22,
    pale: .4, enemy: { plate: [.5, .56, .72], trim: [7.5, .75, .3], food: [.85, .5, .42] },
    bits: { own: [[.3, .006, .05], [.07, .01, .1], [.5, .03, .1], [.05, .07, .22]], foe: [[.2, .004, .01], [.04, .01, .03], [.3, .03, .02], [.05, .045, .04]] },
  },
  sushi: { // walks on four legs: thighL and thighR are the front pair, thighHL and thighHR the hind pair
    name: 'Sushi', foe: 'Spoiled Sushi', file: 'sushi-battle',
    gun: [3.15, 3.5, -.1],
    grip: [.74, -1.63, 1.56], wrist: [.57, -1.25, 1.2], size: { sleeve: .85, shoulder: .85, baguette: .9, crustmaul: .9, skewer: .95 },
    fore: [.74, -1.63, 1.56],
    chest: [0, 1.9, 1.5], face: [0, .2, 1.5], wall: [1.6, 7.3, 4.6],
    guard: { arm: [[.5, -.8, .33], [-.1, -.45, .88]], fore: [[.1, -.25, .96], [-.45, .02, .89]], turn: [[.04, .3, -.06], [-.06, .2, .06]], row: [.943, .139, -.305],
      low: { arm: [[.3, -.95, .2], [-.1, -.95, .3]], fore: [[0, -.45, .9], [-.35, -.3, .88]] } },
    jets: [['torso', [.66, 6.35, -1.74], [0, -.9, -.44], .72], ['hips', [.34, 3.9, .42], [0, -1, 0], .5], ['hips', [.34, 3.9, -.42], [0, -1, 0], .5]],
    flame: [[.01, .16, .4], [.05, .45, .85], [1, 2, 2.4]], glow: 0x35d6e6, wide: .1, tall: .7, agile: .9, lit: .05, dull: .46, lamp: [.42, .012, .006], roe: [[.32, .015, .0], [.85, .085, .003], [.7, .24, .03]],
    pods: { tube: [.12, .3, .95], step: [.31, .27] },
    pale: 1, enemy: { plate: [.2, .2, .3], trim: [4.2, .55, .25], food: [.42, .36, .34] },
    bits: { own: [[.8, .2, .08], [.85, .8, .68], [.05, .07, .02], [.05, .5, .55]], foe: [[.25, .06, .03], [.4, .37, .3], [.03, .04, .02], [.05, .045, .04]] },
  },
  gecko: { // the furnace in its chest, a long tail with a thruster at its tip
    name: 'Chili Gecko', foe: 'Burnt Chili Gecko', file: 'gecko-battle',
    gun: [2.5, 2.95, .1],
    grip: [.72, -1.385, 1.593], wrist: [.52, -1, 1.15], size: { sleeve: .85, shoulder: .85, baguette: .9, crustmaul: .9, skewer: .95 },
    fore: [.72, -1.385, 1.593],
    chest: [0, .7, 1.9], face: [0, .15, 1.35], wall: [1.6, 6.4, 5],
    guard: { arm: [[.5, -.8, .33], [-.05, -.82, .56]], fore: [[.1, -.25, .96], [-.46, -.12, .88]], turn: [[.04, .3, -.06], [-.06, .2, .06]], row: [.938, .108, -.33],
      low: { arm: [[.3, -.95, .2], [-.1, -.95, .3]], fore: [[0, -.45, .9], [-.35, -.3, .88]] } },
    jets: [['tailC', [0, 6.62, -7.6], [0, .725, -.689], 1.1], ['torso', [.54, 6.81, -.96], [.1, -.51, -.85], .6], ['foot', [2.3, 1.71, -1.35], [0, -.97, -.24], .5]],
    tail: [-.16, -.1, -.05], // how far each part of it hangs when the power is gone
    flame: [[.5, .1, .01], [.95, .26, .03], [2.3, 1.2, .45]], glow: 0xff6a14, wide: .2, tall: .1, agile: 1.45, lit: .04, dull: .46, lamp: [1, .3, .03],
    pale: 1, enemy: { plate: [.5, .56, .7], trim: [4, .8, .3], food: [.3, .55, .5], wash: [.42, 2.6, 4.2] },
    bits: { own: [[.5, .02, .01], [.75, .16, .02], [.7, .6, .35], [.03, .03, .03]], foe: [[.12, .16, .05], [.3, .12, .04], [.4, .4, .25], [.05, .045, .04]] },
  },
  hare: { // the tallest: spring legs, and two masts that fold back in the wind
    name: 'Ration Hare', foe: 'Stale Ration Hare', file: 'hare-battle',
    gun: [2.18, 2.5, .4],
    grip: [.604, -1.88, 1.41], wrist: [.45, -1.4, 1.05], size: { sleeve: .82, shoulder: .8, baguette: .92, crustmaul: .9, skewer: .95 },
    fore: [.604, -1.88, 1.41],
    chest: [0, 1.5, 1.2], face: [0, .15, 1.35], wall: [1.6, 7.3, 4.6],
    guard: { arm: [[.5, -.8, .33], [-.05, -.82, .56]], fore: [[.1, -.25, .96], [-.46, -.12, .88]], turn: [[.04, .3, -.06], [-.06, .2, .06]], row: [.948, .072, -.31],
      low: { arm: [[.3, -.95, .2], [-.1, -.95, .3]], fore: [[0, -.45, .9], [-.35, -.3, .88]] } },
    jets: [['torso', [.89, 7.52, -.88], [.17, -.75, -.63], .62], ['torso', [1.42, 7.28, .52], [.1, -.99, 0], .42], ['foot', [2.25, .5, -1.0], [0, -.96, -.28], .45]],
    flame: [[.42, .16, .04], [.85, .45, .16], [2.2, 1.7, 1.1]], glow: 0xffb45a, wide: .16, tall: 1, agile: 1.6, lit: 0, dull: .52, lamp: [.26, .3, .36],
    pale: .8, enemy: { plate: [.3, .36, .52], trim: [2.6, .5, .25], food: [.5, .42, .4], wash: [1.7, .42, .6] },
    bits: { own: [[.6, .42, .16], [.22, .05, .02], [.5, .42, .27], [.1, .11, .05]], foe: [[.2, .15, .08], [.1, .03, .02], [.3, .28, .24], [.05, .045, .04]] },
  },
  boar: { // drives on tracks (node base) under a turning body. give: how far the body sinks when it braces; fall: when it is beaten
    name: 'Truffle Boar', foe: 'Rotten Truffle Boar', file: 'boar-battle',
    gun: [3.1, 4.25, .7],
    grip: [.509, -1.527, 1.964], wrist: [.35, -1.05, 1.35], size: { shoulder: 1.05, sleeve: 1.05 },
    fore: [.509, -1.527, 1.964],
    chest: [0, 2.3, 1.6], face: [0, .25, 1.6], wall: [1.8, 5.2, 5.6],
    guard: { arm: [[.5, -.75, .4], [-.05, -.35, .93]], fore: [[.1, -.2, .97], [-.45, .08, .89]], turn: [[.04, .3, -.06], [-.06, .2, .06]], row: [.969, .007, -.246],
      low: { arm: [[.35, -.85, .4], [-.05, -.75, .65]], fore: [[0, -.3, .95], [-.35, -.2, .9]] } },
    track: { x: 2.15, links: 48, loop: [[-2.3, 1.12, .55], [-1.55, .5, .42], [2.15, .5, .42], [3, 1.05, .6]], axles: [-1.55, -.625, .3, 1.225, 2.15], axle: .5, radius: .38 }, // loop: wheels the track runs round, [towards the back, up, radius]
    touch: [[2.15, 1.6], [2.15, -2.2]], give: .2, fall: .3, tilt: .02,
    jets: [['base', [.75, 1.99, -3.73], [0, .47, -.88], .8], ['base', [.7, .3, .9], [0, -1, 0], .7], ['base', [.7, .3, -1.7], [0, -1, 0], .7]],
    flame: [[.1, .26, .02], [.28, .62, .06], [1.3, 2, .6]], glow: 0x9fe02a, wide: 0, tall: .1, agile: .7, lit: 0, dull: .5, lamp: [.7, .27, .02],
    pale: 1, enemy: { plate: [.6, .62, .75], trim: [4, .7, .3], food: [.7, .5, .42], wash: [3, .8, .55] },
    bits: { own: [[.04, .03, .025], [.5, .42, .3], [.12, .2, .04], [.1, .07, .05]], foe: [[.04, .03, .025], [.25, .2, .16], [.1, .12, .04], [.05, .045, .04]] },
  },
  eel: { // no legs: it hovers on a turning ring, and its tail hangs through the middle. hover: how far it bobs
    name: 'Citrus Eel', foe: 'Sour Citrus Eel', file: 'eel-battle',
    gun: [2.42, 3.9, .35],
    grip: [.734, -1.801, 1.534], wrist: [.55, -1.35, 1.15], size: { sleeve: .85, shoulder: .88, baguette: .92, crustmaul: .9, skewer: .95 },
    fore: [.734, -1.801, 1.534],
    chest: [0, 1.9, 1.5], face: [0, .3, 1.45], wall: [1.6, 7, 4.6],
    guard: { arm: [[.5, -.8, .33], [-.05, -.82, .56]], fore: [[.1, -.25, .96], [-.46, -.12, .88]], turn: [[.04, .3, -.06], [-.06, .2, .06]], row: [.94, .106, -.325],
      low: { arm: [[.3, -.95, .2], [-.1, -.95, .3]], fore: [[0, -.45, .9], [-.35, -.3, .88]] } },
    touch: [[1.5, 1.4], [1.5, -1.6]], hover: .11, give: .8, fall: 1.5, tilt: .1, tail: [.62, -.12, -.2, -.1],
    jets: [['hips', [1.28, 3.5, 1.66], [0, -1, 0], .75], ['hips', [1.28, 3.5, -1.86], [0, -1, 0], .75], ['torso', [1.57, 6.08, -.52], [.21, -.87, -.44], .5]],
    flame: [[.03, .1, .5], [.1, .4, 1.1], [1, 1.7, 2.5]], glow: 0x6cb8ff, wide: 0, tall: .5, agile: 1.15, lit: .22, dull: .6, lamp: [.3, .4, .5],
    pale: 1, enemy: { plate: [.2, .22, .32], trim: [3.4, .5, .22], food: [.6, .5, .3], wash: [.62, .2, 1] },
    bits: { own: [[.9, .55, .04], [.85, .8, .65], [.5, .2, .06], [.05, .08, .16]], foe: [[.35, .36, .05], [.3, .3, .25], [.2, .09, .04], [.05, .045, .04]] },
  },
};
