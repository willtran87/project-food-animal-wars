// Ready-made packs for the 3D test battle: [item, x, y, rotation]. Found by a search for even matchups and fights of about 15 seconds.
export const HP = 85;
export const PACKS = {
  cannon: { frame: 'toast', name: 'Cannon and shield', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cannon', 2, 1, 1], ['buckler', 4, 1, 0], ['spore', 3, 0, 3], ['marrow', 1, 4, 2], ['whetstone', 4, 3, 3], ['battery', 1, 2, 0],
    ['spore', 2, 3, 2], ['pepper', 2, 5, 3], ['chip', 3, 4, 1], ['sprig', 6, 1, 1],
  ] },
  storm: { frame: 'toast', name: 'Two guns', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['gatling', 3, 1, 0], ['cannon', 1, 3, 0], ['jam', 6, 1, 0], ['butter', 3, 0, 0], ['whetstone', 4, 0, 0], ['battery', 7, 2, 0],
    ['battery', 4, 3, 0], ['colander', 1, 2, 0], ['hardtack', 5, 3, 0], ['pepper', 6, 3, 0], ['coolant', 1, 4, 0],
  ] },
  close: { frame: 'toast', name: 'Drill and baguette', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['drill', 3, 0, 0], ['baguette', 4, 0, 0], ['chip', 5, 1, 0], ['battery', 6, 1, 0], ['kiln', 1, 2, 0], ['jam', 2, 2, 0],
    ['butter', 3, 4, 0], ['marrow', 7, 2, 0], ['hotsauce', 4, 3, 0], ['crouton', 5, 3, 0], ['coil', 1, 4, 0],
  ] },
  mixed: { frame: 'toast', name: 'Club, gun and shield', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['baguette', 5, 3, 3], ['gatling', 3, 0, 1], ['buckler', 5, 1, 1], ['spore', 5, 4, 1], ['colander', 1, 2, 0], ['coolant', 7, 4, 0],
    ['kiln', 1, 5, 3], ['butter', 4, 5, 2], ['pepper', 6, 5, 2], ['whetstone', 7, 2, 0], ['urchin', 5, 5, 0],
  ] },
  kennel: { frame: 'toast', name: 'Cannon and three hounds', gear: [
    ['shellrack', 3, 2, 0], ['shellrack', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cannon', 4, 3, 1], ['coil', 4, 1, 2], ['ryehound', 7, 2, 3], ['briochehound', 1, 2, 2], ['pretzelhound', 3, 1, 3], ['kiln', 6, 4, 0],
    ['marrow', 3, 0, 1], ['whetstone', 3, 4, 2], ['sprig', 7, 5, 3],
  ] },
  rifle: { frame: 'berry', name: 'Rifle and blade', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['blaster', 2, 3, 0], ['bramble', 1, 2, 3], ['whetstone', 5, 3, 3], ['hardtack', 5, 1, 0], ['whetstone', 4, 5, 3], ['mitts', 1, 5, 0],
    ['urchin', 6, 1, 1], ['mitts', 1, 3, 1], ['elder', 3, 5, 1], ['coolant', 2, 4, 1], ['elder', 5, 2, 1], ['goggles', 3, 1, 2], ['sprig', 4, 4, 0],
    ['colander', 3, 0, 0], ['kiln', 4, 2, 2],
  ] },
  guard: { frame: 'berry', name: 'Blade and shield', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['bramble', 3, 0, 0], ['buckler', 4, 1, 0], ['gauntlets', 1, 2, 0], ['whetstone', 4, 0, 0], ['mitts', 6, 2, 0], ['optic', 1, 3, 0],
    ['elder', 6, 1, 0], ['spore', 3, 3, 0], ['pepper', 4, 3, 0], ['elder', 5, 3, 0], ['coil', 6, 3, 0],
  ] },
  swarm: { frame: 'berry', name: 'Rifle and gatling', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['gatling', 3, 0, 3], ['blaster', 4, 3, 1], ['chip', 3, 3, 0], ['colander', 1, 4, 3], ['goggles', 5, 2, 0], ['optic', 5, 1, 0],
    ['whetstone', 3, 4, 1], ['sprig', 7, 4, 1], ['kiln', 7, 2, 0],
  ] },
  hunter: { frame: 'berry', name: 'Drill and blade', gear: [
    ['quiver', 3, 2, 0], ['quiver', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['bramble', 3, 0, 0], ['drill', 4, 0, 0], ['whetstone', 5, 1, 0], ['elder', 6, 1, 0], ['urchin', 3, 4, 0], ['colander', 4, 5, 0],
    ['coolant', 2, 2, 0], ['wishbone', 7, 2, 0], ['optic', 5, 3, 0], ['goggles', 1, 4, 0],
  ] },
  frost: { frame: 'sushi', name: 'Cryo cannon and saber', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cryo', 5, 1, 0], ['swordfish', 1, 2, 3], ['miso', 3, 0, 0], ['whetstone', 3, 3, 2], ['urchin', 1, 5, 0], ['sprig', 1, 4, 1],
    ['wishbone', 7, 2, 0], ['hardtack', 5, 4, 2], ['mitts', 6, 2, 3], ['mitts', 4, 3, 0], ['wasabi', 1, 3, 0], ['coil', 6, 4, 1],
  ] },
  hatch: { frame: 'sushi', name: 'Cryo cannon and shield', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cryo', 5, 1, 0], ['buckler', 3, 1, 1], ['wasabi', 1, 4, 2], ['roe', 7, 3, 0], ['hardtack', 5, 4, 0], ['mitts', 6, 2, 0],
    ['miso', 1, 2, 0], ['roe', 6, 4, 3], ['whetstone', 5, 5, 1], ['battery', 3, 3, 3], ['battery', 6, 5, 1], ['mitts', 5, 3, 2], ['peaches', 1, 5, 1],
    ['wishbone', 3, 4, 0], ['urchin', 7, 4, 0], ['marrow', 3, 0, 1],
  ] },
  rockets: { frame: 'sushi', name: 'Saber and shield', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['swordfish', 3, 0, 0], ['buckler', 4, 1, 0], ['wasabi', 1, 2, 0], ['hotsauce', 6, 1, 0], ['marrow', 7, 2, 0], ['coil', 1, 3, 0],
    ['mitts', 4, 3, 0], ['roe', 4, 0, 0], ['battery', 6, 3, 0], ['miso', 3, 4, 0], ['mitts', 1, 5, 0],
  ] },
  broadside: { frame: 'sushi', name: 'Cannon and saber', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['cannon', 4, 0, 3], ['swordfish', 3, 0, 0], ['urchin', 7, 5, 1], ['colander', 1, 2, 0], ['peaches', 2, 4, 0], ['wishbone', 1, 4, 0],
    ['roe', 6, 5, 3], ['kiln', 1, 3, 1], ['mitts', 4, 5, 2], ['whetstone', 4, 3, 1], ['hotsauce', 3, 4, 2], ['sprig', 4, 4, 0],
  ] },
  spirits: { frame: 'sushi', name: 'Saber, cryo cannon and three spirits', gear: [
    ['bento', 3, 2, 0], ['bento', 3, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 6, 2, 0], ['crate', 6, 4, 0], ['crate', 3, 0, 0],
    ['bandolier', 5, 1, 0], ['swordfish', 1, 2, 3], ['koi', 4, 4, 1], ['miso', 1, 3, 0], ['miso', 5, 1, 0], ['cryo', 5, 3, 1], ['otter', 3, 4, 3],
    ['heron', 7, 2, 1], ['sprig', 3, 0, 0], ['urchin', 7, 5, 0], ['roe', 2, 5, 1],
  ] },
  ember: { frame: 'gecko', name: 'Drill and shiv', gear: [
    ['bbqpit', 3, 2, 0], ['offertray', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['moltendrill', 4, 2, 1], ['moltenshiv', 2, 3, 1], ['kiln', 3, 0, 0], ['colander', 5, 4, 0], ['coil', 1, 4, 0], ['peaches', 7, 3, 0], ['sprig', 1, 3, 0],
    ['pepper', 6, 3, 3], ['kiln', 4, 0, 0], ['battery', 3, 4, 1],
  ] },
  scorch: { frame: 'gecko', name: 'Saber and shield', gear: [
    ['bbqpit', 3, 2, 0], ['offertray', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['flamesaber', 5, 2, 3], ['sunbulkhead', 3, 0, 0], ['pepper', 1, 4, 0], ['spark', 2, 2, 2], ['pepper', 7, 4, 3], ['spark', 5, 4, 2], ['whetstone', 2, 3, 2],
    ['kiln', 5, 1, 1], ['spark', 3, 4, 3],
  ] },
  foundry: { frame: 'gecko', name: 'Mortar and lash', gear: [
    ['bbqpit', 3, 2, 0], ['offertray', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['moltenmortar', 3, 0, 2], ['firelash', 1, 4, 3], ['urchin', 7, 2, 1], ['coolant', 6, 3, 2], ['kiln', 5, 3, 2], ['colander', 1, 5, 0], ['colander', 7, 3, 1],
    ['coil', 5, 1, 0], ['wishbone', 1, 2, 0],
  ] },
  kitchen: { frame: 'gecko', name: 'Ladle and mortar', gear: [
    ['bbqpit', 3, 2, 0], ['offertray', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['fireladle', 4, 3, 3], ['moltenmortar', 1, 2, 1], ['sprig', 2, 5, 1], ['colander', 3, 1, 0], ['wishbone', 4, 4, 1], ['coil', 6, 4, 1], ['kiln', 5, 1, 0],
    ['chip', 3, 0, 2], ['embereye', 1, 4, 2], ['pepper', 2, 4, 2], ['spark', 4, 0, 1],
  ] },
  haul: { frame: 'hare', name: 'Long drill and shield', gear: [
    ['goodwill', 3, 2, 0], ['repaircase', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['longdrill', 3, 2, 3], ['quartershield', 5, 3, 1], ['cord', 1, 3, 1], ['whetstone', 5, 5, 2], ['colander', 2, 3, 0], ['greensling', 1, 4, 3], ['sprig', 4, 1, 1],
    ['mitts', 5, 1, 2], ['marrow', 3, 4, 2], ['coolant', 1, 2, 1],
  ] },
  hedge: { frame: 'hare', name: 'Shears and thorn cannon', gear: [
    ['goodwill', 3, 2, 0], ['repaircase', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['shears', 2, 2, 1], ['thorncannon', 5, 1, 1], ['coolant', 2, 5, 3], ['greens', 3, 4, 1], ['wishbone', 7, 2, 2], ['pepper', 7, 5, 2], ['hardtack', 1, 2, 3],
    ['sprig', 5, 5, 2], ['sprig', 1, 3, 2],
  ] },
  boomerang: { frame: 'hare', name: 'Two that come back', gear: [
    ['goodwill', 3, 2, 0], ['repaircase', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['returnrib', 2, 2, 2], ['returnshiv', 5, 2, 3], ['cord', 6, 1, 1], ['coil', 3, 0, 3], ['battery', 2, 4, 3], ['greensling', 5, 4, 0], ['wishbone', 7, 3, 0],
    ['urchin', 7, 5, 1], ['peaches', 3, 5, 1],
  ] },
  magpie: { frame: 'hare', name: 'Ladle and mortar', gear: [
    ['goodwill', 3, 2, 0], ['repaircase', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0],
    ['bandolier', 5, 1, 0], ['magpieladle', 4, 3, 3], ['mortar', 3, 0, 0], ['peaches', 1, 5, 1], ['kiln', 6, 4, 0], ['coil', 4, 4, 1], ['greens', 1, 2, 1], ['coolant', 7, 4, 2],
    ['battery', 1, 3, 2], ['hotsauce', 5, 1, 1], ['sprig', 7, 2, 2], ['coolant', 2, 4, 1], ['cord', 5, 2, 2],
  ] },
  reaper: { frame: 'boar', name: 'Sickle and hex knife', gear: [
    ['cellarvault', 3, 2, 0], ['rootcrate', 4, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0], ['bandolier', 5, 1, 0],
    ['sickle', 1, 2, 3], ['hexknife', 6, 2, 2], ['chip', 6, 5, 1], ['battery', 1, 4, 1], ['crow', 3, 0, 1], ['battery', 5, 1, 0], ['chip', 5, 5, 0], ['whetstone', 7, 5, 2],
    ['toad', 1, 5, 0], ['brothflask2', 4, 4, 3],
  ] },
  harvest: { frame: 'boar', name: 'War sickle', gear: [
    ['cellarvault', 3, 2, 0], ['rootcrate', 4, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0], ['bandolier', 5, 1, 0],
    ['warsickle', 2, 2, 1], ['crow', 1, 4, 0], ['chip', 7, 4, 1], ['brothflask2', 5, 1, 0], ['weepjar', 6, 5, 1], ['toad', 6, 1, 2], ['sprig', 2, 3, 3], ['coil', 5, 3, 3],
    ['urchin', 1, 3, 0], ['whetstone', 3, 0, 0], ['wishbone', 3, 1, 3],
  ] },
  brewer: { frame: 'boar', name: 'Ill ladle', gear: [
    ['cellarvault', 3, 2, 0], ['rootcrate', 4, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0], ['bandolier', 5, 1, 0],
    ['illladle', 4, 1, 2], ['urchin', 1, 4, 0], ['chip', 6, 2, 3], ['mitts', 6, 3, 1], ['coolant', 5, 1, 0], ['toad', 6, 5, 0], ['hardtack', 1, 3, 3], ['battery', 3, 0, 0],
    ['battery', 4, 5, 1],
  ] },
  coven: { frame: 'boar', name: 'Hex knife and mortar', gear: [
    ['cellarvault', 3, 2, 0], ['rootcrate', 4, 4, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['crate', 6, 4, 0], ['bandolier', 5, 1, 0],
    ['hexknife', 5, 3, 3], ['mortar', 3, 1, 0], ['brothflask2', 5, 1, 0], ['shroomling', 1, 3, 2], ['chip', 6, 2, 0], ['marrow', 4, 5, 1], ['pepper', 1, 5, 1], ['toad', 6, 1, 2],
    ['crow', 6, 4, 2], ['mitts', 4, 4, 2],
  ] },
  current: { frame: 'eel', name: 'Wrench and shock rail', gear: [
    ['chargingdock', 3, 2, 0], ['geardrawer', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['bandolier', 5, 1, 0],
    ['crate', 7, 4, 0], ['wrench', 5, 3, 3], ['shockrail', 3, 2, 1], ['lemoncell', 4, 2, 1], ['arcsplitter', 8, 4, 3], ['springrack', 5, 4, 1], ['sprig', 7, 2, 2],
    ['springrack', 1, 2, 0], ['chip', 8, 5, 1], ['peaches', 4, 4, 2], ['coolant', 1, 4, 2], ['clockgear', 7, 5, 1], ['stinkbomb', 7, 4, 3], ['peaches', 2, 4, 0],
    ['kiln', 5, 1, 0],
  ] },
  ripsaw: { frame: 'eel', name: 'Chainsaw and leftovers', gear: [
    ['chargingdock', 3, 2, 0], ['geardrawer', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['bandolier', 5, 1, 0],
    ['crate', 7, 4, 0], ['chainsaw', 3, 3, 3], ['leftovers', 4, 1, 2], ['whetstone', 2, 4, 1], ['lemoncell', 8, 4, 0], ['coil', 5, 4, 0], ['mitts', 1, 3, 1],
    ['lemoncell', 3, 1, 0], ['marrow', 2, 5, 3], ['arcsplitter', 6, 3, 1], ['arcsplitter', 2, 3, 2], ['chip', 1, 2, 1], ['peaches', 7, 5, 3], ['clockgear', 4, 0, 3],
  ] },
  tempest: { frame: 'eel', name: 'Storm ladle and shield', gear: [
    ['chargingdock', 3, 2, 0], ['geardrawer', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['bandolier', 5, 1, 0],
    ['crate', 7, 4, 0], ['stormladle', 3, 2, 3], ['buckler', 5, 3, 0], ['lemoncell', 2, 2, 2], ['wishbone', 2, 4, 2], ['sprig', 8, 5, 3], ['breakfast', 2, 3, 2],
    ['coppercoil', 1, 3, 2], ['coil', 3, 4, 3], ['stinkbomb', 3, 0, 3], ['electricpeaches', 7, 2, 2], ['breakfast', 5, 5, 0], ['sprig', 5, 1, 2], ['whetstone', 1, 5, 0],
    ['kiln', 7, 4, 3], ['whetstone', 6, 1, 2], ['potatoslice', 4, 1, 0],
  ] },
  scraps: { frame: 'eel', name: 'Leftovers, wrench and shield', gear: [
    ['chargingdock', 3, 2, 0], ['geardrawer', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['bandolier', 5, 1, 0],
    ['crate', 7, 4, 0], ['leftovers', 4, 3, 0], ['wrench', 2, 2, 1], ['buckler', 4, 1, 3], ['wishbone', 3, 4, 2], ['mitts', 3, 0, 0], ['marrow', 7, 4, 1],
    ['sprig', 2, 5, 0], ['breakfast', 1, 3, 0], ['mitts', 5, 5, 0], ['wishbone', 1, 4, 2], ['battery', 6, 2, 3], ['lemoncell', 2, 4, 1], ['sprig', 8, 5, 3],
    ['sprig', 7, 3, 1],
  ] },
  sparks: { frame: 'eel', name: 'Wrench and three critters', gear: [
    ['chargingdock', 3, 2, 0], ['geardrawer', 3, 4, 0], ['crate', 6, 2, 0], ['crate', 1, 2, 0], ['crate', 1, 4, 0], ['crate', 3, 0, 0], ['bandolier', 5, 1, 0],
    ['crate', 7, 4, 0], ['thundercock', 3, 0, 1], ['scrounger', 3, 3, 0], ['wrench', 5, 2, 0], ['clockmoth', 1, 5, 0], ['peaches', 7, 4, 0], ['lemoncell', 7, 2, 3],
    ['lemoncell', 1, 3, 3], ['sprig', 8, 5, 1], ['chip', 1, 4, 3],
  ] },
};

export const build = (key, call) => ({
  cls: PACKS[key].frame, hp: HP, round: 6, call, name: PACKS[key].name,
  items: PACKS[key].gear.map(([id, x, y, r], i) => ({ uid: i + 1, id, x, y, r, gl: [] })),
});
