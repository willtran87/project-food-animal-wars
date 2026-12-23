// How large the two mechs are in the picture. The bars above, the buttons below and the racks in the corners leave some room, and the
// mechs should fill it, whatever they are and whatever they carry. The racks take no more of it than the packs need.
import { COLS, ROWS, cellsOf, isBag, shape } from '../core/grid.js';

export const ZOOM = [.86, 1.4]; // the smallest and the largest picture; 1 is the one the stage was built for
const CLEAR = 1.18; // up to this zoom an outer foot may stand behind a rack: large mechs are worth more than whole feet

/** points: the outline of both mechs at zoom 1, in stage units from the middle of the window: x to the right, y up; low: it is about as high as the racks.
 *  room: how far up and down the free part of the window goes, and how far to the side; feet: the same for what is low.
 *  Returns the zoom, and how far to move the picture up so that the mechs stand in the middle of the free part. */
export function fill(points, { up, down, side, feet }) {
  let top = -Infinity, bottom = Infinity, wide = 1, stance = 1;
  for (const { x, y, low } of points) { top = Math.max(top, y); bottom = Math.min(bottom, y); wide = Math.max(wide, Math.abs(x)); if (low) stance = Math.max(stance, Math.abs(x)); }
  const clear = Math.max(CLEAR, feet / stance);
  const zoom = Math.max(ZOOM[0], Math.min(ZOOM[1], (up + down) / (top - bottom), side / wide, clear));
  return { zoom, lift: (up - down) / 2 - zoom * (top + bottom) / 2 };
}

const WAYS = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, -1, 0], [0, 1, 1], [0, 1, -1], [1, 0, 1], [1, 0, -1]];
const SAMPLES = 400; // so many points of a shape are looked at: a mech has half a million
const outlines = new WeakMap();
/** The outermost points of a shape in a few directions: enough to know how much room it takes, however it is turned. */
export function outline(geometry) {
  if (outlines.has(geometry)) return outlines.get(geometry);
  const at = geometry.attributes.position, step = Math.max(1, Math.floor(at.count / SAMPLES)), n = WAYS.length, far = new Float64Array(2 * n).fill(-Infinity), who = new Int32Array(2 * n);
  for (let i = 0; i < at.count; i += step) {
    const x = at.getX(i), y = at.getY(i), z = at.getZ(i);
    for (let k = 0; k < n; k++) { const w = WAYS[k], d = x * w[0] + y * w[1] + z * w[2]; if (d > far[k]) { far[k] = d; who[k] = i; } if (-d > far[n + k]) { far[n + k] = -d; who[n + k] = i; } }
  }
  const all = [...new Set(who)].map(i => [at.getX(i), at.getY(i), at.getZ(i)]);
  outlines.set(geometry, all);
  return all;
}

const RACK = { w: 368, h: 288, cell: 56 }; // how large the racks and their slots may get, in stage units
/** The part of the grid that a pack uses: its racks, and the slots its arcs run through. */
export function used(items) {
  const on = c => c.x >= 0 && c.y >= 0 && c.x < COLS && c.y < ROWS;
  const cells = items.flatMap(it => { const s = shape(it.id, it.r), at = c => ({ x: it.x + c.x, y: it.y + c.y }); return [...cellsOf(it), ...isBag(it) ? [] : [...s.arcs.flat(), ...s.zone].map(at)]; }).filter(on);
  const x = cells.map(c => c.x), y = cells.map(c => c.y), x0 = Math.min(...x), y0 = Math.min(...y);
  return { x0, y0, w: Math.max(...x) - x0 + 1, h: Math.max(...y) - y0 + 1 };
}
/** The largest slot, in pixels, with which both packs fit into the room there is for each. An item looks as big on one side as on the other. */
export const slotFor = (parts, room = RACK) => Math.floor(Math.min(room.cell, ...parts.flatMap(p => [room.w / p.w, room.h / p.h])));
