// Writes art/footprints.json so the Blender tools share the game's item list and shapes.
import { writeFileSync } from 'node:fs';
import { ITEMS } from '../src/data/items.js';
import { shape } from '../src/core/grid.js';
const out = {};
for (const id in ITEMS) { const s = shape(id, 0); out[id] = { w: s.w, h: s.h, name: ITEMS[id].name, bag: ITEMS[id].type === 'bag', ...(s.cells.length < s.w * s.h && { cells: s.cells.map(c => [c.x, c.y]) }) }; }
writeFileSync(new URL('../art/footprints.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(Object.keys(out).length, 'footprints');
