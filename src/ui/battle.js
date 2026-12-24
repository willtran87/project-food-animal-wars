// Plays a Fight in real time and reports what each item did.
import { ITEMS } from '../data/items.js';
import { Fight, DT, BUFFS, DEBUFFS } from '../core/fight.js';
import { COLS, ROWS, shape, isBag, relations } from '../core/grid.js';
import { STATUS } from '../core/text.js';
import { h, icon, stage, card, tastes, note, showTip, hideTip, hint, boxOf } from './dom.js';
import { itemImg, itemUrl, tiled, socketSpot, PilotView } from './art.js';
import { outline, pulse, wires } from './links.js';
import { spark, strike } from './arcs.js';
import { sfx } from './sound.js';
import { holdMusic, music, playMusic, stopMusic } from './music.js';
import { deed, heft, voice } from '../mech/voices.js';
import { RISE, partner, place, rise } from './floats.js';

const SPOT = [{ x: 568, y: 590 }, { x: 1032, y: 590 }], SIZE = 460; // pilot centres and drawn size
const BOARD = { cell: 48, x: [24, 1144], y: 142 };
const HUE = { hurt: '#ffb08a', crit: '#ffe14d', soak: '#c0cabf', heal: '#cdea84', rot: '#8fbf4f', melt: '#f0774a', barbs: '#d6baea' };
const APART = 130, AGAIN = 380; // milliseconds between two small sounds of one side, and between two of the same kind
const CORNERED = 'This mech fell below half its hull. Everything it owns that works while Cornered is switched on.';

export class Battle {
  constructor(app, foe, seed, done) {
    this.app = app; this.done = done;
    this.mine = app.mine; this.foe = foe;
    this.fight = new Fight(this.mine, foe, seed);
    this.speed = app.settings.speed || 1; this.paused = false; this.bank = 0; this.log = []; this.floats = []; this.shots = []; this.bits = [];
    this.key = this.key.bind(this);
  }

  // What the 3D battle replaces: where things sit, who stands in the arena, and how blows look.
  /** The racks of side i: the size of a slot, which part of the grid is shown (from x0, y0, w by h slots), and where that part is on the screen. */
  tray(i) { return { cell: BOARD.cell, x0: 0, y0: 0, w: COLS, h: ROWS, x: BOARD.x[i], y: BOARD.y }; }
  /** How large the screen is, in stage units. */
  size = { w: 1600, h: 900 };
  spot(i) { return SPOT[i]; }
  font(size) { return `${size}px "Jersey 10"`; }
  /** Where damage that was stopped is written. */
  stopSpot(e, p) { return p; }
  /** Milliseconds between the last blow and the result. */
  get outro() { return 900; }
  /** Elements that go behind the effects layer. */
  scenery() {
    this.pilots = [new PilotView(this.mine.cls, 0, SIZE), new PilotView(this.foe.skin, 1, SIZE)];
    this.pilots.forEach((p, i) => { p.el.style.left = `${SPOT[i].x - SIZE / 2}px`; p.el.style.top = `${SPOT[i].y - SIZE * .525}px`; });
    return [...SPOT.map(s => h('div.shade', { style: `left:${s.x - 170}px;top:${s.y + 138}px` })), ...this.pilots.map(p => p.el)];
  }
  animate(dt) {
    this.pilots.forEach((p, i) => { p.tick(dt * Math.min(this.speed, 2), this.app.settings.still); p.el.classList.toggle('untouchable', this.fight.sides[i].invuln > 0); });
  }
  swing(e) {
    const from = this.spot(e.side), to = this.spot(1 - e.side);
    this.pilots[e.side].play('attack', .42);
    if (!e.melee) this.shots.push({ x0: from.x + (e.side ? -110 : 110), y0: from.y - 20, x1: to.x, y1: to.y - 30 + (Math.random() - .5) * 60, t: 0, len: .16 });
    else this.lunge(e.side);
  }
  struck(e) {
    if (e.tag !== 'melt' && e.tag !== 'rot') this.pilots[e.side].play('hurt', .26);
    this.spray(this.spot(e.side), e.n > 0 ? HUE.hurt : HUE.soak, Math.min(14, 3 + (e.n + e.soak) / 2));
    if (e.crit && !this.app.settings.still) this.el.animate([{ transform: 'translate(5px,-3px)' }, { transform: 'translate(-4px,2px)' }, { transform: 'none' }], { duration: 160 });
  }
  fallen(i) { this.pilots[i].dead = true; }

  mount() {
    playMusic('battle', { afresh: true, slowly: 1.2 });
    const names = [{ name: 'You', sub: this.app.className }, { name: this.foe.call, sub: `${this.foe.name} replay` }];
    this.ui = [0, 1].map(i => this.sideUi(i, names[i]));
    this.fx = h('canvas.fx', { width: 1600, height: 900 });
    this.g = this.fx.getContext('2d');
    this.clock = h('b', '0');
    this.clockNote = h('span', `Meltdown at ${+this.fight.dusk.toFixed(1)}s`);
    this.speeds = [1, 2, 4].map(n => h('button', { onclick: () => this.setSpeed(n), 'aria-pressed': n === this.speed }, `${n}×`));
    this.pauseBtn = h('button', { onclick: () => this.pause() }, 'Pause');
    this.el = h('div.screen.battle', h('div.night'),
      ...this.ui.map(u => u.el), h('div.clock', this.clock, this.clockNote),
      ...this.scenery(),
      this.fx,
      h('div.controls', this.pauseBtn, ...this.speeds, h('button', { onclick: () => this.skip() }, 'Skip to result')));
    stage().append(this.el);
    addEventListener('keydown', this.key);
    this.take(); // battle-start effects
    let last = performance.now();
    const loop = now => {
      if (!this.el.isConnected) return;
      this.frame(Math.min(.1, (now - last) / 1000));
      last = now;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  unmount() { removeEventListener('keydown', this.key); hideTip(); this.el.remove(); stopMusic(); }

  sideUi(i, who) {
    const s = this.fight.sides[i], tray = this.tray(i), C = tray.cell;
    const u = { hpFill: h('i.fill'), hpLag: h('i.lag'), hpText: h('b'), armor: h('div.plate', icon('armor'), h('b')), chFill: h('i.fill'), chText: h('b'), chips: h('div.chips'), units: new Map(), sparks: new Map() };
    u.grid = h('div.slots', { style: `left:${-tray.x0 * C}px;top:${-tray.y0 * C}px` });
    u.board = h('div.mini', { style: `--cell:${C}px;--w:${tray.w};--h:${tray.h}` }, h('div.cells'), u.grid);
    const rel = relations(s.units.map(x => x.it)), hoses = h('div.layer'), els = new Map(), still = this.app.settings.still;
    const focus = it => { hoses.replaceChildren(wires(rel, C, { it, still, gear: s.units.map(x => x.it) })); outline(u.board, els, rel, it); };
    for (const bags of [true, false]) for (const unit of s.units) if (isBag(unit.it) === bags) {
      const it = unit.it, sh = shape(it.id, it.r);
      const el = h(`div.it${bags ? '' : '.gear'}`, { style: `left:${it.x * C}px;top:${it.y * C}px;width:${sh.w * C}px;height:${sh.h * C}px` }, ...tiled(it.id, it.r, C));
      const cool = unit.cd ? h('i.cool', { style: `-webkit-mask-image:url(${itemUrl(it.id, it.r)});mask-image:url(${itemUrl(it.id, it.r)})` }, h('u')) : null;
      if (cool) el.append(cool);
      if (it.gl?.length) el.append(h('div.gems', { style: socketSpot(it.id, it.r, C) }, ...it.gl.map(g => h('i', itemImg(g, 0, C * .3)))));
      if (it.fl) el.append(tastes(it, C));
      if (unit.queue && !unit.def.rail) el.append(h('b.turn', String(unit.at + 1)));
      el.addEventListener('pointerenter', () => { focus(it); showTip(card(it, { brief: true }), boxOf(u.board)); });
      el.addEventListener('pointerleave', () => { focus(null); hideTip(); });
      els.set(it.uid, el);
      u.units.set(unit.uid, { unit, el, bar: cool?.firstChild, get x() { return tray.x + (it.x - tray.x0 + sh.w / 2) * C; }, get y() { return tray.y + (it.y - tray.y0 + sh.h / 2) * C; } });
      u.grid.append(el);
    }
    focus(null);
    u.grid.append(hoses);
    u.el = h(`section.combatant.s${i}`,
      h('div.plateau', h('div.id', h('b', who.name), h('span', who.sub)),
        h('div.bar.hp', u.hpLag, u.hpFill, h('span', icon('hull'), u.hpText), u.armor),
        h('div.bar.ch', { style: `--n:${s.maxCharge}` }, u.chFill, h('span', icon('charge'), u.chText))),
      u.board, u.chips);
    u.lag = 1;
    return u;
  }

  // ---------------------------------------------------------------- loop
  frame(dt) {
    const run = this.paused ? 0 : dt * this.speed;
    if (!this.ended) {
      this.bank += run;
      while (this.bank >= DT && this.fight.over === null) { this.bank -= DT; this.fight.step(); this.take(); }
    }
    this.animate(this.paused ? 0 : dt);
    this.paint(dt);
    this.effects(this.paused ? 0 : dt * Math.min(2, Math.max(1, this.speed)));
    if (this.fight.over !== null && !this.ended) this.end();
  }

  paint(dt) {
    const f = this.fight;
    this.clock.textContent = f.t.toFixed(1);
    f.sides.forEach((s, i) => {
      const u = this.ui[i], hp = Math.max(0, s.hp) / s.maxHp;
      u.lag = u.lag > hp ? Math.max(hp, u.lag - dt * .5) : hp;
      u.hpFill.style.transform = `scaleX(${hp})`;
      u.hpLag.style.transform = `scaleX(${u.lag})`;
      this.text(u.hpText, `${Math.max(0, s.hp)} / ${s.maxHp}`);
      this.text(u.armor.lastChild, String(s.armor));
      u.armor.classList.toggle('none', !s.armor);
      u.chFill.style.transform = `scaleX(${Math.min(1, s.charge / s.maxCharge)})`;
      this.text(u.chText, s.charge.toFixed(1));
      u.board.classList.toggle('stunned', s.stun > 0);
      const heat = f.cornered(s) ? Math.ceil(s.rage - f.t) : 0;
      u.board.classList.toggle('cornered', heat > 0);
      for (const q of u.units.values()) if (q.lit !== q.unit.lit > 0) q.el.classList.toggle('live', q.lit = q.unit.lit > 0);
      for (const q of u.units.values()) if (q.bar) q.bar.style.transform = `translateY(${q.unit.used || q.unit.gone ? -101 : -100 * Math.min(1, q.unit.p)}%)`;
      const sig = [...BUFFS, ...DEBUFFS].map(k => s.st[k]).join() + heat;
      if (sig !== u.sig) {
        u.sig = sig;
        u.chips.replaceChildren(...heat ? [hint(h('span.chip.hot', h('b', `Cornered ${heat}s`)), () => note('Cornered', CORNERED))] : [], ...[...BUFFS, ...DEBUFFS].filter(k => s.st[k] > 0).map(k =>
          hint(h(`span.chip${DEBUFFS.includes(k) ? '.foul' : ''}`, icon(k, 'mid'), h('b', String(s.st[k]))), () => note(STATUS[k][0], STATUS[k][1]))));
      }
    });
  }
  text(el, t) { if (el.textContent !== t) el.textContent = t; }

  // ---------------------------------------------------------------- events
  take(quiet) {
    for (const e of this.fight.events) { this.record(e); if (!quiet) this.show(e); }
    this.fight.events.length = 0;
  }

  record(e) {
    const who = i => (i ? this.foe.call : 'you'), name = e.id ? ITEMS[e.id].name : '', does = verb => (e.side ? `${this.foe.call} ${verb}s` : `You ${verb}`);
    const t = {
      hurt: () => (e.tag === 'rot' ? `Rot deals ${e.n} to ${who(e.side)}` : e.tag === 'melt' ? `Meltdown deals ${e.n} to ${who(e.side)}` : e.tag === 'barbs' ? `Barbs deal ${e.n + e.soak} to ${who(e.side)}`
        : e.n + e.soak === 0 ? `${name} hits ${who(e.side)}, but the damage is stopped`
        : `${name} ${e.crit ? 'crits' : 'hits'} ${who(e.side)} for ${e.n + e.soak}${e.soak ? ` (${e.soak} on armor)` : ''}`),
      miss: () => `${name} misses`, reflect: () => `${does('send')} ${e.n} ${STATUS[e.s][0]} back`, kept: () => `${does('protect')} 1 ${STATUS[e.s][0]}`, denied: () => `${does('gain')} no ${STATUS[e.s][0]}`, empty: () => `${name} has no charge`, use: () => `${name} is used`, prevent: () => `${name} stops ${e.n} damage`,
      rage: () => `${e.side ? `${this.foe.call} is` : 'You are'} cornered for ${+e.n.toFixed(1)}s`, fresh: () => `${name} goes round again`,
      stun: () => `${name} stuns ${who(e.side)} for ${e.n}s`, meltdown: () => 'Meltdown begins', immune: () => `${e.side ? this.foe.call : 'You'} cannot be hit`,
    }[e.k];
    const by = e.by ?? (e.tag === 'rot' || e.tag === 'barbs' ? 1 - e.side : e.side);
    if (t) this.log.push([e.t, by, t()]);
  }

  unit(e) { return this.ui[e.by ?? e.side].units.get(e.uid); }

  show(e) {
    const src = this.unit(e), p = this.spot(e.side);
    const pop = () => {
      if (!src?.el.animate) return;
      const pace = Math.min(2, this.speed);
      src.el.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.16)', offset: .3 }, { transform: 'scale(1)' }], { duration: 260 / pace });
      if (!this.app.settings.still) pulse(src.el.parentElement, e.uid, 420 / pace);
    };
    switch (e.k) {
      case 'swing': pop(); this.swing(e); if (src) sfx(voice(src.unit.def.id, e.melee), heft(this.fight.speedOf(src.unit)), e.side); break;
      case 'hurt':
        if (e.n > 0) this.float(p, String(e.n), e.crit ? HUE.crit : HUE[e.tag] || HUE.hurt, e.crit ? 58 : 30 + Math.min(18, e.n), null, .9, !e.crit && HUE[e.tag] ? `${e.tag} ${e.side}` : null, e.n); // a hit stands alone
        if (e.soak > 0) this.float(this.stopSpot(e, { x: p.x + (e.side ? 74 : -74), y: p.y + 10 }), String(e.soak), e.block ? '#e4f3f7' : HUE.soak, e.block ? 36 : 26, 'armor', .9, e.block ? null : `soak ${e.side}`, e.soak);
        if (!e.tag) {
          const k = Math.min(1, 5 * (e.n + e.soak + (e.stop || 0)) / this.fight.sides[e.side].maxHp);
          sfx(e.block || e.soak > e.n ? 'block' : e.type === 'melee' ? 'clash' : 'hit', k, e.side);
          if (e.crit) sfx('crit', 1, e.side);
        }
        this.struck(e);
        break;
      case 'miss': this.float(this.spot(1 - e.side), 'miss', '#93a5a3', 28); sfx('miss', 1, 1 - e.side); break;
      case 'immune': this.float(p, 'untouched', '#d6baea', 28); break;
      case 'prevent': pop(); this.float(this.stopSpot(e, { x: p.x, y: p.y - 60 }), `${e.block ? 'blocked' : 'stopped'} ${e.n}`, e.block ? '#e4f3f7' : HUE.soak, e.block ? 34 : 26); sfx('block', .4, e.side); break;
      case 'heal': this.float({ x: p.x + (e.side ? 60 : -60), y: p.y - 60 }, `+${e.n}`, HUE.heal, 30, null, .9, `heal ${e.side}`, e.n); if (src) sfx('heal', 1, e.side); break;
      case 'armor': pop(); if (src) this.float(src, `+${e.n}`, '#eef0e4', 24, 'armor', .9, `armor ${e.side}`, e.n); break;
      case 'stack': if (src && e.n) this.float(src, `${e.n > 0 ? '+' : ''}${e.n}`, e.n > 0 ? '#fff0a8' : '#93a5a3', 24, e.s, .9, `${e.s} ${e.side} ${e.n > 0}`, Math.abs(e.n)); break;
      case 'reflect': if (src) pop(); this.float({ x: p.x, y: p.y - 60 }, `sent back ${e.n}`, '#d6baea', 26, e.s); break;
      case 'kept': case 'denied': case 'stuck': this.float({ x: p.x, y: p.y - 60 }, { kept: 'protected', denied: 'denied', stuck: 'stuck' }[e.k], '#93a5a3', 24, e.s); break;
      case 'charge': if (src) this.float(src, `+${e.n}`, '#ffcb5c', 24, 'charge', .9, `charge ${e.side}`, e.n); break;
      case 'empty': if (src) { this.float(src, 'no charge', '#f0774a', 22, 'charge'); src.el.animate?.([{ filter: 'grayscale(1)' }, { filter: 'none' }], 400); } break;
      case 'act': pop(); if (src) this.deed(src.unit.def, e.side); break;
      case 'arc': this.spark(e); break;
      case 'flash': this.flash(e, src); break;
      case 'bolt': this.strike(e); break;
      case 'use': if (src) { pop(); src.el.classList.add('spent'); } break;
      case 'fresh': if (src) { pop(); src.el.classList.remove('spent'); } break;
      case 'rage': this.float({ x: p.x, y: p.y - 110 }, 'cornered', '#ff9a52', 42, 'sizzle', 1.3); sfx('stun', 1, e.side); break;
      case 'stun': this.float({ x: p.x, y: p.y - 100 }, 'stunned', '#ffe14d', 34, 'stun'); sfx('stun', 1, e.side); break;
      case 'meltdown':
        this.el.classList.add('melting');
        this.clockNote.textContent = 'Meltdown';
        this.float({ x: this.size.w / 2, y: this.size.h * .44 }, 'Meltdown', '#f0774a', 84, null, 1.8);
        sfx('melt'); playMusic('meltdown', { afresh: true, onBar: true, slowly: .5 });
        break;
      case 'over': stopMusic(1.2); for (const i of e.winner === 'draw' ? [0, 1] : [1 - e.winner]) { this.fallen(i); sfx('wreck', 1, i); } break;
      default:
    }
  }

  /** Food, gadgets, critters and armor can be heard too, but one at a time: late in a run ten of them go off in a second. */
  deed(def, side) {
    const name = deed(def), said = this.ui[side].said ??= {}, now = performance.now();
    if (!name || now - (said.last || 0) < APART || now - (said[name] || 0) < AGAIN) return;
    said.last = said[name] = now;
    sfx(name, 1, side);
  }
  /** An arc on its way: it jumps from cell to cell, grows, and fades where it ends. */
  spark(e) {
    const u = this.ui[e.side], C = this.tray(e.side).cell, old = u.sparks.get(e.arc), gone = e.x === undefined || e.x < 0 || e.y < 0 || e.x >= COLS || e.y >= ROWS;
    if (gone) { u.sparks.delete(e.arc); if (old) { old.classList.add('out'); setTimeout(() => old.remove(), 220); } return; }
    const el = old || spark(), at = `translate(${(e.x + .5) * C}px,${(e.y + .5) * C}px) scale(${(.8 + e.n * .09).toFixed(2)})`;
    el.style.transform = at;
    if (!old) { u.sparks.set(e.arc, el); u.grid.append(el); }
    if (e.to && !this.app.settings.still) sfx('zap');
  }
  /** Everything in a zone comes under current at once. */
  flash(e, src) {
    if (!src) return;
    const { it } = src.unit, C = this.tray(e.side).cell, el = h('div.layer.flash', ...shape(it.id, it.r).zone.map(c => h('i', { style: `left:${(it.x + c.x) * C}px;top:${(it.y + c.y) * C}px;width:${C}px;height:${C}px` })));
    this.ui[e.side].grid.append(el);
    sfx('zap'); setTimeout(() => el.remove(), 500 / Math.min(2, this.speed));
  }
  /** A tower reaches out to one item, wherever it stands. */
  strike(e) {
    const u = this.ui[e.side], C = this.tray(e.side).cell, [a, b] = [e.uid, e.to].map(id => u.units.get(id)?.unit.it);
    if (!a || !b) return;
    const el = strike(a, b, C);
    u.grid.append(el);
    sfx('zap'); setTimeout(() => el.remove(), 260);
  }

  lunge(i) {
    if (this.app.settings.still) return;
    const d = i ? -90 : 90;
    this.pilots[i].el.animate([{ transform: 'none' }, { transform: `translateX(${-d * .2}px)`, offset: .25 }, { transform: `translateX(${d}px)`, offset: .5 }, { transform: 'none' }], { duration: 380 / Math.min(2, this.speed) });
  }
  /** Lets a number or a word rise from p. kind: small gains of one kind that come up together are added up instead of piling up; `n` is what they add. */
  float(p, text, color, size, ic = null, life = .9, kind = null, n = 0) {
    const same = kind && partner(this.floats, kind, p);
    if (same) { same.n += n; same.text = same.text.replace(/\d+(\.\d+)?/, +same.n.toFixed(1)); same.wide = this.widthOf(same); same.fresh = same.t; return; }
    if (this.floats.length > 46) this.floats.shift();
    const one = { x: p.x + (Math.random() - .5) * 30, y: p.y - 40 + (Math.random() - .5) * 16, from: { x: p.x, y: p.y }, text, color, size, ic, kind, n, t: 0, fresh: 0, life };
    one.wide = this.widthOf(one);
    // the racks are at the edge of the window, and the bars at the top: what rises stays between them
    this.floats.push(Object.assign(one, place(this.floats, one, { left: 24, right: this.size.w - 24, top: 150 + RISE, bottom: this.size.h - 24 })));
  }
  /** With its icon on the left, and as much room on the right, because the text is centred. */
  widthOf(f) { this.g.font = this.font(f.size); return this.g.measureText(f.text).width + (f.ic ? 56 : 0); }
  spray(p, color, n) {
    if (this.app.settings.still) return;
    for (let i = 0; i < n; i++) this.bits.push({ x: p.x, y: p.y - 10, vx: (Math.random() - .5) * 460, vy: -Math.random() * 380, t: 0, color, s: 4 + Math.floor(Math.random() * 2) * 4 });
  }

  effects(dt) {
    const g = this.g;
    g.clearRect(0, 0, this.size.w, this.size.h);
    this.shots = this.shots.filter(s => (s.t += dt) < s.len);
    for (const s of this.shots) {
      const k = s.t / s.len, x = s.x0 + (s.x1 - s.x0) * k, y = s.y0 + (s.y1 - s.y0) * k, dir = Math.sign(s.x1 - s.x0);
      g.fillStyle = '#f0774a'; g.fillRect(x - dir * 34 - 18, y - 4, 36, 8);
      g.fillStyle = '#ffe14d'; g.fillRect(x - 12, y - 6, 24, 12);
      g.fillStyle = '#fff'; g.fillRect(x - 4, y - 4, 8, 8);
    }
    this.bits = this.bits.filter(b => (b.t += dt) < .5);
    for (const b of this.bits) {
      b.vy += 1100 * dt; b.x += b.vx * dt; b.y += b.vy * dt;
      g.fillStyle = b.color; g.fillRect(Math.round(b.x / 4) * 4, Math.round(b.y / 4) * 4, b.s, b.s);
    }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    this.floats = this.floats.filter(f => (f.t += dt) < f.life);
    for (const f of this.floats) {
      const k = f.t / f.life, y = f.y - rise(k);
      g.globalAlpha = k > .7 ? (1 - k) / .3 : 1;
      g.font = this.font(f.size * (f.t - f.fresh < .09 ? 1.25 : 1));
      g.lineWidth = 7; g.strokeStyle = '#101a1d'; g.strokeText(f.text, f.x, y);
      g.fillStyle = f.color; g.fillText(f.text, f.x, y);
      if (f.ic) {
        const im = this.icon(f.ic), w = g.measureText(f.text).width;
        if (im.complete) g.drawImage(im, f.x - w / 2 - 28, y - 12, 24, 24);
      }
    }
    g.globalAlpha = 1;
  }
  icon(name) {
    this.icons ||= {};
    if (!this.icons[name]) {
      const probe = icon(name);
      this.el.append(probe);
      const im = new Image();
      im.src = getComputedStyle(probe).backgroundImage.slice(5, -2);
      probe.remove();
      this.icons[name] = im;
    }
    return this.icons[name];
  }

  // ---------------------------------------------------------------- controls
  setSpeed(n) { this.speed = n; this.app.settings.speed = n; this.app.saveSettings(); this.speeds.forEach((b, i) => b.setAttribute('aria-pressed', [1, 2, 4][i] === n)); }
  pause() { this.paused = !this.paused; this.pauseBtn.textContent = this.paused ? 'Resume' : 'Pause'; holdMusic(this.paused); }
  skip() {
    if (this.ended) return;
    while (this.fight.over === null && this.fight.t < 180) { this.fight.step(); this.take(true); }
    this.fight.over ??= 'draw';
    if (this.fight.night) this.el.classList.add('melting');
    this.show({ k: 'over', side: 0, winner: this.fight.over });
  }
  key(e) {
    if (e.key === ' ' && e.target.tagName !== 'BUTTON') { e.preventDefault(); this.pause(); }
    if ('124'.includes(e.key)) this.setSpeed(+e.key);
  }

  end() {
    this.ended = true;
    const win = this.fight.over !== 1;
    setTimeout(() => { if (this.el.isConnected) { playMusic(win ? 'passed' : 'failed', { afresh: true, then: 'shop' }); if (!music.volume) sfx(win ? 'win' : 'lose'); this.done(this); } }, this.outro);
  }

  /** Per-item results for one side, strongest first. */
  /** What the items of one side did, most first. w, h, most: room for a picture, and the largest size of a slot in it. */
  report(i, w = 60, high = 44, most = 30) {
    const units = this.fight.sides[i].units.filter(u => !isBag(u.it));
    const score = u => u.stat.dealt + u.stat.healed + u.stat.armor + u.stat.prevented;
    const rows = units.filter(score).sort((a, b) => score(b) - score(a));
    const top = Math.max(1, ...rows.map(score));
    const seg = (cls, v) => v > 0 && h(`i.${cls}`, { style: `width:${v / top * 100}%`, title: `${v}` });
    return h('div.report', ...rows.map(u => {
      const s = shape(u.def.id), st = u.stat;
      const words = [st.dealt && `${st.dealt} damage`, st.healed && `${st.healed} healed`, st.armor && `${st.armor} armor`, st.prevented && `${st.prevented} stopped`].filter(Boolean).map(w => w.replace(' ', '\u00a0')).join(', ');
      return h('div.rep', h('div.pic', itemImg(u.def.id, 0, Math.min(most, w / s.w, high / s.h))),
        h('div', h('div.line', h('span', u.def.name), h('b', words)), h('div.meter', seg('dealt', st.dealt), seg('healed', st.healed), seg('armored', st.armor + st.prevented))));
    }), !rows.length && h('p', 'Nothing here had an effect.'));
  }
  transcript() {
    return h('ol.log', ...this.log.map(([t, by, text]) => h(`li.b${by}`, h('time', `${t.toFixed(1)}s`), text)));
  }
}
