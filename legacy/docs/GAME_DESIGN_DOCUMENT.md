# Ark Pilots: Backpack Wars — Game Design Document

**Status:** Direction draft, 30 September 2026  
**Relationship to build:** The browser prototype proves selection, a 6 × 3 backpack that expands to 6 × 4, adjacency, patterned auto combat, salvage, and an eight-encounter run. Sections marked **Target** describe the game to build; they are design decisions for discussion, not features already implemented.  
**Companion:** [Art Bible](ART_BIBLE.md)

## One-sentence pitch

A food animal whose body has been grafted to war machinery pilots a scavenged frame through the poisoned remains of the Ark, arranging weapons, organs, batteries, armor, and coolant in a backpack that determines how the fused machine fights on its own.

## The promise

The player should feel protective of one small, visibly altered living pilot and proud of the dangerous machine assembled around their body. A good run tells a story through the backpack: a battered cannon kept alive by a stolen battery, an improvised cooling loop, and a graft that saved the pilot while permanently changing them.

**Genre:** Single-pilot backpack battler with short roguelite runs and automated, legible combat.  
**Primary platform:** Desktop browser first; other platforms after the interaction model is proven.  
**Target run:** 25–40 minutes with several opportunities to rebuild. The current prototype is a shorter eight-fight slice.  
**Tone:** Gritty war survival, industrial technology, unsettling biology, and post-apocalyptic fallout, with rare moments of shelter and tenderness.

### Design pillars

1. **One pilot matters.** Pilot identity changes the value of gear and the meaning of a loss. Their original food-animal form and grotesque mechanical fusion remain visibly present in the frame.
2. **The backpack is the machine.** Size, rotation, adjacency, heat, and equipment timing create builds. The player can understand why a rearrangement changed a fight.
3. **Every fight has a human-scale stake.** Many opposing pilots are trapped in old commands or fighting for scarce resources. Breaking a frame can free its occupant.
4. **Horror has a function.** Mechanical grafts run through the animals' bodies, offering real power and real strain. The environment shows what the war did to bodies, infrastructure, and memory.
5. **Combat teaches.** A short replay or readable event feed connects each attack, block, malfunction, and repair to the item that caused it.

## Setting and story frame

This spinoff is proposed to take place after the original game's command lattice is severed. The Ark's doors have opened, but the war did not end everywhere at once. Autonomous orders remain in disconnected frames, contaminated sectors are collapsing, and survivor groups disagree about who controls the stores of food, medicine, and machinery. Ash and chemical fallout from decades of automated fighting cover the old market districts.

The playable character is a food animal survivor whose body still bears the Ark's war interfaces: scarred neural ports, prosthetic limbs, embedded optics, and living tissue fused to machinery. A recovered frame docks to those interfaces. The immediate mission is to reach isolated nurseries and disable local command nodes. Rival food animals appear as signal-bound pilots, desperate scavengers, and faction champions. A battle outcome can end with an emergency core release, a difficult rescue, a retreat, or destruction of an empty machine. The story should make those distinctions visible.

Frame selection remains possible because the core harness has standardized, detachable couplers. Detachment is a medical procedure, not an effortless costume change. Some enemy grafts have grown beyond those couplers and require rescue work after combat. These facts justify visible body horror while preserving the pilot/frame selection and survival loop.

The campaign's central question is **what a living pilot is willing to integrate into their body to protect other survivors**. The answer emerges from equipment choices and encounters rather than a single morality meter.

### Factions

| Faction | Motive | Combat identity | Story use |
|---|---|---|---|
| **Free Pilots** | Protect evacuees and reclaim supplies | Improvised mixed gear | Player allies, rivals, and rescue targets |
| **Command Remnants** | Complete obsolete orders | Precise, synchronized frames | Main hostile machine force |
| **The Grafted** | Survive contamination through living hardware | Regeneration, adaptation, strain | Uneasy traders and dangerous opponents |
| **Ash Collectors** | Control salvage routes | Traps, scrap armor, stolen modules | Resource pressure and morally mixed encounters |

## Player journey

```mermaid
flowchart LR
  A[Choose pilot and frame] --> B[Enter sector]
  B --> C[Inspect threat and salvage]
  C --> D[Arrange backpack]
  D --> E[Watch auto battle]
  E --> F{Outcome}
  F -->|Win| G[Rescue or salvage choice]
  G --> B
  F -->|Frame disabled| H[Pilot escapes; run ends]
```

### Decisions in each cycle

- **Before combat:** Inspect the next rival and sector rule, set a Pilot Directive, choose a specific module to focus, and set an automatic Surge policy. Place and rotate gear, aim Battery outlets, and activate frame sockets or the pilot's circuit. Spend saved Scrap on a weapon graft or duplicate evolution when a donor is available.
- **During combat:** Watch the frame execute its build. The selected focus and Surge policies run automatically. Pause or speed up the display when desired.
- **After combat:** Inspect the item impact report, then take an item or breached part, repair fully, or strip parts for Scrap. Hold one offer for the next sector if it completes a future build. Spend Scrap on a refresh or backpack expansion. Rebuild before deploying again; surviving hull carries forward.

## Build anatomy

### Pilots

The pilot supplies one signature passive, one emergency response, and a biological tolerance shaped by their existing grafts. This is the emotional center of the build. The current prototype has signature passives and now displays concept-level fused portraits; final animated gameplay sprites remain a production milestone.

| Pilot | Current prototype identity | Target expansion |
|---|---|---|
| **Toast Tortoise** | Armor and a shield every third turn | Converts blocks into stored countercharge; tolerates heavy recoil |
| **Berry Bat** | Stronger frame strike, doubled every third cycle | Rewards fast offense and evasive frames; vulnerable to sustained strain |
| **Sushi Seal** | Periodic healing | Stabilizes biological modules and can redirect repair to a damaged subsystem |

Each pilot must make at least two frames feel different. No pilot should be a mandatory match for one frame.

### Frames

A frame supplies hull, armor, strike rhythm, and two distinctive backpack sockets. Each variant has its own socket positions and role combination. A matching weapon, armor, cooling, repair, or targeting item receives the socket's visible bonus. The bottom row of the 6 × 4 grid begins sealed and can be opened with Scrap.

| Frame | Role | Proposed socket behavior | Main weakness |
|---|---|---|---|
| **Bulwark** | Heavy siege shell | Reinforced cells improve armor or recoil control | Heat accumulates around large weapons |
| **Nightwing** | Fast reconnaissance shell | Signal cells accelerate light equipment | Limited hull and little inherent armor |
| **Tidewalker** | Support and recovery shell | Fluid cells improve cooling and repair | Lower burst damage |

Pilot and frame are selected at the start of a run. Equipment can be changed between encounters. This keeps the run's identity clear while allowing the backpack to evolve.

The current prototype makes three variants of each family playable. Every variant starts with a distinct signature module and loadout; placing that module enables its combat ability, and specific adjacency can strengthen it. The exact stats, starting coordinates, and nine abilities are in the [Frame Gameplay Guide](FRAME_VARIANTS_GAMEPLAY.md).

### Backpack grammar

- Base grid: **6 columns × 3 active rows**, expandable to 6 × 4. Items occupy one or more cells and rotate in 90-degree steps.
- Orthogonal contact activates adjacency. Diagonal contact does not.
- Hovering or selecting an item shows its effect and footprint; placement previews its occupied cells.
- Items retain value through layout. A common battery in the right place can outperform a rare module in the wrong place.

**Current prototype rules:** Each installed active module takes an independent action in backpack grid order; passive modules react to weapon hits or enemy attacks. Each Battery powers one adjacent receiver at full strength or splits weaker output between two, with visible gold routes. A matching frame socket increases that item's damage, block, venting, healing, or targeting bonus. Each pilot has a two-item spatial circuit with two exclusive third-piece endings. Targeting Chip and Coolant can support nearby gear or weaker row/column feeds, making reach and action order compete with strong local links. Fourteen salvage modules add timed blasts, corrosion, opening damage, shield generation, enemy suppression, life steal, repair-driven offense, copied attacks, hull-fueled burst damage, and counters. The frame makes a separate strike after its modules. Prebattle focus selects a rival part to strain and breach; following the current enemy intent is the default. Rival pilots pressure particular positions or modules in the player backpack, while adjacent plating covers gear from disruption. A breached part can replace one standard salvage choice and carries an effect from its source pilot. [The item catalog](ITEM_CATALOG.md) gives exact shapes and values, and the [combat system](COMBAT_SYSTEM.md) explains timing.

The prototype also lets the player set one of four **Pilot Directives** at every preparation screen. Standard keeps the normal rules. Redline makes offensive item attacks stronger but hotter. Fortify weakens the frame strike in exchange for protection against the first enemy hit each cycle. Hunter weakens every player attack but strains rival modules faster, accelerating breaches and scarred salvage opportunities. The choice persists across sectors until changed. It creates a strategic layer above the spatial backpack: the same inventory can be tuned for racing, survival, or targeted dismantling.

**Auto Surge** is configured before deployment. Opening spends 3 hull and adds 2 heat to repeat the first eligible weapon immediately. Emergency waits until hull falls below half, then repeats an eligible support module or falls back to a weapon. Off preserves hull and heat. The extra action does not replace that item's normal action.

**Scrap and salvage:** Each nonfinal victory grants 2 Scrap. Stripping the reward grants 3 more Scrap and a 6-hull routine patch while passing on an item. Each of the two Refresh Salvage uses costs 1 Scrap and replaces the three standard offers. Opening the sealed backpack row costs 4 Scrap. Breached-part extraction and Field Service remain separate reward choices. Unspent Scrap carries through the run.

**Storage pressure and routes:** Three unequipped modules fit in the hangar. Overflow prevents deployment until the player installs gear or dismantles a stored module for 1 Scrap. Before sectors 2 through 7, the player chooses between two previewed opponents and sector conditions. Each route also biases one salvage role toward a clearly named gear family. This commits the build to an upcoming matchup while preserving a way to pursue a needed module. After taking one item or extraction, the player can pay 3 Scrap for a different standard offer or continue; Field Service and Strip Parts remain alternatives to the first item.

**Weapon grafts:** In preparation, an unfused weapon can consume a Spore Canister or Coolant plus 3 Scrap. Septic adds a separate 2-damage corrosion hit and 1 heat after each shot. Cryo vents 3 heat before firing while losing 1 base damage. Both preserve the weapon's footprint, trading an independently acting donor for a compact hybrid.

**Weapon evolution:** The offense salvage offer can be swapped for a copy of the first installed weapon, using that reward choice to pursue an upgrade. Two copies of the same weapon and 2 Scrap can become Overclock or Borehead. Overclock strengthens every shot but builds heat. Borehead grows wider, pierces armor, and fires every other cycle. It may force a backpack rebuild when its new footprint no longer fits. A weapon chooses one transformation path.

**Pilot circuits and sector pressure:** The original game's paired food traits and favorite equipment inform three pilot-specific adjacency recipes. Toast Tortoise stores a countercharge through plating and Barrier Coil; Berry Bat gains a piercing first shot through a weapon and Targeting Chip; Sushi Seal converts a repair-and-cooling link into shield. A third component chooses one of two endings for each pilot: heat control or a hotter counter for Toast, guard burn or a hotter first shot for Berry, and overheal shield or corrosion for Sushi. Earlier backpack order wins if both endings qualify. The eight-encounter run announces a power, cooling, or graft condition before deployment, and sectors 2 through 7 offer two route variants. A held salvage offer can replace its role's next-sector offer, preserving a planned build through one refresh.

**Field Service** gives combat damage a run-level cost. After each nonfinal victory, the player can take salvage with up to 6 hull of routine repair, strip parts for Scrap and the same patch, or repair fully without an item. The next preparation screen shows deploy hull. This makes healing, defense, and Auto Surge costs matter beyond a single battle.

**Target rules:** The current build highlights power routes and sockets. A later interface should add before-and-after stat previews when moving an item. Connections carry one of three clear functions:

| Function | Examples | Player-facing consequence |
|---|---|---|
| **Power** | Battery → cannon; capacitor → shield | Stronger or earlier activation, with added heat |
| **Thermal** | Coolant → weapon; vent → heat sink | Prevents throttling and damage |
| **Biological** | Nutrient pack → repair organ; graft → pilot socket | Healing or adaptation, with biological strain |

Use a small set of explicit connection icons. Item tags and a connection highlight must communicate a valid link without relying on color alone.

### Pressure systems

**Heat** is the mechanical limit. Firing and power modules create it; cooling removes it. High heat delays attacks, damages hull, or forces a vent cycle. The prototype already models a simplified heat threshold.

**Strain** is the biological limit, proposed for a later milestone. The pilot starts with a visible permanent interface; extra grafts and emergency healing build strain through it. Crossing a threshold changes how the pilot and frame behave for that fight: tremor, unstable targeting, or a forced recovery cycle. Strain should create an understandable tradeoff, with visible warning and viable ways to relieve it. A graft's visual transformation should correspond to its gameplay effect.

## Auto combat

### Target encounter sequence

1. Show enemy frame, pilot status, armor, likely attack pattern, and environmental hazard before deployment.
2. At each combat beat, the next installed item acts in backpack order, then the frame strikes, the enemy acts, and post-attack repair resolves.
3. Hits, blocks, heat, biological strain, repairs, and status changes appear beside the responsible item and in a compact event feed.
4. Enemies execute telegraphed responses. Bosses alter their pattern at visible hull thresholds.
5. The result screen explains the decisive interactions and offers salvage or rescue outcomes.

The player's reward for preparation is watching a plan work. Combat should be brisk and readable; a normal fight should expose the key interactions in roughly 20–40 seconds, with speed controls for repeat encounters.

### Enemy roles

| Role | Teaches the player to answer | Example |
|---|---|---|
| **Ash scavenger** | Basic damage, guarding, and a charged armor-piercing hit | Cinder Rat in the Stray Collector |
| **Signal-bound pilot** | Timed burst and rescue consequence | Maki Pup Corsair |
| **Heavy frame** | Armor penetration and heat management | Butterback Warden |
| **Interceptor** | Fast attacks and defensive timing | Bramble Bat Ace |
| **Command-bound pilot** | Multiple phases, shield breaking, and disruption | Ration Hare in the Signal Warden |

The current prototype runs eight encounters. Ash Canteen and the final Lattice Scar are fixed; sectors 2 through 7 each offer two previewed routes with different opponents, rules, and salvage focus. Intermediate encounters reuse established rival pilots with new frames, combat orders, and stronger stats. Every opposing frame visibly carries a food-animal pilot and a combat backpack. Sectors 2–7 apply seeded Screened, Raiders, or Repair Wing formations, changing module placement, opening moves, stats, and preparation priorities. Screened plating protects adjacent modules from strain; Raiders trade hull for attack and hunt rear gear; Repair Wing trades attack for stronger recovery. The preparation scout shows the actual layout and supports module inspection and prebattle targeting. Its likely attack pattern appears in preparation, the next action is telegraphed during combat, and the matching rival module lights up when it acts. Both inventories stay visible, with trails connecting an active module to its frame and target. The player chooses a rival part to focus before battle; the item itself shows strain and its offline state. The Signal Warden switches to an overload pattern below half hull. Combat uses 560 ms action beats with an actor card, actual resource changes, contributing modules, and an upcoming-action queue. Fights can be paused, advanced one action at a time while paused, or run at double speed. An optional opening guide teaches placement, power, deployment, and interpreting the battle report; players can skip it or reopen it from the header.

## Regions and escalation

| Region | Physical story | Fight pressure | Potential reward |
|---|---|---|---|
| **Ash Canteen** | Ration hall under fallout dust and emergency lights | Simple drones and unstable power | Starter batteries and armor |
| **Flooded Protein Docks** | Brackish water around automated processing rigs | Short circuits, corrosion | Cooling and repair parts |
| **Blackout Carnival** | Festival grounds repurposed as a checkpoint | Ambush and rapid strikes | Sensors and signal gear |
| **Cryo Nursery** | Seed banks and life-support chambers | Preservation versus contamination | Biological modules and rescue choices |
| **Lattice Scar** | Collapsed command tower fused with living material | Heat, strain, and phased commands | Final decision and run resolution |

The route revisits imagery from the original game's food infrastructure while showing the consequences after the illusion fell. Each region needs a distinct mechanical reason to change the backpack.

## Progression and rewards

- **Within a run:** Salvage new items, repair the frame, replace a module, or take a biological graft. The player must occasionally choose between immediate power and space for future synergies.
- **Between runs:** Rescued pilots, recovered frame plans, and cataloged gear broaden future options. Unlocks primarily add choices and story, preserving the value of learning the systems.
- **Failure:** An emergency coupler release can pull the fused pilot core from a destroyed frame. The debrief records the sector reached, damage to the pilot, and the cause of failure, then returns to selection.
- **Success:** Disabling the local command network opens a survivor route. A completed run should leave an observable change in the Ark's map or refuge.

## Readability and accessibility requirements

- All core information appears in text as well as icons: item footprint, links, activation, damage, heat, strain, and enemy intent.
- Support click-to-place alongside dragging. Rotation has a visible button as well as a keyboard shortcut in the target interface.
- Provide pause, combat speed, reduced motion, reduced flash, and adjustable horror intensity. Combat outcome and build information remain the same across these presentation settings.
- Maintain readable text at the intended desktop size and avoid encoding item categories by color alone.
- A combat replay or step-through log should let players answer: **What fired? What blocked it? Why did I lose?**

## Production path

| Milestone | Proof required |
|---|---|
| **Prototype — present** | Pilot/frame choice, spatial backpack, auto fight, salvage loop, win and loss |
| **System vertical slice** | Clear before-and-after link previews, more rival patterns, graft strain and counterplay, balance across frame sockets and protocols |
| **Art vertical slice** | One unmistakably grotesque fused pilot, one frame, one signal-bound rival, one region, coherent UI and effects using the Art Bible |
| **Run slice** | Branching route, 8–12 encounters, rescue outcome, boss, debrief and replay |

### Design questions to answer through playtests

1. Does moving one item create a visible, worthwhile combat change?
2. Can a player predict an enemy threat and adapt the backpack within a minute?
3. Do pilot and frame combinations lead to distinct builds without hard pairings?
4. Is biological strain compelling enough to justify a second pressure system beyond heat?
5. Does the rescue context make fights with other food animals feel consequential?

**Scope rule:** Add content only after a small set of items creates interesting spatial decisions and the combat feed explains them reliably.
