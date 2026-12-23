import { CLASSES, ITEMS } from './data/items.js';
import * as R from './core/run.js';
import { opponent } from './core/match.js';
import { isBag, shape } from './core/grid.js';
import { describe, list } from './core/text.js';
import { h, icon, rich, stage, fit, modal, hideTip, toast } from './ui/dom.js';
import { loadArt, itemImg, tiled, PilotView } from './ui/art.js';
import { Bench, rationCard } from './ui/bench.js';
import { Battle } from './ui/battle.js';
import { openManual, openSettings } from './ui/panels.js';
import { setVolume, sfx } from './ui/sound.js';

const SAVE = 'ark-pilots.run', PREFS = 'ark-pilots.settings', AWARD = 'ark-pilots.award';
const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
const write = (key, v) => { try { v == null ? localStorage.removeItem(key) : localStorage.setItem(key, JSON.stringify(v)); } catch { /* private mode: play on without saving */ } };

const app = {
  run: null, screen: null,
  settings: { volume: .5, speed: 1, still: matchMedia('(prefers-reduced-motion: reduce)').matches, ...read(PREFS) },
  get className() { return CLASSES[this.run.cls].name; },
  save() { write(SAVE, this.run); },
  saveSettings() { write(PREFS, this.settings); },

  go(screen) { this.screen?.unmount(); hideTip(); this.screen = screen; screen.mount(); },

  title() { this.run = null; this.go(new Title()); },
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
      h('button.go', { onclick: () => { sfx('click'); shut(); phase === 'next' ? this.next() : this.finale(); } }, phase === 'next' ? 'Back to the bench' : 'See how it ended')), { close: false, wide: true });
    open('Your gear');
  },
  next() { R.nextRound(this.run); this.save(); this.go(new Bench(this)); this.scout(); },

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
    if (app.screen === this) app.go(new Kind(app, this.foe, this.seed, b => app.settle(b)));
  }
  unmount() { this.el?.remove(); }
}

/** A starting pack as it will lie on the bench. */
function spread(pack, C = 47) {
  const at = pack.map(([id, x, y, r]) => ({ id, x, y, r, ...pick(shape(id, r)) })), x0 = Math.min(...at.map(p => p.x)), y0 = Math.min(...at.map(p => p.y));
  const w = Math.max(...at.map(p => p.x + p.w)) - x0, ht = Math.max(...at.map(p => p.y + p.h)) - y0;
  return h('div.spread', h('div', { style: `width:${w * C}px;height:${ht * C}px` }, ...at.map((p, i) => h(`div${i ? '' : '.main-rack'}`, { style: `left:${(p.x - x0) * C}px;top:${(p.y - y0) * C}px;width:${p.w * C}px;height:${p.h * C}px` },
    ...pack.length < 2 ? [itemImg(p.id, p.r, C)] : tiled(p.id, p.r, C)))));
}
const pick = ({ w, h: ht }) => ({ w, h: ht });

class Title {
  mount() {
    const saved = read(SAVE);
    this.views = Object.keys(CLASSES).map(c => new PilotView(c, 0, 384));
    const picks = Object.entries(CLASSES).map(([id, c], i) => h('button.pick', { onclick: () => { sfx('click'); this.start(id, saved); } },
      this.views[i].el, h('h2', c.name), h('p', c.blurb), h('div.kit', ...c.packs.map(([[id]]) => itemImg(id, 0, 15)), h('span', 'Three starting packs'))));
    this.el = h('div.screen.title',
      h('h1', 'Ark Pilots', h('span', 'Backpack Wars')),
      h('p.lead', 'Pack your racks, fuse your gear, and let the frame do the fighting.'),
      h('div.picks', ...picks),
      h('div.foot',
        saved && h('button.go', { onclick: () => { sfx('click'); app.resume(saved); } }, `Continue ${CLASSES[saved.cls].name}, round ${saved.round}`),
        h('button.plain', { onclick: () => openManual() }, 'Field manual'), h('button.plain', { onclick: () => openSettings(app) }, 'Settings')));
    stage().append(this.el);
    let last = performance.now();
    const loop = now => {
      if (!this.el.isConnected) return;
      this.views.forEach(v => v.tick((now - last) / 1000, app.settings.still));
      last = now;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  start(cls, saved) {
    const seed = parseInt(new URLSearchParams(location.search).get('seed'), 16) || undefined;
    const going = saved && ['shop', 'fight', 'next'].includes(saved.phase);
    const shut = modal(h('div.choose', h('h2', `${CLASSES[cls].name}: choose a starting pack`),
      h('p', going ? `This replaces your saved ${CLASSES[saved.cls].name} run in round ${saved.round}.` : 'The rack with the gold outline is what your mech wears its weapons from. It stays with you for the whole run.'),
      h('div.duo.trio', ...CLASSES[cls].packs.map((pack, k) => h('button.core', { onclick: () => { sfx('click'); shut(); app.begin(cls, seed, k); } }, spread(pack), h('h3', ITEMS[pack[0][0]].name),
        h('div.text', ...pack.length < 2 ? [h('p', 'One of the other two starting racks, more racks around it and gear, all by chance. Everything lands ready to fight.')] : [
          ...describe(pack[0][0]).slice(2).map(([, t]) => h('p', ...rich(t))),
          h('p', h('b', 'Comes with '), list([...pack.slice(1).filter(([id]) => ITEMS[id].type !== 'bag').map(([id]) => ITEMS[id].name), pack.filter(([id]) => id === 'crate').length === 2 ? 'two crates' : 'a crate']))])))),
      going && h('div.acts', h('button.plain', { onclick: () => shut() }, 'Keep my run'))), { wide: true });
  }
  unmount() { this.el.remove(); }
}

class Finale {
  constructor() { this.run = app.run; }
  mount() {
    const run = this.run, won = run.phase !== 'lost';
    const view = new PilotView(run.cls, 0, 400);
    view.dead = !won;
    view.tick(0);
    const title = run.phase === 'done' ? 'Last pilot standing' : won ? 'Ten wins. The ration card is full.' : 'Out of cores';
    const text = run.phase === 'done' ? `You reached round ${R.ROUNDS} with ${run.wins} wins.` : won ? 'You can retire here, or keep fighting stronger builds until round 18. If you go on, one spare core comes back.' : `You held out for ${run.round} rounds and won ${run.wins}.`;
    const items = run.items.map(it => {
      const s = shape(it.id, it.r), el = h('div.it', { style: `left:${it.x * 48}px;top:${it.y * 48}px;width:${s.w * 48}px;height:${s.h * 48}px` }, ...tiled(it.id, it.r, 48));
      if (isBag(it)) el.style.zIndex = 0; else el.style.zIndex = 1;
      return el;
    });
    this.el = h('div.screen.finale', h('div.panel', h('h1', title), h('p', text), rationCard(run),
      h('div.last', view.el, h('div.mini', h('div.cells'), ...items)),
      h('div.acts',
        run.phase === 'won' && h('button.go', { onclick: () => { R.survive(run); app.next(); } }, 'Keep fighting'),
        h(`button.${run.phase === 'won' ? 'plain' : 'go'}`, { onclick: () => app.abandon() }, run.phase === 'won' ? 'Retire' : 'New run'))));
    stage().append(this.el);
  }
  unmount() { this.el.remove(); }
}

addEventListener('resize', fit);
fit();
setVolume(app.settings.volume);
Promise.all([loadArt(), document.fonts.load('20px "Jersey 10"'), document.fonts.load('16px "Barlow Semi Condensed"')])
  .then(() => {
    document.getElementById('boot')?.remove(); app.title();
    for (const k of ['', '-sign', '-cord', '-tag', '-flag']) new Image().src = `assets/backdrops/shop${k}.webp`; // ready before the first shop opens
  })
  .catch(e => { document.getElementById('boot').textContent = `${e.message}. Start a local server in this folder and reload.`; });
if (new URLSearchParams(location.search).has('debug')) window.app = app;
