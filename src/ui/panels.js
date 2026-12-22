// Field manual (item list, recipes, rules) and settings.
import { ITEMS, RARITY, RECIPES, CLASSES } from '../data/items.js';
import { STATUS, TYPES } from '../core/text.js';
import { shape } from '../core/grid.js';
import { h, icon, rich, card, modal, showTip, hideTip, boxOf } from './dom.js';
import { itemImg } from './art.js';
import { audio, setVolume, sfx } from './sound.js';

const thumb = (id, max = 72) => {
  const s = shape(id);
  const el = h(`div.thumb.r-${ITEMS[id].rarity}`, { tabindex: 0, 'aria-label': ITEMS[id].name }, itemImg(id, 0, Math.min(32, max / s.w, max / s.h)));
  const on = () => showTip(card({ id, gl: [] }), boxOf(el));
  el.addEventListener('pointerenter', on); el.addEventListener('focus', () => el.matches(':focus-visible') && on());
  el.addEventListener('pointerleave', hideTip); el.addEventListener('blur', hideTip);
  return el;
};

export function openManual(cls) {
  const body = h('div.manual-body');
  let mine = cls || null;
  const fits = d => !mine || !d.cls || d.cls === mine;
  const tabs = {
    'How to play': () => h('div.rules',
      ...[
        ['Racks and gear', 'Racks give you space. Gear only works while it stands on a rack. Move racks around the 9 by 7 bench to make room.'],
        ['The hatch', 'Each round you get scrap and five offers. Restocking costs 1 scrap four times, then 2. Hold an offer to keep it. Gear sells for half its price.'],
        ['Battles', 'You do not control the fight. Every item runs on its own cooldown at the same time as your opponent’s.'],
        ['Charge', 'You hold 5 {charge} and refill 1 per second. A weapon spends it to attack. Without enough, the attack is skipped and its cooldown starts over.'],
        ['Accuracy and crits', 'Weapons roll to hit, then roll to crit for double damage. {lock} and {ash} shift accuracy by 5% per stack.'],
        ['Star slots', 'Hover gear to see its {star} slots. A matching item in that slot feeds the effect. One neighbour fills one slot.'],
        ['Fusing', 'Put the parts of a recipe next to each other. They become the new item after the battle.'],
        ['Glands', 'Drop a gland on gear with an open socket. It does something different in weapons, in armor and loose in a rack. Two of a kind fuse into a stronger one.'],
        ['Meltdown', 'After 17 seconds both reactors fail. Damage starts at 1 per second, grows quickly and ignores {armor}.'],
        ['Winning', 'Win 10 battles before you lose 5. After that you can stop, or keep going to round 18. At round 8 you choose a frame core.'],
      ].map(([t, p]) => h('section', h('h3', t), h('p', ...rich(p)))),
      h('section.keys', h('h3', 'Effects'), h('dl', ...Object.entries(STATUS).filter(([k]) => !['hull', 'charge'].includes(k)).flatMap(([k, [, text]]) => [h('dt', ...rich(`{${k}}`)), h('dd', text)])))),
    Recipes: () => h('div.recipes', ...RECIPES.filter(r => !ITEMS[r.out].gland && fits(ITEMS[r.out])).map(r =>
      h('div.recipe', ...r.parts.flatMap((p, i) => [i ? h('span', '+') : null, thumb(p, 60)]), h('span', '='), thumb(r.out, 78), h('b', ITEMS[r.out].name))),
      h('p', 'Two matching glands also fuse into the next size up.')),
    Items: () => h('div.catalog', ...Object.keys(TYPES).map(t => {
      const list = Object.values(ITEMS).filter(d => d.type === t && fits(d)).sort((a, b) => RARITY[a.rarity].order - RARITY[b.rarity].order);
      return list.length && h('section', h('h3', TYPES[t]), h('div.thumbs', ...list.map(d => thumb(d.id))));
    })),
  };
  const bar = h('div.tabs', { role: 'tablist' });
  const open = name => {
    [...bar.querySelectorAll('[role=tab]')].forEach(b => b.setAttribute('aria-selected', b.textContent === name));
    body.replaceChildren(tabs[name]());
    body.dataset.tab = name;
    body.scrollTop = 0;
    hideTip();
  };
  bar.append(...Object.keys(tabs).map(n => h('button', { role: 'tab', onclick: () => { sfx('click'); open(n); } }, n)));
  if (cls) bar.append(h('label.only', h('input', { type: 'checkbox', checked: true, onchange: e => { mine = e.target.checked ? cls : null; open(body.dataset.tab); } }), `Only what ${CLASSES[cls].name} can use`));
  modal(h('div.manual', h('h2', 'Field manual'), bar, body), { wide: true });
  open('How to play');
}

export function openSettings(app) {
  const s = app.settings;
  let sure = false;
  const shut = modal(h('div.settings', h('h2', 'Settings'),
    h('label', h('span', 'Sound volume'), h('input', { type: 'range', min: 0, max: 100, value: audio.volume * 100, oninput: e => { setVolume(e.target.value / 100); s.volume = audio.volume; app.saveSettings(); }, onchange: () => sfx('drop') })),
    h('label', h('span', 'Reduce motion'), h('input', { type: 'checkbox', checked: s.still, onchange: e => { s.still = e.target.checked; app.saveSettings(); } })),
    h('div.acts',
      h('button.plain', { onclick: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()) }, 'Toggle fullscreen'),
      app.run && h('button.plain', { onclick: () => { shut(); app.title(); } }, 'Save and quit to title'),
      app.run && h('button.plain.danger', { onclick: e => { if (!sure) { sure = true; e.target.textContent = 'Really end this run?'; return; } shut(); app.abandon(); } }, 'End this run'))));
}

