// Pictures of items, icons and pilots. Items and icons are smooth renders that match the 3D mechs, each in a file of its own.
// Pilots are pixel art, enlarged with hard edges; the browser then scales them smoothly, so pixels stay even at any window size.
import { ICONS } from '../data/atlas.js';
import { FRAME, POSES } from '../data/poses.js';
import { shape } from '../core/grid.js';

const img = {};

const load = (key, src) => new Promise((ok, no) => {
  const i = new Image();
  i.onload = () => { img[key] = i; ok(); };
  i.onerror = () => no(new Error(`Could not load ${src}`));
  i.src = src;
});

export const SKINS = {
  toast: ['toast', 'butterback', 'cinder'], berry: ['berry', 'bramble', 'hare'], sushi: ['sushi', 'maki'],
};

export async function loadArt() {
  document.head.append(Object.assign(document.createElement('style'), { textContent: ICONS.map(name => `.ic-${name}{background-image:url(assets/mechs/pack/icon-${name}.webp)}`).join('\n') }));
  await Promise.all(Object.values(SKINS).flat().map(s => load(s, `assets/pilots/${s}.png`)));
}

/** The picture of an item at a rotation. Each rotation was lit separately in Blender. */
export const itemUrl = (id, r = 0) => `assets/mechs/pack/${id}-${r}.webp`;

export function itemImg(id, r, cell) {
  const s = shape(id, r), el = new Image();
  el.src = itemUrl(id, r);
  el.draggable = false;
  el.alt = '';
  el.style.cssText = `width:${s.w * cell}px;height:${s.h * cell}px`;
  return el;
}

/** Animated pilot on its own canvas. */
export class PilotView {
  constructor(skin, facing = 0, size = FRAME * 2) {
    this.skin = skin; this.facing = facing; this.t = Math.random() * 3; this.act = null; this.dead = false;
    this.el = document.createElement('canvas');
    this.el.width = this.el.height = FRAME * 3;
    this.el.className = 'pilot';
    this.el.style.width = this.el.style.height = size + 'px';
    this.g = this.el.getContext('2d');
    this.last = '';
    this.draw('idle0');
  }
  play(act, len) {
    if (this.dead) return;
    if (this.act?.name === 'attack' && act === 'hurt' && this.act.t < this.act.len * .6) return;
    this.act = { name: act, t: 0, len };
  }
  tick(dt, still) {
    this.t += dt;
    let pose = still ? 'idle0' : 'idle' + [0, 1, 2, 3][Math.floor(this.t / .22) % 4];
    if (this.dead) pose = 'down';
    else if (this.act) {
      const k = (this.act.t += dt) / this.act.len;
      if (k >= 1) this.act = null;
      else pose = this.act.name === 'hurt' ? 'hurt' : k < .28 ? 'wind' : k < .66 ? 'strike' : 'follow';
    }
    this.draw(pose);
  }
  draw(pose) {
    if (pose === this.last) return;
    this.last = pose;
    const g = this.g, n = this.el.width;
    g.imageSmoothingEnabled = false;
    g.clearRect(0, 0, n, n);
    g.drawImage(img[this.skin], POSES.indexOf(pose) * FRAME, this.facing * FRAME, FRAME, FRAME, 0, 0, n, n);
  }
}
