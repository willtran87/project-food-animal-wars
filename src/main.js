import { CLASSES, ITEMS } from './data/items.js';
import * as R from './core/run.js';
import { opponent } from './core/match.js';
import { h, stage, fit, modal, hideTip, toast } from './ui/dom.js';
import { loadArt } from './ui/art.js';
import { Bench, rationCard } from './ui/bench.js';
import { Battle } from './ui/battle.js';
import { Title, loadTitle } from './ui/title.js';
import { Opening, MELT } from './ui/opening.js';
import { Finale } from './ui/finale.js';
import { tear } from './ui/tear.js';
import { openManual } from './ui/panels.js';
import { setVolume, sfx } from './ui/sound.js';
import { setMusic } from './ui/music.js';

const SAVE = 'ark-pilots.run', PREFS = 'ark-pilots.settings', AWARD = 'ark-pilots.award'; // from the game's first name: a new one would lose everybody's saved run
const asked = new URLSearchParams(location.search);
const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
const write = (key, v) => { try { v == null ? localStorage.removeItem(key) : localStorage.setItem(key, JSON.stringify(v)); } catch { /* private mode: play on without saving */ } };

const app = {
  run: null, screen: null,
  settings: { volume: .5, music: .5, speed: 1, still: matchMedia('(prefers-reduced-motion: reduce)').matches, ...read(PREFS) },
  get className() { return CLASSES[this.run.cls].name; },
  save() { write(SAVE, this.run); },
  saveSettings() { write(PREFS, this.settings); },

  go(screen) { this.screen?.unmount(); hideTip(); this.screen = screen; screen.mount(); },

  title(melt) { this.run = null; this.go(new Title(this, read(SAVE), melt)); },
  /** How the food wars began. It comes by itself once, and again from the settings. */
  story() { this.go(new Opening(this, () => { this.settings.seenStory = true; this.saveSettings(); this.title(MELT); })); },
  /** The pilot who filled a ration card gets a service star on the next run. */
  begin(cls, seed, pack) { const star = !!read(AWARD); write(AWARD, null); this.run = R.newRun(cls, seed, pack, star); this.save(); this.go(new Bench(this)); this.scout(); if (!this.settings.seenManual) { this.settings.seenManual = true; this.saveSettings(); openManual(cls); } },
  resume(run) {
    this.run = run;
    const off = ['shop', 'fight', 'next'].includes(run.phase) ? R.unload(run) : [];
    if (off.length) this.save();
    if (run.phase === 'fight') this.fight();
    else if (run.phase === 'next') this.next();
    else if (run.phase === 'shop') { this.go(new Bench(this)); this.scout(); }
    else this.finale();
    if (off.length) toast(`Mechs now wear two things in hand and two on the back. Moved off the starting rack: ${off.map(i => ITEMS[i.id].name).join(', ')}.`);
  },

  /** The seed is fixed by the round, so reloading mid-battle replays the same fight. */
  fight() {
    const run = this.run;
    run.phase = 'fight';
    this.save();
    this.mine = R.buildOf(run);
    this.rip = this.screen instanceof Bench && !this.settings.still ? tear(this.screen.el) : null;
    this.go(new Muster(this.mine, opponent(run), (run.seed * 31 + run.round * 977) >>> 0));
  },
  /** Fetch the mechs for the coming fight while the player is still packing. */
  scout() { const run = this.run; theater().then(t => t.prepare(R.buildOf(run), opponent(run))).catch(e => console.warn('The mechs are not ready yet.', e)); },
  settle(battle) {
    const run = this.run, result = battle.fight.over, phase = R.resolve(run, result);
    if (phase === 'won') write(AWARD, true);
    this.save();
    const title = result === 'draw' ? 'Both frames went down' : result === 0 ? 'Round won' : 'Round lost';
    const sub = result === 'draw' ? 'A draw counts as a win.' : result === 0 ? `${battle.foe.call} is out after ${battle.fight.t.toFixed(1)}s.` : `${battle.foe.call} broke through after ${battle.fight.t.toFixed(1)}s. One core burned.`;
    const body = h('div.res-body');
    const views = { 'Your gear': () => battle.report(0), 'Opponent’s gear': () => battle.report(1), 'Battle log': () => battle.transcript() };
    const tabs = h('div.tabs', { role: 'tablist' }, ...Object.keys(views).map(n => h('button', { role: 'tab', onclick: () => open(n) }, n)));
    const open = n => { [...tabs.children].forEach(b => b.setAttribute('aria-selected', b.textContent === n)); body.replaceChildren(views[n]()); };
    const shut = modal(h(`div.result.${result === 1 ? 'lost' : 'won'}`, h('h2', title), h('p', sub), rationCard(run), tabs, body,
      h('button.go', { onclick: () => { sfx('click'); shut(); phase === 'next' ? this.next('mend') : this.finale(); } }, phase === 'next' ? 'Back to the bench' : 'See how it ended')), { close: false, wide: true });
    open('Your gear');
  },
  next(how) { R.nextRound(this.run); this.save(); this.go(new Bench(this, how)); this.scout(); },

  finale() { this.go(new Finale(this)); },
  abandon() { this.run = null; write(SAVE, null); this.title(); },
};

const theater = () => import('./mech/theater.js'); // three.js and the arena, only needed once there is a run

/** Between the bench and the battle: waits for the mechs. If this computer can't show them, the fight is played with the pixel-art pilots. */
class Muster {
  constructor(mine, foe, seed) { this.mine = mine; this.foe = foe; this.seed = seed; }
  async mount() {
    let stop, Kind = Battle;
    const slow = setTimeout(() => { stage().append(this.el = h('div.screen.waiting', h('p', { role: 'status' }, 'Loading the mechs…'))); }, 150);
    try {
      const t = await theater(), done = t.prepare(this.mine, this.foe);
      stop = t.progress(() => this.el?.firstChild);
      await done;
      Kind = t.Showdown;
    } catch (e) { console.error('Playing without 3D mechs.', e); }
    clearTimeout(slow); stop?.();
    if (app.screen === this) { app.go(new Kind(app, this.foe, this.seed, b => app.settle(b))); app.rip?.open(); } else app.rip?.drop();
    app.rip = null;
  }
  unmount() { this.el?.remove(); }
}

addEventListener('resize', fit);
fit();
setVolume(app.settings.volume);
setMusic(app.settings.music);
Promise.all([loadArt(), loadTitle(), document.fonts.load('20px "Jersey 10"'), document.fonts.load('16px "Barlow Semi Condensed"')])
  .then(() => {
    document.getElementById('boot')?.remove();
    if (app.settings.seenStory || asked.has('debug')) app.title(); else app.story();
    for (const k of ['backdrops/shop', 'backdrops/shop-mill', ...['awning', 'sign', 'restock', 'tag', 'half', 'salvage', 'sheet', 'memo', 'leaf', 'pennants', 'stub', 'foot', 'ham', 'garlic', 'chilli', 'bubble', 'moods', 'wins', 'won', 'butterfly', 'sold', 'plaster'].map(n => `title/${n}`)]) new Image().src = `assets/${k}.webp`; // ready before the first shop opens
  })
  .catch(e => { document.getElementById('boot').textContent = `${e.message}. Start a local server in this folder and reload.`; });
if (asked.has('debug')) window.app = app;
