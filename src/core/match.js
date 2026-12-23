// Picks an opponent build. Matchmaking follows your record: winning streaks meet stronger builds.
import { GHOSTS } from '../data/ghosts.js';
import { HEALTH, LIVES } from './run.js';
import { rng } from './fight.js';

const SKINS = { toast: ['butterback', 'cinder', 'toast'], berry: ['bramble', 'berry'], sushi: ['maki', 'sushi'], gecko: ['gecko'], hare: ['hare'], boar: ['boar'], eel: ['eel'] };
const NAMES = {
  toast: ['Toast Tortoise'], butterback: ['Butterback'], cinder: ['Cinder Rat'], berry: ['Berry Bat'],
  bramble: ['Bramble Bat'], hare: ['Ration Hare'], sushi: ['Sushi Seal'], maki: ['Maki Pup'], gecko: ['Chili Gecko'], boar: ['Truffle Boar'], eel: ['Citrus Eel'],
};
const CALL = ['Ladle', 'Rustbite', 'Old Yeast', 'Gristle', 'Second Helping', 'Coldcut', 'Brine', 'Scorch', 'Tin Lid', 'Leftovers',
  'Marrow', 'Skim', 'Low Simmer', 'Burnt Edge', 'Slop Six', 'Peppercorn', 'Dregs', 'Sour Mash', 'Hollow Can', 'Last Call', 'Kettle', 'Crumbs', 'Offal', 'Blue Plate'];

/** What is in an item: its glands, and after a ~ the flavours of a ring. */
function inside(list) {
  const fl = list.filter(k => k[0] === '~').map(k => k.slice(1));
  return { gl: list.filter(k => k[0] !== '~'), ...(fl.length && { fl }) };
}

/** 0 = weakest recorded build this round, 1 = strongest. */
export function challenge(run) {
  const losses = LIVES - run.lives;
  const base = run.round <= 2 ? .1 : .24;
  return Math.max(0, Math.min(1, base + run.wins * .075 - losses * .09));
}

export function opponent(run) {
  const r = rng((run.seed ^ (run.round * 0x9E3779B1)) >>> 0);
  const list = GHOSTS[run.round - 1];
  const spot = Math.round(Math.max(0, Math.min(1, challenge(run) + (r() - .5) * .22)) * (list.length - 1));
  const [cls, rate, gear] = list[spot];
  const skin = SKINS[cls][Math.floor(r() * SKINS[cls].length)];
  return {
    cls, skin, rate, name: NAMES[skin][0], call: CALL[Math.floor(r() * CALL.length)], hp: HEALTH[run.round - 1], round: run.round,
    items: gear.map(([id, x, y, rot, ...gl], i) => ({ uid: i + 1, id, x, y, r: rot, ...inside(gl) })),
  };
}
