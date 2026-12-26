# Harvest Friends: Food Wars

An inventory autobattler. You buy salvaged gear, pack it into racks on a 9×7 bench, and your food-animal war frame fights on its own, as a live 3D mech carrying the weapons you packed. The rules follow Backpack Battles closely. The names, art, items and world are this game's own.

**[Play it in the browser](https://willtran87.github.io/project-food-animal-wars/)**

The war ended when nobody was left to feed, but the batteries never run out, so the training facility never shut off. It still runs its drills, restocks its hatch, stamps records and posts graduates to a front that no longer replies. Its voice stays cheerful and never admits that anything is wrong. On screen a round is a "drill"; the code still says `round`.

## Screenshots

![Harvest Friends: Food Wars paper-theatre title screen with all seven food-animal pilots](docs/screenshots/title.jpg)

| Packing the Racks | Live 3D Mech Battle |
| :---: | :---: |
| ![Shop bench showing the 9x7 rack grid, salvaged gear offers on shelves, sell grinder, and Toast Tortoise standee](docs/screenshots/shop.jpg) | ![Toast Tortoise mech with hound drones and shield fighting the winged Berry Bat mech on the Flooded Protein Docks](docs/screenshots/battle.jpg) |
| *Packing salvaged gear onto the 9×7 bench between drills* | *Live 3D battle on the Flooded Protein Docks with drones and equipped weapons* |

## Play

The [public page](https://willtran87.github.io/project-food-animal-wars/) always has the latest version of `main`. To run it on your own computer:

```
git clone --depth 1 https://github.com/willtran87/project-food-animal-wars.git
cd project-food-animal-wars
npm start
```

Then open http://localhost:8174. You need Python 3 for the local server and a current browser. There is nothing to install or build. The game saves after every change, so you can close the tab and continue later.

| Input | What it does |
| --- | --- |
| Drag | Buy, move, store or sell |
| Double-click | Buy and rack an offer, or move gear between racks and storage |
| R, right-click or wheel while dragging | Rotate |
| Right-click an offer | Hold it for the next round |
| Right-click gear | Remove its last gland |
| F over racked gear | Turn fusing off or on for that item |
| Ctrl+Z, Ctrl+Y | Take back a move, or make it again |
| Space, 1, 2, 4 in battle | Pause, or set the speed |

## Rules

| Backpack Battles | Here |
| --- | --- |
| Gold, health, stamina, block | Scrap, hull, charge, armor |
| Bags and gems | Racks and glands |
| Treasures and badges | Salvage and patches |
| Skills in rounds 3 and 10 | Tunings in rounds 3 and 10 |
| Empower, heat, luck, mana | Spice, Sizzle, Lock-On, Broth |
| Regeneration, spikes, vampirism | Regrowth, Barbs, Siphon |
| Blind, cold, poison | Ashblind, Frost, Rot |
| Fatigue | Meltdown |
| Subclass at round 8 | Frame core at round 8 |
| Customer Card and trade offers | Mess Punch Card and swap offers |
| Box of Riches, Piggybank, Shovel | Organ Cooler, Tip Jar, Scrap Magnet |

The shop is laid out like theirs too: your racks hang on the left, five offers stand on three shelves on the right with a price card beside each, spare gear lies in a crate at the bottom, and a grinder takes what you sell. Click the Restock sign for new offers. The colour of the card behind an offer shows its rarity.

### What the hatch offers

| Round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Common | 90% | 84% | 75% | 64% | 45% | 29% | 20% | 20% | 20% | 20% | 20% | 20% |
| Rare | 10% | 15% | 20% | 25% | 35% | 40% | 35% | 30% | 28% | 25% | 23% | 20% |
| Epic | 0% | 1% | 5% | 10% | 15% | 20% | 25% | 25% | 25% | 25% | 23% | 20% |
| Legendary | 0% | 0% | 0% | 1% | 5% | 10% | 15% | 15% | 15% | 15% | 17% | 20% |
| Godly | 0% | 0% | 0% | 0% | 0% | 1% | 5% | 10% | 12% | 15% | 17% | 20% |
| Salvage, once per round | 30% | 20% | 20% | 7% | 7% | 7% | 7% | 7% | 7% | 7% | 7% | 7% |

- Each offer has a 10% chance to be half price. The game shows the current chances under Restock, with whatever your gear adds.
- Salvage changes the hatch or the whole kit. You can own one piece at a time. In rounds 1 to 3 it is always a patch, which adds another crew's gear to your offers.
- Rounds 3 and 10 open with five tunings, round 8 with five frame cores. Buy one or skip, and the usual offers follow.
- Each run starts with a choice of three packs. The third is left to chance.
- Most glands are only offered while an Organ Cooler is racked. A gland has five sizes, and two of one size fuse into the next.
- Some gear changes over time: a Fortune Cookie opens when you buy it, and an egg hatches after two battles in your racks. Three of the eggs are only offered while a Cockatrice Nest is racked.
- Ten wins earn a Service Star, which waits for you in the next run.
- Gear that works for the shop does so when the hatch opens, and only while it is racked.
- Some recipes need a helper next to the parts. It is not used up.
- One spare core comes back at round 8, and one more if you go on after ten wins.

These numbers come from the [Backpack Battles wiki](https://backpackbattles.wiki.gg/): scrap and hull per round, shop odds, salvage chances, restock, sale and resale prices, 5 charge refilling at 1 per second, stack effects, how speed-ups and slow-downs combine, double damage on crits, and the meltdown damage sequence from 17 seconds.

These are this game's own choices, because the wiki did not settle them:

- 10 wins or 5 losses end a run. After 10 wins you may continue to round 18.
- A draw counts as a win.
- Recipes fuse after the battle, when the next shop opens. An offer that would merge with gear you own, racked or stored, wears a green "Merges" burst with a picture of the result. Point at it or pick it up, and its partners are pinned and twine runs to them.
- Gear can have two kinds of marked slots, forks and spoons. An effect says which of the two it looks at. A filled slot shows a feed hose between the two items. Hovering gear outlines what it feeds in yellow and what feeds it in green, and the card lists both. (In the code the two kinds are still called `star` and `dia`.)
- Tags such as Fresh, Brew, Blood, Spoiled and Loud are printed on the card. Effects count neighbours by tag.
- A can is thrown once per battle and costs no charge.
- Cornered starts the first time a mech falls below 50% hull and lasts 6 seconds. It only starts if the mech owns gear that uses it.
- A Kaiten Belt serves the plates that touch it, gold and red in turn. A plate is cleared when one of the other colour follows. Plates are only offered while a belt is racked.
- An Order Rail serves tickets in a chain: the fork of the rail points to the first ticket, the fork of each ticket to the next. Every ticket is served once per battle and looks at the ones before it. A mech can own one rail, and tickets are only offered while it has one.
- An arc jumps from cell to cell along the way drawn on its item, 2 seconds on each. The item it stands on is under current: it gets what the arc gives, and more for each cell the arc has come. Some gear works only under current, some only without it. Turning the item turns the way. `arcs` in `src/data/items.js` lists the ways, and `~` in a shape marks cells that are put under current all at once.
- With a Gear Drawer nothing fuses by itself. Selling a Clock Gear brings no scrap, but fuses everything on the racks at once.
- Cooldowns vary by up to 7% each time, so identical items drift apart.
- Rot and meltdown ignore armor.
- Skipping tunings or frame cores is free.
- Gear made or found by other gear goes to storage.
- Undo covers moves, not purchases or sales.
- A mech wears the weapons and shields that touch the starting rack: at most two things in its hands and two weapons on its back, so that each has its own place in the 3D battle. A shield takes a hand. Weapons on other racks have no limit; they fight as support fire from off stage. `worn()` in `src/core/grid.js` decides what is worn, and `src/core/arms.js` lists what goes where.

Opponents are not live players. They are 432 builds drafted by bots under the same shop rules, 24 per round, and ranked by win rate. Matchmaking picks stronger ones as you win and weaker ones as you lose.

## Where things are

| Path | Contents |
| --- | --- |
| `src/data/items.js` | Every item, recipe and class, as data |
| `src/core/` | Rules with no interface code: grid, fight, run, tooltips, matchmaking |
| `src/ui/` | Bench, battle, manual, sound. `room.js` moves the shop room (hanging food, signs, grinder, crumbs, dust and scrap), `critters.js` makes living gear breathe, hop and dangle from the hand, `rat.js` is the mess rat that comes out of its pipe for the grinder's crumbs, `links.js` draws the feed hoses between gear that changes other gear, `flight.js` has the paths of gear that is thrown, dropped or put back |
| `art/*.blend` | Blender models |
| `src/mech/` | The live 3D battle |
| `mech.html`, `mech-battle.html` | Test pages for the mechs |
| `opening.html` | The opening on its own |
| `assets/` | Everything the game loads: pictures, models, fonts |
| `assets/icon/` | The icon in the browser tab, `icon.svg`, and the PNGs drawn from it |
| `vendor/three/` | three.js and the Draco decoder |
| `tests/` | Run with `npm test`; GitHub runs them after every push |
| `tools/blender/` | Scripts that build the models and export the art |
| `legacy/` | The previous version of the game, no longer developed |
| `docs/item-parity.md` | The items that brought us to parity with Backpack Battles, and what each one stands in for |

Tooltips are written from the same data the fight runs, so they cannot disagree with it.

## Change an item

1. Edit its entry in `src/data/items.js`.
2. Run `npm test`.
3. Run `node tools/breed-ghosts.mjs 6 --report` to see win rates by class and item. It takes about 6 minutes and changes nothing. For a quick look, add `--rounds 4`.
4. Run `npm run ghosts` to rebuild the opponents. It takes about 9 minutes.

## Art

Battles are live 3D (see [3D battles](#3d-battles)). The items and status icons are smooth renders of Blender models in the same style. The 11 pilots on the title, bench and end screens are still pixel art, 288 pixels to a frame, rendered from Blender models with Cycles. Everything is lit separately for each rotation, so the light always comes from the top left. The backdrop of the battle without 3D is a painting from the old game, reduced to the pixel art's palette. The shop room is a Blender model.

The title screen and the end screen are a paper theatre: sheets of cut card, each a picture of its own in `assets/title/`, stacked by `theatre.css` and moved by `src/ui/theatre.js` in ten steps a second, like stop motion. `title.js` and `finale.js` are the two shows on that stage. The pilots there are their normal sprites, cut out with a cream margin by the page, so a new pilot needs no extra picture. The curtain opens once per page load on the title and at the end of every won run, and not at all with "Reduce motion" on. The words on the end screen are hung letter by letter: a new sign may need new letters in `LETTERS` of `paper_title.py`, and `tests/theatre.test.js` says which.

On the title the pilots dance. `src/ui/dance.js` gives each its own tempo and favourite moves (`STYLE`); nobody follows a common count, no two turn on the same step, and neighbours answer each other a moment late. What comes off a pilot (steam, fire, bubbles, snow, music) is in `CARRIES` in `src/ui/props.js`, as a kind and a spot in the pilot's idle picture; the spot is found again in the other poses, and turned round with the pilot. A new pilot dances without an entry in either.

Every screen has music, and so does the opening book. `src/ui/scores.js` has it written out: chords and notes, eight bars a part, for the title, the shop, the battle and its meltdown, the verdict on a battle (`passed` and `failed`, a few bars that end; then the tune of the shop comes in under the report), and the end of a run (`encore`, or `musicbox` if it was lost). `SCORES` has tempo, swing and loudness. `src/ui/band.js` is the small synthesizer that plays a score. `src/ui/music.js` lets each score record once in a worker, while the one before it plays, loops the recordings and changes from one to the next: the shop goes on from where it was left, a battle starts at the first bar, and the meltdown comes in on the beat. It starts with the first click, because browsers allow no sound before that. Its volume is a setting of its own.

The effects are made on the spot in `src/ui/sound.js`. Those of the battle (`ARMS`) have a louder channel of their own, because the music covers anything quiet: they should reach about twice its level. What is no weapon has a small sound for its kind (`deed` in `src/mech/voices.js`), about a third as loud as a shot, and `battle.js` lets only a few of them through. Yours come from the left and the opponent's from the right. `LEVEL` balances the others against the music of the shop: what you do yourself is above its loud moments, what only goes on in the room stays around or below them.

Every time the game loads, it starts on a pop-up book on the same stage ("Open the book" or "Skip the story") that tells how the food wars began: *The Loaf That Never Ran Out*, seven pages in about a minute and a half. "Watch the opening" in the settings plays it again. `src/ui/opening.js` fetches it only when it is shown. `src/ui/storybook.js` is the book and the show, and `src/ui/book/` has the rest: `kit.js` the timetable (`LONG` is how long each page stands, in tenths of a second; the music fits it only if page 6 starts a whole number of bars, 24 tenths each, after the last bulb of page 3) and the text, `pages.js` what happens on each page, `sound.js` the noises and the music box. Every step follows from its number alone, so `opening.html?beat=560` shows one picture and `opening.html?from=528` plays from there. With "Reduce motion" on it is seven still pages that you turn yourself. At the end the curtain falls slowly in the dark, the last picture melts into the title behind the same curtain, and light and music come up from there (`melt` in `title.js`, `.gently` in `theatre.css`, `playMusic(6)`). `?debug` skips the opening.

So that the story does not stop in the middle, `src/ui/storybook.js` prepares it in two steps. `rehearse()` draws all pages a few times behind the closed curtain, with one small picture in place of all others, before the book can be opened: that builds the lights, shades and folds. `read()` shows the pictures of the next page one by one, two dots of each behind the valance, while the page before is told. The browser forgets a picture that it has not shown for half a minute, so fetching them all at the start does not help.

The shop is paper too, but only what the shop shows you: signs, price tags, clipboard, notes, item cards, the goods on the shelves and the pilot. What goes on your mech is real, so racks, racked gear, hoses, storage and grinder stay metal and wood, and an offer loses its card edge once you pick it up. `shop.css` holds the look, `src/ui/standee.js` the pilot on its card foot, and `room.js` the confetti and the filters that cut an offer out of card: `#cut-card` for its own cream edge, and `#back-c` to `#back-u` for the wider card behind it, whose colour is the rarity and matches the pennants (`BACKING`). `merge.js` marks the offers that merge with your gear; `merges()` in `src/core/run.js` finds them. `src/ui/shop.js` has the flags for your wins, the stamp of the last battle and the butterfly. "Fight" tears the whole shop in two with the battle behind it, and afterwards the halves are taped together again: `src/ui/tear.js` moves two still copies of the screen, so that it runs smoothly while the mechs are set up.

After a battle a paper report lies over the arena: a photo of the two pilots, your ration card with the new medal or the burnt core, both loadouts side by side, and what every item did. `src/ui/report.js` fills it, `src/ui/loadouts.js` lays out the two packs, and `src/ui/soloist.js` draws a single pilot for it and for the end screen. The battle itself stays grim.

The stage is 1600 by 900 and as large as fits. What a wider or taller window sees beside it belongs to the same place: the theatre goes on with a curtain on each side, more valance and more of its box (`wings()` and `pelmet()` in `src/ui/theatre.js`), and the shop with its own walls (`sides()` in `tools/blender/mech/room.py`). `fit()` in `src/ui/dom.js` tells the style sheets how much of the window is left, as `--ox` and `--oy`; whatever has to cover everything, like the shade behind a window, reaches out to `--over`.

While something loads, a closed curtain hangs in front of it. Its lamps light up as the pictures arrive, and a pilot looks out from behind it. The first one is written out in `index.html`, so that it is there before any code; `src/ui/curtain.js` moves it and makes the later ones, and `curtain.css` holds the look. It hangs exactly where the curtain of the storybook hangs, so change both together. Its sign ("Setting the stage") comes down only after three seconds. When the book is ready the sign turns over, and its back says "Open the book"; on a quick load only that one comes down. The looks that only opponents have load after the title is up (`loadFoes` in `art.js`), and on the very first start the book loads before the title.

Paper screens change behind the same curtain: it falls in front of everything, the next screen is put up behind it, and it opens again (`behind()` in `src/main.js`; `late` gives a window time to swing away first). From the title into the shop the chosen pilot hops across in front of it to its card foot, and on the way back it hops home (`src/ui/walk.js`). It waits on the ground in the middle, because the browser can stand still for a moment while it paints the shop. Three things keep that moment short: `primer()` in `room.js` has the shop's filters drawn once behind the very first curtain, `dress()` in `main.js` draws the whole shop once while the title is on, too faint to see and one piece after the other, and the arena is prepared while the title is on (`rehearse()`), not while the shop is put up. `src/mech/gate.js` lets that work pause while a screen changes: call `hold()` before a change and the function it returns afterwards.

The end of a run has its own changes (`finale()` in `src/main.js`): after a lost run the lamps go out one by one before a single one comes on again over the pilot, after any other the curtain falls and the end screen opens it. The report after a battle is slapped onto the screen, and the other paper dialogs swing down from their top edge and up again. With "Reduce motion" none of this happens; the stage then has the class `calm`, for style sheets that cannot ask the settings.

The field manual has a search box (`src/core/search.js`) for names, kinds and effects. It opens with the first letter that is typed, and every tab shows how much it has.

The field manual, the settings and the choice of a starting pack are the same paper: a dialog whose content has the class `paper` gets it from `theatre.css`. Its headings use the Scissor font, which only has the letters in `tools/cutfont.py`.

`export_items.py` still writes pixel-art versions of the items to `assets/items/`. The newer weapons have no pixel-art version: `build_items.py` skips a weapon that only exists as a 3D model in `assets/mechs/gear/`.

| File in `tools/blender/` | Contents |
| --- | --- |
| `surfaces.py` | Materials: worn metal, paint, crust, meat, fur, glass and so on |
| `kit.py`, `parts.py` | Modelling helpers, from bolts and hoses to barrels, jars and lenses |
| `models_*.py` | The items, grouped by kind |
| `pilots.py` | The pilots, their six frames and their poses, for battle and for what they do while you pack |
| `paper_title.py` | The sheets of the title and end screens and of the shop: scenery, curtains, letters, tickets, cards, flowers, signs, notes and the food on the rail. Places are screen pixels, repeated in `theatre.css` and `shop.css` |
| `paper_book.py` | The sheets of the opening in `assets/book/`. Places are screen pixels, repeated in `src/ui/book/` |
| `pixel.py` | Lighting, palette, outlines and the reduction to pixels |

`blender` below means Blender 5.1.

| Task | Command |
| --- | --- |
| Export the pixel-art items after editing `art/items.blend` by hand | `blender -b art/items.blend -P tools/blender/export_items.py` |
| Preview a few items | add `-- --only fork,skillet` to the line above |
| Rebuild `items.blend` from the scripts | `blender -b --factory-startup -P tools/blender/build_items.py` |
| Rebuild and export the pilots | `blender -b --factory-startup -P tools/blender/pilots.py`, and again with `-- --bench` for the shop poses (looking, blinking, cheering, sleeping) |
| Rebuild one pilot and leave the others alone | add `-- --only hare` to the line above |
| Rebuild the title and end screens and the paper in the shop | `blender -b --factory-startup -P tools/blender/paper_title.py`, or only some sheets with `-- --only far,letter-*` |
| Rebuild the opening | `blender -b --factory-startup -P tools/blender/paper_book.py -- --samples 48`, or only some sheets with `--only dial,clerk*` |
| Rebuild the lettering of the title | `uv run --no-project --with fonttools --with brotli python tools/cutfont.py`, then the title screen |
| Check that every pilot pose fits its frame | add `-- --check` instead |
| Update shapes after changing an item's footprint | `npm run footprints`, then rebuild and export |

A full item export takes about 5 minutes and the pilots about 3 on an RTX 3090.

Rebuilding a `.blend` from the scripts discards changes made by hand in that file.

Fonts are Jersey 10 and Barlow Semi Condensed, both under the SIL Open Font License. The licences are in `assets/fonts/`. three.js (MIT) and the Draco decoder (Apache 2.0) are in `vendor/three/` with theirs.

## 3D battles

Every battle is fought by two of seven mechs: Toast, Berry, Sushi, Chili Gecko, Ration Hare, Truffle Boar and Citrus Eel. The next opponent's mech and weapons load while you pack. If the computer can't show 3D, or a model fails to load, that battle is played with the pixel-art pilots instead.

Two test pages show the mechs without playing a run. Run `npm start`, then open:

| Page | What it shows |
| --- | --- |
| http://localhost:8174/mech.html | The Toast mech up close; `mech.html?mech=` with `berry`, `sushi`, `gecko`, `hare`, `boar` or `eel` shows the others. Add `&light` for the lighter model that battles use |
| http://localhost:8174/mech-battle.html | A test battle: any of the seven mechs on each side, with at least four ready-made packs for each mech, in any of the places. Toast's *Cannon and three hounds*, Sushi's *three spirits* and Eel's *Wrench and three critters* show the drones. `?place=` with hangar, canteen, docks, carnival, nursery or scar starts there |

Each mech carries the weapons and shields that touch its starting rack: up to two guns on the shoulders and two weapons, or a weapon and a shield, in the hands. All 96 weapons have a model. Cans are thrown: the mech lifts one, lets go, and the hand stays empty. The Returning Rib and Returning Shiv are thrown too, and fly back to the hand. A worn shield always looks like the mech's own, whichever shield is packed. Sushi also has rocket pods on its shoulders. They fire when an item that isn't a weapon does damage, such as wasabi, and a shoulder gun takes a pod's place.

A shield's own block works against every weapon, guns included. In the picture, a worn shield is raised for every blow it helps to stop: damage taken off by its own block, and damage taken off by armor. Whatever gets past still hits the body. Toast holds its shield by a bar in the fist; Berry's shield grows out of its forearm; Sushi grips a slice of maki roll in a steel hoop. The other four mechs hold theirs by a bar in the fist, like Toast. The arm poses are in `frames.js`, under `guard`.

The three spirits and the 73 critters are drones that fight beside their mech, in the air or on the ground. A mech brings at most three: spirits first, then the rarest. They come along wherever they sit in the pack, and the weapon limit does not count them. Each acts when its item works: it bites, breathes fire, mends the hull, marks the opponent and so on. In between it plays its role: strikers strafe and charge, medics weld the hull, guards hold up shields, heralds circle their mech, hexers harass the opponent, and all of them duel with the other side's drones. The light fire in those moments is only for show: it never does damage, and the rules know nothing of it. They go down with their mech.

| File in `src/mech/` | Contents |
| --- | --- |
| `theater.js` | The arena as the game uses it: loading, showing it, and starting the battle |
| `packs.js` | The ready-made packs of the test battle, and which mech each one is for |
| `frames.js` | What differs between the mechs: where gear and thrusters sit, movement, and colours |
| `loadout.js` | Which weapon goes on which part of the mech, and which blows a shield is shown stopping |
| `weapons.js` | How each weapon is held, swung and aimed |
| `shots.js` | What each gun looks like when it fires, and what each weapon leaves where it hits |
| `mech.js` | One mech: walking, boosting, aiming, recoil, melee, shield, damage and status effects. `trail` moves what only some mechs have: tails, masts, tracks, a turning ring and sparks |
| `tracks.js`, `belt.js` | Tank tracks: one link and one road wheel from the model, repeated and moved along as the mech drives |
| `arena.js` | Two mechs facing each other: footwork, camera, shots, hits, blocks, meltdown, knockout |
| `framing.js` | How the battle fills the window: the zoom at which both mechs fit between the bars, the buttons and the racks (measured while they take their stance), and the part of the grid that the racks show |
| `voices.js` | Which sound a weapon makes. One that is not listed fires a shell or swings |
| `roster.js` | Every drone: how it moves, how it hits or helps, its weapon, its size and colour, and who comes along. A new critter needs a line here and a model |
| `drones.js` | How drones fly, run, dodge, crash and move their parts |
| `tactics.js` | What a drone does between the moments its item works: the plans, and how often each role picks them |
| `moves.js` | What drones' blows, help and light fire look like |
| `weld.js` | Joins the many parts of a drone into one mesh per material when it is loaded. The joints still move, and six drones cost almost nothing to draw |
| `standins.js` | Draws the pieces of a mech together: one call for each material, one for all its shadows. The pieces stay and are moved as before |
| `haze.js` | Draws the puffs of haze, smoke and dust in one call |
| `places.js` | The six places and the round each one is used in. A new place needs a name here, a file in `places/` and a line in `hangar.js` |
| `places/` | One file for each place: its layout, floor, sky and light. `kit.js` has the shared building blocks |
| `hangar.js` | The lights and one-shot effects around the mechs, and the change from one place to another |
| `battle3d.js` | The normal battle screen (`src/ui/battle.js`) with the arena in place of the pilots |

Rounds 1 to 9 go through the hangar, the Ash Canteen, the Flooded Protein Docks, the Blackout Carnival and the Cryo Nursery, and then start over. From round 10, when a run can be won, every second round is fought on the Lattice Scar. Places change how a battle looks, not its rules. They are built in code, without files to download, the first time a battle needs them.

The first visit after a shader changes is slower, because the computer has to build every shader once.

| File in `tools/blender/mech/` | Contents |
| --- | --- |
| `hs.py` | Modelling kit: plates, bolts, pistons, hoses, bread |
| `mats.py` | Paint, metal and food materials. Paint colours are sampled from the original mech art in `legacy/` |
| `toast.py` | The Toast mech: joints and every part |
| `berry.py` | The Berry mech, with its rifle, thorn blade and shield |
| `sushi.py` | The Sushi mech: four legs, rocket pods, cryo cannon, swordfish saber and shield |
| `gecko.py`, `hare.py`, `boar.py`, `eel.py` | The Chili Gecko, the Ration Hare, the Truffle Boar and the Citrus Eel, each with its shield. Camera views and stance are at the top of each file |
| `chassis.py` | Mechanical parts those four share: springs, louvres, weapon sockets, shield handles |
| `tissue.py` | Their food: chili, dried meat and pressed grain, truffle and gills, citrus |
| `organic.py` | Berries, brambles, leaves, wing skin, salmon, rice and roe |
| `curved.py` | Curved limbs, with armour plates and seaweed that follow the curve |
| `armoury.py` | The list of all weapons, and how to build one of them |
| `guns.py`, `melee.py`, `arsenal.py` | The weapons themselves. Those in the approved mech designs are in `toast.py`, `berry.py` and `sushi.py` |
| `fused.py` | Weapons that come from fusing others, each with a recognisable piece of its parts |
| `galley.py` | Mops, ladles, lashes, fangs and light cutters, and what they become |
| `banquet.py` | The grand weapons, the odd ones, and the cans |
| `ember.py` | What the Chili Gecko sets alight: blades, drills, a lash, a ladle and a mortar |
| `haul.py` | What the Ration Hare ties together: the long drill, shears, two that fly back, a ladle and a thorn cannon |
| `blight.py` | What the Truffle Boar grows and hexes: a sickle and its war version, a ladle and a knife |
| `livewire.py` | What the Citrus Eel puts under current: a wrench, a chainsaw, a ladle, and a launcher for leftovers |
| `drones.py` | Parts that all drones share: sensor heads, legs, blade feathers, thrusters, segmented tails. It also lists the family files |
| `outfit.py`, `loadouts.py` | The drones' weapons, boosters, fins and armour plates, and which drone carries what. A gun is a node named `gun…`, and shots leave it from `barrel1`, `barrel2` and so on |
| `spirits.py`, `dumplings.py`, `swarm.py`, `roost.py`, `hounds.py`, `flock.py`, `vermin.py`, `heavies.py`, `oddities.py`, `citrus.py` | The drones, one file for each family of the concept pictures. `roost.py` has the eggs and the cockatrices |
| `export.py` | Bakes the materials to textures and writes the model |
| `build.py` | Runs all of it |
| `pack_art.py` | Item pictures, icons and the shop room, in the same style as the mechs |
| `fitting.py` | Shapes every item picture to the slots the item takes: weapons are stretched and thickened slot by slot, small gear is scaled to the edges |
| `rat.py` | The mess rat of the shop and its drain pipe. Its sizes are repeated at the top of `src/ui/rat.js` |
| `room.py` | The shop room, without its paper (see `paper_title.py`). It is modelled by screen pixel, so if you move a shelf, also change the numbers at the top of `src/ui/bench.js`, and for the gauge or the grinder those in `src/ui/room.js`. The grinder's rollers and gears are rendered apart from the room, as a strip of eight pictures |

| To do this | Run this from the project folder |
| --- | --- |
| Rebuild a mech for the browser (`toast`, `berry`, `sushi`, `gecko`, `hare`, `boar` or `eel`) | `blender -b --factory-startup -P tools/blender/mech/build.py -- toast --export` |
| Do a quicker, blurrier bake | add `--texture 2048` |
| Rebuild the lighter mech for battles (for the others, change both names) | `blender -b --factory-startup -P tools/blender/mech/build.py -- toast --export --texture 2048 --lite --as toast-battle` |
| Rebuild a weapon (any weapon's id from `items.js`) | `blender -b --factory-startup -P tools/blender/mech/build.py -- armoury:saber --export --lite --texture 1024` |
| Rebuild a drone (the id of any spirit or critter) | `blender -b --factory-startup -P tools/blender/mech/build.py -- drones:koi --export --lite --texture 1024` |
| Save all weapons as one Blender file | `blender -b --factory-startup -P tools/blender/mech/build.py -- armoury` |
| Render a still in Blender | `blender -b --factory-startup -P tools/blender/mech/build.py -- toast --look output/toast --views hero,back` (add `--hide cryo` to leave a part out) |

To redo the item pictures, run these three in order. The first two can run at the same time. To redo only some of them, add `--only` and the item names, separated by commas, to the first two, and start with an empty `output/pack`:

```
blender -b art/items.blend -P tools/blender/mech/pack_art.py -- items --out output/pack
blender -b --factory-startup -P tools/blender/mech/pack_art.py -- weapons --out output/pack
blender -b --factory-startup -P tools/blender/mech/pack_art.py -- finish --out output/pack
```

An item picture has to reach the edges of its slots and stay inside them. The last step lists the ones that do not as `LOOSE`. To correct one, change its entry in `fitting.py`: `BANDS` says how wide a weapon is along its length, `SIZES` and `TILT` do the same for small gear.

To redo the shop room (about a minute; add `--scale 1 --samples 24` for a quick look):

```
blender -b --factory-startup -P tools/blender/mech/pack_art.py -- room
blender -b --factory-startup -P tools/blender/mech/pack_art.py -- room --only walls
blender -b --factory-startup -P tools/blender/mech/pack_art.py -- rat
```

The builds write to `assets/mechs/` and, except for the lighter mech, `art/mechs/`. The browser side uses three.js, kept in `vendor/three/` so nothing needs installing.
