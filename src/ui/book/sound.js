// What is heard while the storybook plays: a music box that has the tunes of the title, and the noises of paper.
import { TUNE, CHORDS, bars, pitch } from '../scores.js';
import { S, E, END, BEAT, OPEN, FOLD, CABLE, PLUG, TOAST, DING, GLOW, BULBS, FULL, BANG, BULB, SHUT, dies } from './kit.js';
import { CUTS, SAWN, DAYS, reaches, ROWS, PLUGGED, TOP, NAMED, wakes, LESSON, GEAR, SEA, BRAINY, FOUND, FOLDS, CALLED, DOORS, SHOTS } from './pages.js';

// ------------------------------------------------------------------ the noises: [beat, sound, how]
/** One for everything that stands up from the pages, each a little higher than the one before. */
export const popping = pages => pages.flatMap(p => ['pop', 'thud'].flatMap(name => [...new Set(p.pops.filter(q => q.sound === name).map(q => q.from))].sort((a, b) => a - b).map((at, i) => [at, name, i])));
export const CUES = [
  [1, 'cloth'], [OPEN + 1, 'page', 1.6], [OPEN + 12, 'thud'],
  ...[2, 3, 4, 5, 6, 7].flatMap(n => [[E[n - 1], 'page', .6], [E[n - 1] + FOLD + 1, 'page', 1.4], [S[n] - 2, 'thud']]),
  [CUTS[0][0] - 5, 'swish'], ...CUTS.flatMap(([t, , lands], i) => [...Array.from({ length: SAWN }, (_, k) => [t + k, 'saw', k % 2]), [t + SAWN + 2, 'swish'], [lands, 'plate', i]]),
  ...DAYS.flatMap(([knife, dark, back, , who, fly], n) => [[knife - 2, 'swish'], [knife, 'chop'], ...who.map((_, k) => [knife + 2 + fly + k, 'plate', k]), [dark, 'turn'], [back, 'grow', n], [back + 1, 'turn']]),
  [CABLE, 'swish'], [CABLE + 3, 'clack'], [PLUG, 'clack'], [PLUG, 'buzz'], [TOAST, 'sizzle'], [DING, 'ding'], [DING + 7, 'plop'], [DING + 13, 'thud'],
  ...[...new Set([470, 585, 685, 160, 915, 1020, 1120, 1255, 296].map(reaches))].map((b, i) => [b, 'click', i]), ...Array.from({ length: 16 }, (_, i) => [BULBS + Math.round(i * (FULL - BULBS) / 16), 'spark', i]),
  [S[4] + PLUGGED, 'clack'], [S[4] + PLUGGED, 'buzz'], ...ROWS.flatMap((t, r) => [[S[4] + t, 'page', .4], [S[4] + t + 3, 'thud'], ...[3, 2, 1, 0].map(c => [wakes(r, c), 'click', 3 - c + r * 3])]), [S[4] + TOP, 'page', .5], [S[4] + TOP + 6, 'ding'], [S[4] + NAMED, 'thud'],
  [S[5] + PLUGGED, 'clack'], ...LESSON.flatMap(([turn, tap, eats], i) => [[turn, 'swish'], [tap, 'clack'], [tap + 1, 'click', 6 + i], [eats - 6, 'swish'], [eats, 'crunch'], [eats + 2, 'crunch']]), [S[5] + BRAINY, 'thud'], [GEAR, 'clack'], [SEA, 'page', .5], [SEA + 3, 'swish'], ...[0, 1, 2, 3].map(i => [LESSON[2][1] + 1 + i * 2, 'blip', i]), [FOUND, 'boom', .8], [FOUND + 1, 'ding'],
  ...Object.values(FOLDS).flatMap((t, i) => [[S[6] + t, 'page', .3], [S[6] + t + 3, 'clank', i]]), [S[6] + CALLED, 'thud'], [BANG, 'boom', 1.2], ...DOORS.map((t, i) => [S[6] + t + 3, 'clank', 7 + i]),
  ...SHOTS.map((b, i) => [b, 'boom', .7 - i * .16]), ...Array.from({ length: BULB }, (_, i) => dies(i)).filter((b, i, all) => all.indexOf(b) === i).map((b, i) => [b, 'tick', i]),
  [SHUT, 'cloth', 2],
];

// ------------------------------------------------------------------ the music
const SPEED = 60 / 100, SWING = .62; // slower than the band plays it on the title: a bar is 24 beats of the timetable
/** All notes in the order they sound: [seconds, instrument, note, loudness, length]. The last bulb of page 3 comes on at a first beat, and the march of page 6 begins on one. */
export function score() {
  const notes = [], when = (bar, eighth) => FULL / 10 + (bar * 4 + (eighth >> 1) + (eighth % 2 ? SWING : 0)) * SPEED;
  const box = (part, from, to, bar) => { // the tune on the music box; the left hand joins in once there is power
    const song = bars(TUNE[part]), chords = TUNE[part].chords.split('|').map(s => s.trim().split(' '));
    for (let i = from; i < to; i++, bar++) {
      const full = when(bar, 0) > GLOW / 10, late = bar >= 0;
      let e = 0;
      for (const { note, long } of song[i]) { if (note) { notes.push([when(bar, e), 'tine', note + 12, .11, 1.6]); if (late) notes.push([when(bar, e), 'tine', note, .05, .8]); } e += long; }
      for (let q = 0; q < 4; q++) {
        const chord = CHORDS[chords[i][Math.floor(q * chords[i].length / 4)]];
        if (q % 2 === 0) notes.push([when(bar, q * 2), 'tine', chord[0] + 12, full ? .12 : .05, .9]);
        else if (full) chord.slice(1).forEach(n => notes.push([when(bar, q * 2), 'tine', n, .05, .5]));
        if (late) notes.push([when(bar, q * 2 + 1), 'block', q % 2 ? 84 : 79, .03, .05]);
      }
    }
  };
  [['C4', 'G4', 'E4', 'G4', 'C5', 'G4', 'E4', 'G4'], ['F4', 'G4', 'D4', 'G4', 'B4', 'G4', 'D4', 'G4']].forEach((bar, i) => bar.forEach((n, e) => notes.push([when(i - 15, e), 'tine', pitch(n) + 12, .05, 1.4]))); // somebody has wound it up
  box(1, 4, 8, -13); box(0, 0, 8, -9); // pages 1 to 3; the tune starts with page 2
  ['G4', 'B4', 'D5', 'F5', 'G5', 'B5', 'D6', 'F6'].forEach((n, e) => notes.push([when(-1, e), 'tine', pitch(n), .06 + e * .006, 1.4], ...e % 4 ? [] : [[when(-1, e), 'tine', 55, .12, .9]])); // a run up to the last bulb
  ['C4', 'G4', 'C5', 'E5', 'G5', 'C6', 'E6'].forEach((n, i) => notes.push([FULL / 10 + i * .05, 'tine', pitch(n), .1, 2.8]));
  box(3, 0, 8, 0); box(0, 4, 8, 8); // pages 4 and 5
  const march = bars(TUNE[2]), under = TUNE[2].chords.split('|').map(s => s.trim()); // page 6: the machine has a tune of its own
  for (let i = 0; i < 4; i++) {
    let e = 0;
    for (const { note, long } of march[i]) { if (note) { notes.push([when(12 + i, e), 'horn', note - 12, .055, long * SPEED * .46], [when(12 + i, e), 'tine', note + 12, .08, 1]); } e += long; }
    for (let q = 0; q < 4; q++) { const [bass, ...chord] = CHORDS[under[i]]; notes.push([when(12 + i, q * 2), 'drum', 0, q % 2 ? .22 : .34, .16], [when(12 + i, q * 2), 'horn', q % 2 ? bass + 7 : bass, .07, .3]); if (q % 2) for (const k of [0, 1]) notes.push([when(12 + i, q * 2 + k), 'snare', 0, .2, .1]); if (q === 0) chord.forEach(n => notes.push([when(12 + i, 0), 'horn', n - 12, .02, 1])); }
  }
  notes.push([when(16, 0), 'horn', 45, .07, .5], [when(16, 0), 'drum', 0, .34, .16]);
  // page 7: the spring of the music box runs down, and the tune does not get to its end
  const last = [...bars(TUNE[0])[0], ...bars(TUNE[0])[1].slice(0, 2)].filter(n => n.note), start = S[7] / 10 + 1.8, room = dies(16) / 10 - start;
  const slow = last.map((n, i) => n.long * 1.22 ** i), all = slow.slice(0, -1).reduce((a, b) => a + b);
  let t = 0;
  last.forEach((n, i) => { notes.push([start + room * t / all, 'tine', n.note + 12 - (i > 5 ? .15 * (i - 5) : 0), .1, 1.6 + i * .15]); t += slow[i]; }); // and it goes flat
  return notes.sort((a, b) => a[0] - b[0]);
}

export class Sounds {
  /** volume: the noises, music: the music box; both from 0 to 1. from: the beat the show starts at. */
  constructor(volume, music, from) {
    const c = this.c = new AudioContext(), gain = v => { const g = c.createGain(); g.gain.value = v; g.connect(c.destination); return g; };
    this.out = gain(volume); this.box = gain(music);
    this.zero = c.currentTime + .05 - from * BEAT / 1000;
    this.notes = score().filter(([t]) => t * 1000 >= from * BEAT);
    this.feed(from);
    this.hush = () => { if (document.hidden) c.suspend(); else c.resume(); }; // its clock stands still too, so the tune goes on from where it was
    document.addEventListener('visibilitychange', this.hush);
  }
  /** Writes down the notes of the next second, so that the first click does not have to do them all. */
  feed(b) {
    while (this.notes.length && this.notes[0][0] < b * BEAT / 1000 + 1) {
      const [t, how, note, vol, long] = this.notes.shift(), at = this.zero + t;
      if (at >= this.c.currentTime) this[how](440 * 2 ** ((note - 69) / 12), at, vol, long);
    }
  }
  tine(f, at, vol, long) { [[1, 1, 1], [3, .16, .5], [5.4, .07, .22]].forEach(([k, v, l]) => this.tone('sine', f * k, f * k, long * l, vol * v, at, this.box)); }
  horn(f, at, vol, long) { for (const k of [.997, 1.003]) this.tone('sawtooth', f * k, f * k, long, vol, at, this.box, 900); }
  block(f, at, vol, long) { this.tone('sine', f, f * .97, long, vol, at, this.box); }
  drum(_, at, vol, long) { this.tone('sine', 118, 46, long, vol, at, this.box); }
  snare(_, at, vol, long) { this.rustle(long, 2600, 1500, vol, .7, at, this.box); }

  tone(type, f0, f1, long, vol, at = this.c.currentTime, to = this.out, dull = 0) {
    const o = this.c.createOscillator(), g = this.c.createGain();
    o.type = type; o.frequency.setValueAtTime(f0, at); o.frequency.exponentialRampToValueAtTime(f1, at + long);
    g.gain.setValueAtTime(vol, at); g.gain.exponentialRampToValueAtTime(.0005, at + long);
    if (dull) { const f = this.c.createBiquadFilter(); f.frequency.value = dull; o.connect(f).connect(g); } else o.connect(g);
    g.connect(to); o.start(at); o.stop(at + long);
  }
  rustle(long, f0, f1, vol, q = .8, at = this.c.currentTime, to = this.out) {
    const n = Math.ceil(this.c.sampleRate * long), buf = this.c.createBuffer(1, n, this.c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * Math.sqrt(i / n));
    const s = this.c.createBufferSource(), f = this.c.createBiquadFilter(), g = this.c.createGain();
    s.buffer = buf; f.type = 'bandpass'; f.Q.value = q; f.frequency.setValueAtTime(f0, at); f.frequency.exponentialRampToValueAtTime(f1, at + long); g.gain.value = vol;
    s.connect(f).connect(g).connect(to); s.start(at);
  }
  cloth(k = 1) { this.rustle(.9 * k, 500, 1100, .5 / k, .5); } // twice as slow is half as loud
  page(k) { this.rustle(.75 * k, 900, 3200, .55, .6); this.rustle(.12, 4200, 2600, .3, 1, this.c.currentTime + .6 * k); }
  pop(i) { this.rustle(.09, 2600 + i * 120, 1500, .5, 1); this.tone('triangle', 210 + i * 26, 130 + i * 18, .09, .22); }
  thud() { this.rustle(.12, 320, 160, 1, .8); this.tone('triangle', 130, 62, .14, .45); }
  swish() { this.rustle(.28, 1400, 3600, .3, 1.2); }
  saw(k) { this.rustle(.1, k ? 1500 : 2100, k ? 2100 : 1500, .5, 2.4); }
  chop() { this.rustle(.1, 2400, 900, .7, 1.4); this.tone('triangle', 170, 80, .1, .4); }
  plate(i) { const f = 1568 * [1, 1.26, 1.5][i]; this.tone('sine', f, f * .99, .5, .16); this.tone('sine', f * 1.49, f * 1.48, .3, .08); }
  turn() { this.rustle(.35, 500, 1500, .4, 1); for (const i of [0, 1, 2]) this.rustle(.03, 2600, 2000, .25, 3, this.c.currentTime + i * .08); }
  grow(n) { this.tone('sine', 260 * 1.12 ** n, 620 * 1.12 ** n, .16, .3); }
  clack() { this.rustle(.05, 1800, 900, .9, 1.2); this.tone('square', 190, 90, .06, .16); }
  clank(i) { this.rustle(.08, 1500, 700, .8, 1.4); this.tone('square', 150 - i * 6, 74, .1, .15); this.tone('sine', 920 + i * 45, 900 + i * 45, .28, .05); }
  buzz() { this.tone('sawtooth', 98, 104, .5, .16); this.tone('square', 147, 156, .35, .06); }
  sizzle() { this.rustle(.9, 5200, 6800, .32, .7); }
  ding() { this.tone('sine', 2093, 2090, 1.4, .24); this.tone('sine', 5640, 5630, .5, .06); }
  plop() { this.tone('sine', 330, 140, .12, .35); }
  crunch() { for (const i of [0, 1, 2]) this.rustle(.05, 2200, 1200, .55, 1.6, this.c.currentTime + i * .055); }
  blip(i) { this.tone('sine', 1180 + i * 130, 1180 + i * 130, .07, .12); }
  click(i) { this.rustle(.03, 3000, 2400, .5, 3); this.tone('triangle', 440 + i * 60, 440 + i * 60, .12, .1); }
  tick() { this.rustle(.03, 2400, 1500, .5, 3); this.tone('triangle', 300, 190, .09, .1); }
  spark(i) { const f = 523 * 2 ** ([0, 2, 4, 7, 9][i % 5] / 12 + Math.floor(i / 5)); this.tone('triangle', f, f, .16, .05); }
  boom(k) { this.rustle(.7, 420, 70, 1.1 * k, .5); this.tone('sine', 120, 34, .55, .6 * k); this.rustle(.12, 2600, 700, .5 * k, .7); }
  /** soft: after so many seconds a third is left of it. */
  stop(soft = .05) { const { c } = this; document.removeEventListener('visibilitychange', this.hush); for (const g of [this.out, this.box]) g.gain.setTargetAtTime(0, c.currentTime, soft); setTimeout(() => c.close(), soft * 6000); }
}
