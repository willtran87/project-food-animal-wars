// What every spirit and critter does as a drone beside its mech. No DOM and no 3D, so it can be tested on its own.
import { ITEMS } from '../data/items.js';

export const ESCORT = 3; // drones a mech can have with it
const RANK = 'crelgu';

/**
 * gait: how it moves. In the air: fly, hover (pods), flap (birds), buzz (insects). On the ground: run, walk, crawl, hop, stand.
 * low: whether that is on the ground. size: its scale. hue: the colour of its light. hit: how its damage reaches the opponent. aid: what is seen of the rest of its work.
 */
const LOW = ['run', 'walk', 'crawl', 'hop', 'stand'];
const D = (gait, size, hue, hit, aid = null) => ({ gait, low: LOW.includes(gait), size, hue, hit, aid });
export const DRONES = {
  otter: D('fly', .62, 'cyan', null, 'tend'), koi: D('fly', .68, 'cyan', null, 'mark'), heron: D('flap', .62, 'gold', null, 'bless'),
  dumplet: D('hover', .5, 'green', null, 'mend'), dumpling: D('hover', .6, 'green', null, 'mend'), bloodling: D('hover', .6, 'blood', 'drain', 'cheer'),
  ironling: D('hover', .6, 'fire', null, 'plate'), mochi: D('hover', .6, 'pink', null, 'mend'), steamling: D('hover', .62, 'white', null, 'steam'),
  kingling: D('hover', .7, 'gold', null, 'plate'), fondue: D('hover', .66, 'gold', null, 'mend'), beetling: D('hover', .6, 'violet', null, 'cheer'),
  chililing: D('hover', .6, 'fire', null, 'mend'), greensling: D('hover', .6, 'green', null, 'cheer'), shroomling: D('hover', .6, 'sick', null, 'spores'),
  goldencrust: D('hover', .6, 'gold', null, 'plate'), wildberry: D('hover', .6, 'blood', null, 'mend'), deepsea: D('hover', .6, 'white', null, 'mend'),
  firecracker: D('hover', .6, 'fire', null, 'mend'), travellersum: D('hover', .6, 'green', null, 'mend'), blacktruffle: D('hover', .6, 'sick', null, 'spores'),
  devilegg: D('hover', .6, 'fire', null, 'cheer'), centuryegg: D('hover', .6, 'violet', null, 'curse'), teaegg: D('hover', .6, 'gold', null, 'cheer'), brineegg: D('hover', .6, 'cyan', null, 'cheer'),
  cockatrice: D('walk', .68, 'fire', 'flame'), centurycock: D('walk', .68, 'sick', 'flame', 'curse'), teacock: D('walk', .68, 'sick', 'flame'),
  brinecock: D('walk', .68, 'cyan', 'flame', 'plate'), charcoalcock: D('walk', .7, 'fire', 'flame'), frozencock: D('walk', .7, 'ice', 'flame'),
  armoredcock: D('walk', .72, 'fire', 'flame'), orchardcock: D('walk', .7, 'green', 'flame', 'cheer'), mochicock: D('walk', .7, 'pink', 'flame', 'cheer'),
  ridercock: D('walk', .72, 'fire', 'flame', 'mend'), fatcock: D('walk', .74, 'fire', 'flame', 'cheer'),
  rotisserie: D('flap', .62, 'fire', 'dive'), ragingrotisserie: D('flap', .66, 'fire', 'dive'), magpie: D('flap', .58, 'cyan', null, 'bless'),
  crow: D('flap', .6, 'violet', null, 'bless'), feastbird: D('flap', .64, 'gold', null, 'bless'),
  ryehound: D('run', .66, 'steel', 'bite'), pretzelhound: D('run', .66, 'gold', null, 'howl'), briochehound: D('run', .66, 'white', null, 'plate'),
  platedrye: D('run', .7, 'steel', 'bite'), platedpretzel: D('run', .7, 'gold', null, 'howl'), platedbrioche: D('run', .7, 'cyan', null, 'plate'),
  messrat: D('crawl', .62, 'violet', null, 'curse'), ratking: D('crawl', .62, 'violet', 'bite', 'curse'), hedgehog: D('crawl', .62, 'green', 'spines'),
  roasthog: D('crawl', .62, 'fire', 'spines'), hermit: D('crawl', .62, 'green', null, 'mend'), rocketcrab: D('crawl', .64, 'fire', null, 'mend'),
  toad: D('hop', .66, 'green', null, 'mend'), toadking: D('hop', .72, 'gold', null, 'mend'), snapper: D('stand', .7, 'steel', null, 'plate'),
  trufflesnake: D('stand', .66, 'sick', null, 'spores'), jackalope: D('fly', .6, 'green', null, 'mend'), potato: D('stand', .74, 'fire', null, 'cheer'),
  leechpod: D('fly', .62, 'blood', 'drain'), scrambler: D('crawl', .62, 'sick', null, 'jam'), gunner: D('fly', .6, 'violet', 'shoot'),
  queen: D('buzz', .62, 'gold', 'dive'), moth: D('flap', .62, 'ice', null, 'frost'),
  mother: D('hover', .62, 'green', null, 'mend'), jelly: D('hover', .6, 'green', 'spit', 'mend'), thing: D('hover', .62, 'violet', null, 'mend'),
  aspic: D('hover', .62, 'steel', 'shoot'), popimp: D('hover', .6, 'gold', 'lob'), larder: D('walk', .68, 'fire', 'bite', 'cheer'),
};

/** The drones that a pack brings to battle: spirits first, then the rarest, never more than three. */
export function escort(items) {
  const spirit = i => ITEMS[i.id].solo === 'spirit', rank = i => RANK.indexOf(ITEMS[i.id].rarity);
  return items.filter(i => DRONES[i.id]).sort((a, b) => spirit(b) - spirit(a) || rank(b) - rank(a) || a.uid - b.uid).slice(0, ESCORT);
}
