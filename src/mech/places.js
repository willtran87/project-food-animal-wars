// Where battles happen, and in which round. What a place looks like is in places/.
export const PLACES = { hangar: 'Hangar', canteen: 'Ash Canteen', docks: 'Flooded Protein Docks', carnival: 'Blackout Carnival', nursery: 'Cryo Nursery', scar: 'Lattice Scar' };

/** The way through a run, which starts over when it ends. A run can be won from round 10 on: from there, every second round is fought at the finale, and so is the very last one. No two rounds in a row share a place. */
export const ROUTE = ['hangar', 'canteen', 'docks', 'carnival', 'nursery'], FINALE = 'scar', LATE = 10;
export function placeOf(round) {
  const n = Math.max(1, round || 1), late = n - LATE;
  if (late >= 0 && late % 2 === 0) return FINALE;
  return ROUTE[(late < 0 ? n - 1 : LATE - 1 + (late - 1) / 2) % ROUTE.length];
}
