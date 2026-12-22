# Frame variants: starting builds and combat identity

Every run pairs any of the three food-animal pilots with one of nine frames. Each frame begins with a signature module and ordinary gear in a 6 × 4 backpack; its bottom row begins sealed. The frame supplies hull, base armor, two role sockets, and its own strike; installed items act or react independently. Players can move or remove any starting item. A signature frame ability requires its module to remain installed. A listed adjacency strengthens the effect, so the default layout demonstrates the intended circuit without locking it in.

Coordinates below are zero-based backpack cells, from the upper left. A module's shape is listed width × height before rotation. The table shows frame stats before adding a pilot or items. The frame strike is `5 + frame power + pilot power`. All figures are prototype balance values.

All Nightwings earn **2 evasion per distinct weapon activated**, up to 4 each cycle. This absorbs incoming damage; unused points expire. At 9+ heat when the enemy acts, half is lost. Repeated, disrupted, or power-starved activations cannot add more. See the [family balance report](FAMILY_BALANCE.md) for full rules and campaign checks. Signal's hardpoints are weapon (1,1) and targeting (1,0).

| Family / variant | Hull / armor / power | Starting gear (cell) | Signature ability and build direction |
| --- | --- | --- | --- |
| **Bulwark Bastion** | 57 / 3 / 1 | Hull Plating (0,0), Battery (2,0), **Barrier Coil** (0,1), Pulse Cannon (0,2) | **Fortress Circuit:** 3 opening shield and 2 shield after the frame strike every third cycle. The Coil separately grants 4 shield every third cycle, or 6 beside Plating. |
| **Bulwark Furnace** | 52 / 2 / 2 | Pulse Cannon (0,0), Battery (2,0), **Kiln Core** (3,0), Coolant (4,0) | **Redline Reactor:** its frame strike adds current heat, capped at 6. The Kiln separately burns for 3 every other cycle and adds 4 heat. Heat-sensitive item shots throttle at 7 heat; 9 heat at cycle end burns hull. |
| **Bulwark Breacher** | 50 / 2 / 3 | **Drill Lance** (0,0), Battery (2,0), Pulse Cannon (3,0), Hull Plating (0,2) | **Armor Bore:** the frame strike pierces 2 enemy armor while the Drill is installed. The Drill itself fires for 5 each cycle and pierces 2 armor. |
| **Nightwing Razor** | 38 / 0 / 3 | **Razor Talons** (0,0), Arc Saw (1,0), Battery (2,0), Coolant (3,0) | **Twin Slash:** the frame strike gains 2 damage on even cycles, or 4 when Talons touch Arc Saw. Talons and Saw make their own cuts. |
| **Nightwing Signal** | 40 / 0 / 2 | **Relay Optic** (0,0), Targeting Chip (1,0), Battery (2,0), Pulse Cannon (1,1), Coolant (4,1) | **Signal Lock:** frame strike gains 3 every third cycle, or 5 with the linked Optic. The Optic separately bursts for 3 every third cycle, or 8 beside Targeting Chip, then primes the next weapon for 2 extra pierce. |
| **Nightwing Shade** | 36 / 0 / 3 | Arc Saw (0,0), Battery (1,0), **Veil Drive** (2,0), Coolant (3,0), Capacitor (4,0) | **Veil Ambush:** Veil Drive deals 9 on its own first-cycle action; the frame's opening strike gains 4. Trades durability for a decisive opening. |
| **Tidewalker Mender** | 45 / 1 / 1 | Pulse Cannon (0,0), Battery (2,0), Repair Kit (3,0), **Coral Graft** (4,0) | **Reconstruction:** Graft separately repairs 2 after each enemy action. Every third cycle the frame heals 2 more, or 5 when Graft touches Repair Kit. |
| **Tidewalker Condenser** | 46 / 1 / 2 | Pulse Cannon (0,0), Battery (2,0), **Cryo Tank** (3,0), Coolant (4,0) | **Cold Shield:** 3 opening shield, plus 2 shield after the frame strike every third cycle. Cryo Tank vents 3 heat and converts heat actually removed into up to 3 shield, with 3 additional shield every third cycle. |
| **Tidewalker Splicer** | 43 / 1 / 2 | Arc Saw (0,0), Battery (1,0), Repair Kit (2,0), **Siphon Probe** (3,0) | **Siphon Strike:** Probe fires for 3 and heals 2 on a hit, or 3 when touching Repair Kit. The frame strike separately heals 1 on a hit while Probe is installed. |

## Frame sockets

Gold cells mark sockets. An item must cover the socket cell and match its role. WPN adds 1 damage to each weapon shot; ARM adds 1 block per enemy hit; VENT adds 1 heat vented per action; MED adds 1 hull restored per repair; AIM adds 1 damage to shots guided by a socketed Targeting Chip. Socket positions are zero-based.

| Frame | First socket | Second socket |
| --- | --- | --- |
| Bastion | ARM (0,0) | WPN (0,2) |
| Furnace | WPN (0,0) | VENT (4,0) |
| Breacher | WPN (0,0) | ARM (0,2) |
| Razor | WPN (0,0) | VENT (3,0) |
| Signal | WPN (0,0) | AIM (4,0) |
| Shade | WPN (0,0) | VENT (3,0) |
| Mender | WPN (0,0) | MED (4,0) |
| Condenser | WPN (0,0) | VENT (4,0) |
| Splicer | WPN (0,0) | MED (2,0) |

## Item silhouettes and backpack shapes

Each signature item has a transparent pixel-art icon that echoes its frame's dominant feature. Barrier Coil, Relay Optic, and Veil Drive are 1 × 1. Kiln Core, Razor Talons, Coral Graft, Cryo Tank, and Siphon Probe are 1 × 2. Drill Lance is 2 × 1. The art is in [`assets/items`](../assets/items/README.md); the frame art is in [`assets/frames/variants`](../assets/frames/variants/README.md).

## Combat order

Installed active modules act in backpack grid order on their own cadence. The frame then makes a separate strike, followed by the announced enemy move and post-attack repair modules. Passive modules react to adjacent attacks or enemy hits. The battle panel highlights acting and reacting items, while the combat feed names each action. See the [combat system](COMBAT_SYSTEM.md) for timing, heat, guard, evasion, and defense rules.
