// Plays the music: one tune at a time, and from one to the next. The band (band.js) records each tune once, in a worker, while something
// else is on; here the recordings are only switched on and off. Browsers allow no sound before the first click or key.
export const music = { volume: .5 };
const AHEAD = { title: ['shop'], shop: ['battle'], battle: ['meltdown', 'passed', 'failed'] }; // what is recorded next, while this one plays
const SWELL = Float32Array.from({ length: 65 }, (_, i) => (i / 64) ** 2); // from far away to here; a straight line would be loud too soon
const reels = {}; // the recording of each tune, and where it goes on the next time
const live = new Set(); // what can be heard now: one tune, and for a moment the one before it
let ctx, out, wanted = null, playing = null, ears = false, held = false;

const record = name => new Promise((done, fail) => {
  const band = new Worker(new URL('./band.js', import.meta.url), { type: 'module', name });
  band.onmessage = e => done(e.data);
  band.onerror = e => fail(new Error(e.message || 'The band did not come.'));
});
const loud = () => music.volume ** 1.5 * .9;
const silent = e => console.warn('There is no music.', e);

/** Lets the band record a tune before it is needed. */
export function tuneUp(name = 'title') { if (name && !reels[name] && music.volume > 0) (reels[name] = { at: 0, tape: record(name) }).tape.catch(silent); }

async function load(name) {
  tuneUp(name);
  const reel = reels[name], tape = await reel.tape;
  if (!reel.buffer) {
    reel.buffer = ctx.createBuffer(2, tape.left.length, tape.rate); reel.half = tape.half; reel.once = tape.once;
    reel.buffer.copyToChannel(tape.left, 0); reel.buffer.copyToChannel(tape.right, 1);
    reel.tape = null; // the browser has its own copy now
  }
  return reel;
}

function start(name, reel, want) {
  const { afresh, slowly, onBar } = want;
  const now = ctx.currentTime, half = playing && reels[playing.name].half, at = afresh ? 0 : reel.at;
  const t = onBar && playing ? now + half - (now - playing.began) % half : now; // a tune that takes over in the middle of a fight comes in on the beat
  if (playing) stop(playing, t);
  const source = Object.assign(ctx.createBufferSource(), { buffer: reel.buffer, loop: !reel.once }), near = ctx.createGain(), away = ctx.createGain(), rise = slowly || (at ? .3 : 0);
  source.connect(near).connect(away).connect(out);
  if (rise) near.gain.setValueCurveAtTime(SWELL, t, rise);
  source.start(t, at);
  const take = playing = { name, source, away, began: t - at };
  live.add(take);
  source.onended = () => {
    live.delete(take);
    if (playing !== take) return;
    playing = null; // it came to its own end
    if (wanted === want && want.then) playMusic(want.then, { slowly: 3 });
  };
}
/** It fades away and remembers the bar. */
function stop(take, t = ctx.currentTime, secs = .6) {
  const reel = reels[take.name];
  reel.at = Math.max(0, t - take.began) % reel.buffer.duration;
  take.away.gain.cancelScheduledValues(0); take.away.gain.setTargetAtTime(0, t, secs / 3); take.source.stop(t + secs * 2);
  if (take === playing) playing = null;
}

async function update(secs) {
  const want = wanted, on = () => want && wanted === want && music.volume > 0 && !document.hidden && !held;
  if (ctx && !want) for (const take of live) stop(take, ctx.currentTime, secs);
  if (playing && want && playing.name !== want.name && !want.onBar) stop(playing); // the next one may still be recording
  if (on()) {
    tuneUp(want.name);
    if (!ctx && !navigator.userActivation?.hasBeenActive) return; // the first click will come back here
    if (!ctx) { ctx = new AudioContext(); out = ctx.createGain(); out.gain.value = 0; out.connect(ctx.destination); }
    ctx.resume();
    const reel = await load(want.name);
    if (!on()) return;
    if (playing?.name !== want.name) start(want.name, reel, want);
    out.gain.setTargetAtTime(loud(), ctx.currentTime, .12);
    AHEAD[want.name]?.forEach(tuneUp);
  } else if (ctx) {
    if (want) out.gain.setTargetAtTime(0, ctx.currentTime, .18);
    setTimeout(() => { if (!wanted || !on() && wanted === want) ctx.suspend(); }, want ? 900 : 3000); // it goes on from the same bar next time
  }
}
const heard = () => { if (wanted && ctx?.state !== 'running') update().catch(silent); };

/** slowly: the seconds in which it swells up from nothing; without it the music is simply there. afresh: from the first bar, not from where
    it was left. onBar: the tune before it plays on until the next half bar. then: what comes after a tune that has an end. */
export function playMusic(name, { slowly = 0, afresh = false, onBar = false, then = null } = {}) {
  wanted = { name, slowly, afresh, onBar, then }; held = false;
  if (!ears) { ears = true; for (const e of ['pointerdown', 'pointerup', 'keydown']) addEventListener(e, heard); document.addEventListener('visibilitychange', () => update().catch(silent)); }
  update().catch(silent);
}
/** secs: how long it takes to fade away. If the next screen asks for the same tune at once, it simply goes on. */
export function stopMusic(secs = .6) {
  wanted = null;
  if (held) update(.01).catch(silent); // what is on hold has faded already, and must not be heard again when the next tune starts
  else queueMicrotask(() => { if (!wanted) update(secs).catch(silent); });
  held = false;
}
/** While a fight is paused the music waits too, and goes on from the same bar. */
export function holdMusic(on) { held = on; update().catch(silent); }
export function setMusic(v) { music.volume = v; if (wanted) update().catch(silent); }
