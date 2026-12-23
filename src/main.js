import { CLASSES, ITEMS } from './data/items.js';
import * as R from './core/run.js';
import { opponent } from './core/match.js';
import { h, stage, fit, hideTip, toast } from './ui/dom.js';
import { loadArt, loadFoes, loadPilot } from './ui/art.js';
import { Curtain, settled } from './ui/curtain.js';
import { walk, HOPS } from './ui/walk.js';
import { hold } from './mech/gate.js';
import { spot } from './ui/standee.js';
import { fetchShop, unpackShop } from './ui/shop.js';
import { Bench } from './ui/bench.js';
import { primer } from './ui/room.js';
import { openReport } from './ui/report.js';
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

  go(screen) { this.arrive?.(); this.screen?.unmount(); hideTip(); this.screen = screen; screen.mount(); },

  title(melt) { this.run = null; this.go(new Title(this, read(SAVE), melt)); },
  /** How the food wars began. It comes by itself once, and again from the settings. curtain: one that hangs already. */
  story(curtain) {
    const fetch = () => ready || fetchAll(); // the first time the title comes after the book, so its pictures do too
    this.go(new Opening(this, async () => {
      this.settings.seenStory = true; this.saveSettings();
      if (fetch().done) return this.title(MELT);
      const wait = new Curtain('', { still: this.settings.still }); // skipped, and the title was still on its way
      try { await ready; } catch (e) { return broken(wait, e); }
      await wait.leave('for-title');
      this.screen.covered = true;
      this.title(); wait.remove();
    }, { wait: curtain, shown: fetch }));
  },
  /** The pilot who filled a ration card gets a service star on the next run. */
  begin(cls, seed, pack, clear) {
    const star = !!read(AWARD), first = !this.settings.seenManual;
    write(AWARD, null);
    this.run = R.newRun(cls, seed, pack, star); this.save();
    if (first) { this.settings.seenManual = true; this.saveSettings(); }
    return this.enter(clear).then(() => { if (first) openManual(cls); });
  },
  /** Into the shop. From the title the curtain falls first, the shop is put up behind it, and the pilot walks there in front of it. clear: takes away what else lies on the title. */
  async enter(clear) {
    const title = this.screen, from = !this.settings.still && title instanceof Title && title.release(this.run.cls);
    if (!from) { clear?.(); this.go(new Bench(this)); this.scout(); return; }
    const curtain = new Curtain('', { falls: true }), free = hold(), pilot = walk(this.run.cls, from, spot(from.box));
    await Promise.all([curtain.closed, unpackShop(), pilot.hop(2)]);
    clear?.();
    if (this.screen !== title) { curtain.remove(); pilot.done(); free(); return; }
    const bench = new Bench(this, 'arrive', true);
    this.go(bench);
    await settled();
    curtain.part(); bench.open();
    this.arrive = () => { this.arrive = null; bench.arrived(); pilot.done(); free(); }; // at once if you are off to something else before that
    await pilot.hop(HOPS - 2);
    this.arrive?.();
    if (this.screen === bench) this.scout();
  },
  async resume(run) {
    this.run = run;
    const off = ['shop', 'fight', 'next'].includes(run.phase) ? R.unload(run) : [];
    if (off.length) this.save();
    if (run.phase === 'fight') this.fight();
    else if (run.phase === 'next') this.next();
    else if (run.phase === 'shop') await this.enter();
    else this.finale();
    if (off.length) toast(`Mechs now wear two things in hand and two on the back. Moved off the starting rack: ${off.map(i => ITEMS[i.id].name).join(', ')}.`);
  },

  /** The seed is fixed by the round, so reloading mid-battle replays the same fight. */
  fight() {
    const run = this.run;
    run.phase = 'fight';
    this.save();
    this.mine = R.buildOf(run);
    this.arrive?.();
    this.rip = this.screen instanceof Bench && !this.settings.still ? tear(this.screen.el) : null;
    const muster = new Muster(this.mine, opponent(run), (run.seed * 31 + run.round * 977) >>> 0);
    if (!(this.screen instanceof Title) || this.settings.still) return this.go(muster);
    muster.curtain = new Curtain('Waking the mechs', { falls: true, chase: true }); // straight from the title into a fight
    muster.curtain.closed.then(() => this.go(muster));
  },
  /** Fetch the mechs for the coming fight while the player is still packing. */
  scout(run = this.run) { theater().then(t => t.prepare(R.buildOf(run), opponent(run))).catch(e => console.warn('The mechs are not ready yet.', e)); },
  /** The same while the title is on, for the saved run or for a pilot who may be chosen. It keeps the graphics card busy for seconds, and in the shop that would show. */
  rehearse(cls) {
    const saved = read(SAVE), empty = { cls, round: 1, items: [] };
    if (saved?.cls === cls && ['shop', 'fight', 'next'].includes(saved.phase)) this.scout(saved);
    else theater().then(t => t.prepare(empty, empty)).catch(e => console.warn('The mechs are not ready yet.', e));
  },
  settle(battle) {
    const run = this.run, result = battle.fight.over, phase = R.resolve(run, result);
    if (phase === 'won') write(AWARD, true);
    this.save();
    const title = result === 'draw' ? 'Both frames went down' : result === 0 ? 'Drill passed' : 'Drill failed';
    const sub = result === 'draw' ? 'A draw counts as a win.' : result === 0 ? `${battle.foe.call} is out after ${battle.fight.t.toFixed(1)}s.` : `${battle.foe.call} broke through after ${battle.fight.t.toFixed(1)}s. One core burned.`;
    const button = phase === 'next' ? ['Back to the bench', `Drill ${run.round + 1} is next`] : ['See how it ended'];
    openReport(this, battle, { result, title, sub, button, after: () => phase === 'next' ? this.next('mend') : this.finale() });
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
    const slow = setTimeout(() => {
      if (app.rip) stage().append(this.el = h('div.screen.waiting', h('p', { role: 'status' }, 'Loading the mechs…'))); // a strip of paper across the tear
      else this.curtain ||= new Curtain('Waking the mechs', { still: app.settings.still, chase: true });
    }, 150), looks = loadFoes();
    try {
      const t = await theater(), done = t.prepare(this.mine, this.foe);
      stop = t.progress(() => this.el?.firstChild || this.curtain?.small());
      await done;
      Kind = t.Showdown;
    } catch (e) { console.error('Playing without 3D mechs.', e); }
    await looks;
    clearTimeout(slow); stop?.();
    const { curtain } = this;
    if (app.screen === this) { this.curtain = null; app.go(new Kind(app, this.foe, this.seed, b => app.settle(b))); app.rip?.open(); if (curtain) settled().then(() => curtain.part()); } else app.rip?.drop();
    app.rip = null;
  }
  unmount() { this.el?.remove(); this.curtain?.remove(); }
}

addEventListener('resize', fit);
fit();
setVolume(app.settings.volume);
setMusic(app.settings.music);

const boot = new Curtain('', { el: document.getElementById('boot'), still: app.settings.still });
boot.el.append(primer());
const broken = (curtain, e) => { curtain.small().textContent = `${e.message}. Start a local server in this folder and reload.`; };
let ready; // everything that the title and the shop are made of
/** curtain: the one that shows how far it is. A pilot looks out from behind it as soon as there is one. */
function fetchAll(curtain) {
  const watch = curtain?.watch, ids = Object.keys(CLASSES), last = read(SAVE)?.cls, eager = ids.includes(last) ? last : ids[Math.floor(Math.random() * ids.length)];
  if (curtain) loadPilot(eager).then(() => curtain.peek(eager)).catch(() => {}); // the curtain does without
  const all = ready = Promise.all([loadArt(watch), loadTitle(watch), document.fonts.load('20px "Jersey 10"'), document.fonts.load('16px "Barlow Semi Condensed"')])
    .then(() => {
      all.done = true;
      loadFoes(); fetchShop();
    });
  all.catch(() => {}); // whoever waits for it says so
  return all;
}
if (app.settings.seenStory || asked.has('debug')) fetchAll(boot).then(() => boot.leave('for-title')).then(() => { app.title(); boot.remove(); }).catch(e => broken(boot, e));
else app.story(boot);
if (asked.has('debug')) window.app = app;
