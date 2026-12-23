// The report after a battle: a sheet with a photo of both pilots, the ration card with what this round changed on it, both packs, and
// what each item did as strips of torn paper. The battle behind it stays as it is.
import { h, icon, modal } from './dom.js';
import { rationCard } from './bench.js';
import { loadouts } from './loadouts.js';
import { Soloist } from './soloist.js';
import { sfx } from './sound.js';

const FOLD = 60, FLOOR = 306; // how far a beaten pilot's card is folded, in degrees, and where the boards are in the photo
const BEATEN = [0, 14, 34, 62, 50, 63, FOLD]; // the same, a tenth of a second apart
const LIES = 170; // milliseconds until the sheet lies on the screen
const step = (frames, name) => frames.map(v => ({ [name]: v, easing: 'steps(1)' }));

/** result: 0 won, 1 lost, 'draw'. button: [what it says, a second line]. after(shut): what comes when it is pressed; shut() takes the report away. */
export function openReport(app, battle, { result, title, sub, button, after }) {
  const { run } = app, { still } = app.settings, lost = result === 1;
  const you = new Soloist(run.cls, { x: 122, floor: FLOOR, wide: 214, high: 262, most: 1.4 }), foe = new Soloist(battle.foe.skin, { x: 306, floor: FLOOR, wide: 156, high: 196, most: 1.1 });
  foe.el.classList.add('foe');
  const stamp = h('div.verdict', { 'aria-hidden': 'true' }, h('b', result === 'draw' ? 'Draw' : lost ? 'Failed' : 'Passed'));
  const photo = h('div.photo', { 'aria-hidden': 'true' }, h('i.tape'), h('div', you.el, foe.el), h('p', h('span', 'You'), h('span', battle.foe.call)));

  // what this round changed on the ration card: at first the card is as it was before the battle
  const card = rationCard(run), spot = lost ? h('span', icon('life')) : card.querySelectorAll('.punch')[run.wins - 1];
  if (lost) card.querySelectorAll('.cores .ic')[run.lives]?.replaceWith(spot);
  else if (spot) { spot.classList.remove('done'); spot.textContent = run.wins; }
  const punch = () => { spot?.classList.add(...lost ? ['burnt'] : ['done', 'fresh']); spot?.replaceChildren(icon(lost ? 'dead' : 'medal')); };

  const body = h('div.res-body'), key = h('p.key', h('i.dealt'), 'Damage', h('i.healed'), 'Healed', h('i.armored'), 'Armor');
  const packs = [['You', app.className], [battle.foe.call, battle.foe.name]].map(([name, sub], i) => ({ name, sub, items: battle.fight.sides[i].units.map(u => u.it) }));
  const views = { Loadouts: () => loadouts(packs, still), 'Your gear': () => battle.report(0, 56, 54, 42), 'Opponent’s gear': () => battle.report(1, 56, 54, 42), 'Battle log': () => battle.transcript() };
  const open = n => { [...tabs.children].forEach(b => b.setAttribute('aria-selected', b.textContent === n)); body.replaceChildren(views[n]()); body.scrollTop = 0; key.hidden = !n.endsWith('gear'); };
  const tabs = h('div.tabs', { role: 'tablist' }, ...Object.keys(views).map(n => h('button', { role: 'tab', onclick: () => open(n) }, n)));
  const el = h(`div.result.paper${lost ? '.lost' : '.won'}${still ? '.still' : ''}`, h('h2', title), h('p.sub', sub), photo, stamp, card, tabs, body, key,
    h('button.cut-ticket', { onclick: () => { sfx('click'); after(shut); } }, h('b', button[0]), button[1] && h('span', button[1])));
  el.insertAdjacentHTML('beforeend', '<svg width="0" height="0" aria-hidden="true"><filter id="worn"><feTurbulence type="fractalNoise" baseFrequency=".12" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 5" result="worn"/><feComposite in="SourceGraphic" in2="worn" operator="in"/></filter></svg>'); // the ink has not taken everywhere
  const shut = modal(el, { close: false, wide: true });
  open('Loadouts');

  const beaten = result === 'draw' ? [you, foe] : [lost ? you : foe], glad = result === 'draw' ? null : lost ? foe : you;
  const pose = deg => { glad?.show(deg ? 'cheer0' : 'idle0'); beaten.forEach(p => p.show(deg ? 'sleep0' : 'idle0', deg)); };
  const ready = Promise.all([you.learn(), foe.learn()]).catch(e => console.warn('A pilot in the photo keeps still.', e));
  if (still) { punch(); ready.then(() => pose(FOLD)); return; }

  // the sheet is slapped on the screen, and the rest follows once it lies there
  el.closest('.modal').animate([['0 -880px', -9], ['0 -430px', -6], ['0 26px', 1.6], ['0 -9px', -.7], ['0 0', 0]].map(([translate, a]) => ({ translate, rotate: `${a}deg`, easing: 'steps(1)' })), { duration: 310, fill: 'backwards' });
  setTimeout(() => sfx('land'), 150);
  const later = (ms, f) => setTimeout(() => el.isConnected && f(), LIES + ms), move = (it, frames, ms, delay) => it.animate(frames, { duration: ms, delay: delay && LIES + delay, fill: 'backwards' });
  move(photo, step([0, 0, 1.16, .97, 1], 'scale'), 330, 120); later(280, () => sfx('tape'));
  ready.then(() => BEATEN.forEach((deg, i) => later(560 + i * 100, () => pose(deg))));
  move(stamp, [[2.6, 0], [2.6, 1], [1.7, 1], [.93, 1], [1, 1]].map(([scale, opacity]) => ({ scale, opacity, easing: 'steps(1)' })), 300, 1250);
  later(1450, () => { sfx('stamp'); move(photo, step(['0 0', '3px 6px', '-1px -2px', '0 0'], 'translate'), 240, 0); });
  if (!spot) return; // more wins than the card has room for
  later(1800, () => {
    punch(); sfx(lost ? 'burn' : 'stamp');
    if (lost) return;
    move(spot, step([2.6, 1.8, 1.05, 1.28], 'scale'), 260, 0);
    move(card, step(['0 0', '0 0', '0 4px', '0 -1px', '0 0'], 'translate'), 300, 0);
  });
}
