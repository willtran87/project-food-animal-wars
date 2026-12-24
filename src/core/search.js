// Finds gear, recipes and rules by what they are called and by what they say, for the field manual.
import { ITEMS, RARITY, CLASSES } from '../data/items.js';
import { STATUS, TYPES, describe, tagsOf } from './text.js';

/** Without capitals and accents. It stays as long as it was, so a place in it is the same place in the text. */
export const fold = s => [...s].map(c => c === '’' ? "'" : c.normalize('NFD')[0].toLowerCase()).join('');
export const words = q => [...new Set(fold(q).split(/[\s,]+/).filter(Boolean))];
/** What is read where a status or a slot is drawn as an icon. */
export const plain = text => text.replace(/\{(\w+)\}/g, (_, k) => STATUS[k]?.[0] || '');

/** Where a word starts in a text, or -1: at the beginning of one of its words, so "hot" does not find a shot. inside: anywhere, from three letters on. */
export function at(text, word, inside = false) {
  if (inside && word.length > 2) return text.indexOf(word);
  for (let i = text.indexOf(word); i >= 0; i = text.indexOf(word, i + 1)) if (!i || !/[\p{L}\p{N}]/u.test(text[i - 1])) return i;
  return -1;
}
export const says = (text, ws) => { const t = fold(plain(text)); return ws.every(w => at(t, w) >= 0); };

const known = new Map();
function entry(id) {
  if (!known.has(id)) {
    const d = ITEMS[id], lines = describe(id, { id, gl: [] });
    known.set(id, { name: fold(d.name), lines, said: lines.map(([where, text]) => fold(plain(`${where} ${text}`))),
      kind: fold([RARITY[d.rarity].name, TYPES[d.type], ...tagsOf(d), d.cls && CLASSES[d.cls].name, CLASSES[d.also]?.name].filter(Boolean).join(' ')) });
  }
  return known.get(id);
}

/** Items in three groups: found by name, by kind, and by what they do. The last ones come with the line that says it. */
export function findItems(ids, q) {
  const ws = words(q), all = fold(q).trim(), out = { name: [], kind: [], text: [] };
  if (!ws.length) return out;
  for (const id of ids) {
    const e = entry(id), named = w => at(e.name, w, true) >= 0, kin = w => named(w) || at(e.kind, w) >= 0;
    if (ws.every(named)) out.name.push({ id });
    else if (ws.every(kin)) out.kind.push({ id });
    else if (all.length > 2 && ws.every(w => kin(w) || e.said.some(s => at(s, w) >= 0))) {
      const rest = ws.filter(w => !kin(w)), score = e.said.map(s => rest.filter(w => at(s, w) >= 0).length);
      out.text.push({ id, line: e.lines[score.indexOf(Math.max(...score))] });
    }
  }
  const rank = ({ id }) => { const n = entry(id).name; return n === all ? 0 : n.startsWith(all) ? 1 : at(n, ws[0]) >= 0 ? 2 : 3; };
  const by = (a, b) => rank(a) - rank(b) || RARITY[ITEMS[a.id].rarity].order - RARITY[ITEMS[b.id].rarity].order || ITEMS[a.id].name.localeCompare(ITEMS[b.id].name);
  for (const list of Object.values(out)) list.sort(by);
  return out;
}

/** Recipes that make or need it. Those that make it come first. */
export function findRecipes(recipes, q) {
  const ws = words(q), has = ids => ws.every(w => ids.some(id => at(entry(id).name, w, true) >= 0));
  if (!ws.length) return [];
  const makes = recipes.filter(r => has([r.out])), needs = recipes.filter(r => !makes.includes(r) && has([r.out, ...r.parts, ...r.keep]));
  return [...makes, ...needs];
}
