// A pilot who has the stage alone, on the end screen and in the photo of a battle report.
import { FRAME } from '../data/poses.js';
import { h } from './dom.js';
import { Puppet, canvas } from './theatre.js';

/** A pilot whose card can be folded at the waist, towards the audience. */
export class Soloist {
  /** x, floor: where it stands; wide, high, most: how large it may be. */
  constructor(id, { x = 800, floor = 648, wide = 460, high = 372, most = 1.9 } = {}) {
    this.pup = new Puppet(id);
    const { box } = this.pup, k = Math.min(most, wide / (box.x1 - box.x0), high / (box.y1 - box.y0)), size = FRAME * k;
    this.crease = Math.round(FRAME * 2 * (box.y0 + (box.y1 - box.y0) * .54) / FRAME);
    const at = `left:${x - (box.x0 + box.x1) / 2 * k}px;top:${floor - box.y1 * k}px;width:${size}px`;
    this.halves = [0, 1].map(() => { const [el, g] = canvas(FRAME * 2); el.style.cssText = `${at};transform-origin:50% ${this.crease / FRAME * 50}%`; return { el, g }; });
    this.el = h('div.soloist', { 'aria-hidden': 'true' }, h('i.base'), ...this.halves.map(p => p.el));
    this.show('idle0');
  }
  /** The pictures with closed eyes and raised arms. */
  async learn() {
    const pic = Object.assign(new Image(), { src: `assets/pilots/${this.pup.id}-bench.webp` });
    await pic.decode();
    this.pup.view.moods = pic;
    for (const pose of ['cheer0', 'cheer1', 'blink', 'sleep0', 'idle0']) this.pup.show(pose);
    this.key = '';
  }
  /** deg: how far it is folded. The flap turns out of the light, and the print is worn off along the crease. */
  show(pose, deg = 0) {
    const key = `${pose} ${deg > 0}`, n = FRAME * 2, y = this.crease, { style } = this.halves[1].el;
    style.transform = deg ? `perspective(560px) rotateX(${-deg}deg)` : '';
    style.filter = deg ? `brightness(${(1 - deg / 460).toFixed(2)})` : '';
    if (this.key === key) return;
    this.key = key;
    this.pup.show(pose);
    this.halves.forEach(({ g }, i) => {
      g.clearRect(0, 0, n, n);
      if (i) g.drawImage(this.pup.el, 0, 0, n, y + 1, 0, 0, n, y + 1); else g.drawImage(this.pup.el, 0, y, n, n - y, 0, y, n, n - y);
      if (!deg) return;
      g.globalCompositeOperation = 'source-atop';
      const shade = g.createLinearGradient(0, y, 0, i ? y - 150 : y + 90);
      shade.addColorStop(0, i ? '#0f1a1d00' : '#0f1a1d9e'); shade.addColorStop(1, i ? '#0f1a1d3d' : '#0f1a1d00');
      g.fillStyle = shade; g.fillRect(0, 0, n, n);
      g.fillStyle = '#efe3c28c'; g.fillRect(0, i ? y - 3 : y, n, i ? 4 : 2);
      g.globalCompositeOperation = 'source-over';
    });
  }
}
