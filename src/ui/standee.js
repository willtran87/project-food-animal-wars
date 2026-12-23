// The pilot in the shop: the cut-out from the title screen, on the platter that the backdrop has for it. PilotView (art.js) decides what it feels, this shows
// it in paper: a new picture ten times a second, the card turned round when something happens behind it, and its flames, steam or
// sparks. Nothing of this moves with "Reduce motion" on.
import { PilotView } from './art.js';
import { Puppet, unpack } from './theatre.js';
import { h } from './dom.js';
import { FRAME } from '../data/poses.js';

const MOODS = ['heart', 'star', 'alarm', 'broke', 'sweat', 'tune', 'hungry']; // as they lie in assets/title/moods.webp
const GROW = [.35, .85, 1.14, 1], SHRINK = [1.1, .7, .3];
export const PLACE = { x: 309, y: 572 }; // the corner of its picture in the shop: its feet come down in the middle of the platter
const SIZE = 330, DOWN = 4, SHEETS = ['flame', 'curl', 'gas', 'flake', 'wave', 'note', 'drop', 'bolt', 'burst'];
const LEFT = { back0: 'idle0', back1: 'idle1' }; // over its shoulder is where the racks are: it turns round instead

/** Where a pilot with this outline stands in the shop, for walk(). */
export const spot = ({ x0, x1, y1 }) => { const k = SIZE / FRAME; return { x: PLACE.x + (x0 + x1) / 2 * k, y: PLACE.y + DOWN + y1 * k, k }; };

export class Standee {
  constructor(id) {
    this.mind = new PilotView(id, 0, SIZE).settle();
    this.pup = new Puppet(id);
    this.stick = this.pup.dress(SIZE, 0, DOWN);
    this.word = h('div.bubble', { hidden: true }, h('i')); this.said = 0; this.beats = 0;
    this.el = h('div.standee', this.stick, this.word);
    this.clock = 0; this.n = Math.floor(Math.random() * 50); this.heat = 0; this.air = 0; this.age = 0;
    unpack([], SHEETS).catch(() => {}); // a missing picture leaves a gap
    this.pup.warmUp(['back0', 'back1', 'up0', 'up1', 'ahead0', 'ahead1', 'wince', 'sleep0', 'sleep1']).catch(() => {});
    this.pup.pause();
  }
  play(name, len) { this.mind.play(name, len); this.heat = name === 'cheer' || name === 'attack' ? 1 : .3; if (name === 'cheer') this.air = 1; }
  /** A bubble with a picture, for so many beats of a tenth of a second. */
  say(mood, beats = 15) {
    if (this.still !== false) return;
    this.word.firstChild.style.backgroundPosition = `${MOODS.indexOf(mood) / (MOODS.length - 1) * 100}% 0`;
    this.said = this.word.hidden ? 0 : GROW.length - 2; this.beats = beats; // one that is there only changes its picture
    this.think();
  }
  think() {
    if (this.said >= this.beats) { this.word.hidden = true; return; }
    this.word.style.transform = `scale(${SHRINK[this.said - this.beats + SHRINK.length] ?? GROW[this.said] ?? 1}) rotate(${this.said >> 2 & 1 ? 2 : -2}deg)`;
    this.word.hidden = false; this.said++;
  }
  /** One jump for joy: you bought something. */
  hop() { this.air = Math.max(this.air, .5); }
  set look(v) { this.mind.look = v; }
  set asleep(v) { this.mind.asleep = v; }
  get asleep() { return this.mind.asleep; }

  tick(dt, still) {
    this.mind.tick(dt, still);
    if (still) { if (!this.still) this.pup.pause(); this.still = true; this.air = 0; this.word.hidden = true; return; }
    this.still = false;
    if ((this.clock += dt) < .1) return;
    this.clock = Math.min(.1, this.clock - .1); this.n++;
    if (++this.age > 14 && this.age % 2) this.pup.study(); // not while the shelves are being filled
    if (!this.word.hidden) this.think();
    const pose = this.mind.last, left = pose in LEFT, hop = this.air > 0 ? Math.abs(Math.sin(this.air * Math.PI * 2)) * 15 : 0;
    this.air = Math.max(0, this.air - .11); this.heat = Math.max(0, this.heat - .05);
    this.pup.stand(this.n, left ? LEFT[pose] : pose, left ? -1 : 1, { heat: this.heat, y: -hop, turn: this.asleep ? 2.5 : 1.1 * Math.sin(this.n * .16) });
  }
}
