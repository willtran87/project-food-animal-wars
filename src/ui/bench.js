// Between-battle screen: serving hatch (shop), racks, storage tray, sell chute.
import { ITEMS, CLASSES, RARITY, RECIPES } from '../data/items.js';
import * as R from '../core/run.js';
import { COLS, ROWS, shape, cellsOf, test, starLinks, fusions, contents, isBag, isMain, worn, findSpot } from '../core/grid.js';
import { LIMIT, carried, placeOf } from '../core/arms.js';
import { Fight, BUFFS } from '../core/fight.js';
import { STATUS, pct } from '../core/text.js';
import { h, icon, rich, card, note, showTip, hideTip, hint, at, boxOf, toast, stage } from './dom.js';
import { itemImg, itemUrl, PilotView } from './art.js';
import { sfx } from './sound.js';
import { openManual, openSettings } from './panels.js';

const C = 64, GX = 440, GY = 112;
const TRAY = { x: 24, y: 652, w: 1236, h: 234 };
const inBox = (p, b) => p.x >= b.x && p.y >= b.y && p.x < b.x + b.w && p.y < b.y + b.h;
const CHUTE = { x: 1276, y: 652, w: 142, h: 234 }, SWAP = 118; // the swap offer takes the lower part of the chute
const BOARD = { x: GX - 20, y: GY - 20, w: COLS * C + 40, h: ROWS * C + 40 };

const lies = l => l.at.map(p => [p.uid, p.x, p.y, p.r].join()).sort().join(' ');

export function rationCard(run) {
  const punch = Array.from({ length: R.WINS }, (_, i) => h(`span.punch${i < run.wins ? '.done' : ''}`, i < run.wins ? icon('medal') : String(i + 1)));
  const cores = Array.from({ length: R.LIVES }, (_, i) => icon(i < run.lives ? 'life' : 'dead'));
  return h('div.ration',
    h('div.round', h('b', `Round ${run.round}`), h('span', run.survival ? `Survival, ${run.wins} wins` : `${CLASSES[run.cls].name}`)),
    h('div.punches', { role: 'img', 'aria-label': `${run.wins} of ${R.WINS} wins` }, ...punch),
    hint(h('div.cores', { role: 'img', 'aria-label': `${run.lives} spare cores left` }, ...cores), () => note('Spare cores', 'Losing a battle burns one core. Lose all five and the run ends. One comes back at round 8, and one if you go on after ten wins.')));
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
    (this.run.news || []).forEach(n => toast(`${ITEMS[n.id].name}: ${[n.scrap && `+${n.scrap} scrap`, ...n.got.map(id => ITEMS[id].name)].filter(Boolean).join(', ')}`));
    this.run.news = [];
    let last = performance.now();
    const loop = now => {
      if (!this.el.isConnected) return;
      this.pilot.tick((now - last) / 1000, this.app.settings.still);
      last = now;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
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
      rationCard(run),
      h('div.purse', icon('scrap'), h('b', String(run.scrap)), h('span', 'scrap')),
      h('nav.tools', h('button.plain', { onclick: () => openManual(run.cls) }, 'Field manual'), h('button.plain', { onclick: () => openSettings(this.app) }, 'Settings')),
      this.hatch(), this.board(), this.side(), this.tray(), this.advice(),
      h(`div.chute${run.swap ? '.short' : ''}`, { 'aria-label': 'Sell chute' }, icon('scrap', 'big'), h('b', 'Sell'), h('span', run.swap ? 'For half its price' : 'Drop gear here for half its price')),
      run.swap ? this.swap() : '',
      h('button.fight', { onclick: () => this.app.fight() }, h('b', 'Fight'), h('span', `Round ${run.round}`)),
    );
  }

  hatch() {
    const run = this.run, menu = run.menu;
    const slots = run.shop.map((o, i) => {
      if (!o) return h('div.offer.sold', h('span', 'Sold'));
      const d = ITEMS[o.id], s = shape(o.id), cell = Math.min(80, 150 / s.w, 104 / s.h), price = R.priceOf(o), salvage = R.isSalvage(o.id);
      const el = h(`div.offer.r-${d.rarity}${o.held ? '.held' : ''}${price > run.scrap ? '.dear' : ''}${menu ? '.special' : ''}`, {
        tabindex: 0, role: 'button', 'aria-label': `${d.name}, ${price} scrap`, data: { slot: i },
        onpointerdown: e => this.down(e, { from: 'shop', slot: i, it: { uid: -1, id: o.id, x: 0, y: 0, r: 0, gl: [] } }),
        ondblclick: () => this.quickBuy(i),
        onkeydown: e => { if (e.key === 'Enter') this.quickBuy(i); },
      },
        h('div.pic', itemImg(o.id, 0, cell)),
        h('div.name', d.name),
        h('div.tag', o.sale && h('s', String(d.cost)), icon('scrap'), h('b', String(price))),
        (o.sale || salvage) && h(`div.sale${salvage ? '.salvage' : ''}`, salvage ? 'Salvage' : 'Half price'),
        this.completes(o.id) && h('div.match', { role: 'img', 'aria-label': 'Completes a recipe with your gear' }, icon('fuse')),
        !menu && h('button.pin', { 'aria-pressed': o.held, 'aria-label': o.held ? 'Release this offer' : 'Hold this offer for next round',
          onpointerdown: e => e.stopPropagation(), ondblclick: e => e.stopPropagation(), onclick: () => this.hold(i) }, o.held ? 'Held' : 'Hold'));
      return this.tipOn(el, () => card({ id: o.id, gl: [] }, { have: this.have }));
    });
    const cost = R.rerollCost(run);
    if (menu) return h('section.hatch', { 'aria-label': menu === 'core' ? 'Frame cores' : 'Tunings' }, ...slots,
      h('button.reroll', { onclick: () => this.reroll() }, h('b', 'Skip'), h('small', menu === 'core' ? 'Buy no core and see the usual offers' : 'Buy no tuning and see the usual offers')));
    const p = R.perks(run), odds = Object.entries(R.ODDS).map(([k, by]) => [k, by[Math.min(run.round, by.length) - 1]]);
    return h('section.hatch', { 'aria-label': 'Serving hatch' }, ...slots, h('div.restock',
      h('button.reroll', { onclick: () => this.reroll(), disabled: run.scrap < cost }, h('b', 'Restock'), h('span', icon('scrap'), String(cost)),
        h('small', run.rerolls < 4 ? `${4 - run.rerolls} at this price` : 'Held offers stay')),
      hint(h('div.odds', { tabindex: 0, 'aria-label': `Chances in round ${run.round}` }, ...odds.map(([k, n]) => h(`span.r-${k}${n ? '' : '.no'}`, String(n)))),
        () => h('div.card.plain', h('header', h('h3', `Chances in round ${run.round}`)), h('dl.chances',
          ...odds.flatMap(([k, n]) => [h(`dt.r-${k}`, RARITY[k].name), h('dd', `${n}%`)]),
          h('dt', 'Half price'), h('dd', pct(p.sale)), h('dt', 'Salvage, when the hatch opens'), h('dd', pct(p.salvage)),
          ...(p.swap ? [h('dt', 'Swap offer'), h('dd', pct(p.swap))] : [])),
          p.lift > 0 && h('div.fx', h('p', 'Your punch card moves one offer up a rarity.'))))));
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
    const pic = k => { const s = shape(k); return itemImg(k, 0, Math.min(40, 54 / s.w, 58 / s.h)); };
    const mark = on => this.el.querySelector(`.it[data-uid="${uid}"]`)?.classList.toggle('wanted', on);
    const el = h('button.swap', { 'aria-label': `Swap your ${ITEMS[it.id].name} for ${ITEMS[id].name}`, onclick: () => {
      const got = R.swap(this.run);
      sfx('fuse');
      toast(`Swapped ${ITEMS[it.id].name} for ${ITEMS[got.id].name}${this.run.stash.includes(got) ? ', now in storage' : ''}`, 'gold');
      this.changed();
    } }, h('div.pair', h('div', pic(it.id)), h('div', pic(id))), h('b', 'Swap'));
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
      onkeydown: e => { if (e.key === 'Enter') this.quickMove(it, from); if (e.key === 'Delete') this.sell(it.uid); } }, itemImg(it.id, it.r, cell));
    if (d.sockets) el.append(h('div.gems', ...Array.from({ length: d.sockets }, (_, i) => h('i', it.gl[i] && itemImg(it.gl[i], 0, cell * .3)))));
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
    return h('section.board', { 'aria-label': 'Your racks' }, h('div.cells'), h('div.layer', ...layer(true)), h('div.layer.gear', ...layer(false), ...links), main && h('div.main-rack', { style: this.rect(main) }), this.marks);
  }

  tray() {
    const list = [...this.run.stash].sort((a, b) => shape(b.id, b.r).h - shape(a.id, a.r).h);
    const lay = cell => { // in rows, clear of the buttons on the right
      let x = 14, y = 12, rowh = 0;
      const at = list.map(it => {
        const s = shape(it.id, it.r), w = s.w * cell;
        if (x + w > TRAY.w - 128) { x = 14; y += rowh + 8; rowh = 0; }
        const spot = { it, x, y };
        x += w + 14; rowh = Math.max(rowh, s.h * cell);
        return spot;
      });
      return { cell, at, h: y + rowh };
    };
    let rows = lay(44);
    for (let c = 40; rows.h > TRAY.h - 10 && c >= 16; c -= 4) rows = lay(c);
    const free = this.run.items.some(i => !isBag(i));
    const el = h('section.tray', { 'aria-label': 'Storage' }, ...rows.at.map(({ it, x, y }) => {
      const p = this.piece(it, rows.cell, 'stash');
      p.style.left = `${x}px`; p.style.top = `${y}px`;
      return p;
    }), h('div.moves',
      h('button.plain', { onclick: () => this.undo(this.past, this.next), disabled: !this.past.length, title: 'Ctrl+Z' }, 'Undo'),
      h('button.plain', { onclick: () => this.undo(this.next, this.past), disabled: !this.next.length, title: 'Ctrl+Y' }, 'Redo'),
      h('button.plain', { onclick: () => { R.stowAll(this.run); sfx('drop'); this.changed(); }, disabled: !free }, 'Store all')));
    if (!list.length) el.append(h('p.empty', 'Storage. Gear left here does nothing in battle.'));
    return el;
  }

  side() {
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
    const row = (ic, label, value, bad) => h(`div.row${bad ? '.bad' : ''}`, icon(ic), h('span', label), h('b', value));
    const open = BUFFS.filter(b => s.st[b]).map(b => hint(h('span.chip', icon(b), h('b', String(s.st[b]))), () => note(STATUS[b][0], STATUS[b][1])));
    return h('section.side',
      h('div.bay', this.pilot.el),
      h('div.who', h('h2', c.name), h('span', core ? `${c.frame} ${ITEMS[core.id].frame}` : `${c.frame} frame`)),
      h('div.readout',
        row('hull', 'Hull', String(s.maxHp)),
        row('damage', 'Damage per second', guns.length ? (dps * fed).toFixed(1) : 'no weapon', !guns.length),
        row('charge', 'Charge used / refilled', `${use.toFixed(1)} / ${s.regen.toFixed(1)}`, use > s.regen * 1.6),
        row('armor', 'Opening armor', String(s.armor)),
        row('damage', 'On the mech: hands / back', ['hands', 'back'].map(p => `${carried(worn(run.items), p).length} of ${LIMIT}`).join(' / ')),
        h('div.chips', ...open)));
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
  star(x, y, on) { return h(`div.star${on ? '.on' : ''}`, { style: `left:${x * C}px;top:${y * C}px` }, icon('star')); }
  showStars(it) {
    if (isBag(it)) return;
    this.marks.replaceChildren(...starLinks(this.run.items, it).map(l => this.star(l.x, l.y, l.item)));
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
          for (const l of starLinks(all, next)) out.push(this.star(l.x, l.y, l.item));
          for (const o of all) if (o !== next && !isBag(o)) for (const l of starLinks(all, o)) if (l.item === next) out.push(this.star(l.x, l.y, true), h('div.linked', { style: this.rect(o) }));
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
    this.el.classList.add('dragging');
    if (d.from !== 'shop') this.el.classList.add('sellable');
    stage().append(d.el);
    this.skin();
  }
  skin() {
    const d = this.drag;
    d.el.replaceChildren(itemImg(d.it.id, d.it.r, C), ...(d.it.r === d.home.r ? d.riders : []).map(r => {
      const i = itemImg(r.id, r.r, C);
      i.style.left = `${(r.x - d.home.x) * C}px`; i.style.top = `${(r.y - d.home.y) * C}px`;
      return i;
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
    this.el.classList.toggle('over-chute', d.from !== 'shop' && inBox(d.p, this.chute()));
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
    this.el.classList.remove('dragging', 'sellable', 'over-chute');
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
    else if (d.from !== 'shop' && inBox(d.p, this.chute())) { this.sell(d.home.uid); return; } else if (inBox(d.p, TRAY)) {
      if (d.from === 'shop') { if (pay()) sfx('buy'); } else { d.home.r = d.it.r; if (d.from === 'grid') R.stow(run, d.home.uid); sfx('drop'); }
    }
    this.changed();
  }

  chute() { return this.run.swap ? { ...CHUTE, h: CHUTE.h - SWAP } : CHUTE; }
  pay(i) {
    const sealed = this.run.shop[i]?.id === 'envelope', it = R.buy(this.run, i);
    if (!it) { sfx('bad'); toast('Not enough scrap.', 'bad'); }
    if (it && sealed) toast(`The envelope held ${ITEMS[it.id].name}.`, 'gold');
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
    if (k === 'escape' && this.drag) { const d = this.drag; this.drag = null; d.el?.remove(); this.el.classList.remove('dragging', 'sellable', 'over-chute'); this.draw(); }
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
