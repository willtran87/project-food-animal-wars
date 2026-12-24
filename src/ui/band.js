// The band: a toy piano, an accordion, a tuba and a drummer. They play the jaunty tune of the title, sit together after hours in the shop,
// and bring the heavy machines for the battle. They have a word on how it went, and see off whoever's run is over. All of it is synthesised from the scores in scores.js, once, in a worker of its own (see
// music.js), so whatever moves on the screen never waits for it.
import { SCORES, CHORDS, bars, lengthOf } from './scores.js';

const hertz = note => 440 * 2 ** ((note - 69) / 12);

// ------------------------------------------------------------------ the instruments
const SIZE = 2048;
/** One wave of a sound with these overtones. */
const wave = over => { const w = new Float32Array(SIZE + 1); over.forEach((v, k) => { for (let i = 0; i <= SIZE; i++) w[i] += v * Math.sin(2 * Math.PI * (k + 1) * i / SIZE); }); return w; };
const SINE = wave([1]), REED = wave([1, .7, .5, .42, .28, .2, .12, .08]), WIND = wave([1, .04, .42, .03, .2, .02, .08]), BRASS = wave([1, .85, .7, .45, .3, .18, .1]), TUBA = wave([1, .5, .32, .16, .08]),
  GRIT = wave(Array.from({ length: 16 }, (_, k) => (k % 2 ? .62 : 1) / (k + 1) ** .85));

/** Everybody plays onto one round tape: what rings on past its end is heard at its beginning, so the loop has no joint. */
function band(rate, tape) {
  const n = tape.left.length;
  const seat = pan => [Math.cos((pan + 1) * Math.PI / 4), Math.sin((pan + 1) * Math.PI / 4)];
  const SEATS = { toy: seat(-.25), reed: seat(.35), low: seat(0), wind: seat(.12), brass: seat(-.1), bell: seat(-.45), drum: seat(.15), near: seat(-.35), far: seat(.4) };
  /** One voice: up in `rise` seconds, then either ringing out or held until the end. */
  const voice = (w, f, t, long, vol, [l, r], { rise = .004, held = false, bend = f } = {}) => {
    if (f > rate * .47) return; // too high for this tape
    const from = Math.round(t * rate), count = Math.round(long * rate), up = rise * rate, off = .05 * rate, fade = Math.exp(Math.log(.0015) / count), slide = (bend / f) ** (1 / count);
    let at = 0, step = f * SIZE / rate, ring = 1;
    for (let i = 0; i < count; i++) {
      const p = at | 0, x = w[p] + (w[p + 1] - w[p]) * (at - p), v = vol * Math.min(1, i / up) * (held ? Math.min(1, (count - i) / off) : ring) * x, q = (from + i) % n;
      tape.left[q] += v * l; tape.right[q] += v * r;
      ring *= fade; step *= slide; at += step; if (at >= SIZE) at -= SIZE;
    }
  };
  /** Brushed noise; low, high: what is left of it, in hertz. */
  const brush = (low, high, t, long, vol, [l, r] = SEATS.drum) => {
    const from = Math.round(t * rate), count = Math.round(long * rate), fade = Math.exp(Math.log(.0015) / count), a = 1 - Math.exp(-2 * Math.PI * high / rate), b = 1 - Math.exp(-2 * Math.PI * low / rate);
    let one = 0, two = 0, ring = 1;
    for (let i = 0; i < count; i++) {
      one += a * (Math.random() * 2 - 1 - one); two += b * (one - two);
      const v = vol * ring * (one - two), q = (from + i) % n;
      tape.left[q] += v * l; tape.right[q] += v * r; ring *= fade;
    }
  };
  return {
    toy(t, note, long, vol) { const f = hertz(note); [[1, 1, 1.1], [2.01, .3, .6], [4.1, .2, .16], [6.6, .09, .07]].forEach(([k, v, ring]) => voice(SINE, f * k, t, ring, vol * v, SEATS.toy, { rise: .002 })); },
    bell(t, note, long, vol) { const f = hertz(note); voice(SINE, f, t, 1.5, vol, SEATS.bell, { rise: .002 }); voice(SINE, f * 2.76, t, .5, vol * .3, SEATS.bell, { rise: .002 }); },
    reed(t, note, long, vol) { for (const k of [.9965, 1.0035]) voice(REED, hertz(note) * k, t, long, vol, SEATS.reed, { rise: .018, held: true }); },
    wind(t, note, long, vol) { voice(WIND, hertz(note), t, long, vol, SEATS.wind, { rise: .03, held: true }); },
    brass(t, note, long, vol) { for (const k of [.998, 1.002]) voice(BRASS, hertz(note) * k, t, long, vol, SEATS.brass, { rise: .035, held: true }); },
    tuba(t, note, long, vol) { voice(TUBA, hertz(note), t, long, vol, SEATS.low, { rise: .014 }); },
    // after hours
    tine(t, note, long, vol) { const f = hertz(note); [[1, 1, 2.1], [2.003, .14, 1.1], [4.02, .1, .3], [9.1, .025, .05]].forEach(([k, v, ring]) => voice(SINE, f * k, t, ring, vol * v, SEATS.toy, { rise: .004 })); },
    pad(t, note, long, vol) { voice(WIND, hertz(note) * .998, t, long, vol, SEATS.near, { rise: .35, held: true }); voice(WIND, hertz(note) * 1.002, t, long, vol, SEATS.far, { rise: .35, held: true }); },
    bass(t, note, long, vol) { voice(TUBA, hertz(note), t, long, vol, SEATS.low, { rise: .02 }); voice(SINE, hertz(note), t, long * 1.3, vol * .6, SEATS.low, { rise: .02 }); },
    sweep(t, long, vol) { brush(1800, 5200, t, long, vol); },
    // the machines
    grit(t, note, long, vol) { voice(GRIT, hertz(note) * .996, t, long, vol, SEATS.near, { rise: .003, held: true }); voice(GRIT, hertz(note) * 1.004, t, long, vol, SEATS.far, { rise: .003, held: true }); voice(SINE, hertz(note), t, long, vol, SEATS.low, { rise: .004, held: true }); },
    stomp(t, vol) { voice(SINE, 118, t, .3, vol, SEATS.low, { bend: 36 }); brush(60, 900, t, .06, vol * .9, SEATS.low); },
    anvil(t, vol, f) { [[1, 1, .34], [2.76, .55, .22], [5.4, .3, .12], [8.93, .16, .06]].forEach(([k, v, ring]) => voice(SINE, f * k, t, ring, vol * v, SEATS.far, { rise: .001 })); brush(2500, 8000, t, .04, vol * 1.4, SEATS.far); },
    kick(t, vol) { voice(SINE, 125, t, .16, vol, SEATS.drum, { bend: 48 }); },
    snare(t, vol) { brush(900, 4500, t, .12, vol * 1.6); voice(SINE, 210, t, .07, vol * .3, SEATS.drum, { bend: 150 }); },
    hat(t, vol) { brush(6000, 14000, t, .05, vol * 1.6); },
    crash(t, vol) { brush(4500, 13000, t, 1.1, vol * 1.5); },
    block(t, vol, f = 980) { voice(SINE, f, t, .07, vol, SEATS.toy, { rise: .001 }); voice(SINE, f * 2.4, t, .03, vol * .4, SEATS.toy, { rise: .001 }); },
    whistle(t, from, to, long, vol) { voice(SINE, from, t, long, vol, SEATS.wind, { rise: .04, held: true, bend: to }); },
  };
}

// ------------------------------------------------------------------ how they play
// b: the instruments. part, k: which bar of which part. t: when an eighth of this bar begins. chord: of the first or second half. beat: in seconds.
/** The notes of the tune in a bar: note, when, how many seconds, and 1 on a beat that counts. */
const sung = (part, k, t, up = 0) => { let e = 0; return bars(part)[k].flatMap(({ note, long }) => { const from = e; e += long; return note === null ? [] : [{ note: note + up, at: t(from), secs: t(e) - t(from), loud: from % 4 ? .8 : 1 }]; }); };

function theatre(b, { part, k, t, chord, two, beat }) {
  const march = part.band === 'march', full = part.band === 'all';
  let e = 0;
  for (const { note, long } of bars(part)[k]) {
    const secs = t(e + long) - t(e), loud = e % 4 ? .8 : 1;
    if (note !== null) {
      if (march) { b.brass(t(e), note - 12, secs * .92, .066 * loud); b.reed(t(e), note, secs * .8, .022 * loud); }
      else b.toy(t(e), note, secs, .2 * loud);
      if (part.band === 'duo') b.wind(t(e), note - 12, secs * .85, .05 * loud);
      if (full) { b.wind(t(e), note, secs * .85, .036 * loud); if (e % 4 === 0) b.bell(t(e), note + 12, secs, .05); }
    }
    e += long;
  }
  for (const half of [0, 1]) { // oom-pah, or left-right-left-right
    const [low, ...rest] = chord(half), s = half * 4, fifth = low + (low > 40 ? -5 : 7);
    b.tuba(t(s), half && !two ? fifth : low, .42, .3);
    if (march) b.tuba(t(s + 2), low, .3, .13);
    for (const note of rest) b.reed(t(s + 2), note, march ? .1 : .17, .034);
    if (full) for (const note of rest) b.reed(t(s + 3), note, .09, .018);
    b.kick(t(s), march ? .3 : .2);
    b.snare(t(s + 2), march ? .15 : .085);
    if (march) { b.snare(t(s + 3), .07); if (k % 2 && half) for (let i = 0; i < 4; i++) b.snare(t(6) + i * beat / 4, .05 + i * .02); } else for (const i of [1, 3]) b.hat(t(s + i), .05);
  }
  if (!k) b.crash(t(0), .07);
  if (part.band === 'toy' && k % 4 === 1) { b.block(t(6), .12); b.block(t(7), .1, 1240); }
  if (part.band === 'toy' && k % 4 === 3 && k < 7) { b.block(t(6), .12, 1240); b.block(t(7), .1, 820); }
  if (part.band === 'duo' && k === 1) b.whistle(t(6), 700, 1500, .42, .05);
  if (part.band === 'duo' && k === 3) b.whistle(t(6), 1500, 620, .42, .05);
}

function afterHours(b, { part, k, t, chord, two, next }) {
  for (const { note, at, secs, loud } of sung(part, k, t)) {
    b.tine(at, note, secs, .19 * loud);
    if (part.band === 'duo') b.pad(at, note - 12, secs, .035 * loud);
  }
  for (const half of [0, 1]) {
    const [low, ...rest] = chord(half), s = half * 4;
    if (!half || two) for (const note of rest) b.pad(t(s), note - 12, t(two ? s + 4 : 8) - t(s), .017);
    b.bass(t(s), half && !two ? low + (low > 40 ? -5 : 7) : low, half ? .7 : 1.1, half ? .12 : .17);
    rest.slice(half).forEach((note, i) => b.tine(t(s + (half ? 3 : 2)) + i * .012, note, 1, .032)); // a chord laid down after the beat
    b.sweep(t(s), .42, .05); b.sweep(t(s + 2), .16, .17);
    for (const i of [1, 3]) b.hat(t(s + i), .06);
  }
  if (k % 2) b.bass(t(7), next[0] - 1, .3, .09); // on tiptoe into the next bar
  if (part.band === 'rest' && k % 4 === 0) { b.block(t(3), .05); b.block(t(6), .04, 1240); } // somebody taps on a crate
}

function machines(b, { part, k, t, chord, up, beat, fast }) {
  const toy = part.band === 'toy', all = part.band === 'all', call = part.band === 'call';
  for (const { note, at, secs, loud } of sung(part, k, t, up)) {
    if (toy) { b.toy(at, note, secs, .26 * loud); b.bell(at, note + 12, secs, .05 * loud); b.wind(at, note - 12, secs * .9, .065 * loud); } // the toy theatre, seen from below
    else { b.brass(at, note - 12, secs * .92, .07 * loud); b.brass(at, note - 24, secs * .92, .05 * loud); b.reed(at, note, secs * .85, (all ? .032 : .018) * loud); }
    if (all) b.bell(at, note, secs, .035 * loud);
  }
  const RUN = [0, 0, 12, 0, 0, 7, 0, 12]; // the engine: up an octave, up a fifth, and back
  for (let e = 0; e < 8; e++) {
    const [low, ...rest] = chord(e >> 2), root = (low > 38 ? low - 12 : low) + up, long = t(1) - t(0);
    if (fast) for (const half of [0, 1]) b.grit(t(e) + half * beat / 4, root + (half ? 0 : RUN[e]), long * .4, e % 4 || half ? .052 : .07);
    else b.grit(t(e), root + RUN[e], long * (toy ? .4 : .72), e % 4 ? .058 : .078);
    if (e === 3 || e === 6) for (const note of rest) b.reed(t(e), note + up, .12, call || all ? .03 : .022); // steam
    b.hat(t(e), e % 2 ? .09 : .14); if (fast) b.hat(t(e) + beat / 4, .08);
  }
  for (const e of fast ? [0, 2, 4, 6] : toy ? [0, 5] : [0, 3, 4]) b.stomp(t(e), e % 4 ? .42 : .62);
  const steel = (e, i) => hertz(chord(e >> 2)[i] + 12 + up); // the anvils belong to the chord
  for (const e of [2, 6]) { b.snare(t(e), toy ? .28 : .46); if (!toy) b.anvil(t(e), .13, steel(e, e === 2 ? 2 : 1)); }
  if (k % 2 && !toy) b.anvil(t(7), .09, steel(7, 3));
  if (k % 4 === 3) for (let i = 0; i < 4; i++) b.snare(t(6) + (i + .5) * beat / 4, .14 + i * .06);
  if (k === 7) for (let i = 0; i < 4; i++) b.stomp(t(4) + i * beat / 2, .3 + i * .08); // into the next part
  if (!k) b.crash(t(0), .24);
  if (fast && k % 2 === 0) { b.whistle(t(0), 520, 1040, beat * 2, .022); b.whistle(t(4), 1040, 520, beat * 2, .022); } // the siren
}

/** Passed: once round with everybody, and a full stop. */
function hurrah(b, bar) {
  const { part, k, t, chord } = bar;
  if (k < 3) return encore(b, bar);
  if (k > 3) return; // it rings out
  for (const { note, at, secs, loud } of sung(part, k, t)) { b.toy(at, note, secs, .22 * loud); b.bell(at, note, secs, .06); b.brass(at, note - 12, secs * .8, .07 * loud); }
  const [low, ...rest] = chord(0);
  for (const e of [0, 4]) { b.tuba(t(e), low, .5, .34); b.kick(t(e), .34); b.snare(t(e), .16); for (const note of rest) b.reed(t(e), note, e ? .5 : .22, .04); }
  b.crash(t(4), .11);
}
/** Failed: the accordion lets its shoulders hang, and the tuba sits down. */
function alas(b, { part, k, t, chord, two }) {
  for (const { note, at, secs, loud } of sung(part, k, t)) { b.reed(at, note, secs * .92, .06 * loud); b.wind(at, note - 12, secs * .92, .07 * loud); }
  if (k > 2) return;
  for (const half of k < 2 ? [0, 1] : [0]) { const [low, ...rest] = chord(half); b.tuba(t(half * 4), half && !two ? low - 5 : low, .5, .3); for (const note of rest) b.reed(t(half * 4 + 2), note, .16, .026); }
  if (k < 2) return;
  b.whistle(t(1), 330, 196, .8, .07); b.tuba(t(4), 33, .7, .34); b.stomp(t(4), .3);
}
/** The whole band, with more brass than the title. */
function encore(b, bar) {
  const { part, k, t } = bar;
  theatre(b, bar);
  if (part.band === 'march') return;
  for (const { note, at, secs, loud } of sung(part, k, t)) { b.brass(at, note - 12, secs * .8, .045 * loud); if (secs > .4) b.bell(at, note + 12, secs, .035); }
  if (k === 4) b.crash(t(0), .06);
}
/** Its spring is weak: it wavers, drags at the end of a line, and some teeth of the comb are gone. */
function musicBox(b, { part, k, t, bar, all, chord, beat }) {
  const flat = .16 * Math.sin(2 * Math.PI * 3 * bar / all);
  sung(part, k, t).forEach(({ note, at, secs, loud }, i) => {
    const drag = k % 4 === 3 ? .1 * beat * (i + 1) : 0;
    if (secs < 1 && (bar * 5 + i * 3) % 13 === 8) return b.block(at + drag, .05, 1900); // only the click is left
    b.tine(at + drag, note + 12 + flat, secs, .15 * loud);
    if (loud === 1) b.tine(at + drag + .02, note + flat - .06, secs, .06);
  });
  const [low, , ...rest] = chord(0);
  for (const note of rest) b.pad(t(0), note - 12, t(8) - t(0), k % 2 ? .009 : .014);
  b.tine(t(0), low + 12 + flat, 1, .07);
  for (let e = 0; e < 8; e++) b.hat(t(e), e % 2 ? .022 : .035); // the works go round
}
const PLAY = { title: theatre, shop: afterHours, battle: machines, meltdown: machines, passed: hurrah, failed: alas, encore, musicbox: musicBox };

/** A small wooden hall around the band: a few echoes that feed themselves. */
function hall(tape, rate) {
  const { left, right } = tape, n = left.length, lead = Math.round(rate * .9), dry = new Float32Array(n);
  for (let i = 0; i < n; i++) dry[i] = (left[i] + right[i]) * .5;
  [[left, 0], [right, 23]].forEach(([side, wider]) => {
    const walls = [1116, 1277, 1422, 1617].map(d => ({ line: new Float32Array(Math.round((d + wider) * rate / 44100)), at: 0, dull: 0 }));
    for (let i = -lead; i < n; i++) { // it starts early, with the end of the tape, so the hall already rings when the tune begins
      const x = dry[(i + n) % n];
      let sum = 0;
      for (const w of walls) { const y = w.line[w.at]; w.dull += .55 * (y - w.dull); w.line[w.at] = x + w.dull * .66; if (++w.at === w.line.length) w.at = 0; sum += y; }
      if (i >= 0) side[i] += sum * .055;
    }
  });
}

/** Lets the band play a score once. What is heard in the game is this recording. half: seconds of half a bar, a good moment to change to another tune. */
export function record(name = 'title', rate = SCORES[name].rate) {
  const score = SCORES[name], { parts, bpm, swing, up, press, level, once = false, bars: size = 8 } = score, beat = 60 / bpm, all = parts.length * size;
  const n = Math.round(lengthOf(score) * rate), tape = { left: new Float32Array(n), right: new Float32Array(n) }, b = band(rate, tape);
  const chordsOf = bar => parts[Math.floor(bar / size) % parts.length].chords.split('|')[bar % size].trim().split(' ');
  for (let bar = 0; bar < all; bar++) {
    const names = chordsOf(bar);
    PLAY[name](b, { part: parts[Math.floor(bar / size)], k: bar % size, bar, all, up, beat, fast: name === 'meltdown', two: names.length > 1, chord: half => CHORDS[names[half] || names[0]], next: CHORDS[chordsOf(bar + 1)[0]],
      t: e => (bar * 4 + (e >> 1) + (e % 2 ? swing : 0)) * beat });
  }
  hall(tape, rate);
  const sides = [tape.left, tape.right], power = () => Math.sqrt(sides.reduce((sum, side) => sum + side.reduce((a, x) => a + x * x, 0), 0) / n / 2);
  const squeeze = level ? press / 3 / power() : 1.15; // loud moments are pressed, not cut off
  for (const side of sides) for (let i = 0; i < n; i++) side[i] = Math.tanh(side[i] * squeeze);
  if (level) { const k = level / power(); for (const side of sides) for (let i = 0; i < n; i++) side[i] *= k; }
  return { ...tape, rate, once, half: beat * 2 };
}

if (typeof WorkerGlobalScope !== 'undefined') { const tape = record(self.name); postMessage(tape, [tape.left.buffer, tape.right.buffer]); close(); }
