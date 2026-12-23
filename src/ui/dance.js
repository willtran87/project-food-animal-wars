// The dance of the title screen. Nobody follows a common count: every pilot has a tempo, favourite moves and moods of its own,
// and picks the next move when it feels like it. What ties them together is that they notice each other, a moment late.

/** tempo: bounces per beat of 0.4 seconds; hop, slide: pixels; lean: degrees; likes: more often named, more often danced. */
const STYLE = {
  toast: { tempo: .74, hop: 5, lean: 3.4, slide: 6, likes: 'groove groove rest rest look shuffle turn cheer' },
  berry: { tempo: 1.12, hop: 12, lean: 5, slide: 10, likes: 'twirl hop groove shuffle turn look twirl cheer' },
  sushi: { tempo: .92, hop: 7, lean: 3.8, slide: 8, likes: 'shuffle shuffle groove look turn rest twirl cheer' },
  gecko: { tempo: 1.04, hop: 8, lean: 4.8, slide: 8, likes: 'look look turn groove hop twirl turn cheer' },
  hare: { tempo: 1.26, hop: 14, lean: 4, slide: 6, likes: 'hop hop hop rest look twirl turn cheer' },
  boar: { tempo: .64, hop: 4, lean: 2.8, slide: 12, likes: 'shuffle shuffle groove rest turn look rest cheer' },
  eel: { tempo: .86, hop: 6, lean: 5.6, slide: 11, likes: 'groove groove groove shuffle look turn twirl cheer' },
};
const PLAIN = { tempo: 1, hop: 8, lean: 4, slide: 7, likes: 'groove shuffle look turn hop twirl rest cheer' };

/** Step k of a move for dancer d. way: where it faces (1 right, -1 left); up, lean, slide: how much of its own hop, lean and slide. */
const MOVES = {
  rest: () => ({ up: .15 }),
  groove: (k, d) => ({ up: .42, lean: Math.sin(d.phase * Math.PI / 2), slide: .8 * Math.sin(d.phase * Math.PI / 2) }),
  shuffle: (k, d) => ({ up: .3, lean: .6 * d.side, slide: 1.5 * d.side * Math.sin(Math.PI * k / d.long) }),
  look: (k, d) => ({ up: .3, lean: .5 * d.way, way: k > 2 && k < d.long - 4 ? -d.home : d.home }), // over the shoulder and back
  turn: (k, d) => ({ up: .45, lean: .4 * Math.sin(d.phase * Math.PI / 2), way: -d.home }),
  twirl: (k, d) => ({ up: .9, way: (k >> 2) % 2 ? d.home : -d.home }),
  hop: () => ({ up: 1.5 }),
  cheer: k => ({ up: 1, way: 1, pose: `cheer${(k >> 2) % 2}`, heat: .55 }),
  answer: (k, d) => ({ up: k > 4 ? 1 : .2, lean: .8 * d.to, slide: .7 * d.to, way: d.to }), // towards the one that called
};
const LONG = { rest: [10, 26], groove: [14, 38], shuffle: [11, 22], look: [11, 24], turn: [9, 24], twirl: [8, 16], hop: [8, 18], cheer: [9, 15], answer: [12, 24] };
const LEAP = 5; // steps in the air, when a wave of jumps goes down the line

export class Troupe {
  constructor(ids, random = Math.random) {
    this.random = random;
    this.all = ids.map((id, i) => ({ ...PLAIN, ...STYLE[id], i, phase: this.from(0, 4), way: 1, want: 1, x: 0, turn: 0, k: 0, long: 0, leap: 0, cue: -1 }));
    for (const d of this.all) this.begin(d, 'groove', Math.round(this.from(4, 34)));
    this.quiet = 0; // steps until the next one may turn: two never turn together
    this.next = this.from(130, 240); this.wave = -1;
  }
  from(a, b) { return a + (b - a) * this.random(); }

  begin(d, move, long) {
    const likes = d.likes.split(' ').filter(m => m !== d.move);
    d.move = move || likes[Math.floor(this.random() * likes.length)];
    d.long = long || Math.round(this.from(...LONG[d.move]));
    d.k = 0; d.home = d.way; d.side = this.random() < .5 ? -1 : 1;
    d.pace = d.tempo * this.from(.9, 1.1);
    if ((d.move === 'look' || d.move === 'turn') && this.random() < .55) this.call(this.all[d.i - d.way], d); // the neighbour it turns to
  }
  /** Dancer d will turn to the caller, once it has noticed. */
  call(d, caller, wait = this.from(4, 13)) { if (d && !(d.wait > 0)) { d.wait = Math.round(wait); d.caller = caller.i; } }
  /** Pilot i was picked and strikes, facing right. Some of the others look. */
  strike(i) {
    const star = this.all[i];
    star.way = star.want = 1; star.wait = 0;
    this.begin(star, 'rest', 14);
    for (const d of this.all) if (d !== star && this.random() < 1.1 - .3 * Math.abs(d.i - i)) this.call(d, star, this.from(2, 12));
  }

  /** The next step: what every pilot does now. */
  step() {
    this.quiet--;
    if (this.wave >= 0 && ++this.wave > 40) this.wave = -1;
    if (--this.next < 0) {
      this.next = this.from(200, 420); this.wave = 0; this.end = this.random() < .5 ? 1 : -1;
      for (const d of this.all) d.cue = Math.round((this.end > 0 ? d.i : this.all.length - 1 - d.i) * 2.1 + this.from(0, 3));
    }
    return this.all.map(d => this.move(d));
  }
  move(d) {
    d.phase += d.pace / 4;
    if (d.wait > 0 && --d.wait === 0) { d.to = Math.sign(d.caller - d.i); this.begin(d, 'answer'); }
    else if (++d.k > d.long) this.begin(d);
    if (d.cue >= 0 && d.cue-- === 0) d.leap = LEAP;
    const { up, lean = 0, slide = 0, way = d.way, pose, heat = 0 } = MOVES[d.move](d.k, d);
    d.want = way;
    if (d.want !== d.way && this.quiet <= 0) { d.way = d.want; this.quiet = 2; }
    d.x += (d.slide * slide - d.x) * .45; d.turn += (d.lean * lean - d.turn) * .5; // one move flows into the next
    const bounce = Math.abs(Math.sin(d.phase * Math.PI)), air = d.leap > 0 ? Math.sin(Math.PI * (d.leap-- - .5) / LEAP) : 0;
    return { way: d.way, pose, heat, x: d.x, y: -d.hop * (up * bounce) - (6 + d.hop * 1.4) * air, turn: d.turn, tall: air ? 1.02 : 1 + (bounce - .7) * .05 * Math.min(1, up * 2), clock: d.phase * 2 };
  }

  /** How hard the wave pushes letter i of n on the sign above. */
  push(i, n) {
    const k = this.wave < 0 ? 0 : (this.wave - (this.end > 0 ? i : n - 1 - i) * .85) / 4;
    return k > 0 && k < 1 ? this.end * Math.sin(k * Math.PI * 2) : 0;
  }
}
