// The music: what is written down, and what the band makes of it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { SCORES, CHORDS, bars, lengthOf } from '../src/ui/scores.js';
import { record } from '../src/ui/band.js';

for (const [name, score] of Object.entries(SCORES)) {
  const size = score.bars || 8;
  test(`the score of the ${name} adds up`, () => {
    score.parts.forEach((part, p) => {
      const chords = part.chords.split('|').map(c => c.trim().split(' ')), song = bars(part);
      assert.equal(song.length, size); assert.equal(chords.length, size);
      song.forEach((bar, n) => {
        const where = `part ${p + 1} (${part.band}), bar ${n + 1}`;
        assert.equal(bar.reduce((sum, x) => sum + x.long, 0), 8, `${where} is not full`);
        assert.ok(bar.every(x => x.note === null || (x.note >= 60 && x.note <= 84)), `${where}: a note out of reach`);
        assert.ok(chords[n].every(c => CHORDS[c]), `${where}: no such chord`);
        const first = CHORDS[chords[n][0]].map(x => x % 12), sung = bar.filter(x => x.note !== null && x.long > 1).map(x => x.note % 12);
        if (!chords[n][1]) assert.ok(!sung.length || sung.some(x => first.includes(x)), `${where}: no long note belongs to ${chords[n][0]}`);
      });
    });
  });

  test(`the recording of the ${name} is clean and joins up at its ends`, () => {
    const { left, right, rate, half } = record(name, 16000), n = left.length, whole = [];
    assert.ok(Math.abs(n / rate - lengthOf(score)) < .001);
    assert.ok(Math.abs(n / rate / half - score.parts.length * size * 2) < .01, 'the bars do not fit into the loop');
    for (const side of [left, right]) {
      let peak = 0, power = 0, jump = 0;
      for (let i = 0; i < n; i++) { peak = Math.max(peak, Math.abs(side[i])); power += side[i] ** 2; if (i) jump = Math.max(jump, Math.abs(side[i] - side[i - 1])); }
      assert.ok(peak < .95, `peak ${peak}`); // NaN fails here too
      whole.push(Math.sqrt(power / n));
      assert.ok(Math.abs(side[0] - side[n - 1]) <= jump, 'it clicks where the loop starts again');
    }
    if (score.once) for (const side of [left, right]) assert.ok(side.slice(-rate / 10).every(x => Math.abs(x) < .004), 'it is cut off before it has rung out');
    const level = Math.hypot(...whole) / Math.SQRT2;
    assert.ok(Math.abs(level / (score.level || .072) - 1) < .1, `it is ${level.toFixed(3)} loud`);
  });
}

test('the shop is quieter than the title, and no fight is louder', () => {
  const { shop, battle, meltdown } = SCORES;
  assert.ok(shop.level < battle.level && battle.level < meltdown.level && meltdown.level < .072);
  assert.ok(SCORES.musicbox.level < shop.level && SCORES.encore.level < .072);
});
