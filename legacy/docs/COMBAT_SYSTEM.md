# Combat system — playable prototype

Combat is an auto battle between two piloted war frames. The **installed backpack modules perform the combat actions**. Every active item has its own timing and damage, cooling, shield, or repair effect. The chosen frame makes a separate strike each cycle and applies its signature ability. Passive items react to specific weapon hits or enemy attacks. An item in storage has no combat effect.

The [Inventory Depth Guide](INVENTORY_DEPTH.md) specifies the current shared-power costs, firing lanes and shaped links, Targeting → Drill → Siphon sequence, frame bay masks, support and Siege upgrades, run mutations, and campaign pressure traits. Weapons now consume a shared supply that refills each cycle; a resource-starved shot skips its action without paying heat or Carrion hull costs. Targeting Chips actively place marks in grid order in addition to their existing passive guidance. Enemy-derived offense/defense salvage and the route cache replace the earlier three independent generic pools. The Workshop provides an isolated test range and clickable causal reports.

Mechanical presentation follows these resolved actions without changing combat rules. Player and rival attacks trigger weapon recoil or a servo strike; incoming hits compress the chassis; armor braces, cooling vents, and repairs cycle the suspension. The frame's own strike has a separate movement. Family-specific idle poses, segmented art, and telescoping rods give the shell weight while the pilot remains attached to its cockpit. Animation uses the battle clock, freezes on pause, and follows the speed control. Reduced Motion disables displacement, articulation, and steam. Older saved fights initialize missing animation fields safely.

The player's backpack is read by its top-left cell, from top row to bottom row. Rotating or moving an item can change both its links and when it acts. **Both 6 × 4 backpacks stay visible during battle.** The acting item brightens and sends an animated trail through its frame toward the target; support and block effects travel back to their own frame. The center panel names the current actor and records each hit or block. Pause and 1×/2× speed controls allow inspection.

Presentation separates item activation, weapon release, impact, and recovery. The item-to-mount pulse occupies the first 30% of a 360 ms action effect; projectile arrival remains at 55% (~200 ms). Actual shield absorption, armor/guard absorption, and hull loss create separate delayed impact channels. Their labels and overkill popups use hull actually removed. Effects finish inside the 560 ms combat beat; text panels mask crossing trails, and minor support effects dim while attacks play. Reduced Motion retains static source/mount cues and impact labels without moving particles or chassis.

Power, targeting, reactive cooling, and protective cover emit links only when those modules contribute. Module damage shows cracks and pressure bars, pending disruption shows DISRUPT, missed-cycle gear shows OFFLINE, and reconnection shows an ONLINE scan. Enemy recovery bars are clamped to their three-cycle maximum. These visuals never change item order or eligibility.

Frame strikes use nine distinct presentations: Bastion locks its stance, Furnace vents reactor exhaust, Breacher drives a twisting drill, Razor sweeps paired arcs, Signal stabilizes a reticle, Shade lunges through fading trails, Mender cycles its pumps, Condenser braces among frost marks, and Splicer retracts a siphon filament. Weapon items retain separate cannon, drill, saw, and biological motion. Upper hits twist; lower hits compress suspension. Ground dust, heat glow/tremor, cooling exhaust, cockpit-confined pilot inertia, and pilot ability rim lights follow the same pause/speed clock. These are procedural presentations of existing artwork, not equipment-specific replacement sprites.

Final results resolve once immediately, but the renderer holds the last combat action for 1.05 seconds (525 ms at 2×) before showing result controls. The hit lands before the defeated chassis settles and its pressure lights extinguish. No further combat beats execute. Pause freezes the sequence; Next Action is disabled after the outcome. A saved victory can resume this presentation paused without rerolling or duplicating its reward. The text hook reports `finishing` while this presentation is visible, then the resolved `reward` or `end` mode.

After a nonfinal victory, the player gains **2 Scrap**. Refresh Salvage costs 1 Scrap and can be used twice per run; each refresh replaces ordinary item offers. Opening the sealed fourth backpack row costs 4 Scrap. Stripping the reward instead of taking an item grants 3 more Scrap and a routine hull patch. Holding one offer costs 1 Scrap, requires taking a different reward, and replaces that role's offer after the next fight. A refresh preserves the held offer. Field Service and breached-part extractions remain separate first choices. After taking an item or extracted part, the player may continue or buy one different standard offer for 3 Scrap. The extra item does not add another hull patch.

The hangar stores at most **three** unequipped modules. Rewards can temporarily exceed that limit, but deployment is locked until the player installs or dismantles the excess. Dismantling a selected stored module yields 1 Scrap. From sectors 2 through 7, preparation offers two previewed routes. Each route shows its rival, attack pattern, sector condition, and favored salvage role; the chosen route determines the encounter and biases one reward slot after victory. The eighth encounter is the fixed command boss.

## Power routing, sockets, and grafts

The backpack starts with three active rows. Each Battery normally commits its output to **one** adjacent weapon, Hull Plating, or Phase Capacitor. Its outlet starts on AUTO, which picks an eligible receiver in top-left item order; it can be aimed up, right, down, or left to restrict the route to that side. **SPLIT** feeds the first two adjacent eligible receivers in that order. When two are connected, each weapon gains +1 shot damage instead of +3, powered Hull Plating gains +1 block instead of +2, and Phase Capacitor starts with 2 shield instead of 4. If only one receiver qualifies, it gets full output. An item receives at most one Battery route. Dashed gold lines and an outlet badge show the choice.

Every frame has two gold sockets with role labels. Matching gear covering a socket gains +1 weapon damage, +1 armor block, +1 vent, +1 repair, or +1 Targeting Chip guidance, as marked. The chosen frame determines socket positions. These bonuses apply to individual item actions; they do not add a combined frame attack.

Targeting Chip and Coolant can use **Local**, **Row**, or **Column** feed. Local Targeting adds 2 to adjacent weapon shots; Row and Column add 1 to aligned weapons. A targeting socket adds another 1. A weapon uses the first matching Targeting Chip in grid order. Local Coolant vents 3 on its own action. Row and Column vent 1 on their own action, then reactively vent 1 after each of the first two aligned weapon shots per cycle. A cooling socket adds 1 to Coolant's own vent. Feed mode can be changed in preparation with R or the inspector button; the blue link and L/R/C badge show its coverage.

An unfused weapon in preparation can consume a Spore Canister or Coolant and 3 Scrap. A **Septic** graft adds a separate 2-damage armor-bypassing corrosion hit and 1 heat after the weapon fires. A **Cryo** graft vents 3 heat before firing and reduces base shot damage by 1. The donor's independent action disappears, and the fused weapon keeps its footprint.

The salvage screen can replace its rolled offense offer with a copy of the first installed weapon. Claiming that copy uses the normal reward pick. A weapon with a duplicate can then consume the copy and 2 Scrap to take one **evolution**. **Overclock** keeps the footprint and adds 2 damage and 2 heat to each shot. **Borehead** adds 3 damage and 1 armor pierce, grows one cell across before rotation, and fires only on odd cycles. If the wider form no longer fits, it returns to storage for rearrangement. A weapon can have a graft or an evolution.

## Pilot circuits and sector rules

Pilot circuits activate through installed orthogonal neighbors. **Toast Tortoise:** plating beside Barrier Coil stores +2 damage for the next frame strike after the first plating block each cycle. **Berry Bat:** a weapon beside Targeting Chip pierces 1 armor on its first linked shot each cycle. **Sushi Seal:** repair beside cooling grants 2 shield when that repair module acts. The backpack marks the active circuit.

A third piece advances each circuit along one of two paths. **Toast:** Coolant beside either circuit piece vents 2 heat on the first plating block; Mirror Carapace instead raises the stored frame counter from +2 to +4 and adds 1 heat. **Berry:** a Battery feeding the linked weapon burns up to 2 guard on its first linked shot; an Echo Spindle beside that weapon instead gives the shot +3 damage and +2 heat. **Sushi:** Phase Capacitor beside either circuit piece turns up to 3 unused healing into shield; Blood Pump instead adds a 3-damage corrosion pulse and 1 heat when linked repair acts. If both third pieces qualify, the earlier item in backpack order selects the path. The footer names the active rank and path.

Every sector announces its rule in preparation. The **Flooded Protein Docks** add 1 heat to shots from weapons powered through AUTO Battery outlets; aimed outlets avoid the leak. The **Blackout Carnival** reduces unpowered weapon shots by 1 damage. The **Cryo Nursery** reduces each cooling module's venting by 1. The **Lattice Scar** adds 1 heat when a scarred or grafted weapon fires. Ash Canteen has stable circuits. These rules apply automatically during combat and create reasons to rearrange the same inventory between encounters.

The route choices reuse these conditions in new settings: Ash Foundry and Brine Spillway stress AUTO power, Signal Drain and Signal Kennel stress unpowered shots, Cryo Silo and Cryo-Dairy Vault reduce cooling, and Butterback Barracks heats grafts. Route reward focus favors the advertised category inside one normal offense, defense, or utility offer; held offers and copied weapons still override that offer as usual.

## One combat cycle

1. The next enemy intent is visible. Bleed, if active, hurts the player at the cycle's start.
2. Active installed items act independently in backpack order when due. A cannon fires every cycle; a capacitor fires every other cycle; a barrier coil grants shield every third cycle. Opening items act only in the first cycle. Their own heat, armor, links, and effects resolve immediately.
3. The frame takes its **own strike**. Its base damage is `5 + pilot power + frame power`. Frame signature and pilot bonuses can modify that strike. The frame does not bundle item damage into it.
4. If the enemy survives, its announced move resolves. Base frame armor applies first; each installed plating module then blocks separately. Shield absorbs what remains. A Cryo Nozzle linked to Coolant weakens incoming hits.
5. Repair Kit, Coral Graft, and Field Stitcher act after the enemy. The frame radiator vents 2 heat. Frame and pilot end-cycle healing resolves. The next cycle begins.

A killing module or frame hit ends combat before enemy retaliation. A frame at zero hull is disabled before later repair can save it. All installed items of the same type act independently. Multiple links can trigger on distinct weapon hits; Leech Pod healing is capped at 4 per cycle.

## Pilot Directives

Choose a directive on the preparation screen. It persists after salvage until changed at another preparation screen. The selected directive is shown during combat and applies to the entire build, so it changes the value of item placement and target focus without replacing individual item actions.

| Directive | Benefit | Cost or limit |
| --- | --- | --- |
| **Standard** | Baseline rules | None |
| **Redline** | Each offensive item attack gains 2 raw damage, including repeat attacks | Each such attack adds 1 heat; heat is added before overheat is checked |
| **Fortify** | Absorbs up to 3 damage from the first enemy hit each cycle, after armor and plating and before shield | Frame strike loses 2 raw damage; later hits that cycle get no Fortify block |
| **Hunter** | Each connected player attack adds 1 extra strain to its targeted rival module | Every player attack loses 1 raw damage, including frame strikes and armor-bypassing attacks |

Redline stacks with the extra damage and heat from a scarred attack module. Hunter helps reach the 5-strain breach threshold sooner, which can also add more choices to Harvest Protocol. Fortify resolves before Mirror Carapace, so damage it absorbs is unavailable to the counterattack.

## Automatic Surge

Choose Off, Opening, or Emergency during preparation. **Opening** repeats the first eligible installed weapon before the first normal action. **Emergency** repeats the first eligible installed repair, shield, or cooling module after hull falls to half or less; it falls back to a weapon if no support module is eligible. The pilot spends **3 hull** and gains **2 heat** once per fight. The item's regular scheduled action remains in the queue. Passive items cannot be surged.

The extra action follows normal links, heat, scars, and directive rules. Surge does not spend its charge if no eligible module can act; disrupted modules are ineligible. Emergency Surge triggers before the next item action when hull reaches half or less. If that happens during end-cycle effects, it waits until the next cycle begins. It is unavailable at 3 hull or less, and a Carrion Engine requires enough hull to cover both Surge and its own fuel cost.

## Heat and defensive timing

Heat is a running value rather than one aggregate build stat. Weapons and powered modules add it when they act. Coolant, Cryo Tank, and Cryo Nozzle vent it at their own position in the backpack sequence; the frame radiator vents 2 at cycle end. A heat-sensitive item firing at 7 or more heat has its damage halved. At 9 or more heat at cycle end, emergency venting burns 2 hull. This makes the placement of cooling before or after weapons consequential.

The enemy's guard is a finite pool shared across separate module and frame hits. Evasion weakens the first eligible hit only. Armor piercing applies to that one attack. Corrosion bypasses armor, guard, and evasion. Signal jam weakens the next eligible attack. These interactions make the action order visible and meaningful.

## Subsystem Breach

The rival backpack is a targetable part of combat. During preparation, cycle **Target** through the next rival's visible modules or choose **Follow Intent**. The pilot locks that focus automatically on deployment. While a chosen part is offline or recovering, hits fall back to the module behind the announced move.

Each damaging player item or frame hit adds **1 strain** to the focused module. Hits with at least 2 armor pierce or armor-bypassing damage add **2 strain**. Hits fully stopped by guard or evasion add none. The gold strip along a rival item shows its progress toward the **5-strain breach**. A breach is shown as a red crossed-out module and a targeted effect trail.

An active module that breaches misses its next scheduled action. If it is the announced action, any unused guard or evasion ends immediately. Breaching rival plating instead removes that frame's module armor for the current and next cycles. After a canceled action or repaired armor, the module resists strain for two cycles. This creates a choice between automatically pressuring the immediate threat and focusing a later, more dangerous module. Damage still reduces enemy hull while it strains the target.

## Rival module pressure and cover

Each damaging rival move pressures one installed player module according to that pilot's approach. The attack still follows its normal hull damage and shield rules. A normal move adds **1 pressure**; a rending, piercing, or overload move adds **2**. At **2 pressure**, the module is disrupted and misses the next cycle, then reconnects. The red strip shows buildup and the crossed-out item shows a missed cycle. The effect trail runs from the acting rival module to the pressured player item. Disruption also pauses a module's passive block, support, power, and pilot circuit contribution while it is offline.

Orthogonally adjacent Hull Plating or Ossuary Plate absorbs **1 pressure per rival move** for the targeted module. A disrupted plate cannot provide cover. This makes the same armor item valuable for both its usual hit blocking and its position in the backpack. Covering a weapon can surrender a frame hardpoint or Battery adjacency, so protection competes with damage and routing.

| Rival pilot | Module it pressures first |
| --- | --- |
| Cinder Rat | Edge weapon, then Battery or other exposed edge gear |
| Maki Pup | Powered receiver, then Battery |
| Butterback | Plating or Mirror Carapace |
| Bramble Bat | Rear-row or far-side module |
| Ration Hare | Strongest installed weapon |

The encounter panel names the rival's pressure style before deployment. The battle report records disruptions and pressure absorbed by cover.

## Harvest Protocol

Every distinct rival part breached in a winning fight appears below the three standard salvage choices. The player takes **one** standard item or **one** breached part, never both. An extracted part enters storage as a scarred item with its original footprint, base effect, and a visible living graft mark. Its source pilot is recorded in the loadout inspection panel. Breaching the same part twice does not create duplicate rewards. The final boss ends the run, so its parts have no subsequent sector in which to be equipped.

The source pilot also gives the extracted item a **first activation each cycle** effect. Cinder Rat adds 1 to the next frame strike; Maki Pup marks the next item strike for 1 damage and 1 strain; Butterback grants 2 shield; Bramble Bat seeds 2 armor-bypassing corrosion at cycle end. This source effect triggers once per item per cycle, including reactive items when they first act, and stacks with that item's scar effect below.

## Field Service and persistent hull

Surviving hull carries into the next sector. A first standard or scarred item choice includes a routine patch that restores **up to 6 hull** before the next deployment. **Field Service** restores the frame to full hull but gives no item; it is unavailable at full hull. **Strip Parts** gives no item, restores up to 6 hull, and grants 3 Scrap. The salvage screen previews repair amounts, and preparation telemetry shows deploy hull. The paged **Battle Report** shows actual per-module damage, repair, block, shield, and connections, plus unpowered shots, unused cooling, and support triggers.

| Scarred part | Added power | Cost |
| --- | --- | --- |
| Attack module | +3 damage to each attack, including repeated shots | +1 heat per attack |
| Hull or Ossuary plating | +2 block against each enemy hit | +1 heat each time it blocks, in addition to any base heat cost |
| Barrier Coil | +2 shield per activation | Consumes 1 hull; cannot activate at 1 hull |
| Coral Graft | +3 repair after the enemy acts | +2 heat when it repairs |

The base item art was generated with imagegen. A generated transparent scar graft is overlaid on extracted items in the reward screen, storage, backpack, and combat inventory.

## High-impact item interactions

- **Blood Pump** stores up to 6 actual hull restored by adjacent healing modules. Its next pulse consumes that store to deal `1 + stored healing`, then begins filling again. Overhealing supplies no fuel, and a disrupted pump neither receives fuel nor drains hull. This rewards arranging healing around the pump and accepting some damage to sustain its offense.
- **Cryo Tank** grants shield equal to heat actually removed on its action, capped at 3. It still receives its Condenser bonus. Placing it after a hot weapon enables the conversion; firing it into an empty heat pool yields no conversion shield.
- **Relay Optic** keeps its guided burst and, when beside Targeting Chip, primes the next weapon shot for 2 additional armor piercing. The mark lasts until a weapon consumes it and does not stack. Place the optic before the weapon intended to receive the mark.

- **Echo Spindle** acts on cycles 2, 5, 8, and so on. It repeats the first orthogonally adjacent weapon at half base power. The repeat is a separate hit, so Battery, Targeting Chip, Leech Pod, guard, evasion, and heat apply again. Repeating Carrion Engine consumes 2 hull.
- **Scrambler Parasite** acts on cycles 1, 4, 7, and so on. It cancels the announced enemy module action and any unused guard or evasion once it activates. Damage dealt before Scrambler acts can still meet that guard or evasion. The rival backpack highlights the module it disabled.
- **Carrion Engine** acts on cycles 1, 4, 7, and so on. It consumes 4 hull, fires for 16 with 2 armor pierce, and generates 4 heat. It cannot fire at 4 hull or less. Its 2 × 2 footprint and health cost make adjacent links and sustain meaningful choices.
- **Mirror Carapace** reacts to the first enemy hit it can block each cycle, after frame armor and plating and before shield. It blocks up to 4, then counters for the amount blocked plus 2 through armor. The counter resolves after the enemy's hits if the player survives; a killing counter stops subsequent enemy recovery or status effects.

## Enemy patterns

Each enemy frame visibly contains its own food-animal pilot and an installed loadout. Each move is sourced from a module shown in the rival backpack. A rival armor module flashes when it blocks damage. The table gives base patterns; intermediate encounters apply the seeded formations below. The opening encounter and final boss retain their authored layouts and patterns.

### Seeded formations

Sectors 2–7 select a formation per route from the run seed and repack its modules into a valid 6 × 4 grid. The preparation screen shows the actual backpack, formation, and pressure style. Hover modules to inspect them or click to set prebattle focus.

| Formation | Capabilities and tradeoff | Preparation choice |
| --- | --- | --- |
| Screened | Adjacent online plating reduces strain on another module by 1 per hit, without reducing hull damage. Adds plating if needed, loses 4 hull, and opens with guard when available. | Breach the plate first, use stronger strain, or race hull damage. |
| Raiders | Gains 1 attack and loses 6 hull. Opens with a heavy attack when available and hunts rear gear. | Cover vulnerable rear modules or exploit the reduced hull with early damage. |
| Repair Wing | Gains 4 hull, loses 1 attack (minimum 1), and repairs 7 hull instead of 5. Receives a repair module if needed. | Disrupt the graft or arrange enough damage to overcome recovery. |

Screened cover ends while its armor source is offline. Formation layouts and patterns repeat for the same run seed and route; the player can inspect the threat before committing.

| Encounter and pilot | Pattern and visible modules | Main preparation question |
| --- | --- | --- |
| Stray Collector — **Cinder Rat** | Arc Saw hook → Barrier Coil brace → Drill Lance slam | Can armor and shield cover the piercing drill? |
| Maki Pup Corsair — **Maki Pup** | Pulse Cannon hook → Arc Saw twin strike → Relay Optic jam; Hull Plating blocks | Can the build cover two hits and a weakened next attack? |
| Butterback Warden — **Butterback** | Barrier Coil brace → Drill Lance slam → Coral Graft repair; Hull Plating blocks | Can separate module hits exhaust guard and outrun 5 hull of repair? |
| Bramble Bat Ace — **Bramble Bat** | Veil Drive evade → Razor Talons slash → Spore Canister rake; Hull Plating blocks | Which module should spend the one-use evasion, and can the build cover bleed? |
| Signal Warden — **Ration Hare** | Shock Rail pulse → Barrier Coil brace → Siphon Probe; below half hull: Kiln Core overload replaces brace; Ossuary Plate blocks | Can the loadout survive shield breaking and finish the core before repeated siphons undo progress? |

After a victory the player chooses one offensive, defensive, or utility salvage item; extracts a breached part; takes Field Service; or strips parts for Scrap. The result screen reports cycles, hull, and item impact.

## Prototype balance check

Salvage order is seeded per run, sector, route, frame, and reward role. Refresh advances through the shuffled pool without immediately repeating an offer. Copy Current Weapon and held offers still override their respective slots. The eight-character run code can be supplied as a `seed` URL parameter to reproduce offers with the same choices.

Placement inspection compares actual connections before pickup with the candidate arrangement without mutating the backpack. The combat report records per-item missed cycles, unpowered shots, overheating, and wasted cooling, and turns those observations into up to three Workshop Notes. These are explanations of recorded events and current placement, not predicted combat outcomes.

Browser checks cleared the first encounter with all nine starting frame variants. A Bastion run cleared all eight encounters, including two alternate routes and the final boss, by choosing salvage when healthy and Field Service when badly damaged. Taking offense at every stop failed in the sixth fight, so repair has a meaningful cost and benefit in this slice. The new circuit paths and split routes need broader player balance testing.
