// Ready-made packs for the 3D test battle: [item, x, y, rotation]. Found by a search for even matchups and fights of about 15 seconds.
export const HP = 85;
export const PACKS = {
  cannon: { frame: 'toast', name: 'Cannon and shield', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cannon', 3, 1, 0], ['buckler', 1, 2, 0], ['marrow', 6, 1, 0], ['whetstone', 3, 0, 0], ['pepper', 4, 0, 0], ['whetstone', 3, 2, 0],
    ['chip', 5, 2, 0], ['sprig', 7, 2, 0], ['spore', 3, 3, 0], ['battery', 4, 3, 0],
  ] },
  storm: { frame: 'toast', name: 'Two guns', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['gatling', 3, 1, 0], ['cannon', 1, 3, 0], ['jam', 6, 1, 0], ['butter', 3, 0, 0], ['whetstone', 4, 0, 0], ['battery', 7, 2, 0],
    ['battery', 4, 3, 0], ['colander', 1, 2, 0], ['hardtack', 5, 3, 0], ['pepper', 6, 3, 0], ['coolant', 1, 4, 0],
  ] },
  close: { frame: 'toast', name: 'Drill and baguette', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['drill', 3, 0, 0], ['baguette', 4, 0, 0], ['chip', 5, 1, 0], ['battery', 6, 1, 0], ['kiln', 1, 2, 0], ['jam', 2, 2, 0],
    ['butter', 5, 2, 0], ['marrow', 7, 2, 0], ['hotsauce', 4, 3, 0], ['crouton', 5, 3, 0], ['coil', 1, 4, 0],
  ] },
  mixed: { frame: 'toast', name: 'Club, gun and shield', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['baguette', 3, 0, 0], ['gatling', 4, 1, 0], ['buckler', 1, 2, 0], ['spore', 7, 2, 0], ['colander', 3, 3, 0], ['coolant', 5, 3, 0],
    ['kiln', 6, 3, 0], ['butter', 4, 0, 0], ['pepper', 1, 4, 0], ['whetstone', 2, 4, 0], ['urchin', 3, 4, 0],
  ] },
  rifle: { frame: 'berry', name: 'Rifle and blade', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['blaster', 3, 0, 0], ['bramble', 3, 1, 0], ['whetstone', 4, 1, 0], ['hardtack', 5, 1, 0], ['whetstone', 6, 1, 0], ['mitts', 1, 2, 0],
    ['urchin', 4, 2, 0], ['mitts', 5, 2, 0], ['elder', 7, 2, 0], ['coolant', 1, 3, 0], ['elder', 2, 3, 0], ['goggles', 4, 3, 0], ['sprig', 6, 3, 0],
    ['colander', 2, 4, 0], ['kiln', 7, 3, 0],
  ] },
  guard: { frame: 'berry', name: 'Blade and shield', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['bramble', 3, 0, 0], ['buckler', 4, 1, 0], ['blaster', 1, 2, 0], ['whetstone', 4, 0, 0], ['mitts', 6, 2, 0], ['optic', 1, 3, 0],
    ['elder', 6, 1, 0], ['spore', 3, 3, 0], ['pepper', 4, 3, 0], ['elder', 5, 3, 0], ['coil', 6, 3, 0],
  ] },
  swarm: { frame: 'berry', name: 'Rifle and gatling', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['gatling', 3, 1, 0], ['blaster', 3, 0, 0], ['chip', 6, 1, 0], ['colander', 1, 2, 0], ['goggles', 6, 2, 0], ['optic', 1, 3, 0],
    ['whetstone', 3, 3, 0], ['sprig', 4, 3, 0], ['kiln', 5, 3, 0],
  ] },
  hunter: { frame: 'berry', name: 'Drill and blade', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['bramble', 3, 0, 0], ['drill', 4, 0, 0], ['whetstone', 5, 1, 0], ['elder', 6, 1, 0], ['urchin', 1, 2, 0], ['colander', 5, 2, 0],
    ['coolant', 2, 2, 0], ['wishbone', 7, 2, 0], ['optic', 5, 3, 0], ['goggles', 1, 4, 0],
  ] },
  frost: { frame: 'sushi', name: 'Cryo cannon and saber', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cryo', 3, 0, 0], ['swordfish', 4, 1, 0], ['miso', 5, 1, 0], ['whetstone', 1, 2, 0], ['urchin', 2, 2, 0], ['sprig', 3, 2, 0],
    ['wishbone', 7, 2, 0], ['hardtack', 1, 3, 0], ['mitts', 2, 3, 0], ['mitts', 5, 3, 0], ['wasabi', 1, 4, 0], ['coil', 5, 4, 0],
  ] },
  hatch: { frame: 'sushi', name: 'Cryo cannon and shield', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cryo', 3, 0, 0], ['buckler', 4, 1, 0], ['wasabi', 1, 2, 0], ['roe', 6, 1, 0], ['hardtack', 3, 2, 0], ['mitts', 6, 2, 0],
    ['miso', 1, 3, 0], ['roe', 3, 3, 0], ['whetstone', 4, 3, 0], ['battery', 5, 3, 0], ['battery', 6, 3, 0], ['mitts', 3, 4, 0], ['peaches', 7, 3, 0],
    ['wishbone', 1, 5, 1], ['urchin', 3, 5, 0], ['marrow', 4, 5, 1],
  ] },
  rockets: { frame: 'sushi', name: 'Saber and shield', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['swordfish', 3, 0, 0], ['buckler', 4, 1, 0], ['wasabi', 1, 2, 0], ['hotsauce', 6, 1, 0], ['marrow', 7, 2, 0], ['coil', 1, 3, 0],
    ['mitts', 4, 3, 0], ['roe', 4, 0, 0], ['battery', 6, 3, 0], ['miso', 3, 4, 0], ['mitts', 1, 5, 0],
  ] },
  broadside: { frame: 'sushi', name: 'Cannon and saber', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cannon', 3, 1, 0], ['swordfish', 6, 1, 0], ['urchin', 3, 0, 0], ['colander', 1, 2, 0], ['peaches', 3, 2, 0], ['wishbone', 5, 2, 0],
    ['roe', 4, 0, 0], ['kiln', 7, 2, 0], ['mitts', 1, 3, 0], ['whetstone', 4, 3, 0], ['hotsauce', 1, 4, 0], ['sprig', 2, 4, 0],
  ] },
};

export const build = (key, call) => ({
  cls: PACKS[key].frame, hp: HP, round: 6, call, name: PACKS[key].name,
  items: PACKS[key].gear.map(([id, x, y, r], i) => ({ uid: i + 1, id, x, y, r, gl: [] })),
});
