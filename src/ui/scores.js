// Everything the band (band.js) can play, written out. A part has eight bars, except in the verdicts. Notes are name:length in eighths, eight to a bar; r is a
// rest. Chords stand between the same bar lines, two of them share a bar.

/** The title: a jaunty tune for a toy theatre. The middle part is a grim little march, for the mechs behind the paper. */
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

/** The shop: the band after hours. The tune of the title comes by slowly and in pieces, and leaves room for thinking. */
const HATCH = [
  { band: 'tine', chords: 'C | Am | Dm | G7 | C | A7 | Dm G7 | C',
    song: 'G4:1 A4:1 C5:1 E5:5 | r:4 C5:2 E5:2 | D5:3 F5:1 A4:4 | r:2 B4:2 D5:2 F5:2 | E5:3 G5:1 C5:4 | r:2 C#5:2 E5:2 G5:2 | F5:2 D5:2 B4:2 G4:2 | C5:6 r:2' },
  { band: 'tine', chords: 'C | C | A7 | A7 | D7 | G7 | C Am | Dm G7',
    song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | G5:6 r:2 | A4:1 C#5:1 E5:1 A5:2 G5:1 E5:2 | C#5:6 r:2 | F#5:2 A5:1 F#5:1 D5:4 | B4:1 D5:1 F5:1 E5:2 D5:1 B4:2 | C5:3 E5:1 A4:4 | D5:2 F5:2 B4:4' },
  { band: 'duo', chords: 'F | C | E7 | Am | F | C | D7 | G7',
    song: 'A4:3 C5:1 F5:4 | E5:2 G5:2 C5:4 | B4:3 D5:1 G#4:4 | A4:2 C5:2 E5:4 | F5:3 E5:1 C5:2 A4:2 | G4:2 C5:2 E5:4 | F#5:3 E5:1 D5:2 C5:2 | B4:4 r:4' },
  { band: 'rest', chords: 'C | Am | Dm | G7 | C | Am | D7 | G7',
    song: 'r:8 | r:4 E5:1 G5:1 A5:2 | r:8 | r:4 D5:1 F5:1 G5:2 | r:8 | r:4 C5:1 E5:1 A4:2 | F#5:2 A5:2 r:4 | G5:2 F5:1 D5:1 B4:4' },
];

/** The battle: the march of the title, grown up. The third part is the tune of the title itself, turned into minor. */
const DRILL = [
  { band: 'call', chords: 'Am | Am | F | E7 | Am | Am | F | E7',
    song: 'A4:3 B4:1 C5:4 | r:6 E5:1 D5:1 | C5:3 A4:1 F4:4 | E4:2 G#4:2 B4:4 | A4:3 B4:1 C5:4 | r:6 E5:1 F5:1 | A5:3 F5:1 C5:4 | B4:2 D5:2 G#4:4' },
  { band: 'march', chords: 'Am | E7 | Am | E7 | F | C | Dm | E7',
    song: 'A4:3 B4:1 C5:2 E5:2 | D5:3 C5:1 B4:2 G#4:2 | A4:1 C5:1 E5:1 A5:3 G#5:1 A5:1 | B5:3 A5:1 G#5:2 E5:2 | A5:2 F5:1 A5:1 C6:2 A5:2 | G5:2 E5:1 G5:1 C6:2 G5:2 | D5:2 F5:1 A5:1 F5:2 D5:2 | E5:3 D5:1 B4:2 G#4:2' },
  { band: 'toy', chords: 'Am | Am | Dm | Dm | E7 | E7 | Am F | E7',
    song: 'E4:1 F4:1 A4:1 C5:2 A4:1 C5:2 | E5:3 C5:1 A4:4 | A4:1 D5:1 F5:1 A5:2 F5:1 D5:2 | F5:3 D5:1 A4:4 | B4:1 D5:1 E5:1 G#5:2 E5:1 D5:2 | B4:3 D5:1 G#4:4 | A4:2 C5:2 F5:2 A5:2 | G#5:4 E5:4' },
  { band: 'all', chords: 'F | C | E7 | Am | F | C | Dm | E7',
    song: 'A5:2 F5:1 A5:1 C6:2 A5:2 | G5:2 E5:1 G5:1 C6:2 G5:2 | G#5:3 B5:1 E5:2 D5:2 | C5:2 E5:2 A5:4 | A5:2 F5:1 A5:1 C6:2 A5:2 | G5:2 E5:1 G5:1 C6:2 E5:2 | F5:2 A5:1 F5:1 D5:4 | E5:2 G#5:2 B5:4' },
];

/** The meltdown: the head of the march, over and over, faster and a tone higher. */
const ALARM = [
  { band: 'march', chords: 'Am | F | Dm | E7 | Am | F | D7 | E7',
    song: 'A4:1 r:1 A4:1 B4:1 C5:2 E5:2 | F5:2 E5:1 C5:1 A4:4 | D5:1 r:1 D5:1 E5:1 F5:2 A5:2 | G#5:2 E5:1 D5:1 B4:4 | A4:1 r:1 A4:1 B4:1 C5:2 E5:2 | A5:2 F5:1 C5:1 A4:4 | F#5:2 D5:1 F#5:1 A5:4 | G#5:2 B5:2 E5:4' },
  { band: 'all', chords: 'Am | F | Dm | E7 | Am | F | D7 | E7',
    song: 'A5:6 G5:2 | F5:6 E5:2 | D5:6 F5:2 | E5:4 G#5:4 | A5:6 B5:2 | C6:6 A5:2 | A5:2 F#5:2 D5:4 | E5:2 G#5:2 B5:4' },
];

/** The verdict on a battle: a few bars that end, with room to ring out. The stamp comes down on the last bar but one. */
const PASSED = [{ band: 'all', chords: 'C | D7 G7 | C G7 | C | C', song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | F#5:1 A5:1 F#5:1 D5:1 G5:2 B4:2 | C5:1 E5:1 G5:1 E5:1 D5:1 F5:1 B5:2 | C6:2 r:1 G5:1 C6:2 r:2 | r:8' }];
const FAILED = [{ band: 'sad', chords: 'Am | Dm E7 | Am | Am', song: 'E5:1 D5:1 C5:1 A4:2 C5:1 A4:2 | F4:1 A4:1 D5:2 B4:1 G#4:1 E4:2 | A4:5 r:3 | r:8' }];

/** A full ration card: the whole band again. The grim march comes back in major. */
const ENCORE = [
  TUNE[3],
  { band: 'march', chords: 'C | G7 | C | G7 | F | C | D7 | G7',
    song: 'C5:3 D5:1 E5:2 G5:2 | F5:3 E5:1 D5:2 B4:2 | C5:1 E5:1 G5:1 C6:3 B5:1 C6:1 | B5:3 A5:1 G5:2 D5:2 | A5:2 F5:1 A5:1 C6:2 A5:2 | G5:2 E5:1 G5:1 C6:2 G5:2 | F#5:1 G5:1 A5:1 F#5:2 D5:1 E5:1 F#5:1 | G5:1 A5:1 B5:1 G5:1 D5:2 r:2' },
  { band: 'duo', chords: 'F | F | C | A7 | Dm | G7 | C | G7',
    song: 'A4:1 C5:1 F5:1 A5:2 F5:1 C5:2 | A5:2 G5:1 F5:1 C5:4 | G4:1 C5:1 E5:1 G5:2 E5:1 C5:2 | C#5:3 E5:1 A5:4 | F5:1 r:1 A5:1 F5:1 D5:2 A4:2 | B4:1 D5:1 G5:1 F5:2 D5:1 B4:2 | E5:3 G5:1 C6:4 | B5:2 A5:1 G5:1 F5:2 D5:2' },
  { band: 'all', chords: 'C | C | A7 | A7 | D7 | G7 | C F | C G7',
    song: 'G4:1 A4:1 C5:1 E5:2 C5:1 E5:2 | G5:1 A5:1 G5:1 E5:1 C5:2 E5:2 | A4:1 C#5:1 E5:1 A5:2 G5:1 E5:2 | C#5:1 E5:1 G5:1 E5:1 A4:2 A5:2 | F#5:1 r:1 A5:1 F#5:1 D5:2 A5:2 | B4:1 D5:1 F5:1 G5:2 F5:1 D5:2 | E5:1 G5:1 C6:1 A5:2 F5:1 A5:2 | G5:1 r:1 E5:1 r:1 C5:2 D5:2' },
];

/** Out of cores: a worn-out music box still knows the tune, more or less. */
const BOX = [
  { band: 'box', chords: 'C | Am | F | G7 | C | Am | Dm | G7',
    song: 'G4:1 A4:1 C5:1 E5:5 | C5:2 E5:2 A4:4 | A4:1 C5:1 F5:1 A5:5 | G5:2 F5:2 B4:4 | G4:1 A4:1 C5:1 E5:5 | E5:2 C5:2 A4:4 | D5:2 F5:2 A4:4 | B4:4 r:4' },
  { band: 'box', chords: 'F | C | Dm | Am | F | C | D7 | G7',
    song: 'A4:3 C5:1 F5:4 | E5:2 C5:2 G4:4 | D5:3 F5:1 A4:4 | C5:2 B4:2 A4:4 | r:4 A4:2 C5:2 | E5:6 r:2 | F#5:2 D5:2 A4:4 | G4:2 B4:2 D5:2 r:2' },
];

/** bars: of a part, if it has not eight. once: it is played to its end and not over again. bpm: beats a minute. swing: how much of a beat its first half gets. up: played so many semitones higher. rate: samples a second of the
    recording. press: how hard loud moments are pressed. level: how loud it is on the whole; the title is .072. */
export const SCORES = {
  title: { parts: TUNE, bpm: 116, swing: .62, up: 0, rate: 32000 },
  shop: { parts: HATCH, bpm: 84, swing: .6, up: 0, rate: 24000, press: .5, level: .034 },
  battle: { parts: DRILL, bpm: 132, swing: .5, up: 0, rate: 32000, press: .55, level: .058 },
  meltdown: { parts: ALARM, bpm: 160, swing: .5, up: 2, rate: 32000, press: .65, level: .066 },
  passed: { parts: PASSED, bars: 5, once: true, bpm: 126, swing: .6, up: 0, rate: 32000, press: .5, level: .056 },
  failed: { parts: FAILED, bars: 4, once: true, bpm: 92, swing: .6, up: 0, rate: 32000, press: .5, level: .042 },
  encore: { parts: ENCORE, bpm: 112, swing: .6, up: 0, rate: 32000, press: .55, level: .064 },
  musicbox: { parts: BOX, bpm: 63, swing: .5, up: 0, rate: 24000, press: .4, level: .03 },
};
/** How long a score is, in seconds. */
export const lengthOf = ({ parts, bpm, bars = 8 }) => parts.length * bars * 4 * 60 / bpm;

export const CHORDS = { C: [36, 60, 64, 67], F: [41, 60, 65, 69], Am: [45, 60, 64, 69], Dm: [38, 62, 65, 69], A7: [45, 61, 64, 67], D7: [38, 60, 62, 66], E7: [40, 59, 62, 68], G7: [43, 59, 62, 65] }; // bass first
const LETTER = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
/** 'C#5' as a number: 60 is the C in the middle of a piano. */
export const pitch = name => LETTER[name[0]] + (name.includes('#') ? 1 : 0) + 12 * (Number(name.at(-1)) + 1);
export const bars = part => part.song.split('|').map(b => b.trim().split(' ').map(n => { const [name, long] = n.split(':'); return { note: name === 'r' ? null : pitch(name), long: Number(long) }; }));
