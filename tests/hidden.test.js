import test from 'node:test';
import assert from 'node:assert/strict';

// a browser, as far as the two sound engines need one
const made = [], page = new EventTarget();
page.hidden = false;
const node = () => ({ connect: to => to, start() {}, stop() {}, gain: { value: 0, setValueAtTime() {}, exponentialRampToValueAtTime() {}, setTargetAtTime() {} }, frequency: { value: 0, setValueAtTime() {}, exponentialRampToValueAtTime() {} } });
class Ears {
  state = 'running'; currentTime = 0; voices = 0; destination = {};
  constructor() { made.push(this); }
  suspend() { this.state = 'suspended'; }
  resume() { this.state = 'running'; }
  close() {}
  createGain() { return node(); }
  createOscillator() { this.voices++; return node(); }
}
const pointer = new EventTarget();
Object.assign(globalThis, { document: page, AudioContext: Ears, addEventListener: pointer.addEventListener.bind(pointer) });
const turn = hidden => { page.hidden = hidden; page.dispatchEvent(new Event('visibilitychange')); };

test('the effects sleep while the page is hidden, and nothing piles up for later', async () => {
  const { sfx } = await import('../src/ui/sound.js');
  pointer.dispatchEvent(new Event('pointerdown'));
  const ears = made.at(-1);
  turn(true);
  assert.equal(ears.state, 'suspended');
  sfx('gulp');
  assert.equal(ears.voices, 0);
  assert.equal(ears.state, 'suspended');
  turn(false);
  assert.equal(ears.state, 'running');
  sfx('gulp');
  assert.ok(ears.voices > 0);
});

test('the storybook sounds sleep too, and let go of the page when they stop', async () => {
  const { Sounds } = await import('../src/ui/book/sound.js');
  const show = new Sounds(.5, .5, 0), ears = made.at(-1);
  turn(true);
  assert.equal(ears.state, 'suspended');
  turn(false);
  assert.equal(ears.state, 'running');
  show.stop();
  turn(true);
  assert.equal(ears.state, 'running');
  turn(false);
});
