// Field manual (item list, recipes, rules) and settings.
import { ITEMS, RARITY, RECIPES, CLASSES } from '../data/items.js';
import { STATUS, TYPES, pct } from '../core/text.js';
import { shape } from '../core/grid.js';
import { GOLD, HEALTH, ODDS, SALE, SALVAGE, ROUNDS, TUNE_ROUNDS, CORE_ROUND } from '../core/run.js';
import { h, icon, rich, card, modal, showTip, hideTip, boxOf } from './dom.js';
import { itemImg } from './art.js';
import { audio, setVolume, sfx } from './sound.js';
import { music, setMusic } from './music.js';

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
  const fits = d => !mine || !d.cls || d.cls === mine || d.also === mine;
  const tabs = {
    'How to play': () => h('div.rules',
      ...[
        ['The facility', 'Welcome to the training facility! Drills run on schedule, the quartermaster restocks the hatch, and your record is stamped for you. Every opponent is a past trainee’s loadout, played back. Graduates are posted to the front.'],
        ['Racks and gear', 'Racks give you space. Gear only works while it stands on a rack. An item covers its slots with a tile of exactly its own shape; dark holes are still free, and light up while you hold something. Move racks around the 9 by 7 bench to make room.'],
        ['Forks, spoons and feed hoses', 'Some gear changes its neighbours, or gets better because of them. Its {star} slots show where to put them. When the right item is there, a hose with a fork connects the two. Hover gear to see its links: it feeds everything outlined in yellow, and everything outlined in green feeds it. One neighbour fills one slot. A few pieces also have {dia} slots, which work the same way for an effect of their own.'],
        ['The hatch', 'Each drill you get scrap and five offers. Restocking costs 1 scrap four times, then 2. Hold an offer to keep it. Gear sells for half its price. The numbers above the shelves are the chances of each rarity. The card behind an offer has the colour of its rarity.'],
        ['Tunings and frame cores', 'Drills 3 and 10 open with tunings and drill 8 with frame cores. Buy one, or skip. The usual offers come after that. They need a place on your racks like other gear.'],
        ['Salvage', 'Now and then the hatch opens with a piece of salvage: rare gear that often changes the hatch itself. You can own one piece at a time. A patch from another crew adds their gear to your offers.'],
        ['Gear that works for the shop', 'A tip jar, magnet, cooler or melting pot does its job when the hatch opens, if it is racked. A punch card improves your offers and brings people who want to swap for your gear.'],
        ['Your mech', 'It wears the weapons and shields that touch your starting rack, the one with the gold outline: two in its hands and two on its back. A shield takes one hand. Weapons on other racks fight too, but from off stage.'],
        ['Battles', 'You do not control the fight. Every item runs on its own cooldown at the same time as your opponent’s.'],
        ['Charge', 'You hold 5 {charge} and refill 1 per second. A weapon spends it to attack. Without enough, the attack is skipped and its cooldown starts over.'],
        ['Accuracy and crits', 'Weapons roll to hit, then roll to crit for double damage. {lock} and {ash} shift accuracy by 5% per stack.'],
        ['Tags', 'The words under a name, such as Hot, Fresh or Brew, say what an item is made of. Slots and tunings ask for them.'],
        ['Thrown cans', 'A can is thrown once per battle and is back on your rack for the next one. Its {charge} is paid when it flies.'],
        ['Gear that opens or grows', 'A Fortune Cookie and a Snow Cone Stand open the moment you buy them. A Devil Egg hatches after two drills on your racks.'],
        ['Fusing', 'Put the parts of a recipe next to each other. They become the new item after the battle. Some recipes also need a helper beside them, which is not used up. A rack can be a part too, with the other part standing on it. A fuse mark on an offer means it completes a recipe with your gear.'],
        ['Cornered', 'Some gear, most of it Toast’s, waits for your hull to fall below 50%. Then you are Cornered for 6 seconds, once per battle, and that gear switches on. Your racks glow while it lasts.'],
        ['The Kaiten Belt', 'Sushi’s belt serves the plates that touch it, gold and red in turn, from the top left on. A plate is cleared when one of the other colour follows it. Some plates do more when they are cleared. Owning a belt brings plates to the hatch.'],
        ['The Order Rail', 'Boar’s rail serves order tickets in a chain. The {star} of the rail points to the first ticket, and the {star} of each ticket to the next, so turn them until the numbers on them run on. Every ticket is served once per battle, and many get better with what came before. Owning a rail brings tickets to the hatch.'],
        ['Arcs', 'Citrus Eel’s cells send arcs over the racks. An arc jumps from cell to cell along the way drawn in light blue, and turning the cell turns its way. Gear is under current while an arc stands on it: it gets what the arc gives, and more the further the arc has come. Some gear only works under current, some only without it.'],
        ['Clock Gears', 'With a Gear Drawer nothing fuses by itself. You get a Clock Gear every drill: selling it brings no scrap, but fuses everything on your racks at once, also right before a battle.'],
        ['Glands', 'Drop a gland on gear with an open socket. It does something different in weapons, in armor and loose in a rack. Two of a kind fuse into a stronger one. They come in five sizes. An Organ Cooler brings them to the hatch, and a few other pieces grow one.'],
        ['Meltdown', 'After 17 seconds both reactors fail. Damage starts at 1 per second, grows quickly and ignores {armor}.'],
        ['Packing', 'Ctrl+Z takes back a move and Ctrl+Y makes it again. Store all clears your racks. R turns what you are holding.'],
        ['Graduating', 'Win 10 battles before you lose 5 to graduate. After that you can report for duty, or stay on to drill 18. You get one spare core back at drill 8, and one if you stay on. Ten wins also earn a Service Star for your next run.'],
      ].map(([t, p]) => h('section', h('h3', t), h('p', ...rich(p)))),
      h('section.keys', h('h3', 'Effects'), h('dl', ...Object.entries(STATUS).filter(([k]) => !['hull', 'charge'].includes(k)).flatMap(([k, [, text]]) => [h('dt', ...rich(`{${k}}`)), h('dd', text)])))),
    Recipes: () => h('div.recipes', ...RECIPES.filter(r => !ITEMS[r.out].gland && fits(ITEMS[r.out])).map(r =>
      h('div.recipe', ...r.parts.flatMap((p, i) => [i ? h('span', '+') : null, thumb(p, 60)]), ...r.keep.flatMap(p => [h('span', '+'), h('div.stays', thumb(p, 60), 'stays')]),
        h('span', '='), thumb(r.out, 78), h('b', ITEMS[r.out].name))),
      h('p', 'Two matching glands also fuse into the next size up.')),
    Chances: () => h('div.chart', h('table',
      h('tr', ...['Drill', 'Scrap', 'Hull', ...Object.keys(ODDS).map(k => RARITY[k].name), 'Salvage'].map((t, i) => h(`th${i > 2 && i < 8 ? `.r-${Object.keys(ODDS)[i - 3]}` : ''}`, t))),
      ...Array.from({ length: ROUNDS }, (_, i) => h('tr', h('th', String(i + 1)), h('td', String(GOLD[i])), h('td', String(HEALTH[i])),
        ...Object.values(ODDS).map(by => h('td', `${by[Math.min(i, by.length - 1)]}%`)), h('td', pct(SALVAGE[Math.min(i, SALVAGE.length - 1)]))))),
      h('div', h('p', `Each offer has a ${pct(SALE)} chance to be half price.`),
        h('p', 'Rarity counts for each offer. Salvage counts once, when the hatch opens. In drills 1 to 3 it can only be a patch.'),
        h('p', `Tunings come in drills ${TUNE_ROUNDS.join(' and ')}, frame cores in drill ${CORE_ROUND}.`),
        h('p', 'Gear on your racks can raise these chances. Point at the numbers under Restock to see yours.'))),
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
  modal(h('div.manual.paper', h('h2', 'Field manual'), bar, body), { wide: true });
  open('How to play');
}

export function openSettings(app) {
  const s = app.settings;
  let sure = false;
  const shut = modal(h('div.settings.paper', h('h2', 'Settings'),
    h('label', h('span', 'Sound effects'), h('input', { type: 'range', min: 0, max: 100, value: audio.volume * 100, oninput: e => { setVolume(e.target.value / 100); s.volume = audio.volume; app.saveSettings(); }, onchange: () => sfx('drop') })),
    h('label', h('span', 'Music'), h('input', { type: 'range', min: 0, max: 100, value: music.volume * 100, oninput: e => { setMusic(e.target.value / 100); s.music = music.volume; app.saveSettings(); } })),
    h('label', h('span', 'Reduce motion'), h('input', { type: 'checkbox', checked: s.still, onchange: e => { s.still = e.target.checked; app.saveSettings(); } })),
    h('div.acts',
      h('button.plain', { onclick: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()) }, 'Toggle fullscreen'),
      !app.run && h('button.plain', { onclick: () => { shut(); app.story(); } }, 'Watch the opening'),
      app.run && h('button.plain', { onclick: () => { shut(); app.title(); } }, 'Save and quit to title'),
      app.run && h('button.plain.danger', { onclick: e => { if (!sure) { sure = true; e.target.textContent = 'Really end this run?'; return; } shut(); app.abandon(); } }, 'End this run'))));
}

