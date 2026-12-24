// What stands on the seven pages of the storybook, and what it does there. Every function fills one page of kit.js.
import { h } from '../dom.js';
import { S, E, CABLE, PLUG, TOAST, DING, GLOW, BULBS, FULL, DYING, BANG, SIZE, says, RISE, DROP, key, run, chance, hop, put, show, frame, cut, flipped, net, stroke, cable, light } from './kit.js';

const HERO = [624, 312, 340, 320]; // the tortoise has the same place on every page
const TOWN = [[222, 400], [345, 405], [470, 405], [935, 405], [1060, 400], [1185, 405]]; // six people with plates, three on each side
const fromHero = i => i < 3 ? 2 - i : i - 3; // steps from the tortoise
const plate = i => TOWN[i][0] + (i < 3 ? 142 : 58) - 736; // how far a slice has to fly
/** A slice falls forward out of the loaf at `out` and sails to the plate of person i. */
const sail = (el, b, out, lands, i) => {
  const t = key(b, [out + 2, 0], [lands, 1]), s = 1 - .7 * t, way = i < 3 ? -1 : 1; show(el, b >= out && b < lands);
  put(el, { transformOrigin: '120px 120px', transform: `translate(${(plate(i) * t).toFixed(1)}px, ${(98 * t - 190 * Math.sin(Math.PI * t) + (b < out + 2 ? 7 * (b - out + 1) : 0)).toFixed(1)}px) rotate(${(way * (t * 356 - (b < out + 2 ? 4 : 0))).toFixed(0)}deg) scale(${s.toFixed(2)})` });
};
/** A slice that lies on the plate of person i. */
const served = (page, i, on) => { const el = page.every(cut('slice', (i < 3 ? 142 : 58) - 120, 136 - 120), (e, b) => show(e, on(b))); el.style.cssText += 'transform-origin:120px 120px;transform:rotate(-4deg) scale(.3, .13)'; return el; };

// ------------------------------------------------------------------ 1: the village
export const CUTS = [[52, 3, 66], [63, 4, 78], [74, 5, 90]].map(([a, who, c]) => [S[1] + a, who, S[1] + c]), SAWN = 6, FED = CUTS[2][2]; // the knife starts, whom the slice is for, it lands on the plate; all are served
function village(p) {
  [['home1', 420, 220, 0], ['home2', 905, 225, 3], ['home0', 165, 200, 6], ['home3', 1135, 185, 9]].forEach(([n, x, y, t]) => p.stand(n, x, y, t));
  [[373, 211, .8], [611, 241, .6], [983, 242, .6], [1235, 208, .8]].forEach(([x, y, s], i) => p.puffs(x, y, p.S + 16 + i, p.E - 1, s));
  p.stand('field0', 110, 425, 13); p.stand('field1', 1270, 425, 15);
  TOWN.forEach(([x, y], i) => {
    const near = fromHero(i), [, , lands] = CUTS.find(c => c[1] === i) || [];
    p.pop(x, y, 200, 270, 31 + near * 2, cut('v' + i), ...lands ? [served(p, i, b => b >= lands)] : []).move = b => [0, hop(b, p.S + 45 + near * 2) + (lands && b < FED ? hop(b, lands, 20) : 0) + hop(b, FED + near, 15, 2)];
  });
  const plain = cut('white'), hero = p.pop(...HERO, says(1, 4) - p.S - 2, plain), // it stands up when it is mentioned
     sawing = b => CUTS.some(([from]) => b >= from && b < from + SAWN);
  hero.move = b => [0, sawing(b) ? 3 * (b % 2) : 0];
  p.job(b => frame(plain, sawing(b) ? 4 : b >= FED && b < p.E - 2 ? 3 : b >= p.S + 42 && b < CUTS[0][0] ? 2 : [34, 35].includes(b - p.S) ? 1 : 0));
  p.board(40);
  const saw = [[CUTS[0][0] - 6, -690], ...CUTS.flatMap(([t]) => [[t, -335], [t + SAWN - 1, -120], [t + SAWN, -120]]), [CUTS.at(-1)[0] + SAWN + 5, -690]];
  p.add(p.every(cut('knife', 696, 0), (el, b) => { // comes down on its threads and saws, once for every plate
    show(el, b >= saw[0][0] && b < saw.at(-1)[0]); put(el, { transform: `translate(${sawing(b) ? (b % 2 ? 9 : -9) : 0}px, ${key(b, ...saw).toFixed(0)}px)` });
  }), ...CUTS.map(([from, who, lands]) => p.every(cut('slice', 616, 322), (el, b) => sail(el, b, from + SAWN, lands, who))));
}

// ------------------------------------------------------------------ 2: day and night, one like the other
/** The knife comes down, it gets dark, the bread is back, it is light again; who is served, and how long a slice flies. */
export const DAY = 24; // a bar of the music, so that the knife comes down on a beat every time
export const DAYS = [[3, 4, 5], [2, 1, 0], [3, 1, 4], [2, 5, 0]].map((who, n) => [...[0, 10, 18, 22].map(t => S[2] + 18 + n * DAY + t), who, 6]);
const DIAL = DAYS.flatMap(([, dark, back, day], i) => [[dark - 1, i * 360], [Math.min(dark + 3, back - 1), i * 360 + 180], [back, i * 360 + 180], [day, i * 360 + 360]]);
/** 0 by day, 1 by night. */
export const night = b => b < S[2] || b >= E[2] ? 0 : (1 - Math.cos(key(b, ...DIAL) * Math.PI / 180)) / 2;
const LANE = [[548, 418, .42], [496, 414, .39], [446, 410, .36], [400, 406, .34], [356, 402, .32], [314, 398, .3], [274, 394, .28], [236, 390, .26], [200, 386, .24]]; // where the queue stands on the hill, above the heads of the six: foot and size
function days(p) {
  const grown = DAYS.slice(0, 3).map(d => d[3]);
  for (const side of [0, 1]) {
    const town = p.pop(side ? 1120 : 190, 130, 290, 274, 1 + side, side ? flipped(cut('town')) : cut('town'));
    town.move = b => [0, 0, 0, key(b, [grown[0], .58], [grown[0] + 2, .78], [grown[0] + 3, .72], [grown[1], .72], [grown[1] + 2, .92], [grown[1] + 3, .86], [grown[2], .86], [grown[2] + 2, 1.05], [grown[2] + 3, 1])];
    p.puffs(side ? 1217 : 383, 200, grown[2] + 4, p.E - 1, .6);
  }
  const dial = cut('dial', 53, 27, 0, 463);
  p.pop(515, 72, 570, 516, 3, dial, cut('ring', 0, 0, 0, 570)).loose = 0;
  p.job(b => put(dial, { transform: `rotate(${key(b, ...DIAL).toFixed(0)}deg)` }));
  p.behind('bank', 80, 320);
  LANE.map((at, k) => [at, k]).reverse().forEach(([[x, foot, s], k]) => [0, 1].forEach(side => { // the far end of the queue first, so that it stands behind
    const w = 200 * s, since = k < 2 ? 8 + k * 2 : DAYS[Math.min(2, Math.floor((k - 2) / 2.4))][3] - p.S + (k - 2) % 3, one = p.pop((side ? 1600 - x : x) - w / 2, foot - 250 * s, w, 270 * s, since + side, cut('v' + (side ? 3 + k % 3 : (k + 1) % 3), 0, 0, 0, w));
    one.sound = null; one.move = b => [0, hop(b, p.S + 30 + (k * 3 + side) % 5, 7, 7, 5)];
  }));
  const meal = (b, i) => DAYS.some(([knife, dark, , , who, fly]) => who.includes(i) && b >= knife + 2 + fly + who.indexOf(i) && b < dark + 2);
  TOWN.forEach(([x, y], i) => {
    p.pop(x, y, 200, 270, 6 + fromHero(i), cut('v' + i), served(p, i, b => meal(b, i))).move = b => [0, DAYS.reduce((n, [knife, , , , who, fly]) => n + (who.includes(i) ? hop(b, knife + 2 + fly + who.indexOf(i), 18, 1, 4) : 0), 0)];
  });
  const whole = cut('white'), eaten = cut('doze'), gap = cut('stitch', -8, 10), hero = p.pop(...HERO, 4, whole, eaten, gap);
  const at = b => DAYS.find(([knife, , , day]) => b >= knife && b < day);
  hero.move = b => { const d = at(b); return [d && b < d[0] + 2 ? 4 * (b % 2 ? 1 : -1) : 0, d ? hop(b, d[2], 16, 1, 4) : hop(b, DAYS.at(-1)[3], 12, 1, 5)]; };
  p.job(b => {
    const d = at(b), [knife, dark, back] = d || [], gone = !!d && b >= knife + 1 && b < back, asleep = gone && b >= dark + 1;
    show(whole, !gone); show(eaten, gone); show(gap, asleep && b % 4 < 3);
    frame(eaten, asleep ? 1 : 0); frame(whole, d && b < knife + 1 ? 4 : d && b < back + 1 ? 1 : b >= DAYS.at(-1)[3] ? 3 : d ? 0 : 2);
  });
  DAYS.forEach(([knife, dark, back, , who, fly]) => {
    p.add(p.every(cut('knife', 696, 0), (el, b) => { show(el, b >= knife - 3 && b < knife + 5); put(el, { transform: `translateY(${key(b, [knife - 3, -690], [knife, -110], [knife + 1, -110], [knife + 4, -690]).toFixed(0)}px)` }); }));
    who.forEach((i, k) => p.add(p.every(cut('slice', 616, 322), (el, b) => sail(el, b, knife + 1, knife + 2 + fly + k, i))));
    [0, 1, 2].forEach(k => p.add(p.every(cut('zed', 912, 318), (el, b) => { const t = b - dark - 2 - k * 2; show(el, t >= 0 && b < back); put(el, { transform: `translate(${(t * 4 + 5 * Math.sin(t)).toFixed(0)}px, ${-t * 11}px) rotate(${t % 2 ? 8 : -6}deg) scale(${Math.min(1, .5 + t * .1).toFixed(2)})` }); })));
  });
  p.board(9);
}

// ------------------------------------------------------------------ the cable: down both curtains, along the edge of the page, to the tortoise
export const KNOT = [606, 666];
export const WIRES = ['M58 24C70 180 46 330 57 446S56 640 118 676S300 692 420 686S560 692 606 666', 'M1542 24C1530 180 1554 330 1543 446S1544 640 1482 676S1300 692 1180 686S900 688 606 666'];
const LONG = [1230, 1610]; // about, in px
/** The beat in which the light reaches what stands at x. */
export const reaches = x => Math.round(GLOW + (BULBS - GLOW) * Math.abs(x - KNOT[0]) / LONG[x < KNOT[0] ? 0 : 1]);

// ------------------------------------------------------------------ 3: the city. Everything has a second frame with its lights on
function city(p) {
  const after = at => b => b >= at && b !== at + 1 ? 1 : 0;
  const lit = (n, x, y, t, r, dy = 0) => { const [w, tall] = SIZE[n], on = after(reaches(x + w / 2)); p.halo(x + w / 2, y + tall / 2 + dy, r, .9, on); return p.pop(x, y, w, tall, t, ...p.lamps(n, on)); };
  lit('bottle', 412, 120, 2, 150, 60); lit('can', 520, 160, 3, 120, 20); lit('shaker', 630, 170, 4, 110, 20); lit('clock', 835, 120, 3, 140, 40); lit('grater', 945, 120, 2, 160);
  p.add(h('div.view', p.every(cut('bushes', 80, 360), (el, b) => { show(el, b >= p.S); put(el, { transform: `translateY(${p.low(b)}px)` }); })));
  const at = reaches(1255), spin = b => p.still ? 0 : Math.max(0, b - at) * 2.4, hub = [110, 110];
  const wheel = p.pop(1145, 150, 220, 262, 2, cut('stand', 20, 90), ...p.lamps('wheel', after(at)), ...[0, 1, 2, 3, 4, 5].map(i => {
    const el = h('div.cut', { style: 'left:0;top:0;width:50px;height:56px' }, ...p.lamps('gondola', after(at)));
    return p.every(el, (e, b) => { const a = i * Math.PI / 3 + .26 + spin(b) * Math.PI / 180; put(e, { transform: `translate(${(hub[0] + 95 * Math.cos(a) - 25).toFixed(1)}px, ${(hub[1] + 95 * Math.sin(a) - 8).toFixed(1)}px) rotate(${(spin(b) ? 4 * Math.sin(b / 2 + i) : 0).toFixed(1)}deg)` }); });
  }));
  for (const el of [...wheel.el.children].slice(1, 3)) p.job(b => put(el, { transform: `rotate(${spin(b).toFixed(1)}deg)` }));
  p.halo(1255, 260, 170, 1, b => b >= at ? 1 : 0);
  lit('houses0', 560, 285, 4, 120); lit('houses1', 800, 290, 5, 130);
  p.stand('bridge', 170, 340, 1);
  const tram = lit('tram', 196, 255, 5, 1), go = reaches(296);
  tram.move = b => [p.still ? 60 : key(b, [go + 2, 0], [go + 60, 205]), b > go + 2 && b % 4 === 0 ? -1.5 : 0];
  lit('lamp', 1085, 250, 6, 95, -75);
  p.ground();
  lit('lamp', 128, 432, 7, 95, -75); lit('lamp', 1402, 432, 7, 95, -75);
  const CHEER = [[212, 402, 180, 405], [336, 405, 300, 405], [462, 405, 430, 405], [950, 405, 975, 405], [1075, 400, 1100, 400], [1200, 405, 1225, 405]];
  CHEER.forEach(([x, y, x2, y2], i) => { // plates down, arms up, when the light goes by
    const near = fromHero(i), when = reaches(x + 100) + 1, waits = cut('v' + i), cheers = cut('w' + i, x2 - x, y2 - y);
    p.pop(x, y, 200, 270, 9 + near, waits, cheers).move = b => [0, hop(b, PLUG + 1, 12) + (p.still || b < when ? 0 : hop(b, when, 18, 2) + hop(b, BULBS + near * 2, 12, 2) + (b >= FULL ? hop(b, FULL + (i * 2) % 5, 20, 6) : 0))];
    p.job(b => { show(waits, b < when); show(cheers, b >= when); });
    p.add(p.every(cut('dish'), (el, b) => { const t = b - when, on = t >= 0 && t < 22 && !p.still, s = i < 3 ? 1 : -1; show(el, on); // over their shoulders, high and spinning
      if (on) put(el, { transform: `translate(${x + (i < 3 ? 92 : 8) - s * t * (15 + 4 * near)}px, ${(y + 90 - 84 * t + 4.6 * t * t).toFixed(1)}px) rotate(${-s * (12 + t * 9)}deg) scaleY(${(.55 + .9 * Math.abs(Math.sin(t * .9))).toFixed(2)})` }); }));
  });
  const white = cut('white'), gold = cut('gold'), socket = cut('socket', 26, 158), butter = cut('butter', 74, 20), hero = p.pop(...HERO, 7, white, gold, socket, butter);
  hero.move = b => [b >= PLUG && b < TOAST + 6 && !p.still ? (b % 2 ? 3 : -3) : 0, hop(b, PLUG, 20) + hop(b, DING, 12)];
  p.job(b => {
    frame(white, b >= PLUG ? 5 : b >= PLUG - 5 ? 4 : b >= PLUG - 7 ? 1 : 0);
    frame(gold, b < DING ? 0 : b < DING + 7 ? 1 : b < DING + 9 ? 3 : b < FULL ? 2 : b < p.E - 12 ? 4 : 5);
    show(white, b < DING); put(gold, { opacity: (Math.round(key(b, [TOAST, 0], [DING - 1, 1]) * 5) / 5).toFixed(1) });
    show(socket, b >= CABLE + 3); put(socket, { transform: b === CABLE + 3 ? 'scale(1.5)' : 'none' });
    show(butter, b >= DING + 4); frame(butter, b < DING + 9 ? 0 : b < DING + 17 ? 1 : 2); put(butter, { transform: `translateY(${key(b, [DING + 4, -150], [DING + 7, 0]).toFixed(0)}px)` });
  });
  p.puffs(700, 335, TOAST + 2, DING + 22, .9); p.puffs(780, 330, TOAST + 4, DING + 20, .7);
  p.halo(736, 440, 250, 1, b => key(b, [PLUG, 0], [PLUG + 1, 1], [PLUG + 3, .3], [DING, 1], [DING + 6, .35]));
  p.board(11, [], 'slip', DING + 13 - p.S);
  p.confetti(FULL, 46);
}

// ------------------------------------------------------------------ 4: shelf after shelf
export const ROWS = [10, 22, 34], PLUGGED = 12; // when the shelves fold out; when the tortoise is plugged in again
const WHO = ['berry', 'sushi', 'hare', 'boar', 'gecko', 'eel']; // the frames of the sheet
const SHELF = [['boar', 'hare', 'sushi', 'eel', 'berry', 'gecko', 'toast', 'boar'], ['toast', 'eel', 'gecko', 'berry', 'boar', 'hare', 'sushi', 'toast'], ['berry', 'sushi', 'hare', 'boar', 'gecko', 'eel', 'toast', 'berry']]; // from the ground up
/** The beat in which the box in column c of row r gets its light. */
export const wakes = (r, c) => S[4] + ROWS[r] + 6 + 2 * (c < 4 ? 3 - c : c - 4);
export const TOP = 49, NAMED = 66; // the town at the other end
function shelves(p) {
  Object.assign(p.stand('skyline', 320, 92, TOP), { loose: 0, sound: null });
  p.halo(800, 190, 330, .5, b => key(b, [p.S + TOP + 6, 0], [p.S + TOP + 7, 1], [p.S + TOP + 9, .4], [p.S + TOP + 11, .7]));
  p.pop(612, 262, 376, 350, 4, h('div.back')).loose = 0;
  ROWS.forEach((t, r) => [0, 1].forEach(side => {
    const y = 494 - 116 * r, x = side ? 980 : 172;
    const row = p.pop(x, y, 448, 116, t, ...[0, 1, 2, 3].flatMap(k => {
      const c = side * 4 + k, at = wakes(r, c), who = SHELF[r][c], box = h('div.cut', { style: `left:${k * 112}px;top:0;width:112px;height:116px` }, ...p.lamps('cell', b => b >= at && b !== at + 1));
      const pet = who === 'toast' ? cut('gold', k * 112, 15, 4, 102) : cut('pets', k * 112 - 4, 24, WHO.indexOf(who), 98);
      p.every(pet, (el, b) => { show(el, b >= at - 2); put(el, { transform: `translateY(${(b < at ? -16 : hop(b, at, 13, 1, 4) + (p.still ? 0 : hop(b, p.S + 60 + (c * 5 + r * 3) % 11, 9, 2, 5))).toFixed(1)}px)` }); });
      return [box, pet];
    }));
    Object.assign(row, { loose: 0, sound: null });
    p.halo(x + 224, y + 50, 250, .16, b => key(b, [p.S + t + 6, 0], [p.S + t + 12, 1]));
  }));
  // the bundle that takes it all to the town
  const wires = net(), PATHS = ['M690 480C612 430 690 330 792 256', 'M700 480C640 430 716 340 800 256', 'M680 484C584 430 664 320 784 258'], runs = PATHS.map(d => [cable(wires, d), light(wires, d)]);
  p.add(p.every(wires, (el, b) => { show(el, b >= p.S + TOP - 4 && b < p.E); runs.forEach(([dark, bright], i) => {
    const long = key(b, [p.S + TOP - 4 + i, 0], [p.S + TOP + 3 + i, 100]);
    dark.forEach(s => s.setAttribute('stroke-dasharray', `${long} 200`)); bright.forEach(s => { s.style.display = long < 100 ? 'none' : ''; s.setAttribute('stroke-dasharray', '7 18'); s.setAttribute('stroke-dashoffset', p.still ? 0 : -(b * 5 + i * 9) % 25); });
  }); }));
  const ladder = p.stand('ladder', 78, 372, 17); ladder.loose = 0;
  p.stand('clerk0', 66, 282, 22, 150).move = b => [0, hop(b, p.S + 30, 6, 6, 7)];
  p.pop(1392, 420, 180, 243, 28, flipped(cut('clerk1', 0, 0, 0, 180))).move = b => [0, hop(b, p.S + 34, 6, 5, 8)];
  const gold = cut('gold', 0, 0, 4), butter = cut('butter', 74, 20, 2), hero = p.pop(...HERO, 0, gold, cut('socket', 26, 158), butter);
  hero.move = b => [0, hop(b, p.S + PLUGGED, 12)];
  p.job(b => { const t = b - p.S; frame(gold, t < PLUGGED ? 4 : t < PLUGGED + 5 ? 1 : t < TOP - 3 ? 2 : t < TOP + 3 ? 3 : t < 78 ? 1 : 5); });
  p.board(3, ['slip'], 'battery', NAMED);
}

// ------------------------------------------------------------------ 5: the lesson
/** The card is turned to frame k at the first beat, the paw taps it at the second; the biscuit lands at the third. */
export const LESSON = [[10, 20, 30], [38, 45, 55], [60, 78, 98]].map(l => l.map(v => S[5] + v)), FOUND = S[5] + 88;
export const GEAR = S[5] + 33, SEA = S[5] + 62, BRAINY = 24; // it has got another name as soon as the book has said that it could think
function lesson(p) {
  p.stand('globe', 208, 128, 3); p.stand('cards', 412, 138, 5);
  const target = p.stand('target', 990, 96, SEA - p.S, 410); target.sound = null; target.move = b => [0, 0, b >= FOUND ? 0 : 3 * Math.sin(b / 3)];
  const sink = b => key(b, [FOUND, 0], [FOUND + 14, 1]), rock = (b, k) => p.still ? 0 : 9 * Math.sin(b / 4 + k);
  const wave = (y, k, t) => p.add(h('div.view', ...[0, 1, 2].map(i => p.every(cut('waves', 846 + i * 300, y, 0, 400), (el, b) => put(el, { transform: `translate(${rock(b, k).toFixed(1)}px, ${(p.low(b, SEA + t - p.S) + 3 * Math.sin(b / 5 + k)).toFixed(1)}px)` })))));
  const ship = p.add(p.every(cut('warship', 968, 236, 0, 430), (el, b) => { show(el, b >= SEA + 3); put(el, { transformOrigin: '50% 90%', transform: `translate(${key(b, [SEA + 3, 420], [SEA + 15, 0]).toFixed(0)}px, ${(3 * Math.sin(b / 4) + 74 * sink(b) + (b >= p.E ? p.low(b) * 1.4 : 0)).toFixed(1)}px) rotate(${(2 * Math.sin(b / 5) - 17 * sink(b)).toFixed(1)}deg)` }); }));
  p.add(h('div.view', ship));
  wave(452, 0, 1); wave(494, 2, 3);
  p.ground();
  const blast = p.add(cut('blast', 1090, 230)); p.job(b => { const t = b - FOUND; show(blast, t >= 0 && t < p.E - FOUND - 1); put(blast, { transform: `scale(${run([.5, 1.2, 1.3, 1.1, .95, .85, .8], t)}) rotate(${t % 2 * 11}deg)` }); });
  p.halo(1190, 330, 330, 1, b => key(b, [FOUND - 1, 0], [FOUND, .8], [FOUND + 8, .2]));
  p.puffs(1190, 250, FOUND + 3, p.E, 1.5); p.puffs(1240, 270, FOUND + 5, p.E, 1.2);
  // what the eyepiece sees, and where it goes
  const aim = net(), way = 'M926 408C960 210 1090 170 1186 318', dots = [stroke(aim, way, '#2b1d16', 12), stroke(aim, way, '#fff3d0', 7)];
  p.add(p.every(aim, (el, b) => { const n = Math.min(12, Math.floor((b - LESSON[2][1] - 1) * 1.5)); show(el, n > 0 && b < p.E); dots.forEach(d => d.setAttribute('stroke-dasharray', `${Array(Math.max(1, n)).fill('4 4.4').join(' ')} 0 200`)); }));
  const card = cut('easel'), easel = p.pop(930, 420, 160, 220, 9, card);
  easel.move = b => [LESSON.some(([, tap]) => b === tap || b === tap + 1) ? 6 : 0, 0, LESSON.some(([, tap]) => b === tap) ? 5 : 0];
  p.job(b => { const k = LESSON.findLastIndex(([turn]) => b >= turn), t = k < 0 ? 9 : b - LESSON[k][0]; frame(card, Math.max(0, t < 2 && k > 0 ? k - 1 : k)); put(card, { transform: k > 0 && t < 4 ? `scaleX(${[.5, .1, .4, .9][t]})` : 'none' }); });
  const prof = cut('prof'); p.pop(424, 388, 200, 270, 7, prof).move = b => [0, LESSON.reduce((n, [, tap]) => n + hop(b, tap + 2, 12, 1, 4), 0) + hop(b, FOUND + 1, 18, 3, 5)];
  p.job(b => frame(prof, LESSON.some(([, tap, eats]) => b >= Math.max(tap + 2, eats - 7) && b < eats) || b >= FOUND + 1 ? 1 : 0));
  const wise = cut('wise'), gold = cut('gold', 0, 0, 4), bite = cut('munch'), hero = p.pop(...HERO, 0, wise, gold, bite, cut('socket', 26, 158), cut('butter', 74, 20, 2));
  hero.move = b => [0, hop(b, GEAR, 14, 1, 4) + LESSON.reduce((n, [, , eats]) => n + hop(b, eats, 9, 1, 3), 0)];
  p.job(b => { // reaching, chewing, looking; from the second card on with the eyepiece it still wears. It keeps its eyes open over the first biscuit, or it seems to blink
    const geared = b >= GEAR, reach = LESSON.some(([, tap]) => b >= tap - 1 && b < tap + 3), chew = LESSON.some(([, , eats]) => b >= eats && b < eats + 6), first = b < LESSON[1][0], sorry = b >= E[5] - 5 || (b >= FOUND && b < LESSON[2][2] - 1);
    show(gold, !geared && !reach && !chew); show(bite, !geared && chew); show(wise, geared || reach);
    frame(gold, b < p.S + 8 ? 4 : 1); frame(wise, !geared ? 0 : reach ? 2 : chew && !first ? 3 : sorry ? 4 : 1);
  });
  for (const [, , eats] of LESSON) p.add(p.every(cut('biscuit', 582, 470), (el, b) => { const t = (b - eats + 6) / 6; show(el, t >= 0 && t < 1); put(el, { transform: `translate(${(322 * t).toFixed(0)}px, ${(-20 * t - 250 * Math.sin(Math.PI * t)).toFixed(0)}px) rotate(${Math.round(t * 400)}deg)` }); }));
  p.halo(920, 425, 70, 1, b => b >= GEAR ? b < GEAR + 3 ? 1 : .55 : 0);
  p.board(3, ['slip', 'battery'], 'brains', BRAINY);
}

// ------------------------------------------------------------------ 6: the machine folds shut
const AT = { legs: [430, 400], dome: [520, 96], cabin: [676, 288], hull: [530, 230], plates: [450, 136], cannon: [140, 100], guard: [950, 176] };
export const FOLDS = { legs: 0, dome: 6, cabin: 11, pilot: 15, hull: 21, plates: 28, cannon: 35, guard: 42 }, DOORS = [75, 81];
export const CALLED = 51, STEP = 6; // it gets its last name; one step of the march // beats after the page opens
/** The two doors in front of the pilot. shut(i) runs from 0 to 1. */
const doors = (p, shut) => [0, 1].map(i => p.every(i ? flipped(cut('door', 927, 293)) : cut('door', 667, 293), (el, b) => put(el, { transformOrigin: '6px 50%', transform: `scaleX(${key(shut(i, b), [0, -.62], [1, 1]).toFixed(2)})` })));
function machine(p) {
  const rig = p.add(h('div.all')), since = (b, name) => b - p.S - FOLDS[name];
  p.every(rig, (el, b) => { // it breathes in march time, and jumps back when it fires
    const t = b - BANG, step = !p.still && b >= p.S + 48 && b < p.E - 12 ? Math.abs(Math.sin((b - p.S) * Math.PI / STEP)) * -7 : 0;
    put(el, { transformOrigin: '50% 655px', transform: b >= p.E ? `perspective(1200px) rotateX(${run(DROP, b - p.E)}deg)` : `translate(${run([0, 16, 11, 7, 3, 0], t + 1)}px, ${step.toFixed(1)}px)` });
  });
  const part = (name, how) => rig.append(p.every(cut(name, ...AT[name]), (el, b) => { const t = since(b, name); show(el, t >= 0); put(el, how(t)); }));
  const up = origin => t => ({ transformOrigin: origin, transform: `perspective(1200px) rotateX(${run(RISE, t)}deg)` });
  part('legs', up('50% 100%')); part('dome', up('50% 100%')); part('cabin', t => ({ transform: `scaleY(${run([.1, .6, 1.1, 1], t)})` }));
  const pilot = cut('wise', 706, 302, 1, 180); rig.append(p.every(pilot, (el, b) => { const t = since(b, 'pilot'); show(el, t >= 0); frame(el, t < 8 ? 1 : b < BANG - 2 ? 3 : 4); put(el, { transform: `translateY(${(run([-330, -170, 8, 0], t) + hop(b, BANG, 8, 1, 4)).toFixed(0)}px)` }); }));
  part('hull', up('50% 100%'));
  part('plates', t => ({ transform: `translateY(${run([-300, -140, 12, -5, 0], t)}px)` }));
  part('guard', t => ({ transformOrigin: '36px 184px', transform: `rotate(${run([-120, -80, -30, 12, -6, 3, 0], t)}deg)` }));
  part('cannon', t => ({ transformOrigin: '470px 256px', transform: `rotate(${run([110, 76, 34, -12, 6, -3, 0], t)}deg)` }));
  rig.append(...doors(p, (i, b) => key(b, [p.S + DOORS[i], 0], [p.S + DOORS[i] + 3, 1])).map((el, i) => p.every(el, (e, b) => show(e, b >= p.S + FOLDS.hull + 5))));
  p.halo(790, 385, 170, .35, b => key(b, [p.S + 26, 0], [p.S + 27, 1], [p.S + DOORS[0], 1], [p.S + DOORS[1] + 2, 0]));
  p.halo(190, 262, 300, 1, b => key(b, [BANG - 1, 0], [BANG, 1], [BANG + 6, 0]));
  const flash = p.add(cut('blast', 60, 150)); p.job(b => { const t = b - BANG; show(flash, t >= 0 && t < 6); put(flash, { transform: `scale(${run([.6, 1.1, 1.2, .9, .6, .3], t)}) rotate(${t * 9}deg)` }); });
  p.puffs(150, 250, BANG + 3, p.E, 1.6);
  p.stand('bunt', 236, 142, 45).loose = .4; p.stand('bunt', 1010, 128, 46, 380).loose = .4;
  [[330, 92, 47], [1262, 112, 49]].forEach(([x, y, t], i) => { p.stand('plane', x, y, t).move = b => [p.still ? 0 : 14 * Math.sin(b / 6 + i * 2), p.still ? 0 : 8 * Math.sin(b / 4 + i), 5 * Math.sin(b / 5 + i)]; });
  [[128, 0, 0], [250, 1, 1], [1168, 5, 2], [1290, 4, 0]].forEach(([x, who, colour], i) => { // flags in their raised hands
    const waves = p.every(cut('flag', who > 2 ? 14 : 153, -26, colour), (el, b) => put(el, { transformOrigin: '12px 96px', transform: `rotate(${p.still ? 0 : 16 * Math.sin(b * .9 + i * 2)}deg)` }));
    p.pop(x, 408, 200, 270, 38 + i * 2, cut('w' + who), waves).move = b => [0, b < p.S + 50 ? 0 : hop(b, p.S + 50 + i, 15, 6, STEP)];
  });
  p.board(10, ['slip', 'battery', 'brains'], 'pilot', CALLED);
  p.confetti(BANG, 40, 7);
}

// ------------------------------------------------------------------ 7: nobody left to feed
export const SHOTS = [19, 31, 46].map(t => S[7] + t);
const OUT = [DYING + 6, DYING + 19, DYING + 31, DYING + 43]; // the last windows
function ashes(p) {
  [['bottle', 236, 150, -13, 160], ['can', 470, 176, 9, 160], ['grater', 1010, 128, 7, 170], ['shaker', 1204, 178, -12, 150]].forEach(([n, x, y, r, wide], i) => { // what is left of the city
    const [w, tall] = SIZE[n], s = wide / w, on = b => b < OUT[i] && b !== OUT[i] - 3, one = p.pop(x, y, wide, tall * s, 2 + i * 3, ...p.lamps(n, on, wide));
    one.el.classList.add('burnt'); one.move = () => [0, 0, r]; one.loose = .3;
    p.halo(x + wide / 2, y + tall * s * .6, 110, .5, b => b >= p.S + 7 + i * 3 && on(b) ? 1 : 0);
  });
  p.behind('rubble', 80, 340);
  const rig = h('div.all.burnt', ...['legs', 'dome', 'hull', 'plates', 'guard'].map(n => cut(n, ...AT[n])), ...doors(p, () => 1), cut('cannon', ...AT.cannon));
  p.add(p.every(rig, (el, b) => { // the machine, far off, still at it
    const t = b - p.S - 9, shot = SHOTS.findLast(s => b >= s), back = shot === undefined ? 0 : run([18, 12, 6, 2, 0], b - shot); show(el, t >= 0);
    put(el, { transformOrigin: '800px 655px', transform: `perspective(1200px) translate(${back}px, -10px) scale(.62) rotateX(${b >= p.E ? 0 : run(RISE, t)}deg)` });
  }));
  const flash = p.add(cut('blast', 318, 296)); p.job(b => { const t = b - (SHOTS.findLast(s => b >= s) ?? Infinity); show(flash, t >= 0 && t < 4); if (t >= 0) put(flash, { transform: `scale(${run([.5, .9, .8, .4], t)}) rotate(${t * 13}deg)` }); });
  p.halo(420, 400, 230, .9, b => { const t = b - (SHOTS.findLast(s => b >= s) ?? -99); return run([1, .8, .4, .15, 0], t); });
  p.puffs(420, 390, SHOTS[2] + 2, p.E, 1);
  const lies = (name, x, y, t, r, wide) => { const one = p.stand(name, x, y, t, wide); one.el.classList.add('burnt'); one.move = () => [0, 0, r]; one.loose = 0; };
  lies('cap', 236, 590, 18, -6); lies('scarf', 1246, 592, 20, 5); lies('dish', 410, 634, 22, -3); lies('dish', 500, 606, 23, 4, 80); lies('dish', 1080, 632, 24, 3); lies('dish', 1186, 606, 25, -5, 80);
  const sign = p.board(15, ['slip', 'battery', 'brains', 'pilot']); sign.el.classList.add('burnt'); sign.loose = .3; // it hangs from one nail
  sign.move = b => [0, key(b, [SHOTS[2], 0], [SHOTS[2] + 2, 14]), key(b, [SHOTS[2], 0], [SHOTS[2] + 2, 15], [SHOTS[2] + 4, 6], [SHOTS[2] + 6, 11], [SHOTS[2] + 8, 9])];
  if (!p.still) for (let i = 0; i < 26; i++) { const [a, c, d] = [i, i + 40, i + 90].map(chance); // ash comes down
    p.sign.append(p.every(h('div.cut', { style: `left:${200 + 1200 * a}px;top:90px;width:${5 + 6 * c}px;height:${4 + 5 * d}px;background:${['#9aa7a4', '#c9c3ae', '#6d7f82'][i % 3]}` }), (el, b) => { const t = (b - p.S + d * 90) % 90; show(el, b >= p.S + 6 && b < p.E); put(el, { transform: `translate(${(18 * Math.sin(t / 7 + c * 9)).toFixed(1)}px, ${(t * 6).toFixed(0)}px) rotate(${Math.round(t * 9 * (c - .5))}deg)` }); }));
  }
}

export const FILL = [null, village, days, city, shelves, lesson, machine, ashes];
