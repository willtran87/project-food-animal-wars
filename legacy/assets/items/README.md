# Inventory item art

All 31 inventory items have transparent PNG icons generated with the built-in image generation tool. The nine frame signature icons used matching variant frame art as style references. The 22 shared items include eight core modules and fourteen salvage modules. Every icon is a newly generated isolated item, drawn in the backpack and salvage cards by `src/game.js`. [Browse all art](../../docs/item-catalog.html) and [read item rules](../../docs/ITEM_CATALOG.md).

Harvested scarred variants reuse the generated art of their base item and overlay `harvest-scar-v1.png`, a separate generated transparent biomechanical graft emblem. The game composes these two imagegen assets in salvage, storage, the backpack, and combat. The base catalog remains 31 item types; scarred variants are run-specific modifications of those types.

| Variant | Icon | Source image generated under Codex home |
| --- | --- | --- |
| Bulwark Bastion | `barrier-coil-v1.png` | `exec-6e8aadd1-c337-4801-a855-0ac29304c07f.png` |
| Bulwark Furnace | `kiln-core-v1.png` | `exec-9198ba6a-412b-4ffd-a156-93c6b597dd2b.png` |
| Bulwark Breacher | `drill-lance-v1.png` | `exec-dba9f815-f3aa-4c60-b3cf-6e13dfae8633.png` |
| Nightwing Razor | `razor-talons-v1.png` | `exec-7d144ee0-1889-483a-a8a3-3e95d784f0bd.png` |
| Nightwing Signal | `relay-optic-v1.png` | `exec-7f0d4b1b-d6be-48d4-9097-dbc952ed6dac.png` |
| Nightwing Shade | `veil-drive-v1.png` | `exec-c0f0741f-7f5c-4f84-9e6c-b9e39e55f84d.png` |
| Tidewalker Mender | `coral-graft-v1.png` | `exec-3bcb8cd5-681f-4b9a-9c91-c9a05e76fd76.png` |
| Tidewalker Condenser | `cryo-tank-v1.png` | `exec-350afc93-8f75-4f61-9962-9de961bb3d83.png` |
| Tidewalker Splicer | `siphon-probe-v1.png` | `exec-6a141f4d-614e-4d46-8397-9244a6988a12.png` |

All source images were saved under `C:\Users\Will\.codex\generated_images\01a0f127-bee1-7c31-b948-28d0d4439616\` before being copied here.

## Final prompt set

Shared structure for each prompt: “Generate a NEW isolated square game inventory item icon for [variant]. The attached frame is a STYLE REFERENCE ONLY; do not include or recreate the whole mech. Subject: [subject]. Dark post-apocalyptic biomechanical horror, greasy machinery, bone-like details, gritty high-resolution pixel art with bold readable silhouette and strong value separation. Center one entire item with generous transparent margin. Designed to remain recognizable at 64 pixels. No lettering, numbers, UI card, floor, backdrop, other objects, or drop shadow. Genuine transparent background.”

Subjects, respectively: a thick horseshoe shield projector coil with cyan energy plates; a scorched vertical furnace cartridge with molten vents; a heavy horizontal drill module with steel bit and red pistons; paired crimson motorized claw blades; an antenna optic with a luminous iris; a folded black-wing stealth generator; a living coral repair graft; an icy coolant tank; a vascular needle siphon probe. Each prompt used its matching `assets/frames/variants/*-v1.png` as the reference image.

## Shared equipment art: 3 October 2026

Each file below was copied from the listed generated source in the same Codex generated-images directory above. All were created in built-in imagegen mode with `transparent_background: true`.

| Item | File | Generated source |
| --- | --- | --- |
| Pulse Cannon | `cannon-v1.png` | `exec-6dab95e8-0dd9-4c0c-9c0e-2d1c62bb9b18.png` |
| Arc Saw | `saw-v1.png` | `exec-938bcbee-d166-4927-8554-82fa57207116.png` |
| Battery | `battery-v1.png` | `exec-3895bce2-747a-4c4d-b635-8cd4604c9c5c.png` |
| Targeting Chip | `targeting-v1.png` | `exec-6c975ee3-0da2-49f8-9405-f06604323dd0.png` |
| Hull Plating | `plating-v1.png` | `exec-ec7eb953-3e16-46fb-946b-d4eb5396c148.png` |
| Coolant | `coolant-v1.png` | `exec-9a2f2b7f-e4ac-401a-9756-18b9a7605cd9.png` |
| Repair Kit | `repair-v1.png` | `exec-e54c3cb5-9f92-4824-9c56-45fc655f28bf.png` |
| Capacitor | `capacitor-v1.png` | `exec-e27f2ca7-7585-4843-8347-96af9dcda642.png` |
| Bone Mortar | `bone-mortar-v1.png` | `exec-5fa51519-d10f-47f6-8f73-3a8aae2f608d.png` |
| Shock Rail | `shock-rail-v1.png` | `exec-2301205d-16d8-4757-a279-303fddb95ba7.png` |
| Spore Canister | `spore-canister-v1.png` | `exec-00df150d-73de-4c4f-9ebd-d175e82be09e.png` |
| Adrenal Gland | `adrenal-gland-v1.png` | `exec-df024820-1c26-403b-9692-a033c8f4c878.png` |
| Ossuary Plate | `bone-plating-v1.png` | `exec-9940774c-43d7-4c4d-9c7d-1d4ca0547e9d.png` |
| Cryo Nozzle | `cryo-nozzle-v1.png` | `exec-3a92eb10-c5f1-46bd-8540-1d392f4f5ba6.png` |
| Phase Capacitor | `phase-capacitor-v1.png` | `exec-6847034a-46c1-4c35-98b0-dce0f00d72e4.png` |
| Field Stitcher | `field-stitcher-v1.png` | `exec-3a05c89c-0dcd-4be5-a2a7-d40691678d61.png` |
| Leech Pod | `leech-pod-v1.png` | `exec-3f02c1d7-0607-4571-ae2c-a567ff2a84c7.png` |
| Blood Pump | `blood-pump-v1.png` | `exec-13c3fd50-e6e7-47fa-8c70-57ce8854f154.png` |

The prompt template for each: “Generate a NEW isolated square game inventory icon for Ark Pilots: [subject]. The attached image is a style reference only; do not recreate it. Post-apocalyptic biomechanical horror, gritty high-resolution pixel art, bold functional silhouette readable at 64 pixels, strong color identity and value contrast. One object centered with transparent margin. No lettering, UI card, floor, backdrop, other objects, or drop shadow. Genuine transparent background.”

Subject prompts, in table order: a horizontal pulse cannon with copper coils; a vertical motorized arc saw; a lightning-lit battlefield battery; a blue crosshair microchip; bone-reinforced hull plating; a frosted coolant vial; a surgical repair kit; a stacked orange charge capacitor; an oversized bone-lined mortar; a violet twin-rail electric gun; a leaking fungal spore canister; a pulsing red adrenal injector; a fused-bone heavy armor slab; a frost sprayer nozzle; a violet crystalline phase capacitor; a surgical stitcher with green thread; a mechanical leech with a blood chamber; and an iron-ivory heart pump. The exact style reference for each was a related PNG already in this directory: Drill Lance, Razor Talons, Kiln Core, Relay Optic, Barrier Coil, Cryo Tank, Coral Graft, or Siphon Probe.

## High-impact item art: 4 October 2026

These four icons were generated with the built-in imagegen tool and `transparent_background: true`, then copied from the same Codex generated-images directory above. The prompt set called for one isolated item with a bold silhouette readable in a 64-pixel backpack cell, post-apocalyptic biomechanical horror, greasy metal and living tissue, strong color identity, and no lettering, UI, floor, backdrop, or other objects.

| Item | File | Prompt subject | Generated source |
| --- | --- | --- | --- |
| Echo Spindle | `echo-spindle-v1.png` | Tall copper and amber spinal repeater coil, forked connectors and repeated electrical pulse | `exec-c9ee0d6e-1cc7-4112-a9fd-81738ab78026.png` |
| Scrambler Parasite | `scrambler-parasite-v1.png` | Small violet signal-jamming parasite with an ocular core, legs, and antennae | `exec-a435f5ff-4341-486f-a8b5-a9538a787edd.png` |
| Carrion Engine | `carrion-engine-v1.png` | Large red bone-and-flesh siege motor with an exposed heart and gun barrel | `exec-73d121f4-a367-4c64-b0ed-7c82a120a3c8.png` |
| Mirror Carapace | `mirror-carapace-v1.png` | Wide pale cyan reflective armor shell, bone rim and glassy facets | `exec-0ca7d014-62a6-409c-92bb-25edcaca6c47.png` |

## Harvest scar overlay: 4 October 2026

`harvest-scar-v1.png` was copied from `exec-5695d3d9-ddb3-4efb-98f1-b389e516b99e.png` in the same Codex generated-images directory. It was created with the built-in imagegen tool and `transparent_background: true`. Prompt subject: one isolated, asymmetric knot of crimson living sinew, corroded copper hooks, a bright surgical stitch, and torn edges, in gritty post-apocalyptic biomechanical pixel art. The prompt required a compact silhouette legible at 24–40 pixels, generous genuine transparency, and no lettering, card, border, floor, backdrop, shadow, other object, or full item.
