// The numbers and words that rise from a fight, and how they keep out of each other's way. Late in a run twenty things can happen in a
// second: small gains of one kind become one number, and everything else looks for the free place nearest to where it belongs.
export const RISE = 54; // pixels from where one comes up to where it fades
const TALL = .86; // the height of a line, as a share of its size
const GAP = 6; // pixels between two of them, side by side
const TOGETHER = .3; // seconds in which gains of one kind still join
const NEAR = 110; // and pixels

/** How far one has risen after the share k of its life: quickly at first. */
export const rise = k => RISE * (1 - (1 - k) ** 2);

/** Whether a new one at a touches f now or later. All of them rise along the same curve, the older one ahead, so the distance between two only
    shrinks to that of their places: what it is now and what it is in the end tell everything. */
export function meet(a, f) {
  if (Math.abs(a.x - f.x) >= (a.wide + f.wide) / 2 + GAP) return false;
  const gap = (a.size + f.size) / 2 * TALL, end = a.y - f.y, now = end + rise(f.t / f.life);
  return Math.min(now, end) < gap && Math.max(now, end) > -gap;
}

/** Where to look, the nearest first. Sideways is better than up or down: the eye reads a row more easily than a pile. */
const PLACES = [];
for (let dx = -240; dx <= 240; dx += 24) for (let dy = -120; dy <= 120; dy += 20) PLACES.push([dx, dy, Math.hypot(dx, dy * 1.3)]);
PLACES.sort((a, b) => a[2] - b[2]);

/** The free place for `one` nearest to its x and y, inside room { left, right, top, bottom }. If there is none, the place where the fewest are in the way. */
export function place(floats, one, room) {
  const inside = (v, a, b) => Math.max(a, Math.min(b, v)), half = one.wide / 2;
  let best = null, least = Infinity;
  for (const [dx, dy] of PLACES) {
    const at = { x: inside(one.x + dx, room.left + half, room.right - half), y: inside(one.y + dy, room.top, room.bottom) };
    const hits = floats.reduce((n, f) => n + meet({ ...one, ...at }, f), 0);
    if (hits < least) { best = at; least = hits; }
    if (!hits) break;
  }
  return best;
}

/** The number that a new one of this kind, coming from p, can be added to. */
export const partner = (floats, kind, p) => floats.find(f => f.kind === kind && f.t < TOGETHER && Math.hypot(f.from.x - p.x, f.from.y - p.y) < NEAR);
