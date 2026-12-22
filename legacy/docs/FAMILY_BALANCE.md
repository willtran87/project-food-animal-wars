# Full-run family balance — November 5, 2026

Nightwings now generate defensive movement through their inventory. Each distinct weapon that successfully pays its activation cost earns **2 evasion**, capped at **4 per cycle**. Evasion absorbs actual incoming damage after armor and mirrors, before shield. A multi-hit attack consumes one shared budget. Unused evasion expires at cycle end; it cannot accumulate through an enemy's guard turns.

At **9 or more heat when the enemy acts**, half the available evasion is lost, rounded up. A repeated activation of the same weapon does not earn more, including Echo and Surge. Disrupted or power-starved weapons earn none. Damage-over-time and self-inflicted hull costs bypass evasion. A fired shot still earns movement if the enemy guards or evades it. This is deterministic damage absorption, not a random dodge roll.

The combat feed shows **EVA**. The item that earned each point receives credit for actual blocked damage in its battle report and causal evidence. Workshop → Build explains the rule. Existing saves initialize missing evasion fields safely; saved partial cycles preserve their earned budget and contributing items.

Signal starts with Relay and Targeting before its Cannon, with the Battery adjacent to the Cannon and a clear firing lane. Its weapon and targeting hardpoints match this arrangement. Condenser starts with Cryo Tank before Coolant, so weapon heat becomes shield before ordinary cooling removes it. Existing inventory arrangements are preserved; only new runs receive the revised starter placements. Signal's new hardpoint locations apply to existing runs as well.

No hull, armor, enemy stats, loot odds, repair prices, or reward grants were changed. Bulwark and Tidewalker variants were already completing full campaigns with suitable acquisition and arrangement choices, so they did not receive blanket stat increases.

## Paired campaign measurements

The test uses actual eight-encounter campaigns: normal starter gear, carried hull, seeded offers, earned Scrap, paid extra salvage and bay expansions, and full repairs that forfeit item picks. No free items, hull resets, seed retries, or fight-result lookahead. All three pilots are tested with every frame.

Two deterministic policies favor assault or sustain. Both acquire some defense, use visible item relationships to rearrange gear, and alternate routes on opposite schedules, covering both branches at each branching sector. They use the Stable genome, Standard directive, automatic module targeting, and no Surge, fusion, or upgrades. These probes demonstrate viable progression paths; they are **not human win-rate estimates** and do not exhaust every route sequence or build archetype.

Four tuning seeds produced 216 campaigns per version. A separate set of 16 seeds produced the 864 paired campaigns below and was not used to adjust the changes afterward.

| Variant | Before / 96 | After / 96 | After, assault / 48 | After, sustain / 48 |
| --- | ---: | ---: | ---: | ---: |
| Bastion | 96 | 96 | 48 | 48 |
| Furnace | 96 | 96 | 48 | 48 |
| Breacher | 96 | 96 | 48 | 48 |
| Razor | 43 | 88 | 43 | 45 |
| Signal | 76 | 96 | 48 | 48 |
| Shade | 65 | 95 | 48 | 47 |
| Mender | 96 | 96 | 48 | 48 |
| Condenser | 96 | 96 | 48 | 48 |
| Splicer | 96 | 96 | 48 | 48 |

Nightwing completion rose from **184/288 (63.9%)** to **279/288 (96.9%)** on the same held-out cases. All families have successful complete runs with all three pilots. The weakest frame/pilot pairing remains Razor/Berry at **25/32**, versus **5/32** before. Razor's losses are retained rather than tuning away every failure. Strong acquisition policies also make the other families highly reliable; these results do not establish an ideal overall difficulty.

## Reproduction and regression checks

- `node tests/frame-campaigns.mjs`: 216 campaigns using seeds 1, 2, 123, 713; fails below 85% completion per frame or 70% per frame/pilot pairing. `BALANCE_REQUIRE=0` disables those thresholds for baseline measurement.
- Set `BALANCE_SEEDS=11,29,47,83,157,251,419,631,997,2027,4093,8191,15551,32749,65521,99991` and `BALANCE_LABEL=held-out` for the 864-campaign set.
- `BALANCE_SOURCE` can select a source snapshot for paired comparison. Raw baseline and final artifacts for this pass are in `output/family-balance/`; the local pre-change source is `output/pre-family-balance.js`.
- `node tests/nightwing-balance.mjs`: 20 targeted checks cover earning, duplicate/cap limits, multi-hit consumption, item attribution, expiry, heat penalty, starvation, disruption, other families, old combat state, save/resume, and starter order.
- Inventory-depth, combat-feedback, and run-usability regression suites passed. The shared web-game browser client also exercises Nightwing selection and actual combat.
- Combat and Workshop were inspected at 2560×1600; combat also checked at 1280×800 and 700×900. The existing narrow-screen scaled text remains small.

Next human playtests should compare one large weapon against two smaller weapons, assess whether evasion is understandable without opening Workshop, and examine Razor/Berry's late-run losses. More mutations and upgrade strategies need separate acquisition-cost comparisons.
