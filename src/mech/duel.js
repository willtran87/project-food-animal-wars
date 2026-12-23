// Test page: pick a mech and a pack for each side and a place to meet, watch them fight by the real rules, fight again.
import { worn } from '../core/grid.js';
import { h, stage, fit, modal, hideTip } from '../ui/dom.js';
import { loadArt, loadFoes } from '../ui/art.js';
import { sfx, setVolume } from '../ui/sound.js';
import { Arena } from './arena.js';
import { MechBattle } from './battle3d.js';
import { PACKS, build } from './packs.js';
import { FRAMES } from './frames.js';
import { PLACES } from './places.js';
import { escort } from './roster.js';

const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const app = { settings: { speed: 1, still }, saveSettings() {}, get className() { return PACKS[pick[0]].name; } };
const pick = ['cannon', 'rifle'], WHO = ['Your mech', 'Opponent’s mech'];
const frames = () => pick.map(k => PACKS[k].frame), packs = f => Object.entries(PACKS).filter(([, p]) => p.frame === f), rival = () => FRAMES[frames()[1]].foe;
const arms = () => pick.flatMap(k => { const { items } = build(k); return [...worn(items), ...escort(items)].map(i => i.id); }); // both mechs: what neither brings is unloaded
const query = new URLSearchParams(location.search);
let battle, seed = 1 + Math.floor(Math.random() * 1e6), panel, place = query.get('place') in PLACES ? query.get('place') : 'hangar';

const arena = new Arena(frames(), place);
arena.calm = still;
const boot = document.getElementById('boot'), loaded = arena.view.progress(() => boot);
document.body.prepend(arena.view.renderer.domElement);
const size = () => { fit(); arena.resize(Math.min(innerWidth / 1600, innerHeight / 900)); };
addEventListener('resize', size); size();
setVolume(.5);

function lineUp() {
  battle?.unmount();
  app.mine = build(pick[0], 'You');
  battle = new MechBattle(app, build(pick[1], rival()), seed, result, arena);
  battle.mount();
  battle.el.classList.add('mech');
}
function show(...kids) { panel?.remove(); panel = h('div.deck', ...kids); stage().append(panel); }

/** Change something about the fight. The first time a mech or a place is chosen, it still has to load. */
async function change(set, undo, button, find) {
  sfx('click');
  set(); button.setAttribute('aria-busy', 'true');
  const wait = setTimeout(() => { button.textContent = 'Loading…'; }, 250);
  try { await arena.prepare(frames(), arms(), place); }
  catch (e) { console.error(e); undo(); clearTimeout(wait); button.textContent = 'Could not load, try again'; button.removeAttribute('aria-busy'); return; }
  clearTimeout(wait);
  choose();
  find().querySelector('[aria-pressed=true]').focus({ preventScroll: true });
}
function choose() {
  lineUp();
  const button = (on, label, ...how) => h('button', { 'aria-pressed': on, onclick: e => { if (!on && !panel.querySelector('[aria-busy]')) change(how[0], how[1], e.currentTarget, how[2]); } }, label);
  const option = (i, on, label, key, row) => { const old = pick[i]; return button(on, label, () => { pick[i] = key; }, () => { pick[i] = old; }, () => panel.querySelectorAll('fieldset')[i].querySelector(`.${row}`)); };
  const old = place, places = h('div.row.places', ...Object.entries(PLACES).map(([k, name]) => button(place === k, name, () => { place = k; }, () => { place = old; }, () => panel.querySelector('.places'))));
  const column = i => h('fieldset', h('legend', WHO[i]),
    h('div.frames', ...Object.entries(FRAMES).filter(([f]) => packs(f).length).map(([f, m]) => option(i, frames()[i] === f, m.name, packs(f)[0][0], 'frames'))),
    h('div.packs', ...packs(frames()[i]).map(([k, p]) => option(i, pick[i] === k, p.name, k, 'packs'))));
  show(h('div.pickers', column(0), column(1)), places, h('button.go', { onclick: begin }, 'Fight'));
}
function begin() { sfx('click'); hideTip(); panel.remove(); panel = null; battle.start(); }
function result(b) {
  b.el.classList.remove('live'); // the fight controls make way for the result
  const over = b.fight.over, title = over === 'draw' ? 'Both mechs went down' : over === 0 ? 'You win' : `${rival()} wins`;
  const again = same => () => { sfx('click'); if (!same) seed = 1 + Math.floor(Math.random() * 1e6); lineUp(); show(h('button.go', { onclick: begin }, 'Fight')); begin(); };
  show(h('h2', title), h('p', `${b.fight.t.toFixed(1)} seconds`), h('div.row', h('button.go', { onclick: again(false) }, 'Fight again'), h('button', { onclick: () => { sfx('click'); choose(); } }, 'Change packs'),
    h('button', { onclick: () => modal(h('div.result', h('h2', 'What each item did'), h('div.two', h('section', h('h3', 'You'), b.report(0)), h('section', h('h3', rival()), b.report(1)))), { wide: true }) }, 'What each item did')));
}

try {
  await Promise.all([arena.ready, loadArt(), loadFoes(), document.fonts.load('600 20px "Barlow Semi Condensed"'), document.fonts.load('20px "Jersey 10"')]);
  if (query.has('debug')) window.duel = { arena, app, pick, choose, begin, get battle() { return battle; } };
  performance.mark('art');
  await arena.prepare(frames(), arms(), place);
  choose();
  boot.remove();
  performance.mark('first frame');
  document.documentElement.dataset.ready = 1;
} catch (e) { console.error(e); boot.textContent = `The battle could not load: ${e.message}`; }
finally { loaded(); }
