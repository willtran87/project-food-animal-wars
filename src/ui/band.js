// The band of the title screen: a toy piano, an accordion, a tuba and a drummer play a jaunty tune for a toy theatre. The middle
// part is a grim little march, for the mechs behind the paper. All of it is synthesised from the score below, once, in a worker of
// its own (see music.js), so the dance on the stage never waits for it.
const BPM = 116, BEAT = 60 / BPM, SWING = .62; // the first half of a beat is the longer one

/** Four parts of eight bars. Notes are name:length in eighths, eight to a bar; r is a rest. Two chords share a bar. */
export const TUNE = [
  { band: 'toy', chords: 'C | C | A7 | A7 | D7 | G7 | C Am | Dm G7',
    song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | G5:3 E5:1 C5:2 r:2 | A4:1 C#5:1 E5:1 A5:2 G5:1 E5:2 | C#5:3 E5:1 A4:2 r:2 | F#5:1 r:1 A5:1 F#5:1 D5:2 C5:2 | B4:1 D5:1 F5:1 E5:2 D5:1 B4:2 | C5:2 E5:1 C5:1 A4:2 C5:2 | D5:1 E5:1 F5:1 F#5:1 G5:2 r:2' },
  { band: 'duo', chords: 'C | C | A7 | A7 | D7 | G7 | C F | C G7',
    song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | G5:1 A5:1 G5:1 E5:1 C5:2 r:2 | A4:1 C#5:1 E5:1 A5:2 G5:1 E5:2 | C#5:1 E5:1 G5:1 E5:1 A4:2 r:2 | F#5:1 r:1 A5:1 F#5:1 D5:2 C5:2 | B4:1 D5:1 G5:1 F5:2 D5:1 B4:2 | C5:1 E5:1 G5:1 E5:1 A5:2 F5:2 | E5:1 r:1 G4:1 r:1 C5:2 r:2' },
  { band: 'march', chords: 'Am | E7 | Am | E7 | F | C | D7 | G7',
    song: 'A4:3 B4:1 C5:2 E5:2 | D5:3 C5:1 B4:2 G#4:2 | A4:1 C5:1 E5:1 A5:3 G#5:1 A5:1 | B5:3 A5:1 G#5:2 E5:2 | A5:2 F5:1 A5:1 C6:2 A5:2 | G5:2 E5:1 G5:1 C6:2 G5:2 | F#5:1 G5:1 A5:1 F#5:2 D5:1 E5:1 F#5:1 | G5:1 F5:1 D5:1 B4:1 G4:2 r:2' },
  { band: 'all', chords: 'C | C | A7 | A7 | D7 | G7 | C F | C G7',
    song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | G5:3 E5:1 C5:1 E5:1 G5:2 | A4:1 C#5:1 E5:1 A5:2 G5:1 E5:2 | C#5:3 E5:1 A4:1 C#5:1 E5:2 | F#5:1 r:1 A5:1 F#5:1 D5:2 C5:2 | B4:1 D5:1 F5:1 G5:2 F5:1 D5:2 | E5:1 G5:1 C6:1 A5:2 F5:1 A5:2 | G5:1 r:1 E5:1 r:1 C5:2 r:2' },
];
export const CHORDS = { C: [36, 60, 64, 67], F: [41, 60, 65, 69], Am: [45, 60, 64, 69], Dm: [38, 62, 65, 69], A7: [45, 61, 64, 67], D7: [38, 60, 62, 66], E7: [40, 59, 62, 68], G7: [43, 59, 62, 65] }; // bass first
const LETTER = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
/** 'C#5' as a number: 60 is the C in the middle of a piano. */
export const pitch = name => LETTER[name[0]] + (name.includes('#') ? 1 : 0) + 12 * (Number(name.at(-1)) + 1);
export const bars = part => part.song.split('|').map(b => b.trim().split(' ').map(n => { const [name, long] = n.split(':'); return { note: name === 'r' ? null : pitch(name), long: Number(long) }; }));

export const LOOP = TUNE.length * 8 * 4 * BEAT; // seconds
const hertz = note => 440 * 2 ** ((note - 69) / 12);
const when = (bar, eighth) => (bar * 4 + (eighth >> 1) + (eighth % 2 ? SWING : 0)) * BEAT;

// ------------------------------------------------------------------ the instruments
const SIZE = 2048;
/** One wave of a sound with these overtones. */
const wave = over => { const w = new Float32Array(SIZE + 1); over.forEach((v, k) => { for (let i = 0; i <= SIZE; i++) w[i] += v * Math.sin(2 * Math.PI * (k + 1) * i / SIZE); }); return w; };
const SINE = wave([1]), REED = wave([1, .7, .5, .42, .28, .2, .12, .08]), WIND = wave([1, .04, .42, .03, .2, .02, .08]), BRASS = wave([1, .85, .7, .45, .3, .18, .1]), TUBA = wave([1, .5, .32, .16, .08]);

/** Everybody plays onto one round tape: what rings on past its end is heard at its beginning, so the loop has no joint. */
function band(rate, tape) {
  const n = tape.left.length;
  const seat = pan => [Math.cos((pan + 1) * Math.PI / 4), Math.sin((pan + 1) * Math.PI / 4)];
  const SEATS = { toy: seat(-.25), reed: seat(.35), low: seat(0), wind: seat(.12), brass: seat(-.1), bell: seat(-.45), drum: seat(.15) };
  /** One voice: up in `rise` seconds, then either ringing out or held until the end. */
  const voice = (w, f, t, long, vol, [l, r], { rise = .004, held = false, bend = f } = {}) => {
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
    kick(t, vol) { voice(SINE, 125, t, .16, vol, SEATS.drum, { bend: 48 }); },
    snare(t, vol) { brush(900, 4500, t, .12, vol * 1.6); voice(SINE, 210, t, .07, vol * .3, SEATS.drum, { bend: 150 }); },
    hat(t, vol) { brush(6000, 14000, t, .05, vol * 1.6); },
    crash(t, vol) { brush(4500, 13000, t, 1.1, vol * 1.5); },
    block(t, vol, f = 980) { voice(SINE, f, t, .07, vol, SEATS.toy, { rise: .001 }); voice(SINE, f * 2.4, t, .03, vol * .4, SEATS.toy, { rise: .001 }); },
    whistle(t, from, to, long, vol) { voice(SINE, from, t, long, vol, SEATS.wind, { rise: .04, held: true, bend: to }); },
  };
}

/** Bar n of the tune. */
function play(b, n) {
  const part = TUNE[n >> 3], k = n % 8, march = part.band === 'march', full = part.band === 'all', t = e => when(n, e);
  const chords = part.chords.split('|')[k].trim().split(' '), chord = half => CHORDS[chords[half] || chords[0]];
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
    b.tuba(t(s), half && !chords[1] ? fifth : low, .42, .3);
    if (march) b.tuba(t(s + 2), low, .3, .13);
    for (const note of rest) b.reed(t(s + 2), note, march ? .1 : .17, .034);
    if (full) for (const note of rest) b.reed(t(s + 3), note, .09, .018);
    b.kick(t(s), march ? .3 : .2);
    b.snare(t(s + 2), march ? .15 : .085);
    if (march) { b.snare(t(s + 3), .07); if (k % 2 && half) for (let i = 0; i < 4; i++) b.snare(t(6) + i * BEAT / 4, .05 + i * .02); } else for (const i of [1, 3]) b.hat(t(s + i), .05);
  }
  if (!k) b.crash(t(0), .07);
  if (part.band === 'toy' && k % 4 === 1) { b.block(t(6), .12); b.block(t(7), .1, 1240); }
  if (part.band === 'toy' && k % 4 === 3 && k < 7) { b.block(t(6), .12, 1240); b.block(t(7), .1, 820); }
  if (part.band === 'duo' && k === 1) b.whistle(t(6), 700, 1500, .42, .05);
  if (part.band === 'duo' && k === 3) b.whistle(t(6), 1500, 620, .42, .05);
}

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

/** Lets the band play once. What is heard on the title is this recording. */
export function record(rate = 32000) {
  const n = Math.round(LOOP * rate), tape = { left: new Float32Array(n), right: new Float32Array(n) }, b = band(rate, tape);
  for (let bar = 0; bar < TUNE.length * 8; bar++) play(b, bar);
  hall(tape, rate);
  for (const side of [tape.left, tape.right]) for (let i = 0; i < n; i++) side[i] = Math.tanh(side[i] * 1.15); // loud moments are pressed, not cut off
  return { ...tape, rate };
}

if (typeof WorkerGlobalScope !== 'undefined') { const tape = record(); postMessage(tape, [tape.left.buffer, tape.right.buffer]); close(); }
