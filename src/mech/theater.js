// The 3D arena as the game uses it: made once, filled while the player packs, and on screen only during a battle.
import { worn } from '../core/grid.js';
import { fit } from '../ui/dom.js';
import { Arena } from './arena.js';
import { MechBattle } from './battle3d.js';
import { FRAMES } from './frames.js';
import { turn } from './gate.js';
import { createView } from './render.js';
import { placeOf } from './places.js';
import { escort } from './roster.js';

let arena, canvas, opening;

async function open(frames, place) {
  const view = createView(42), maps = await view.reflections();
  await turn();
  arena = new Arena(frames, place, view, maps);
  canvas = view.renderer.domElement;
  size();
}

function size() { fit(); arena?.resize(Math.min(innerWidth / 1600, innerHeight / 900)); }
addEventListener('resize', size);

/** Load whatever these two builds need and don't have yet. The round decides where they meet. */
export async function prepare(mine, foe) {
  await turn();
  const frames = [mine.cls, foe.cls], place = placeOf(mine.round);
  if (!arena) await (opening ??= open(frames, place).finally(() => { opening = null; }));
  const current = arena;
  try {
    await current.ready;
    await current.prepare(frames, [mine, foe].flatMap(b => [...worn(b.items), ...escort(b.items)]).map(i => i.id), place);
  } catch (e) { // give the graphics card back, so that the next try starts clean
    if (arena === current) { arena.view.renderer.dispose(); arena.view.renderer.forceContextLoss(); arena = null; }
    throw e;
  }
}

/** Explain a slow first visit in the element that `el()` returns. Returns a function that stops. */
export const progress = el => arena?.view.progress(el);

/** A battle of the game in the arena. `prepare` must have finished for the same two builds. */
export class Showdown extends MechBattle {
  constructor(app, foe, seed, done) {
    super(app, { ...foe, name: FRAMES[foe.cls].foe }, seed, b => { this.el.classList.remove('live'); done(b); }, arena);
  }
  mount() {
    this.arena.calm = this.app.settings.still;
    document.body.prepend(canvas); document.body.classList.add('fighting');
    size();
    super.mount();
    this.el.classList.add('mech');
    this.ready = setTimeout(() => this.start(), this.app.settings.still ? 200 : 900); // a moment to see who is fighting
  }
  unmount() { clearTimeout(this.ready); super.unmount(); canvas.remove(); document.body.classList.remove('fighting'); }
}
