import test from 'node:test';
import assert from 'node:assert/strict';
import { PLACES, ROUTE, FINALE, placeOf } from '../src/mech/places.js';

test('every round has a place, and never the same one twice in a row', () => {
  for (let round = 1; round <= 18; round++) {
    assert.ok(placeOf(round) in PLACES, `round ${round}`);
    assert.notEqual(placeOf(round), placeOf(round + 1), `rounds ${round} and ${round + 1}`);
  }
  assert.equal(placeOf(undefined), ROUTE[0]);
});
test('every place is on the way, and the finale is kept for the rounds that can end a run', () => {
  assert.deepEqual([...ROUTE, FINALE].sort(), Object.keys(PLACES).sort());
  const at = Array.from({ length: 18 }, (_, i) => placeOf(i + 1));
  assert.deepEqual(at.slice(0, 5), ROUTE);
  assert.equal(at.indexOf(FINALE), 9);
  assert.equal(at[17], FINALE);
});
