// What differs from one mech to the next: where things sit on its body, how it moves, and the colours of its insides.
// Positions are in the built pose, in metres; x is the mech's left. Entries for one side are mirrored for the other.
// tall: 1 if it reaches so high that the camera has to take in more to keep it below the health bars.
// lamp: colour of its lamps. dull: how smooth its surfaces can be at most, so that flat steel doesn't flare white under the spotlights (roughness, 0 is a mirror). roe: colours of the glow that is butter on Toast. pods: rocket pods on the shoulders, seen from their own pivot; they fire for items that do damage without being a weapon.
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
    pale: 1, enemy: { plate: [.17, .22, .36], trim: [3.3, .5, .2], food: [.4, .3, .27] }, // repaint for the opponent: light plates (pale: how light those are), second colour, food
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
};
