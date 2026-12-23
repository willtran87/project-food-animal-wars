// Plays the tune of the title screen. The band (band.js) records it in a worker while the curtain is still down; here it is only
// switched on and off. Browsers allow no sound before the first click or key.
export const music = { volume: .5 };
let ctx, out, tape, reel, wanted = false, ears = false;
const record = () => new Promise((done, fail) => {
  const band = new Worker(new URL('./band.js', import.meta.url), { type: 'module' });
  band.onmessage = e => done(e.data);
  band.onerror = e => fail(new Error(e.message || 'The band did not come.'));
});
const loud = () => music.volume ** 1.5 * .9;

async function update() {
  const on = () => wanted && music.volume > 0 && !document.hidden;
  if (on()) {
    tape ||= record();
    if (!ctx && !navigator.userActivation?.hasBeenActive) return; // the first click will come back here
    if (!ctx) { ctx = new AudioContext(); out = ctx.createGain(); out.gain.value = 0; out.connect(ctx.destination); }
    ctx.resume();
    const { left, right, rate } = await tape;
    if (!on()) return;
    if (!reel) {
      const buffer = ctx.createBuffer(2, left.length, rate);
      buffer.copyToChannel(left, 0); buffer.copyToChannel(right, 1);
      reel = Object.assign(ctx.createBufferSource(), { buffer, loop: true });
      reel.connect(out); reel.start();
      tape = Promise.resolve({}); // the browser has its own copy now
    }
    out.gain.setTargetAtTime(loud(), ctx.currentTime, .12);
  } else if (ctx) {
    out.gain.setTargetAtTime(0, ctx.currentTime, .18);
    setTimeout(() => { if (!on()) ctx.suspend(); }, 900); // it goes on from the same bar next time
  }
}
const heard = () => { if (wanted && ctx?.state !== 'running') update().catch(silent); };
const silent = e => console.warn('There is no music.', e);

export function playMusic() {
  wanted = true;
  if (!ears) { ears = true; for (const e of ['pointerdown', 'pointerup', 'keydown']) addEventListener(e, heard); document.addEventListener('visibilitychange', () => update().catch(silent)); }
  update().catch(silent);
}
export function stopMusic() { wanted = false; update().catch(silent); }
export function setMusic(v) { music.volume = v; if (wanted) update().catch(silent); }
