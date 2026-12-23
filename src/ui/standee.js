// The pilot in the shop: the cut-out from the title screen on its card foot. PilotView (art.js) decides what it feels, this shows
// it in paper: a new picture ten times a second, the card turned round when something happens behind it, and its flames, steam or
// sparks. Nothing of this moves with "Reduce motion" on.
import { PilotView } from './art.js';
import { Puppet, unpack } from './theatre.js';
import { h } from './dom.js';

const SIZE = 330, SHEETS = ['foot', 'flame', 'curl', 'gas', 'flake', 'wave', 'note', 'drop', 'bolt', 'burst'];
const LEFT = { back0: 'idle0', back1: 'idle1' }; // over its shoulder is where the racks are: it turns round instead

export class Standee {
  constructor(id) {
    this.mind = new PilotView(id, 0, SIZE).settle();
    this.pup = new Puppet(id);
    this.stick = this.pup.dress(SIZE, 0, 4);
    this.el = h('div.standee', h('i.foot'), this.stick);
    this.clock = 0; this.n = Math.floor(Math.random() * 50); this.heat = 0; this.air = 0; this.age = 0;
    unpack([], SHEETS).catch(() => {}); // a missing picture leaves a gap
    this.pup.warmUp(['back0', 'back1', 'up0', 'up1', 'ahead0', 'ahead1', 'wince', 'sleep0', 'sleep1']).catch(() => {});
    this.pup.pause();
  }
  play(name, len) { this.mind.play(name, len); this.heat = name === 'cheer' || name === 'attack' ? 1 : .3; if (name === 'cheer') this.air = 1; }
  /** One jump for joy: you bought something. */
  hop() { this.air = Math.max(this.air, .5); }
  set look(v) { this.mind.look = v; }
  set asleep(v) { this.mind.asleep = v; }
  get asleep() { return this.mind.asleep; }

  tick(dt, still) {
    this.mind.tick(dt, still);
    if (still) { if (!this.still) this.pup.pause(); this.still = true; this.air = 0; return; }
    this.still = false;
    if ((this.clock += dt) < .1) return;
    this.clock = Math.min(.1, this.clock - .1); this.n++;
    if (++this.age > 14 && this.age % 2) this.pup.study(); // not while the shelves are being filled
    const pose = this.mind.last, left = pose in LEFT, hop = this.air > 0 ? Math.abs(Math.sin(this.air * Math.PI * 2)) * 15 : 0;
    this.air = Math.max(0, this.air - .11); this.heat = Math.max(0, this.heat - .05);
    this.pup.stand(this.n, left ? LEFT[pose] : pose, left ? -1 : 1, { heat: this.heat, y: -hop, turn: this.asleep ? 2.5 : 1.1 * Math.sin(this.n * .16) });
  }
}
