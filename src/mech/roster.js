// What every spirit and critter does as a drone beside its mech. No DOM and no 3D, so it can be tested on its own.
import { ITEMS } from '../data/items.js';

export const ESCORT = 3; // drones a mech can have with it
const RANK = 'crelgu';

/**
 * gait: how it moves. In the air: fly, hover (pods), flap (birds), buzz (insects). On the ground: run, walk, crawl, hop, roll (on tracks), stand.
 * low: whether that is on the ground. size: its scale. hue: the colour of its light. hit: how its damage reaches the opponent. aid: what is seen of the rest of its work.
 * arm: what it fires between those moments. That is only for show: it never does damage. role: what it spends the fight doing, see tactics.js.
 */
const LOW = ['run', 'walk', 'crawl', 'hop', 'roll', 'stand'];
const ROLE = { mend: 'medic', charge: 'medic', siphon: 'hexer', magnet: 'hexer', tend: 'medic', steam: 'medic', plate: 'guard', cheer: 'herald', howl: 'herald', bless: 'herald', curse: 'hexer', jam: 'hexer', spores: 'hexer', frost: 'hexer', mark: 'hexer' };
const D = (gait, size, hue, hit, aid, arm) => ({ gait, low: LOW.includes(gait), size: size * 1.12, hue, hit, aid, arm, role: hit ? 'striker' : ROLE[aid] });
export const DRONES = {
  otter: D('fly', .62, 'cyan', null, 'tend', 'laser'), koi: D('fly', .68, 'cyan', null, 'mark', 'laser'), heron: D('flap', .62, 'gold', null, 'bless', 'laser'),
  dumplet: D('hover', .5, 'green', null, 'mend', 'gun'), dumpling: D('hover', .6, 'green', null, 'mend', 'mortar'), bloodling: D('hover', .6, 'blood', 'drain', 'cheer', 'laser'),
  ironling: D('hover', .6, 'fire', null, 'plate', 'gun'), mochi: D('hover', .6, 'pink', null, 'mend', 'pods'), steamling: D('hover', .62, 'white', null, 'steam', 'gun'),
  kingling: D('hover', .7, 'gold', null, 'plate', 'pods'), fondue: D('hover', .66, 'gold', null, 'mend', 'mortar'), beetling: D('hover', .6, 'violet', null, 'cheer', 'laser'),
  chililing: D('hover', .6, 'fire', null, 'mend', 'gun'), greensling: D('hover', .6, 'green', null, 'cheer', 'laser'), shroomling: D('hover', .6, 'sick', null, 'spores', 'mortar'),
  goldencrust: D('hover', .6, 'gold', null, 'plate', 'pods'), wildberry: D('hover', .6, 'blood', null, 'mend', 'pods'), deepsea: D('hover', .6, 'white', null, 'mend', 'pods'),
  firecracker: D('hover', .6, 'fire', null, 'mend', 'pods'), travellersum: D('hover', .6, 'green', null, 'mend', 'gun'), blacktruffle: D('hover', .6, 'sick', null, 'spores', 'pods'),
  devilegg: D('hover', .6, 'fire', null, 'cheer', 'gun'), centuryegg: D('hover', .6, 'violet', null, 'curse', 'laser'), teaegg: D('hover', .6, 'gold', null, 'cheer', 'gun'), brineegg: D('hover', .6, 'cyan', null, 'cheer', 'laser'),
  cockatrice: D('walk', .68, 'fire', 'flame', null, 'gun'), centurycock: D('walk', .68, 'sick', 'flame', 'curse', 'laser'), teacock: D('walk', .68, 'sick', 'flame', null, 'gun'),
  brinecock: D('walk', .68, 'cyan', 'flame', 'plate', 'laser'), charcoalcock: D('walk', .7, 'fire', 'flame', null, 'gun'), frozencock: D('walk', .7, 'ice', 'flame', null, 'laser'),
  armoredcock: D('walk', .72, 'fire', 'flame', null, 'pods'), orchardcock: D('walk', .7, 'green', 'flame', 'cheer', 'gun'), mochicock: D('walk', .7, 'pink', 'flame', 'cheer', 'pods'),
  ridercock: D('walk', .72, 'fire', 'flame', 'mend', 'gun'), fatcock: D('walk', .74, 'fire', 'flame', 'cheer', 'pods'),
  rotisserie: D('flap', .62, 'fire', 'dive', null, 'pods'), ragingrotisserie: D('flap', .66, 'fire', 'dive', null, 'pods'), magpie: D('flap', .58, 'cyan', null, 'bless', 'gun'),
  crow: D('flap', .6, 'violet', null, 'bless', 'pods'), feastbird: D('flap', .64, 'gold', null, 'bless', 'pods'),
  ryehound: D('run', .66, 'steel', 'bite', null, 'gun'), pretzelhound: D('run', .66, 'gold', null, 'howl', 'gun'), briochehound: D('run', .66, 'white', null, 'plate', 'gun'),
  platedrye: D('run', .7, 'steel', 'bite', null, 'pods'), platedpretzel: D('run', .7, 'gold', null, 'howl', 'pods'), platedbrioche: D('run', .7, 'cyan', null, 'plate', 'gun'),
  messrat: D('crawl', .62, 'violet', null, 'curse', 'gun'), ratking: D('crawl', .62, 'violet', 'bite', 'curse', 'gun'), hedgehog: D('crawl', .62, 'green', 'spines', null, 'pods'),
  roasthog: D('crawl', .62, 'fire', 'spines', null, 'pods'), hermit: D('crawl', .62, 'green', null, 'mend', 'mortar'), rocketcrab: D('crawl', .64, 'fire', null, 'mend', 'pods'),
  toad: D('hop', .66, 'green', null, 'mend', 'mortar'), toadking: D('hop', .72, 'gold', null, 'mend', 'laser'), snapper: D('stand', .7, 'steel', null, 'plate', 'gun'),
  trufflesnake: D('stand', .66, 'sick', null, 'spores', 'mortar'), jackalope: D('fly', .6, 'green', null, 'mend', 'laser'), potato: D('roll', .74, 'fire', null, 'cheer', 'mortar'),
  leechpod: D('fly', .62, 'blood', 'drain', null, 'laser'), scrambler: D('crawl', .62, 'sick', null, 'jam', 'arc'), gunner: D('fly', .6, 'violet', 'shoot', null, 'gun'),
  queen: D('buzz', .62, 'gold', 'dive', null, 'pods'), moth: D('flap', .62, 'ice', null, 'frost', 'laser'),
  mother: D('hover', .62, 'green', null, 'mend', 'mortar'), jelly: D('hover', .6, 'green', 'spit', 'mend', 'mortar'), thing: D('hover', .62, 'violet', null, 'mend', 'laser'),
  aspic: D('hover', .62, 'steel', 'shoot', null, 'gun'), popimp: D('hover', .6, 'gold', 'lob', null, 'pods'), larder: D('walk', .68, 'fire', 'slam', 'cheer', 'gun'),
  potatodumpling: D('hover', .62, 'volt', null, 'charge', 'arc'), sparkling: D('hover', .62, 'volt', null, 'charge', 'arc'), clockmoth: D('flap', .64, 'volt', null, 'siphon', 'laser'),
  scrounger: D('roll', .66, 'volt', null, 'magnet', 'arc'), thundercock: D('walk', .7, 'volt', 'shock', null, 'arc'), autochef: D('walk', .74, 'fire', 'slam', 'steam', 'mortar'),
};

/** The drones that a pack brings to battle: spirits first, then the rarest, never more than three. */
export function escort(items) {
  const spirit = i => ITEMS[i.id].solo === 'spirit', rank = i => RANK.indexOf(ITEMS[i.id].rarity);
  return items.filter(i => DRONES[i.id]).sort((a, b) => spirit(b) - spirit(a) || rank(b) - rank(a) || a.uid - b.uid).slice(0, ESCORT);
}
