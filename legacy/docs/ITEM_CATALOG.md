# Backpack item catalog

The prototype has **31 items**: 8 shared core modules, 14 salvage modules, and 9 frame signature modules. Every one has a generated transparent pixel-art icon. [Browse the art catalog](item-catalog.html) or [see the frame starting builds](FRAME_VARIANTS_GAMEPLAY.md).

Items occupy the listed width × height in a 6 × 4 backpack whose bottom row begins sealed. Opening it costs 4 Scrap. Effects count only while installed. Active modules take their own actions from top-left to bottom-right; passive modules react to adjacent actions or enemy hits. Orthogonal contact creates links; corner contact does nothing. Each Battery routes to one adjacent eligible receiver at full power or two at reduced power in SPLIT mode; AUTO chooses in top-left order, while an aimed outlet restricts the route to one side. Matching items on the frame's gold sockets gain the marked bonus. In preparation, hover or select an item to read its effect and footprint. After each victory, salvage presents one offensive, one defensive, and one utility item. One offer can be held for the next sector at a cost of 1 Scrap.

Only three unequipped modules fit in storage. An overflowed hangar cannot deploy until modules are installed or dismantled; a selected stored module yields 1 Scrap when dismantled. Sectors 2–7 offer two routes with different opponents, sector rules, and focused salvage. The advertised focus biases one normal reward slot after victory. One item or extraction is free after each victory; a different standard offer may then be purchased for 3 Scrap without another hull patch.

**Weapon grafts:** Select an unfused weapon in preparation with a Spore Canister or Coolant in the inventory. Spend 3 Scrap and consume the donor to make a Septic or Cryo version. Septic adds a separate 2-damage armor-bypassing corrosion hit and 1 heat after each shot. Cryo vents 3 heat before firing but loses 1 base damage. These grafts keep the weapon's footprint and icon, with a BIO or ICE mark. They trade the donor's independent action for a compact hybrid.

**Duplicate evolution:** The salvage screen can replace its offense offer with a copy of the first installed weapon. Claiming the copy uses that reward pick. Select a weapon with another ordinary copy in the inventory. Spend 2 Scrap and consume that copy to choose Overclock or Borehead. Overclock retains the original shape and adds 2 damage and 2 heat per shot. Borehead grows one cell across, adds 3 damage and 1 armor pierce, and fires only on odd cycles. An evolved weapon cannot also receive a Septic or Cryo graft. The original icon gains an OC or BR badge.

**Harvest Protocol:** Breaching a rival module makes that specific part an extraction option after victory. Extracting replaces the ordinary salvage pick. The scarred item keeps the base module's art, shape, timing, and effect, and adds a generated living graft mark. Scarred attack parts deal +3 damage and generate +1 heat per attack; plating blocks +2 and gains +1 heat when it blocks; Barrier Coil generates +2 shield but consumes 1 hull; Coral Graft repairs +3 more but adds 2 heat. See [combat timing and targeting](COMBAT_SYSTEM.md#harvest-protocol).

## High-impact salvage modules

| Item | Shape | Effect | Build decision |
| --- | --- | --- | --- |
| **Echo Spindle** | 1 × 2 | Every third cycle from cycle 2, repeats the first adjacent weapon at half its base damage. The copied shot triggers weapon links and reactions. Repeating Carrion Engine costs 2 hull. | Choose its neighbor deliberately. A repeated hit can trigger Battery, Targeting, and Leech Pod, while a large weapon adds heat and may draw on hull. |
| **Scrambler Parasite** | 1 × 1 | Every third cycle from cycle 1, cancels the enemy module action announced for that cycle. Guard or evasion already used before Scrambler acts still applies to earlier hits. | A small control piece whose backpack position matters. Set up damage after its action to exploit a canceled defensive move. |
| **Carrion Engine** | 2 × 2 | Every third cycle from cycle 1, spends 4 hull to fire for 16 with 2 armor pierce and +4 heat. Cannot fire at 4 hull or less. | Take a huge burst and weapon synergies at the cost of four cells, heat, and survival. Healing and cooling make repeated firing viable. |
| **Mirror Carapace** | 2 × 1 | Blocks up to 4 from the first enemy hit each cycle, then counters for the amount blocked +2, ignoring armor. | Turns defense into offense, especially against frequent attacks. It cannot counter if the frame is destroyed by the hit. |

## Other salvage modules

| Item | Shape | Effect | Build decision |
| --- | --- | --- | --- |
| **Bone Mortar** | 2 × 2 | Fires for 6 every other cycle, +4 heat; its third shell adds 5. Counts as a weapon. | Huge footprint and high heat for heavy bursts. Battery and Targeting can power its shot. |
| **Shock Rail** | 2 × 1 | Fires for 4 each cycle, +2 heat. A Battery route adds 3 and another 3 on even cycles. | Aim a Battery at a compact repeating weapon. |
| **Spore Canister** | 1 × 2 | Corrodes for 3 on its own action each cycle, bypassing armor, guard, and evasion. | Reliable damage against armored enemies. Multiple canisters act separately. |
| **Adrenal Gland** | 1 × 1 | Deals 5 on its own opening action, +1 heat. | A tiny opening burst before the frame strikes. |
| **Ossuary Plate** | 2 × 1 | Blocks 3 from each enemy hit; adds 1 heat when it blocks. | Stronger armor than basic Hull Plating, with thermal cost. Also braces a Field Stitcher. |
| **Cryo Nozzle** | 1 × 1 | Vents 2 heat each cycle. Beside Coolant, reduces each enemy hit by 1 (up to 3 total across Nozzles). | Cold gear can become damage prevention. |
| **Phase Capacitor** | 1 × 1 | Starts a battle with 1 shield; 4 when powered by a Battery. | Gives fragile frames early protection and competes for Battery output. |
| **Field Stitcher** | 1 × 2 | On its action, grants 1 shield before the enemy, or 2 beside plating; repairs 1 after the enemy. | Sustained survival rewards packing armor beside biological repair hardware. |
| **Leech Pod** | 1 × 1 | Reacts to each adjacent weapon hit, healing 2 hull (maximum 4 per cycle). | Converts a weapon's exposed edge into recovery. |
| **Blood Pump** | 1 × 1 | Stores up to 6 actual healing from adjacent modules. Next pulse deals 1 + stored healing and consumes the store. Drains 1 hull after enemy attacks. | Build a healing loop; overhealing provides no fuel. |

## Core equipment

| Item | Shape | Effect |
| --- | --- | --- |
| Pulse Cannon | 2 × 1 | Fires for 5 each cycle, +2 heat; gains +3 from a Battery route and +2 beside Targeting Chip. |
| Arc Saw | 1 × 2 | Cuts for 4 each cycle, +1 heat; receives the same weapon links. |
| Battery | 1 × 1 | Routes to one adjacent eligible module: weapon shots gain +3 damage, powered Hull Plating blocks +2 more, or Phase Capacitor starts with 4 shield. AUTO chooses the first receiver in grid order; the outlet can instead face up, right, down, or left. SPLIT feeds two adjacent receivers at reduced output: +1 weapon damage, +1 plating block, or 2 opening shield. |
| Targeting Chip | 1 × 1 | Local feed adds 2 damage to adjacent weapons. Row or Column feed adds 1 to aligned weapons; a targeting socket adds 1 more. Each weapon uses the first matching Chip in grid order. |
| Hull Plating | 2 × 1 | Blocks 2 per enemy hit; another 2 when powered by Battery. |
| Coolant | 1 × 1 | Local feed vents 3 heat on its action. Row or Column vents 1 on its action and 1 after each of the first two aligned weapon shots each cycle. Also activates an adjacent Cryo Nozzle. |
| Repair Kit | 1 × 1 | Repairs 2 hull after the enemy acts each cycle. |
| Capacitor | 1 × 2 | Arcs for 3 every other cycle, +1 heat. |

## Combat timing

Each active installed item acts independently on its own cadence in backpack grid order. Its links and current heat affect that action. A heat-sensitive item firing at 7+ heat has its damage halved. The frame makes a separate strike after active modules; the enemy acts if it survives. Repair items then heal, the radiator vents 2 heat, and pilot or frame end-cycle healing resolves. A killing item or frame action ends the fight before enemy retaliation. See the [combat system](COMBAT_SYSTEM.md) for full order and enemy patterns.

The fourteen salvage items and their numbers are prototype balance values. The art and mechanics are implemented; visible equipment attachments on the external frame remain later production work.
