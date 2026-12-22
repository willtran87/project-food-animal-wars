# Inventory choices and campaign progression

Open **Workshop** beneath Deploy. Its five tabs cover build rules, upgrades, a test range, mutations, and the next encounter. Hovering a Cannon, Mortar, Kiln, or Coral Graft outlines its influence cells. Placement comparisons include firing clearance, reactor links, and diagonal tissue links. Numbered modules show grid order, including passive modules; active modules resolve in that order on their eligible cycles.

## Space, order, and power

| Decision | Benefit | Cost or constraint |
| --- | --- | --- |
| Clear Cannon lane | +2 shot damage | All cells immediately ahead must be usable and empty. Rotation points the lane down instead of right. |
| Clear Mortar lane | Preserves its full shot | Obstruction removes 4 damage and adds 2 heat. |
| Kiln cross-link | Adjacent weapons gain +2 damage | Each linked shot gains 1 heat. Rotating the Kiln changes its cross-shaped footprint. |
| Coral diagonal link | A diagonal biological neighbor enables +2 repair | Consumes 2 shield, only when hull is missing and shield is available. |
| Targeting before a weapon | Marks the next shot that cycle for +2 damage and +1 pierce | A mark after the last weapon expires unused. Passive directional guidance remains separate. |
| Mark → Drill → Siphon | A marked Drill opens a wound; a subsequent Siphon heals 3 extra hull | Requires all three actions in that order, sufficient power, and actual damage. Wounds expire at cycle end. |

Power refills each cycle: **4 base +2 per online Battery**. Batteries add shared supply even without an outlet connection; their routed damage bonus still requires a receiver. Offline Batteries do not contribute to the next refill. Already charged power is not retroactively removed when a Battery is disrupted.

| Weapon | Power per shot |
| --- | --- |
| Arc Saw, Siphon Probe | 1 |
| Pulse Cannon, Razor Talons | 2 |
| Drill Lance, Shock Rail, Bone Mortar | 3 |
| Carrion Engine | 4 |

A weapon without enough power skips its shot. Moving it earlier changes which weapon receives the remaining supply. Echo shots and Surge repeats pay their weapon costs too. Carrion does not consume hull if it cannot fire. Nonweapon attacks such as spores and capacitor discharges retain their own existing costs and rhythms.

Family bays differ within the six-column grid. Bulwark seals column 6 in the lower two rows; Nightwing seals columns 1 and 6 there; Tidewalker seals columns 1 and 2 there. The fourth row still requires the bay expansion, and frame-sealed cells remain unavailable after expansion. Each variant keeps its distinct hardpoints. Older preparation saves move any gear overlapping new frame cells into storage, preserving the items; older saved fights finish before migration at the next loadout.

## Specialization

Weapon evolution still consumes a duplicate unmodified weapon and 2 Scrap. Overclock adds 2 damage and 2 heat. Borehead adds 3 damage and 1 pierce, widens the footprint, and fires on odd cycles. **Siege chamber** adds damage equal to current heat divided by three, rounded down and capped at 4; it ignores heat throttling but adds 2 heat and costs 1 more power. A weapon takes one evolution or biological graft.

Support specialization costs **3 Scrap**, consumes no donor, and is permanent:

| Module | Branch A | Branch B |
| --- | --- | --- |
| Battery | Reservoir: supplies 3 power; routed bonus loses 1, minimum 1 | Amplifier: supplies only 1 power; routed bonus gains 2 |
| Coolant | Deep sink: own vent gains 2 but needs 1 power | Recycler: own vent loses 1; removing at least 2 heat restores 1 power, up to capacity |
| Targeting | Focus lens: +4 mark damage, activates on odd cycles | Broadcast: marks the next two shots for +1 damage and +1 pierce each |

## Mutation and enemy progression

Before sector 3, the Workshop offers one permanent run mutation. It remains available if deferred. Stable genome explicitly keeps the standard rules. Conductive tissue adds one power per biological module, capped at three, but loses one frame armor. Capacitive blood adds four opening shield and converts two shield per missing weapon power, but reduces base supply to three. Open circulation adds one radiator vent per four empty usable cells, capped at three, but removes one base weapon damage.

The opening fight teaches the basic loop. Subsequent sectors introduce edge exposure, crowding, slow openings, and high heat in stages, alongside existing formations and route rules. Edge raiders add 2 attack against uncovered edge weapons. Cluster breakers add 2 when a weapon touches at least two other modules. Opening rush adds 3 on cycle 1 unless two weapons have already fired. Heat hunters add 3 at seven or more heat. The command boss alternates cluster and heat checks; its second phase also adds 2 attack when fewer than two weapons have fired that cycle. These bonuses modify actual incoming hits; guard-only actions do not deal damage.

Workshop → Encounter reveals the pressure trait, formation, counterplay, fitted enemy gear, and route cache. Offense and defense salvage pools use that enemy's matching installed modules when available. The third offer uses the route's advertised supply pool. Copy Current Weapon and held rewards retain their explicit overrides. Breaching a chosen module still unlocks its scarred extraction, trading the ordinary pick for a targeted reward.

## Learning from actual combat

The **Test Range** runs three real combat cycles against a stationary armored or guarded rig. It does not deal incoming damage, so it demonstrates sequencing and offense rather than defensive survival. Exit at any time or review the resulting report. The campaign's hull, items, Scrap, mutation, route, guide, undo state, and local save are preserved. Reloading during a test returns to the existing saved campaign.

Report rows and Workshop Notes are clickable. The evidence view highlights the selected module in gold and related modules in mint, and shows recorded power failures, support sources, blocked lanes, expired marks, and disruption cycles. No projected battle result is calculated.

## Validation and limits

`tests/inventory-depth.mjs` checks legal starting layouts and opening wins for all nine variants; rotation and clearance; sequence-dependent healing; shared power; reactor, mortar, and tissue tradeoffs; support upgrades; permanent mutations; rival salvage; enemy pressure thresholds; isolated test-range saves; clickable reports; Workshop input isolation; and Siege evolution costs.

The original 27-run repair-policy probe exposed a Nightwing progression problem. The subsequent [family balance pass](FAMILY_BALANCE.md) tests actual acquisition and carried damage with all nine variants, all three pilots, and assault/sustain policies. Nightwings now earn up to 4 evasion per cycle from distinct weapon activations, halved at 9+ heat. Signal and Condenser starters demonstrate the correct support order. On 864 held-out campaigns, every variant completed at least 91% of probes; these are scripted viability checks, not human win rates. The older [controlled audit](BALANCE_AUDIT.md) covers isolated full-hull encounters and predates the evasion pass.

Next: measure how often players understand mark timing, evasion, and shared power; investigate Razor/Berry's remaining campaign losses; and test equal-cost upgrade alternatives. The added choices are implemented; their relative strength still needs human playtesting.
