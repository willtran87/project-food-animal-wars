// Small synthesised effects. Nothing is loaded, and nothing plays until the first click.
let ctx, master, lastAt = {};
export const audio = { volume: .5 };

export function setVolume(v) { audio.volume = v; if (master) master.gain.value = v * .5; }

function ready() {
  if (!ctx) {
    ctx = new AudioContext();
    master = ctx.createGain();
    master.gain.value = audio.volume * .5;
    master.connect(ctx.destination);
  }
  if (ctx.state === 'suspended' && !document.hidden) ctx.resume();
  return ctx;
}
addEventListener('pointerdown', ready, { once: true });
document.addEventListener?.('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });

function tone(type, f0, f1, len, vol = .3, delay = 0) {
  const t = ctx.currentTime + delay, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type;
  o.frequency.setValueAtTime(f0, t);
  o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + len);
  g.gain.setValueAtTime(vol, t);
  g.gain.exponentialRampToValueAtTime(.001, t + len);
  o.connect(g).connect(master);
  o.start(t); o.stop(t + len);
}
function noise(len, freq, vol = .3, q = 1, delay = 0) {
  const t = ctx.currentTime + delay, n = Math.floor(ctx.sampleRate * len), buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = buf; f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q; g.gain.value = vol;
  s.connect(f).connect(g).connect(master);
  s.start(t);
}

const FX = {
  pick: () => tone('triangle', 420, 640, .06, .2),
  drop: () => { noise(.08, 700, .4); tone('triangle', 240, 150, .08, .25); },
  bad: () => tone('square', 150, 110, .12, .12),
  turn: () => tone('triangle', 520, 700, .05, .15),
  buy: () => { tone('square', 880, 880, .05, .08); tone('square', 1320, 1320, .09, .08, .05); },
  sell: () => { tone('square', 990, 990, .05, .08); tone('square', 660, 660, .1, .08, .05); },
  roll: () => { for (let i = 0; i < 4; i++) noise(.04, 1400 + i * 300, .25, 3, i * .045); },
  fuse: () => { [392, 523, 659, 784].forEach((f, i) => tone('triangle', f, f, .22, .2, i * .08)); noise(.3, 2600, .12, 2, .1); },
  melee: () => { noise(.09, 1900, .35, 1.4); tone('sawtooth', 190, 70, .09, .16); },
  ranged: () => { tone('square', 640, 120, .09, .13); noise(.07, 900, .3); },
  crit: () => { noise(.16, 1200, .5); tone('sawtooth', 320, 60, .2, .24); },
  miss: () => noise(.1, 3200, .1, .7),
  block: () => tone('triangle', 900, 500, .07, .18),
  heal: () => tone('sine', 520, 780, .14, .12),
  stun: () => { tone('square', 1200, 300, .2, .08); tone('square', 900, 200, .22, .07, .03); },
  melt: () => { tone('sawtooth', 110, 55, .9, .3); tone('sawtooth', 116, 58, .9, .25); },
  win: () => [523, 659, 784, 1047].forEach((f, i) => tone('square', f, f, .2, .1, i * .11)),
  lose: () => [330, 277, 220, 165].forEach((f, i) => tone('triangle', f, f * .97, .28, .22, i * .15)),
  land: () => { noise(.1, 260, .5); tone('triangle', 150, 80, .09, .28); },
  grind: () => { tone('sawtooth', 74, 52, .6, .16); for (let i = 0; i < 9; i++) noise(.07, 420 + (i % 3) * 330, .42, 1.6, i * .062); },
  coin: () => tone('triangle', 1650 + Math.random() * 500, 1500, .07, .07),
  chain: () => { for (let i = 0; i < 3; i++) noise(.03, 3600 - i * 500, .16, 5, i * .05); },
  click: () => tone('square', 700, 560, .04, .08),
  chirp: size => { const f = 1500 / Math.sqrt(size); tone('sine', f, f * 1.5, .07, .13); tone('sine', f * 1.25, f * 1.8, .08, .1, .09); },
  squeak: () => { tone('sine', 2100, 3300, .07, .13); tone('sine', 2500, 1700, .11, .11, .08); },
  nibble: () => noise(.03, 2600 + Math.random() * 900, .09, 4),
  zap: () => { noise(.05, 4400, .12, 3); tone('sawtooth', 1900, 480, .05, .035); },
  rip: () => { for (let i = 0; i < 13; i++) noise(.075, 1500 + i * 190 + Math.random() * 500, .2 + .02 * i, .9, i * .034 + Math.random() * .012); },
  tape: () => { noise(.05, 2900, .22, 2.2); noise(.03, 900, .2, 1, .03); },
  stamp: () => { noise(.07, 300, .55); tone('triangle', 130, 70, .09, .3); },
  burn: () => { for (let i = 0; i < 9; i++) noise(.05, 700 + Math.random() * 2400, .22 - i * .015, 1.6, i * .055 + Math.random() * .03); },
  lamp: () => { noise(.03, 1700, .3, 3); tone('triangle', 170, 60, .14, .2); },
  drape: () => { noise(.3, 800, .2, .7); noise(.26, 1500, .1, .8, .07); },
  rustle: () => { noise(.06, 2300, .1, 1.1); noise(.07, 3100, .08, 1.3, .05); },
  gulp: () => { tone('sine', 300, 130, .1, .2); tone('sine', 170, 330, .07, .12, .1); },
};
export function sfx(name, x = 1) {
  if (!ctx || !audio.volume || document.hidden) return; // a sleeping engine would keep it all, and play it at once on waking
  const now = performance.now();
  if (now - (lastAt[name] || 0) < 45) return; // busy fights stay readable
  lastAt[name] = now;
  FX[name]?.(x);
}
