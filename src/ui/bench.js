// Between-battle screen: the shop room. Racks hang on the peg board, offers stand on the shelves, spare gear lies in the crate.
import { ITEMS, CLASSES, RARITY, RECIPES } from '../data/items.js';
import * as R from '../core/run.js';
import { COLS, ROWS, shape, cellsOf, test, starLinks, fusions, contents, isBag, isMain, worn, findSpot } from '../core/grid.js';
import { LIMIT, carried, placeOf } from '../core/arms.js';
import { Fight, BUFFS } from '../core/fight.js';
import { STATUS, pct } from '../core/text.js';
import { h, icon, rich, card, tastes, note, showTip, hideTip, hint, at, boxOf, toast, stage } from './dom.js';
import { itemImg, itemUrl, tiled, socketSpot, PilotView } from './art.js';
import { sfx } from './sound.js';
import { openManual, openSettings } from './panels.js';

// These places are modelled into the backdrop: keep them in step with tools/blender/mech/room.py.
const C = 68, GX = 34, GY = 40;
const TRAY = { x: 612, y: 652, w: 432, h: 190 };
const SHELF = [[1268, 226], [950, 410], [1268, 410], [950, 594], [1268, 594]], WIDE = 310, TALL = 146; // left end and top of the board under each offer
const inBox = (p, b) => p.x >= b.x && p.y >= b.y && p.x < b.x + b.w && p.y < b.y + b.h;
const CHUTE = { x: 1086, y: 636, w: 236, h: 236 };
const BOARD = { x: GX - 20, y: GY - 20, w: COLS * C + 40, h: ROWS * C + 40 };

/** Long weapons lie on the shelf, the rest stands. */
const laid = id => { const s = shape(id); return s.h > 2 && s.h > s.w && (s.w === 1 || ITEMS[id].weapon) ? 1 : 0; };
const lies = l => l.at.map(p => [p.uid, p.x, p.y, p.r].join()).sort().join(' ');

const CORES = 'Losing a battle burns one core. Lose all five and the run ends. One comes back at round 8, and one if you go on after ten wins.';

export function rationCard(run) {
  const punch = Array.from({ length: R.WINS }, (_, i) => h(`span.punch${i < run.wins ? '.done' : ''}`, i < run.wins ? icon('medal') : String(i + 1)));
  const cores = Array.from({ length: R.LIVES }, (_, i) => icon(i < run.lives ? 'life' : 'dead'));
  return h('div.ration',
    h('div.round', h('b', `Round ${run.round}`), h('span', run.survival ? `Survival, ${run.wins} wins` : `${CLASSES[run.cls].name}`)),
    h('div.punches', { role: 'img', 'aria-label': `${run.wins} of ${R.WINS} wins` }, ...punch),
    hint(h('div.cores', { role: 'img', 'aria-label': `${run.lives} spare cores left` }, ...cores), () => note('Spare cores', CORES)));
}

export class Bench {
  constructor(app) {
    this.app = app; this.run = app.run; this.drag = null; this.hover = null;
    this.past = []; this.next = []; this.now = R.layout(this.run);
    this.pilot = new PilotView(this.run.cls, 0, 330);
    this.el = h('div.screen.bench');
    this.down = this.down.bind(this); this.move = this.move.bind(this); this.up = this.up.bind(this);
    this.key = this.key.bind(this); this.wheel = this.wheel.bind(this); this.menu = this.menu.bind(this);
  }

  mount() {
    stage().append(this.el);
    addEventListener('pointermove', this.move); addEventListener('pointerup', this.up); addEventListener('pointercancel', this.up);
    addEventListener('keydown', this.key); addEventListener('wheel', this.wheel, { passive: false }); addEventListener('contextmenu', this.menu);
    this.draw();
    const made = this.run.fused || [];
    if (made.length) { sfx('fuse'); made.forEach(m => toast(`Fused: ${ITEMS[m.id].name}${this.run.stash.some(i => i.uid === m.uid) ? ', now in storage' : ''}`, 'gold')); this.run.fused = []; }
    this.tell();
    let last = performance.now();
    const loop = now => {
      if (!this.el.isConnected) return;
      this.pilot.tick((now - last) / 1000, this.app.settings.still);
      last = now;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  /** What gear did on its own: scrap and items it brought, eggs that hatched, boxes that were opened. */
  tell(tone) {
    (this.run.news || []).forEach(n => toast(`${ITEMS[n.id].name}: ${[n.scrap && `+${n.scrap} scrap`, ...n.got.map(id => ITEMS[id].name)].filter(Boolean).join(', ')}`, tone));
    this.run.news = [];
  }
  unmount() {
    hideTip(); this.el.remove();
    removeEventListener('pointermove', this.move); removeEventListener('pointerup', this.up); removeEventListener('pointercancel', this.up);
    removeEventListener('keydown', this.key); removeEventListener('wheel', this.wheel); removeEventListener('contextmenu', this.menu);
  }

  changed() {
    const now = R.layout(this.run);
    if (now.of !== this.now.of) this.past = [], this.next = []; // a move can only be taken back while you own the same gear
    else if (lies(now) !== lies(this.now)) { this.past.push(this.now); this.next = []; }
    this.now = now;
    this.app.save(); hideTip(); this.draw();
  }
  /** Take back the last move, or make it again. */
  undo(from, to) {
    const was = this.drag ? null : from.pop();
    if (!was) return;
    to.push(this.now);
    R.restore(this.run, was);
    this.now = R.layout(this.run);
    sfx('drop');
    this.app.save(); hideTip(); this.draw();
  }

  // ---------------------------------------------------------------- drawing
  draw() {
    const run = this.run;
    this.have = [...run.items, ...run.stash].map(i => i.id);
    this.el.replaceChildren(
      h('div.stand', this.pilot.el),
      this.board(), this.hatch(), this.tray(), this.clipboard(), this.advice(),
      h('button.fight', { onclick: () => this.app.fight() }, h('b', 'Fight'), h('span', `Round ${run.round}`)),
      h('div.chute', { 'aria-label': 'Sell chute' }, h('b', 'Sell'), h('span', 'for half its price')),
      h('nav.slips', h('button', { onclick: () => openManual(run.cls) }, 'Field manual'), h('button', { onclick: () => openSettings(this.app) }, 'Settings')),
      run.swap ? this.swap() : '',
    );
  }

  hatch() {
    const run = this.run, menu = run.menu;
    const slots = run.shop.map((o, i) => {
      const [x, y] = SHELF[i], place = { style: `left:${x}px;top:${y - TALL}px` };
      if (!o) return h('div.offer.sold', { ...place, 'aria-label': 'Sold' });
      const d = ITEMS[o.id], r = laid(o.id), s = shape(o.id, r), cell = Math.min(C, 204 / s.w, TALL / s.h), price = R.priceOf(o), salvage = R.isSalvage(o.id);
      const el = h(`div.offer.r-${d.rarity}${o.held ? '.held' : ''}${price > run.scrap ? '.dear' : ''}${menu ? '.special' : ''}`, { ...place,
        tabindex: 0, role: 'button', 'aria-label': `${d.name}, ${price} scrap`, data: { slot: i },
        onpointerdown: e => this.down(e, { from: 'shop', slot: i, it: { uid: -1, id: o.id, x: 0, y: 0, r, gl: [] } }),
        ondblclick: () => this.quickBuy(i),
        onkeydown: e => { if (e.key === 'Enter') this.quickBuy(i); },
      },
        h('div.pic', itemImg(o.id, r, cell)),
        h('div.tag', o.sale ? h('s', String(d.cost)) : h('b', String(price)), icon('scrap')),
        (o.sale || salvage) && h(`div.flag${salvage ? '.salvage' : ''}`, h('span', salvage ? 'Salvage' : 'Half'), o.sale && h('b', String(price))),
        this.completes(o.id) && h('div.match', { role: 'img', 'aria-label': 'Completes a recipe with your gear' }, icon('fuse')),
        h('div.name', d.name),
        !menu && h('button.pin', { 'aria-pressed': o.held, 'aria-label': o.held ? 'Release this offer' : 'Hold this offer for next round',
          onpointerdown: e => e.stopPropagation(), ondblclick: e => e.stopPropagation(), onclick: () => this.hold(i) }, o.held ? 'Held' : 'Hold'));
      return this.tipOn(el, () => card({ id: o.id, gl: [] }, { have: this.have }), () => ({ ...boxOf(el), x: 962, w: 616 })); // beside the shelves, so no offer is covered
    });
    const cost = R.rerollCost(run);
    if (menu) return h('section.hatch', { 'aria-label': menu === 'core' ? 'Frame cores' : 'Tunings' }, ...slots,
      h('button.reroll', { onclick: () => this.reroll() }, h('b', 'Skip'), h('small', `Buy no ${menu === 'core' ? 'core' : 'tuning'}, see the usual offers`)));
    const p = R.perks(run), odds = Object.entries(R.ODDS).map(([k, by]) => [k, by[Math.min(run.round, by.length) - 1]]);
    return h('section.hatch', { 'aria-label': 'Serving hatch' }, ...slots,
      h('button.reroll', { onclick: () => this.reroll(), disabled: run.scrap < cost }, h('b', 'Restock ', icon('scrap'), String(cost)),
        h('small', run.rerolls < 4 ? `${4 - run.rerolls} at this price` : 'Held offers stay')),
      hint(h('div.odds', { tabindex: 0, 'aria-label': `Chances in round ${run.round}` }, ...odds.map(([k, n]) => h(`span.r-${k}${n ? '' : '.no'}`, `${n}%`))),
        () => h('div.card.plain', h('header', h('h3', `Chances in round ${run.round}`)), h('dl.chances',
          ...odds.flatMap(([k, n]) => [h(`dt.r-${k}`, RARITY[k].name), h('dd', `${n}%`)]),
          h('dt', 'Half price'), h('dd', pct(p.sale)), h('dt', 'Salvage, when the hatch opens'), h('dd', pct(p.salvage)),
          ...(p.swap ? [h('dt', 'Swap offer'), h('dd', pct(p.swap))] : [])),
          p.lift > 0 && h('div.fx', h('p', 'Your punch card moves one offer up a rarity.')))));
  }

  /** Would this offer finish a recipe with gear you already own? */
  completes(id) {
    return RECIPES.some(r => {
      if (!r.all.includes(id)) return false;
      const need = [...r.all], left = [...this.have];
      need.splice(need.indexOf(id), 1);
      return need.every(k => left.includes(k) && left.splice(left.indexOf(k), 1));
    });
  }

  /** Someone at the hatch wants one of your items and offers another for it. */
  swap() {
    const { uid, id } = this.run.swap, it = R.find(this.run, uid);
    const pic = k => { const s = shape(k); return itemImg(k, 0, Math.min(34, 62 / s.w, 58 / s.h)); };
    const mark = on => this.el.querySelector(`.it[data-uid="${uid}"]`)?.classList.toggle('wanted', on);
    const el = h('button.swap', { 'aria-label': `Swap your ${ITEMS[it.id].name} for ${ITEMS[id].name}`, onclick: () => {
      const got = R.swap(this.run);
      sfx('fuse');
      toast(`Swapped ${ITEMS[it.id].name} for ${ITEMS[got.id].name}${this.run.stash.includes(got) ? ', now in storage' : ''}`, 'gold');
      this.changed();
    } }, h('div', pic(it.id)), h('b', 'Swap'), h('div', pic(id)));
    this.tipOn(el, () => h('div.versus', h('div', h('p', 'You give'), card(it, { brief: true })), h('div', h('p', 'You get'), card({ id, gl: [] }, { brief: true }))));
    el.addEventListener('pointerenter', () => mark(true)); el.addEventListener('pointerleave', () => mark(false));
    return el;
  }

  /** Cards for racked gear open beside the board, so its star slots stay visible. */
  tipOn(el, build, anchor = () => boxOf(el)) {
    el.addEventListener('pointerenter', () => { if (!this.drag) showTip(build(), anchor()); });
    el.addEventListener('pointerleave', () => { if (!this.drag) hideTip(); });
    el.addEventListener('focus', () => el.matches(':focus-visible') && showTip(build(), anchor()));
    el.addEventListener('blur', hideTip);
    return el;
  }

  piece(it, cell, from) {
    const d = ITEMS[it.id];
    const el = h(`div.it.t-${d.type}`, { tabindex: 0, 'aria-label': d.name, data: { uid: it.uid },
      onpointerdown: e => this.down(e, { from, it }), ondblclick: () => this.quickMove(it, from),
      onkeydown: e => { if (e.key === 'Enter') this.quickMove(it, from); if (e.key === 'Delete') this.sell(it.uid); } },
      ...tiled(it.id, it.r, cell, from === 'grid' ? c => this.taken.has(`${it.x + c.x},${it.y + c.y}`) : undefined));
    if (d.sockets) el.append(h('div.gems', { style: socketSpot(it.id, it.r, cell) }, ...Array.from({ length: d.sockets }, (_, i) => h('i', it.gl[i] && itemImg(it.gl[i], 0, cell * .3)))));
    if (it.fl) el.append(tastes(it, cell));
    el.addEventListener('pointerenter', () => { if (this.drag) return; this.hover = { it, from }; if (from === 'grid') this.showStars(it); });
    el.addEventListener('pointerleave', () => { if (this.drag) return; this.hover = null; this.marks?.replaceChildren(); });
    const has = list => list.some(p => p.uid === it.uid), recipe = from === 'grid' && this.fus?.find(f => has(f.parts) || has(f.kept));
    return this.tipOn(el, () => card(it, { have: this.have, note: recipe ? `${has(recipe.kept) ? `Helps make ${ITEMS[recipe.out].name} after this battle, and stays.` : `Becomes ${ITEMS[recipe.out].name} after this battle.`} Press F to stop it.` : it.hold ? 'Fusing is off for this item. Press F to allow it.'
      : from === 'grid' && placeOf(it.id) && !worn(this.run.items).includes(it) ? 'Fights from off stage. To put it on the mech, let it touch the rack with the gold outline.'
      : it.gl?.length ? 'Right-click removes the last gland.' : null }),
      from === 'grid' ? () => ({ ...boxOf(el), x: BOARD.x, w: BOARD.w }) : undefined);
  }

  board() {
    const run = this.run;
    this.fus = fusions(run.items);
    this.taken = new Set(run.items.filter(i => !isBag(i)).flatMap(cellsOf).map(c => `${c.x},${c.y}`));
    const slots = run.items.filter(isBag).flatMap(cellsOf).length;
    const layer = bags => run.items.filter(i => isBag(i) === bags).map(it => {
      const el = this.piece(it, C, 'grid');
      el.style.left = `${it.x * C}px`; el.style.top = `${it.y * C}px`;
      if (this.fus.some(f => [...f.parts, ...f.kept].some(p => p.uid === it.uid))) el.classList.add('fusing');
      return el;
    });
    this.marks = h('div.marks');
    const links = this.fus.flatMap(f => [...f.parts, ...f.kept].slice(1).map(p => [f.parts[0], p])).map(pair => {
      const [[x0, y0], [x1, y1]] = pair.map(p => { const s = shape(p.id, p.r); return [(p.x + s.w / 2) * C, (p.y + s.h / 2) * C]; });
      return h('div.fuse', { style: `left:${(x0 + x1) / 2 - 17}px;top:${(y0 + y1) / 2 - 17}px` }, icon('fuse', 'mid'));
    });
    const main = run.items.find(isMain);
    return h('section.board', { 'aria-label': 'Your racks' }, h('div.cells'), h('div.layer', ...layer(true)), main && h('div.main-rack', { style: this.rect(main) }), h('div.layer.gear', ...layer(false), ...links), main && h('div.main-corners', { style: this.rect(main) }), this.marks,
      h('p.usage', h('b', `${this.taken.size}/${slots}`), ' slots in use'));
  }

  tray() {
    const list = [...this.run.stash];
    for (const it of list) { const s = shape(it.id, it.r); if (s.h > 2 && s.h > s.w) it.r = (it.r + 1) % 4; } // long gear lies down
    const size = it => { const s = shape(it.id, it.r); return s.w * s.h; };
    list.sort((a, b) => size(b) - size(a));
    const pile = cell => { // each item goes as low as it fits, as big as the crate allows
      const cols = Math.floor((TRAY.w - 8) / cell), rows = Math.floor((TRAY.h - 2) / cell), full = new Set();
      const at = [];
      for (const it of list) {
        const s = shape(it.id, it.r), room = (x, y) => { for (let i = 0; i < s.w * s.h; i++) if (full.has(`${x + i % s.w},${y + Math.floor(i / s.w)}`)) return false; return true; };
        let spot = null;
        for (let y = 0; y + s.h <= rows && !spot; y++) for (let x = 0; x + s.w <= cols && !spot; x++) if (room(x, y)) spot = { x, y };
        if (!spot) return null;
        for (let i = 0; i < s.w * s.h; i++) full.add(`${spot.x + i % s.w},${spot.y + Math.floor(i / s.w)}`);
        at.push({ it, x: 4 + spot.x * cell, y: spot.y * cell });
      }
      return { cell, at };
    };
    let rows = null;
    for (let c = C; !rows && c > 6; c -= 2) rows = pile(c);
    const free = this.run.items.some(i => !isBag(i));
    const el = h('section.tray', { 'aria-label': 'Storage' }, ...(rows?.at || []).map(({ it, x, y }) => {
      const p = this.piece(it, rows.cell, 'stash');
      p.style.left = `${x}px`; p.style.bottom = `${y}px`;
      return p;
    }), h('div.moves',
      h('button.plain', { onclick: () => this.undo(this.past, this.next), disabled: !this.past.length, title: 'Ctrl+Z' }, 'Undo'),
      h('button.plain', { onclick: () => this.undo(this.next, this.past), disabled: !this.next.length, title: 'Ctrl+Y' }, 'Redo'),
      h('button.plain', { onclick: () => { R.stowAll(this.run); sfx('drop'); this.changed(); }, disabled: !free }, 'Store all')));
    if (!list.length) el.append(h('p.empty', 'Gear left here does nothing in battle.'));
    return el;
  }

  /** The pilot's numbers, on the clipboard. */
  clipboard() {
    const run = this.run, c = CLASSES[run.cls];
    const f = new Fight(R.buildOf(run), { hp: 10, items: [] }, 1), s = f.sides[0];
    const guns = s.units.filter(u => u.def.weapon);
    const use = guns.reduce((n, u) => n + f.cost(u) / f.speedOf(u), 0);
    const dps = guns.reduce((n, u) => {
      const avg = (u.def.dmg[0] + u.def.dmg[1]) / 2 + u.dmg + s.st.spice, acc = Math.max(0, Math.min(1, f.accuracy(u)));
      return n + avg * acc * (1 + f.critChance(u)) / f.speedOf(u);
    }, 0);
    const fed = use > s.regen ? s.regen / use : 1;
    this.stats = { guns: guns.length, use, regen: s.regen };
    const core = run.items.concat(run.stash).find(i => ITEMS[i.id].core);
    const row = (ic, label, value, cls = '') => h(`div.row${cls}`, icon(ic), h('span', label), h('b', value));
    const open = BUFFS.filter(b => s.st[b]).map(b => hint(h('span.chip', icon(b), h('b', String(s.st[b]))), () => note(STATUS[b][0], STATUS[b][1])));
    return h('section.clipboard', { 'aria-label': 'Your mech' },
      h('header', h('h2', c.name), h('span', core ? `${c.frame} ${ITEMS[core.id].frame}` : c.frame)),
      row('scrap', 'Scrap', String(run.scrap), '.cash'),
      row('hull', 'Hull', String(s.maxHp), '.hull'),
      row('charge', 'Charge used / refilled', `${use.toFixed(1)} / ${s.regen.toFixed(1)}`, use > s.regen * 1.6 ? '.bad' : ''),
      row('damage', 'Damage per second', guns.length ? (dps * fed).toFixed(1) : 'no weapon', guns.length ? '' : '.bad'),
      row('armor', 'Opening armor', String(s.armor)),
      row('damage', 'Mech hands / back', ['hands', 'back'].map(p => `${carried(worn(run.items), p).length}/${LIMIT}`).join('  ')),
      h('div.chips', ...open),
      h('footer',
        h('div', h('span', 'Round'), h('b', String(run.round))),
        h('div', h('span', 'Wins'), h('b', run.survival ? String(run.wins) : `${run.wins}/${R.WINS}`)),
        hint(h('div.cores', { role: 'img', 'aria-label': `${run.lives} spare cores left` }, ...Array.from({ length: R.LIVES }, (_, i) => icon(i < run.lives ? 'life' : 'dead'))), () => note('Spare cores', CORES))));
  }

  advice() {
    const { guns, use, regen } = this.stats, run = this.run;
    let t;
    if (run.menu === 'core') t = 'A frame core refits your mech for the rest of the run. Buy one, or skip.';
    else if (run.menu) t = 'A tuning changes how your whole kit works. Buy one, or skip.';
    else if (!guns) t = 'You have no weapon racked. Drag one from the hatch onto your racks.';
    else if (this.fus.length) t = `${ITEMS[this.fus[0].out].name} will fuse after this battle.`;
    else if (!worn(run.items).some(i => ITEMS[i.id].weapon)) t = 'Your mech holds no weapon. Let one touch the rack with the gold outline.';
    else if (use > regen * 1.6) t = 'Your weapons burn {charge} faster than it refills, so some attacks will be skipped.';
    else if (run.stash.length) t = 'Gear in storage does nothing. Rack it, or sell it.';
    else t = ['Press R or right-click while dragging to rotate.', 'Hover an item to see its {star} slots. Fill them with the right neighbours.',
      'Racks can move too, and they carry what is inside.', 'Hold an offer to keep it for the next round.'][run.round % 4];
    return h('p.advice', h('span', ...rich(t)));
  }

  // ---------------------------------------------------------------- marks
  star({ x, y, c, lit }) { return h(`div.star${lit ? '.on' : ''}`, { style: `left:${x * C}px;top:${y * C}px` }, icon(c === '+' ? 'dia' : 'star')); }
  showStars(it) {
    if (isBag(it)) return;
    this.marks.replaceChildren(...starLinks(this.run.items, it).map(l => this.star(l)));
  }

  showDrop() {
    const d = this.drag, run = this.run;
    const skip = new Set([d.it.uid, ...(d.riders || []).map(i => i.uid)]);
    const others = run.items.filter(i => !skip.has(i.uid));
    const spot = this.spot();
    d.target = null; d.host = null; d.full = false;
    const out = [];
    if (spot) {
      const p = d.p, cx = Math.floor((p.x - GX) / C), cy = Math.floor((p.y - GY) / C);
      if (ITEMS[d.it.id].type === 'gland') {
        const host = run.items.find(o => !isBag(o) && o.uid !== d.it.uid && R.freeSockets(o) > 0 && cellsOf(o).some(c => c.x === cx && c.y === cy));
        if (host) {
          d.host = host;
          this.marks.replaceChildren(...cellsOf(host).map(c => h('div.spot.gem', { style: `left:${c.x * C}px;top:${c.y * C}px` })));
          return;
        }
      }
      const next = { ...d.it, ...spot, r: d.it.r }, t = test(others, next);
      const bag = isBag(next), ok = bag ? t.ok : !t.unsupported && !t.full;
      d.full = !bag && !t.unsupported && t.full;
      const cls = ok ? (t.hits.length ? 'swap' : 'ok') : 'bad';
      for (const c of cellsOf(next)) if (c.x >= 0 && c.y >= 0 && c.x < COLS && c.y < ROWS) out.push(h(`div.spot.${cls}`, { style: `left:${c.x * C}px;top:${c.y * C}px` }));
      if (ok) {
        d.target = spot;
        if (!bag) {
          const all = [...others.filter(o => !t.hits.includes(o)), next];
          for (const l of starLinks(all, next)) out.push(this.star(l));
          for (const o of all) if (o !== next && !isBag(o)) for (const l of starLinks(all, o)) if (l.item === next) out.push(this.star(l), h('div.linked', { style: this.rect(o) }));
        }
      }
    }
    this.marks.replaceChildren(...out);
  }
  rect(o) { const s = shape(o.id, o.r); return `left:${o.x * C}px;top:${o.y * C}px;width:${s.w * C}px;height:${s.h * C}px`; }

  // ---------------------------------------------------------------- dragging
  spot() {
    const { p, ox, oy, it } = this.drag, s = shape(it.id, it.r);
    const x = Math.round((p.x - ox - GX) / C), y = Math.round((p.y - oy - GY) / C);
    return x > -s.w && y > -s.h && x < COLS && y < ROWS && inBox(p, BOARD) ? { x, y } : null;
  }

  down(e, src) {
    if (e.button || this.drag) return;
    e.preventDefault();
    e.currentTarget.focus({ preventScroll: true });
    const p = at(e), pic = boxOf(e.currentTarget.querySelector('img')), s = shape(src.it.id, src.it.r);
    const fx = Math.max(.08, Math.min(.92, (p.x - pic.x) / pic.w)), fy = Math.max(.08, Math.min(.92, (p.y - pic.y) / pic.h));
    this.drag = { ...src, home: src.it, it: { ...src.it }, node: e.currentTarget, p, start: p, ox: fx * s.w * C, oy: fy * s.h * C, live: false,
      riders: src.from === 'grid' && isBag(src.it) ? contents(this.run.items, src.it) : [] };
  }

  lift() {
    const d = this.drag;
    d.live = true;
    for (let r = 0; r < 4; r++) new Image().src = itemUrl(d.it.id, r); // so that turning it doesn't flicker
    hideTip(); sfx('pick');
    d.node.classList.add('lifted');
    for (const r of d.riders) this.el.querySelector(`[data-uid="${r.uid}"]`)?.classList.add('lifted');
    d.el = h('div.held-item');
    this.el.classList.add('dragging', isBag(d.it) ? 'moves-rack' : 'moves-gear');
    if (d.from !== 'shop') this.el.classList.add('sellable');
    if (d.from === 'grid' && !isBag(d.it)) this.vacate(cellsOf(d.home));
    stage().append(d.el);
    this.skin();
  }
  /** Show the slots of the gear in hand as free. Dropping it draws everything again. */
  vacate(cells) {
    for (const rack of this.run.items.filter(isBag)) {
      const holes = this.el.querySelectorAll(`.board [data-uid="${rack.uid}"] .hole`);
      cellsOf(rack).forEach((c, i) => { if (cells.some(o => o.x === c.x && o.y === c.y)) holes[i].classList.add('free'); });
    }
  }

  skin() {
    const d = this.drag;
    d.el.replaceChildren(...tiled(d.it.id, d.it.r, C), ...(d.it.r === d.home.r ? d.riders : []).map(r => {
      return h('div', { style: `left:${(r.x - d.home.x) * C}px;top:${(r.y - d.home.y) * C}px` }, ...tiled(r.id, r.r, C));
    }));
  }

  move(e) {
    const d = this.drag;
    if (!d) return;
    d.p = at(e);
    if (!d.live) { if (Math.hypot(d.p.x - d.start.x, d.p.y - d.start.y) < 5) return; this.lift(); }
    this.follow();
  }
  follow() {
    const d = this.drag;
    d.el.style.transform = `translate(${d.p.x - d.ox}px,${d.p.y - d.oy}px)`;
    this.el.classList.toggle('over-chute', d.from !== 'shop' && inBox(d.p, CHUTE));
    this.showDrop();
  }
  rotate() {
    const d = this.drag;
    if (!d?.live) return;
    const s = shape(d.it.id, d.it.r);
    [d.ox, d.oy] = [s.h * C - d.oy, d.ox];
    d.it.r = (d.it.r + 1) % 4;
    sfx('turn');
    this.skin(); this.follow();
  }

  up() {
    const d = this.drag;
    if (!d) return;
    this.drag = null;
    if (!d.live) return;
    d.el.remove();
    this.el.classList.remove('dragging', 'moves-rack', 'moves-gear', 'sellable', 'over-chute');
    const run = this.run;
    const pay = () => this.pay(d.slot);
    if (d.host) {
      const g = d.from === 'shop' ? pay() : d.home;
      if (g && R.socket(run, g.uid, d.host.uid)) { R.settle(run); sfx('fuse'); }
    } else if (d.target) {
      const it = d.from === 'shop' ? pay() : d.home;
      if (it) {
        const res = R.place(run, it.uid, d.target.x, d.target.y, d.it.r);
        sfx(res.ok ? 'drop' : 'bad');
        if (d.from === 'shop') sfx('buy');
      }
    } else if (d.full) this.refuse(d.it.id);
    else if (d.from !== 'shop' && inBox(d.p, CHUTE)) { this.sell(d.home.uid); return; } else if (inBox(d.p, TRAY)) {
      if (d.from === 'shop') { if (pay()) sfx('buy'); } else { d.home.r = d.it.r; if (d.from === 'grid') R.stow(run, d.home.uid); sfx('drop'); }
    }
    this.changed();
  }

  pay(i) {
    const full = R.barred(this.run, ITEMS[this.run.shop[i].id]);
    const it = R.buy(this.run, i);
    if (!it) { sfx('bad'); toast(full ? 'You can own only one spirit.' : 'Not enough scrap.', 'bad'); }
    this.tell('gold');
    return it;
  }
  sell(uid) {
    const it = R.find(this.run, uid);
    if (R.keeps(it)) { sfx('bad'); toast(`Your ${isMain(it) ? 'starting rack' : 'frame core'} cannot be sold.`, 'bad'); return this.changed(); }
    sfx('sell');
    toast(`Sold ${ITEMS[it.id].name} for ${R.sell(this.run, uid)} scrap.`);
    this.changed();
  }
  quickBuy(i) {
    const it = this.pay(i);
    if (!it) return;
    sfx('buy');
    this.quickMove(it, 'stash');
  }
  quickMove(it, from) {
    if (from === 'grid') R.stow(this.run, it.uid);
    else {
      const s = findSpot(this.run.items, it);
      if (s) R.place(this.run, it.uid, s.x, s.y, s.r);
      else toast('No free space on your racks.', 'bad');
    }
    sfx('drop');
    this.changed();
  }
  /** Say why the mech can't wear this. */
  refuse(id) {
    sfx('bad');
    toast(`The mech’s ${placeOf(id) === 'back' ? 'back is' : 'hands are'} full. Swap one out, or use another rack.`, 'bad');
  }
  hold(i) { const o = this.run.shop[i]; if (this.run.menu) return; o.held = !o.held; sfx('click'); this.changed(); }
  reroll() { if (R.reroll(this.run)) { sfx('roll'); this.changed(); } }

  key(e) {
    if (document.querySelector('.veil')) return;
    const k = e.key.toLowerCase();
    if (e.ctrlKey || e.metaKey) {
      if (k !== 'z' && k !== 'y') return;
      e.preventDefault();
      return k === 'y' || e.shiftKey ? this.undo(this.next, this.past) : this.undo(this.past, this.next);
    }
    if (k === 'r') this.drag ? this.rotate() : null;
    if (k === 'escape' && this.drag) { const d = this.drag; this.drag = null; d.el?.remove(); this.el.classList.remove('dragging', 'moves-rack', 'moves-gear', 'sellable', 'over-chute'); this.draw(); }
    if (k === 'f' && this.hover?.from === 'grid' && !isBag(this.hover.it)) { this.hover.it.hold = !this.hover.it.hold; sfx('click'); this.changed(); }
  }
  wheel(e) { if (this.drag?.live) { e.preventDefault(); this.rotate(); } }
  menu(e) {
    if (this.drag) { e.preventDefault(); return this.rotate(); }
    const offer = e.target.closest?.('.offer[data-slot]'), piece = e.target.closest?.('.it');
    if (offer) { e.preventDefault(); this.hold(+offer.dataset.slot); } else if (piece) {
      e.preventDefault();
      if (R.eject(this.run, +piece.dataset.uid)) { sfx('pick'); this.changed(); }
    }
  }
}
