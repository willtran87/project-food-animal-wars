// Drafts bot runs in parallel, ranks every build in a tournament and writes src/data/ghosts.js.
//   node tools/breed-ghosts.mjs [bots per worker] [--report] [--rounds n] [--gear pilot]   (--report prints balance data, writes nothing; --rounds stops early, for a quick look; --gear lists everything that pilot can use alone)
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { fileURLToPath } from 'node:url';
import { ITEMS, CLASSES } from '../src/data/items.js';
import { worn } from '../src/core/grid.js';
import { Fight, rng } from '../src/core/fight.js';
import { ROUNDS, CORE_ROUND } from '../src/core/run.js';
import { Bot } from './bot.mjs';

const CLS = Object.keys(CLASSES), FIRST = { toast: 'fork', berry: 'peashooter', sushi: 'cryo', gecko: 'knife', hare: 'fork', boar: 'fork', eel: 'peashooter' }; // the weapon of each pilot's first sparring partner
const starter = (cls, weapon) => ({ cls, items: [
  { uid: 1, id: 'crate', x: 3, y: 2, r: 0, gl: [] }, { uid: 2, id: 'crate', x: 5, y: 2, r: 0, gl: [] },
  { uid: 3, id: weapon, x: 3, y: 2, r: 0, gl: [] }, { uid: 4, id: 'hardtack', x: 5, y: 2, r: 0, gl: [] }, { uid: 5, id: 'sprig', x: 6, y: 3, r: 0, gl: [] },
] });

if (!isMainThread) {
  const { k, bots, seed, last } = workerData;
  if (workerData.job === 'draft') {
    const rand = rng(seed + k);
    const pop = Array.from({ length: bots }, (_, i) => new Bot(CLS[(i + k) % CLS.length], seed + k * 1000 + i));
    const rounds = [];
    for (let r = 0; r < last; r++) {
      const prev = r ? rounds[r - 1] : CLS.map(c => starter(c, FIRST[c] || 'fork'));
      const panel = [...prev].sort(() => rand() - .5).slice(0, 6);
      for (const b of pop) { if (r) b.advance(); b.shop(panel); }
      rounds.push(pop.map(b => b.snapshot()));
    }
    parentPort.postMessage(rounds);
  } else {
    const { field, meets } = workerData, rand = rng(k + 5), out = [];
    for (const { r, list } of field) list.forEach((a, i) => {
      let w = 0, t = 0;
      for (let m = 0; m < meets; m++) {
        let j = Math.floor(rand() * (list.length - 1));
        if (j >= i) j++;
        const f = new Fight(a, list[j], (i + 1) * 7919 + m * 31 + r), res = f.finish(90);
        w += res === 0 ? 1 : res === 1 ? 0 : .5; t += f.t;
      }
      out.push([r, i, w / meets, t / meets]);
    });
    parentPort.postMessage(out);
  }
} else {
  const report = process.argv.includes('--report'), last = report && Number(process.argv[process.argv.indexOf('--rounds') + 1]) || ROUNDS;
  const bots = Number(process.argv[2]) || 9, workers = Math.max(2, Math.min(20, availableParallelism() - 4));
  const me = fileURLToPath(import.meta.url);
  const go = data => new Promise((ok, no) => { const w = new Worker(me, { workerData: data }); w.once('message', ok); w.once('error', no); });
  let t0 = Date.now();
  const drafts = await Promise.all(Array.from({ length: workers }, (_, k) => go({ job: 'draft', k, bots, seed: 4200, last })));
  const rounds = Array.from({ length: last }, (_, r) => drafts.flatMap(d => d[r]));
  console.log(`${workers} workers drafted ${rounds[0].length} runs in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  t0 = Date.now();
  const buckets = Array.from({ length: workers }, () => []);
  rounds.forEach((list, r) => buckets[r % workers].push({ r, list }));
  const rated = (await Promise.all(buckets.filter(b => b.length).map((field, k) => go({ job: 'rate', k, field, meets: 40 })))).flat();
  for (const [r, i, w, t] of rated) Object.assign(rounds[r][i], { rate: w, t });
  console.log(`rated in ${((Date.now() - t0) / 1000).toFixed(0)}s`);

  const avg = a => a.reduce((n, v) => n + v, 0) / (a.length || 1), p = v => (v * 100).toFixed(0).padStart(3);
  console.log('round  time  ' + CLS.map(c => c.padEnd(6)).join('') + ' gear');
  rounds.forEach((l, r) => console.log(String(r + 1).padStart(5), avg(l.map(b => b.t)).toFixed(1).padStart(5), ' ' + CLS.map(c => p(avg(l.filter(b => b.cls === c).map(b => b.rate))).padEnd(6)).join(''), avg(l.map(b => b.items.length)).toFixed(1)));
  const use = {};
  for (const l of rounds.slice(3)) for (const b of l) for (const id of new Set(b.items.map(i => i.id))) (use[id] ||= []).push(b.rate);
  const rows = Object.entries(use).filter(([, v]) => v.length > 25).map(([id, v]) => [id, avg(v), v.length]).sort((a, b) => b[1] - a[1]);
  const show = r => r.map(([id, w, n]) => `${id} ${p(w).trim()}% (${n})`).join(', ');
  console.log('strongest:', show(rows.slice(0, 16)));
  console.log('weakest:', show(rows.slice(-16)));
  const each = (title, ids, from, to) => console.log(title, ids.map(id => {
    const v = rounds.slice(from - 1, to).flatMap(l => l.filter(b => b.items.some(i => i.id === id)).map(b => b.rate));
    return `${id} ${p(avg(v)).trim()}% (${v.length})`;
  }).join(', '));
  each('starting racks, rounds 1-4:', Object.values(CLASSES).flatMap(c => c.packs.map(k => k[0][0])), 1, 4);
  each('starting racks, rounds 5-18:', Object.values(CLASSES).flatMap(c => c.packs.map(k => k[0][0])), 5, 18);
  each('cores:', Object.values(CLASSES).flatMap(c => c.cores), CORE_ROUND, ROUNDS);
  each('tunings:', Object.values(ITEMS).filter(d => d.type === 'tuning').map(d => d.id), 3, ROUNDS);
  const whose = process.argv.includes('--gear') && process.argv[process.argv.indexOf('--gear') + 1];
  if (whose) each(`${whose} gear:`, Object.values(ITEMS).filter(d => (d.cls === whose || d.also === whose) && !d.core && d.type !== 'tuning').map(d => d.id), 1, ROUNDS);
  console.log('rarely built:', Object.values(ITEMS).filter(d => (use[d.id]?.length || 0) < 12).map(d => d.id).join(' '));

  if (!report) {
    const pack = b => [b.cls, Math.round(b.rate * 100), b.items.map(i => [i.id, i.x, i.y, i.r, ...i.gl, ...(i.fl || []).map(k => '~' + k)])];
    const arms = l => l.some(i => ITEMS[i.id].weapon), shown = b => arms(worn(b.items)) || !arms(b.items); // no bare hands while the weapons lie on other racks
    const out = rounds.map(list => {
      const s = list.filter(shown).sort((a, b) => a.rate - b.rate), n = Math.min(24, s.length);
      return Array.from({ length: n }, (_, i) => pack(s[Math.round(i * (s.length - 1) / (n - 1))]));
    });
    writeFileSync(new URL('../src/data/ghosts.js', import.meta.url),
      '// Generated by tools/breed-ghosts.mjs. Per round, weakest to strongest: [class, win %, [[item, x, y, r, ...glands or ~flavours]]]\nexport const GHOSTS = [\n'
      + out.map(l => ' ' + JSON.stringify(l)).join(',\n') + ',\n];\n');
    console.log('wrote src/data/ghosts.js');
  }
}
