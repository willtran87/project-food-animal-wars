// Small synthesised effects. Nothing is loaded, and nothing plays until the first click.
let ctx, master, field, to, lastAt = {}; // to: where the sound that is being made goes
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
  o.connect(g).connect(to);
  o.start(t); o.stop(t + len);
}
function noise(len, freq, vol = .3, q = 1, delay = 0) {
  const t = ctx.currentTime + delay, n = Math.floor(ctx.sampleRate * len), buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = buf; f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q; g.gain.value = vol;
  s.connect(f).connect(g).connect(to);
  s.start(t);
}
/** Noise whose colour moves: from one frequency to the next, all in equal times. swell: it comes and goes instead of starting at once. */
function sweep(type, len, path, vol, { q = .7, delay = 0, swell = false } = {}) {
  const t = ctx.currentTime + delay, n = Math.floor(ctx.sampleRate * len), buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (swell ? Math.sin(Math.PI * i / n) ** 2 : (1 - i / n) ** 2);
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = buf; f.type = type; f.Q.value = q; g.gain.value = vol;
  f.frequency.setValueAtTime(path[0], t); path.slice(1).forEach((hz, i) => f.frequency.exponentialRampToValueAtTime(hz, t + len * (i + 1) / (path.length - 1)));
  s.connect(f).connect(g).connect(to);
  s.start(t);
}
const blast = (len, from, down, vol, delay) => sweep('lowpass', len, [from, down], vol, { delay });
const whoosh = (len, low, high, vol) => sweep('bandpass', len, [low, high, low * 1.3], vol, { q: 1.1, swell: true });
const thud = (f, len, vol, delay) => tone('sine', f, f * .35, len, vol, delay);
/** A plate that is struck. Its overtones are no multiples of each other, that is what makes it metal. */
const metal = (f, len, vol, delay) => [1, 1.47, 2.09, 2.76, 3.9].forEach((r, i) => tone(i % 2 ? 'sine' : 'triangle', f * r, f * r * .985, len * (1 - i * .15), vol / (1 + i * .7), delay));

// The battle. x: how heavy it is, from 0 to 1
const ARMS = {
  shot: x => { noise(.03, 3800, .8, .8); blast(.18 + .2 * x, 5200 - 2200 * x, 320 - 60 * x, 1.3 - .3 * x); thud(170 - 70 * x, .18 + .14 * x, 1); },
  lob: x => { thud(230 - 70 * x, .2 + .1 * x, .9); tone('sine', 340, 120, .15, .3); blast(.2, 1500, 200, .7); },
  bolt: x => { tone('sawtooth', 1500 - 500 * x, 170, .2, .26); tone('square', 2300, 260, .13, .1); blast(.1, 6000, 900, .35); thud(140, .12, .45); },
  frost: () => { blast(.34, 7500, 2400, .45); noise(.3, 5200, .3, 2); tone('sine', 1900, 2600, .16, .09); thud(120, .12, .4); },
  bow: () => { tone('triangle', 240, 150, .22, .6); noise(.05, 2600, .4, 2); whoosh(.2, 900, 2200, .5); },
  toss: x => { whoosh(.26 + .1 * x, 420, 1500, .9); tone('sawtooth', 70, 110, .12, .2); },
  swing: x => { whoosh(.2 + .14 * x, 380, 1900 - 700 * x, 1); tone('sawtooth', 62, 96, .16, .22); },
  motor: x => { tone('sawtooth', 130 - 30 * x, 190, .34, .3); tone('square', 97, 140, .34, .15); noise(.3, 3100, .4, 1.5); },
  hit: x => { blast(.14 + .26 * x, 3000, 150, .55 + .4 * x); thud(130 - 40 * x, .14 + .2 * x, .7 + .3 * x); metal(430 - 170 * x, .12 + .14 * x, .15); },
  clash: x => { metal(530 - 240 * x, .2 + .25 * x, .26 + .12 * x); blast(.07 + .1 * x, 5200, 700, .6); thud(125 - 45 * x, .14 + .16 * x, .7 + .3 * x); },
  block: x => { metal(900 - 200 * x, .3 + .15 * x, .24); noise(.04, 4200, .4); thud(190 - 50 * x, .1 + .06 * x, .45); },
  crit: () => { blast(.5, 2400, 90, 1); thud(85, .5, 1); metal(300, .5, .18); },
  miss: () => whoosh(.2, 900, 3000, .5),
  heal: () => { tone('sine', 520, 780, .16, .26); tone('sine', 780, 1170, .18, .17, .07); },
  stun: () => { tone('square', 1200, 300, .2, .18); tone('square', 900, 200, .22, .15, .03); noise(.2, 5000, .25, 3); },
  zap: () => { noise(.06, 4400, 1, 2); tone('sawtooth', 1900, 480, .06, .2); },
  melt: () => { tone('sawtooth', 110, 55, .9, .4); tone('sawtooth', 116, 58, .9, .35); blast(.9, 1200, 120, .6); },
  // what is no weapon: src/mech/voices.js, deed()
  munch: () => { noise(.05, 1900, 1.4, 1.3); noise(.06, 1250, 1.3, 1.2, .085); tone('triangle', 200, 110, .07, .3, .085); },
  sip: () => { tone('sine', 310, 620, .09, .38); tone('sine', 430, 900, .08, .3, .1); },
  whirr: () => { for (const t of [0, .045, .09]) noise(.02, 3300, 1.5, 4, t); tone('triangle', 640, 860, .08, .36, .09); },
  peep: () => { tone('sine', 1500, 2150, .06, .29); tone('sine', 1950, 2700, .07, .25, .085); },
  clank: () => { metal(760, .11, .2); noise(.04, 1200, 1.1, 1.2); },
  wreck: () => {
    blast(1.2, 2600, 60, 1); thud(72, 1, 1); metal(190, .9, .26); blast(.8, 900, 70, .7, .4); thud(55, .5, .8, .42);
    for (let i = 0; i < 8; i++) metal(280 + Math.random() * 520, .12, .1, .3 + i * .12 + Math.random() * .05); // pieces come down
  },
};

// What each pilot has to say when it is picked on the title screen
const PILOTS = {
  toast: () => { noise(.04, 1800, .7, 2); tone('triangle', 170, 430, .1, .5); tone('sine', 2093, 2090, .8, .34, .1); tone('sine', 5640, 5630, .3, .08, .1); }, // it pops up, and dings
  berry: () => { blast(.1, 900, 180, 1.4); blast(.1, 1000, 180, 1.4, .12); tone('sine', 2000, 3100, .1, .5, .22); tone('sine', 2500, 1700, .14, .45, .33); }, // two beats of its wings and a squeak
  sushi: () => [0, .19].forEach((t, i) => { tone('sawtooth', 350 + i * 40, 200, .15, .5, t); tone('triangle', 520, 300, .13, .45, t); noise(.12, 900, .7, 2, t); }), // arf, arf
  gecko: () => { sweep('lowpass', .42, [300, 3200, 500], .9, { swell: true }); tone('square', 900, 1350, .06, .16, .1); tone('square', 1150, 760, .1, .16, .2); }, // a flame, and "geck-o"
  hare: () => { tone('sine', 230, 640, .15, .55); tone('sine', 640, 360, .13, .4, .15); tone('square', 1400, 1400, .05, .1, .3); tone('square', 1760, 1760, .07, .1, .37); }, // a spring, and its radio
  boar: () => [0, .2].forEach(t => { tone('sawtooth', 118, 66, .16, .5, t); noise(.15, 380, 1, 1, t); }), // two snorts
  eel: () => { for (let i = 0; i < 4; i++) noise(.05, 4400 - i * 500, .8, 2, i * .06); tone('sawtooth', 1900, 260, .2, .2); tone('sine', 380, 900, .22, .34, .08); },
};
const FX = {
  pilot: id => PILOTS[id]?.(),
  flip: () => { noise(.06, 2300, .95, 1); noise(.06, 3300, .6, 1.2, .04); }, // a sheet of paper turned over
  rack: () => { noise(.05, 900, .8); tone('triangle', 190, 85, .13, .55); metal(620, .18, .1, .015); }, // it is put down in front of you
  pick: () => tone('triangle', 420, 640, .06, .2),
  drop: () => { noise(.08, 700, .4); tone('triangle', 240, 150, .08, .25); },
  bad: () => tone('square', 150, 110, .12, .12),
  turn: () => tone('triangle', 520, 700, .05, .15),
  buy: () => { tone('square', 880, 880, .05, .08); tone('square', 1320, 1320, .09, .08, .05); },
  sell: () => { tone('square', 990, 990, .05, .08); tone('square', 660, 660, .1, .08, .05); },
  roll: () => { for (let i = 0; i < 4; i++) noise(.04, 1400 + i * 300, .25, 3, i * .045); },
  fuse: () => { [392, 523, 659, 784].forEach((f, i) => tone('triangle', f, f, .22, .2, i * .08)); noise(.3, 2600, .12, 2, .1); },
  win: () => [523, 659, 784, 1047].forEach((f, i) => tone('square', f, f, .2, .1, i * .11)),
  lose: () => [330, 277, 220, 165].forEach((f, i) => tone('triangle', f, f * .97, .28, .22, i * .15)),
  land: () => { noise(.1, 260, .5); tone('triangle', 150, 80, .09, .28); },
  grind: () => { tone('sawtooth', 74, 52, .6, .16); for (let i = 0; i < 9; i++) noise(.07, 420 + (i % 3) * 330, .42, 1.6, i * .062); },
  coin: () => tone('triangle', 1650 + Math.random() * 500, 1500, .07, .07),
  chain: () => { for (let i = 0; i < 3; i++) noise(.03, 3600 - i * 500, .16, 5, i * .05); },
  click: () => { tone('square', 700, 560, .04, .16); noise(.02, 2600, .4, 2); },
  chirp: size => { const f = 1500 / Math.sqrt(size); tone('sine', f, f * 1.5, .07, .13); tone('sine', f * 1.25, f * 1.8, .08, .1, .09); },
  squeak: () => { tone('sine', 2100, 3300, .07, .13); tone('sine', 2500, 1700, .11, .11, .08); },
  nibble: () => noise(.03, 2600 + Math.random() * 900, .09, 4),
  rip: () => { for (let i = 0; i < 13; i++) noise(.075, 1500 + i * 190 + Math.random() * 500, .2 + .02 * i, .9, i * .034 + Math.random() * .012); },
  tape: () => { noise(.05, 2900, .22, 2.2); noise(.03, 900, .2, 1, .03); },
  stamp: () => { noise(.09, 300, 1.2); tone('triangle', 130, 70, .12, .65); },
  burn: () => { for (let i = 0; i < 9; i++) noise(.05, 700 + Math.random() * 2400, .22 - i * .015, 1.6, i * .055 + Math.random() * .03); },
  lamp: () => { noise(.03, 1700, .3, 3); tone('triangle', 170, 60, .14, .2); },
  drape: () => { noise(.3, 800, .2, .7); noise(.26, 1500, .1, .8, .07); },
  rustle: () => { noise(.06, 2300, .1, 1.1); noise(.07, 3100, .08, 1.3, .05); },
  gulp: () => { tone('sine', 300, 130, .1, .2); tone('sine', 170, 330, .07, .12, .1); },
};
/** How much louder or softer than written above. Measured against the music, about as an ear hears it: what you do yourself is above its loud moments, what only goes on in the room stays around or below them. */
const LEVEL = {
  pick: 1.6, drop: 2.1, bad: 2.6, turn: 1.7, buy: 2.3, sell: 2.1, roll: 4, fuse: 1.3, land: 3, grind: 2, gulp: 1.5, flip: .5,
  coin: 1.5, chain: 3, rustle: 2.2, nibble: 2.5, rip: 1.3, tape: 2.5, burn: 2.8, lamp: 2.8, drape: 2, win: 1.3, lose: 1.3,
};
const levels = {};
function level(name) {
  if (!LEVEL[name]) return master;
  if (!levels[name]) { levels[name] = ctx.createGain(); levels[name].gain.value = LEVEL[name]; levels[name].connect(master); }
  return levels[name];
}
/** The battle has a channel of its own, loud enough for the music. A compressor keeps many blows at once from becoming too loud. side: your mech stands on the left. */
function stand(side) {
  if (!field) {
    const press = ctx.createDynamicsCompressor(), gain = ctx.createGain();
    press.threshold.value = -16; press.ratio.value = 6; press.attack.value = .002; press.release.value = .14; gain.gain.value = 1;
    press.connect(gain).connect(master);
    field = [-.4, .4, 0].map(p => { const pan = ctx.createStereoPanner(); pan.pan.value = p; pan.connect(press); return pan; });
  }
  return field[side ?? 2];
}
/** x: for some sounds, how big or heavy it is. side: whose it is in a battle. */
export function sfx(name, x = 1, side) {
  if (!ctx || !audio.volume || document.hidden) return; // a sleeping engine would keep it all, and play it at once on waking
  const now = performance.now();
  const who = name + (side ?? '');
  if (now - (lastAt[who] || 0) < 45) return; // busy fights stay readable
  lastAt[who] = now;
  to = ARMS[name] ? stand(side) : level(name);
  (ARMS[name] || FX[name])?.(x);
}
