// Paths for gear that travels across the shop screen, as keyframes for element.animate().
// A path ends where the element lies. Its start is given from there: `dx` and `dy` in pixels, `scale`, and `turn` in degrees.
const pose = (x, y, turn, w, ht = w) => ({ transform: `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${w.toFixed(3)},${ht.toFixed(3)}) rotate(${turn.toFixed(1)}deg)` });
const ease = u => u * u * (3 - 2 * u);
const BACK = .34; // speed left after a bounce

/** Thrown: up by `lift`, over, down, and two small bounces unless `stop` is set. Returns the keyframes, their length and the moment it lands, in milliseconds. */
export function toss({ dx, dy, scale = 1, turn = 0 }, { lift = 70, spin = 24, pull = 7500, stop = false } = {}) {
  const top = Math.min(dy, 0) - lift - Math.abs(dx) * .06 * (lift > 0), way = dx > 0 ? -1 : 1, tilt = stop ? 0 : 6 * way * Math.min(1, spin / 24);
  const up = Math.sqrt(2 * (dy - top) / pull), down = Math.sqrt(2 * -top / pull) || .001, land = up + down;
  const hops = [land, land + 2 * BACK * down, land + 2 * (BACK + BACK * BACK) * down], end = stop ? land : hops[2];
  const times = [...Array.from({ length: 41 }, (_, i) => end * i / 40), ...(stop ? [] : hops.slice(0, 2))].sort((a, b) => a - b);
  const frames = times.map(t => {
    const u = Math.min(1, t / land), e = ease(u);
    if (t < land) {
      const far = t - up;
      return { offset: t / end, ...pose(dx * (1 - u * .96), top + pull * far * far / 2, turn * (1 - e) + tilt * e + spin * way * Math.sin(Math.PI * u), (scale + (1 - scale) * e) * (1 + .14 * Math.sin(Math.PI * u) * Math.min(1, lift / 40))) };
    }
    const k = t < hops[1] ? 0 : 1, v = pull * down * BACK ** (k + 1), s = t - hops[k], rest = 1 - (t - land) / (end - land);
    const flat = .13 * BACK ** k * Math.exp(-s / .035) * rest; // it gives a little where it hits
    return { offset: t / end, ...pose(dx * .04 * rest, -Math.max(0, v * s - pull * s * s / 2) + flat * 20, tilt * rest * Math.cos((1 - rest) * 5), 1 + flat * .5, 1 - flat) };
  });
  frames[frames.length - 1] = { offset: 1, ...pose(0, 0, 0, 1) };
  return { frames, ms: end * 1000, land: land * 1000 };
}

/** Straight there, quick at first. */
export const slide = ({ dx, dy, scale = 1, turn = 0 }, ms = 190) => ({ frames: [{ ...pose(dx, dy, turn, scale), easing: 'cubic-bezier(.2,.8,.25,1)' }, pose(0, 0, 0, 1)], ms, land: ms });

/** Out of the hand and into its slots: a short way, then a small press. */
export const press = ({ dx, dy, scale = 1, turn = 0 }) => ({ frames: [{ ...pose(dx, dy, turn, scale * 1.07), easing: 'ease-in' }, { offset: .5, ...pose(0, 0, 0, .965) }, pose(0, 0, 0, 1)], ms: 170, land: 85 });

/** Out of nothing. */
export const pop = () => ({ frames: [{ ...pose(0, 0, -8, .2), opacity: 0 }, { offset: .6, ...pose(0, 0, 2, 1.12), opacity: 1 }, pose(0, 0, 0, 1)], ms: 300, land: 180 });
