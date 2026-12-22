# Ark Pilots: Backpack Wars — Art Bible

**Status:** Visual direction draft, 30 September 2026  
**Companion:** [Game Design Document](GAME_DESIGN_DOCUMENT.md)  
**Working title:** Ark Pilots: Backpack Wars

![Grotesquely fused Toast Tortoise inside the Bulwark at the ruined Ash Canteen](art/ash-canteen-key-visual-v2.png)

**War and fusion keyframe:** The shell, body, cables, and control yoke have grown into one system. It establishes scale, fallout atmosphere, salvage materials, and the altered pilot as the emotional focus. Runtime art needs cleaner pixel clusters and more space around combatants. The distant rival is a placeholder, not the final Maki Pup design.

![Grotesquely fused Sushi Seal and living Tidewalker repair organ at the flooded docks](art/flooded-docks-biograft-v2.png)

**Biology and horror keyframe:** The seal's body, embedded optic, scarred seaweed band, pressure controls, nutrient vessels, and repair organ visibly share one physiology. The source images, prompts, and iteration notes are in [the art provenance note](art/README.md).

## Visual north star

**A recognizable food animal grotesquely merged with a vast, damaged survival machine.** The world is an Ark that kept fighting after its purpose died: ration markets turned into military infrastructure, animal bodies grown through war hardware, and fallout drifting through spaces built to look cheerful. Every image should hold all four ideas at once: **war, technology, biology, and the living survivor fused into them**.

The animals themselves carry the horror. Toast crust splits around steel implants; seaweed tissue threads through tubing; berry clusters share vascular cables with targeting vanes. The player should still identify the pilot, frame, weapon, and active threat at a glance. A familiar ingredient shape beside an unnatural mechanical growth makes the body horror personal.

### Visual hierarchy

1. **Pilot:** Grotesquely altered face and food-animal silhouette, smallest but most emotionally readable element.
2. **Frame:** Large functional outline that tells the player how it moves and survives.
3. **Fusion path and active equipment:** A visible chain from animal tissue through clamps, nerves, cables, and organs into the weapon or defense it operates.
4. **Threat and consequence:** Enemy intent, hit location, heat, contamination, and damage.
5. **World detail:** Ruined market infrastructure and biological growth support the scene without covering the combat read.

## Relationship to the parent game's art

The original game's food animals use bright collectible pixel-art silhouettes and warm sticker edges. Their shapes and color identities remain recognizable here. The prototype keeps three original portraits in `../assets/pilots/` as source references and displays three new fused pilot portraits derived from them.

For the finished spinoff, every pilot receives a **biomechanical transformation** as well as soot, repair scars, and directional rim light. Even shelter and selection portraits show permanent grafts; the warm expression survives inside the deformation. Combat sprites lose the collectible sticker border in favor of a controlled light edge and contact shadow. The character's original face, animal shape, and food ingredient remain identifiable through the fusion.

## Medium and rendering rules

- **Primary look:** High-resolution pixel art with deliberate pixel clusters, strong silhouettes, and limited functional palettes. Keep one consistent virtual pixel scale within a scene.
- **Forms:** Chunky readable shapes first; exposed systems and surface detail second. A frame must still read at half its gameplay size.
- **Outlines:** Deep blue-black or green-black outer contours. Use selective broken lines where blast light or smoke dissolves an edge.
- **Texture:** Chipped enamel, ash, corrosion, weld scars, sutures, condensation, and cable braids use grouped pixels. Concentrate texture at focal edges and damage sites.
- **Lighting:** One dominant environmental source plus a small functional source such as a reactor, optic, or emergency lamp. Color from a source should affect nearby metal and tissue.
- **Motion:** Whole-pixel displacement and stepped timing. Add anticipation and recoil to heavy actions; keep living motion subtly irregular.
- **Depth:** Layer foreground frame, midground pilot/equipment, and atmospheric background. Smoke and particulate effects must leave the pilot and hit reactions readable.

## Biomechanical body-horror grammar

Every playable food animal has permanent, undeniable fusion. A mask, helmet, or clean passenger in a cockpit is insufficient. At gameplay size, show **three linked facts**:

1. **The food-animal anatomy has changed.** Ingredient and animal features deform together: cracked toast carapace with exposed living crust, rice flesh pulled around a seaweed interface, berries sharing a single vascular web.
2. **Machinery enters or replaces the body.** An optic grows into an eye socket; a forelimb ends in a control prosthesis; plating passes through scarred tissue; spinal cables anchor under the shell.
3. **The altered body operates the frame.** Nerve bundles, fluid lines, or muscle-cable couplers visibly reach a motor, weapon, cooling loop, or organ. The connection has a readable purpose.

Use asymmetry, tense posture, wet/dry material contrast, and uneven motion to make the fusion disturbing. Preserve one recognizable facial expression or gesture so each character still has agency. The body-machine seam should be the visual focal point at close range; it must remain detectable as a shape break at combat size.

### Escalation by role

| Role | Fusion read | Example |
|---|---|---|
| **Playable pilot** | Strong, permanent grafts with a readable face and recognizable food-animal identity | Toast shell split around a spinal mount; one living eye and one optic |
| **Signal-bound rival** | Extra command growth invading posture and senses | Antennae and cable roots pulling a Maki Pup's head toward a target |
| **The Grafted** | Deliberate survival alterations adapted to the environment | Gill tissue and coolant pumps sharing a blood-like loop |
| **Boss / failed system** | Severe loss of symmetry and distributed anatomy, with a clear central threat | Multiple bodies and machine cores grown into one command organism |

Fusion is present in idle, selection, and rescue art. Damage may expose deeper interfaces. Liberation removes command hardware and changes behavior, while permanent scars and chosen grafts remain.

## Palette and value system

Most of a scene should be dark or desaturated; saturated color signals life, danger, or a working system. The table is a starting palette, not a strict per-image limit.

| Role | Color | Hex | Use |
|---|---|---|---|
| Deep contour | Charred ink | `#101A1D` | Outlines, cavities, deep UI backing |
| Structural dark | Gunmetal | `#26363A` | Frame masses, ruined architecture |
| Midtone | Oxidized teal | `#496B6B` | Worn machinery, cold ambient fill |
| Dust | Fallout ash | `#8D9188` | Concrete, deposits, smoke-lit planes |
| Living neutral | Bone cream | `#D9D0B5` | Food-animal highlights, labels, medical surfaces |
| Survival signal | Emergency amber | `#F0B75F` | Interactable hardware, power, safe route |
| Medical signal | Sterile cyan | `#82C9D2` | Cooling, diagnostics, life support |
| Biological signal | Tissue coral | `#D46E67` | Living grafts, injury, strain |
| Contamination | Bruise violet | `#9B79AD` | Mutated tissue, signal interference |
| Recovery | Quiet green | `#8EC5A0` | Shelter, healing, freed pilots |

**Value rule:** The pilot's face and the frame's active device should separate from the background in grayscale. Use one dominant accent per faction or arena plus small gameplay accents. Reserve full white and the brightest cyan/amber for short-lived emphasis.

### Palette by state

- **Shelter / selection:** More bone cream, quiet green, and warm amber; cleaner shapes; visible handmade repairs.
- **Exploration / preparation:** Gunmetal and ash dominate; item colors remain distinct enough to organize the backpack.
- **Combat:** A cold base with controlled flashes of weapon, heat, and biological color. Hits brighten briefly, then return to the scene's value range.
- **Horror reveal:** Increase asymmetry, interrupted surfaces, and mismatched living/mechanical motion. Preserve the same value hierarchy.

## Material language

| Material | Pixel treatment | Narrative meaning |
|---|---|---|
| **Salvaged steel** | Broad planes, chipped corners, weld clusters, soot | War hardware kept working beyond its design life |
| **Ceramic armor** | Pale fractured plates with dark seams | Expensive protection scavenged from old facilities |
| **Rubber and fabric** | Matte blocks, frayed edges, stitched repairs | Hand-maintained survival gear |
| **Glass and optics** | Few hard highlights, dark interior, tiny live pixels | Someone or something is observing |
| **Living tissue** | Bruised uneven clusters, translucent membranes, exposed fibrous edges, irregular pulse | Biology is active, vulnerable, and difficult to separate |
| **Grafted interfaces** | Deliberate transition: deformed food-animal anatomy → scar → embedded clamp → nerve/cable bundle | The body and machine have become one functional system |
| **Fallout residue** | Sparse ash along ledges and airflow paths | Time, exposure, and abandoned infrastructure |

Biological horror should reveal **function**. A repair organ has a pulse and nutrient line running into the pilot; a signal parasite roots under an eye and reaches a targeting antenna; a heat-absorbing graft blisters near an exhaust. The player should infer what each horrific alteration does before reading its tooltip.

## Silhouette grammar

### Food-animal pilots

Keep the ingredient and animal readable together, then deform them through fusion. Face, eyes, and posture convey agency even when one eye is an optic, a limb is jointed metal, or the food body has grown around a socket. The first read is still “toast tortoise,” “berry bat,” or “sushi seal”; the second read is the disturbing cost of operating the frame.

### Player frames

Frames are built around a living pilot core. The fusion cradle, exposed interface, or viewing aperture should be visible in selection and close combat views. Frame parts follow a practical load path: feet or thrusters support a chassis; weapons connect to mounts; cables and nerve lines lead somewhere; armor protects the vulnerable body-machine seam.

| Frame | Primary silhouette | Surface and motion cues |
|---|---|---|
| **Bulwark** | Wide, low, squared shoulders; heavy feet | Salvaged ration-loader plates, staggered piston recoil, patched blast ceramic |
| **Nightwing** | Narrow torso, split wing/thruster outline | Exposed signal vanes, quick wing fold, thin armor and hot exhaust |
| **Tidewalker** | Rounded pressure hull, long stabilizing limbs | Pump lines, translucent coolant reservoirs, measured buoyant steps |

### Variant silhouettes

Each family now has three concept variants. Keep the family chassis and open cockpit recognizable, then make one role-defining feature large enough to read at the game's frame-card size. Color reinforces the silhouette; it does not carry the distinction alone. [Compare all nine concepts](frame-variants.html).

| Family | Variant | Dominant silhouette and material cue |
|---|---|---|
| Bulwark | **Bastion** | Stacked shield plates and cyan barrier coils |
| Bulwark | **Furnace** | Scorched kiln vents and an orange overcharged cannon |
| Bulwark | **Breacher** | Forward drill lance and heavy ramming shoulder |
| Nightwing | **Razor** | Red-edged wing scythes and arc-saw claws |
| Nightwing | **Signal** | Antenna crown and blue optic lattice across both wings |
| Nightwing | **Shade** | Dark cloak wings wrapped around a narrow violet core |
| Tidewalker | **Mender** | Enlarged coral repair organ and surgical arms |
| Tidewalker | **Condenser** | Twin cryogenic towers, frost, and cyan barrier emitter |
| Tidewalker | **Splicer** | Invasive magenta vascular graft and forward injector claw |

These nine frame stills are playable choices in the hangar. Each starts with a matching biomechanical module whose silhouette repeats its frame's dominant feature: shield ring, kiln, drill, twin blades, optic, veil wings, coral graft, cryo tank, or siphon probe. Keep that correspondence when producing later animations and visible equipment attachments. [Frame abilities and starting builds](FRAME_VARIANTS_GAMEPLAY.md) and [signature item art](../assets/items/README.md) are documented separately.

### Enemies

- **Command Remnants:** Repeated clean geometry, identical timing, and cold optics. Damage reveals old food-service machinery beneath military plating.
- **Signal-bound pilots:** Recognizable food animals with invasive guidance hardware rooted in their bodies. Their motion contains a visible conflict between pilot and command.
- **The Grafted:** Asymmetrical growth serving a survival purpose. Their gear is maintained and personalized rather than random mutation.
- **Ash Collectors:** Practical scavenged silhouettes, mixed paint, labeled containers, and repairs from incompatible machines.

At thumbnail size, faction and role must be clear before facial details. Signal-bound pilots should remain visually distinct from empty drones so rescue outcomes feel credible.

## Character and frame briefs

### Toast Tortoise + Bulwark

The toast shell remains unmistakable, but its crust is split and warped around a spinal steel mount. Scarred green tissue grows into the control yoke; one forelimb ends in a jointed prosthesis; a wet living eye contrasts with a small implanted optic. The Bulwark is a converted ration hauler with broad ceramic armor and a low center of gravity. Exposed nerves and hydraulic lines meet at the cradle around the face. The visual contrast is a gentle expression surviving inside a brutal artillery organism.

**Key animation:** The Bulwark braces, plates lock, the pilot's fused shoulder contracts, and the cannon fires with a heavy two-step recoil. On a successful block, the spinal bundle briefly pulses before the pilot looks up.

### Berry Bat + Nightwing

The berry cluster and triangular wings remain readable, but the berries share a bruised vascular web threaded through signal wiring. One wing membrane grows around a metal vane; the other is reinforced by exposed articulated struts. A targeting optic nests among the berry growths. Purple belongs to living tissue; the Nightwing frame is mostly dark oxidized metal. Heat exposes cracks and stressed membranes at the wing roots.

**Key animation:** The living wing and metal vane fold at slightly different times, then snap into one attack. A strain event sends an irregular pulse through the berry cluster before the targeting optic jitters.

![Berry Bat fused to the Nightwing in the ruined Blackout Carnival](art/blackout-carnival-berry-fusion-v1.png)

**Character keyframe:** The berry body has expanded into a vascular control mass, while each wing shows a different living/mechanical seam. For gameplay, simplify the background and reduce small surface detail while preserving the swollen berry shape, asymmetric wings, and implanted optic.

### Sushi Seal + Tidewalker

Keep the oval rice body, seaweed band, and fish stripe visible through heavy deformation. The rice body is scarred and pulled around a pressure socket; the seaweed band has become a ribbed living interface threaded with filaments; one flipper merges with a pump-control prosthesis. The Tidewalker's repair organ shares nutrient vessels with the pilot. Medical cyan belongs to the machinery; bone cream and fish pink belong to the altered body.

**Key animation:** A pump cycle pushes coolant through a clear line and the graft visibly swells; the pilot's fused flipper steadies the frame with a small deliberate motion.

### Signal-bound rival: Maki Pup Corsair

This is a living opponent. A familiar Maki Pup silhouette survives under scarred rice tissue and a cracked optic. Command antennae root through the seaweed band and tug its gaze ahead of its body. At defeat, the optic dies, the antennae slacken, and voluntary motion returns. The invasive scars remain after liberation.

## Environment bible

Combat backgrounds keep the center visually quiet for frame silhouettes, projectiles, and UI. Dense narrative detail sits at the sides, upper distance, and lower foreground. Each region gets one identifiable piece of repurposed food infrastructure.

| Region | Architecture and evidence | Light and atmosphere | Biological/war detail |
|---|---|---|---|
| **Ash Canteen** | Ration dispensers, collapsed serving rails, taped evacuation arrows | Amber emergency lamps through gray dust | Ash in conveyor joints; drone tracks across abandoned trays |
| **Flooded Protein Docks** | Processing cranes, broken tanks, half-submerged market signs | Cyan reflections, distant red beacons | Growth inside intake pipes; electrified water around wrecked frames |
| **Blackout Carnival** | Festival stalls turned checkpoints and barricades | Sparse bulbs, searchlight sweeps, firelight | Signal cables strung like bunting; field repairs beneath cheerful paint |
| **Cryo Nursery** | Gene vaults, incubator rows, insulated service corridors | Cold blue with isolated warm life-support windows | Living roots through sterile seals; protected survivors in the distance |
| **Lattice Scar** | Command tower collapsed into a reactor trench | Violet interference and harsh white command pulses | Cable/tissue fusion with a visible central signal path |

**Composition target:** Background masters at 2048 × 1280 or larger, with the central 55–60% reserved for action and safe cropping to the prototype's 1400 × 900 canvas. Dynamic labels, health bars, and item data remain in UI layers, never painted into the environment image.

## UI and backpack art

The interface is a field-repaired military diagnostic console. It should feel used, clear, and reliable even when the world is not. The prototype's teal panels and amber action buttons are a useful readability base; a finished pass adds restrained edge wear, stamped identifiers, and specific panel functions.

### Backpack cells and items

- Grid cells are machined slots with readable boundaries. Valid placement, collision, and active links each have a distinct shape cue as well as color.
- Item silhouettes communicate footprints before placement: a cannon is long, a coolant reservoir compact, a graft irregular but grid-fitted.
- A selected item shows orientation, covered cells, and predicted stat changes. Linked cells light as a trace from source to recipient.
- Mechanical, thermal, and biological functions use distinct icon families: **bolt/circuit**, **radiator/drop**, and **pulse/cell**. Every icon also has a text label.
- Primary weapon and large defensive items should appear on the combat frame as modular attachments. Smaller modules can appear as lamps, tubes, or status effects.

### Type and information

Use a sturdy, simple sans serif for game text and a restrained monospaced face for telemetry. Headings can be condensed and industrial; body copy stays open and easy to scan. Reserve all-caps for short labels. Damage, healing, overheating, and strain have separate motion and sound cues so a player can follow combat without reading every line.

## Animation, effects, and sound

| Event | Visual beat | Sound direction |
|---|---|---|
| **Idle** | Pilot breathes independently; frame servo corrects its balance | Low motor hum, cloth/harness movement |
| **Weapon fire** | Power trace → mount charge → recoil → impact | Layered relay click, metal report, restrained low end |
| **Block** | Armor plate catches light; energy dissipates along seams | Dense plate strike and short servo response |
| **Heat warning** | Exhaust vents brighten; thermal shimmer stays outside the pilot face | Rising fan pitch, irregular pressure hiss |
| **Biological strain** | Graft pulse falls out of sync with frame indicators | Muffled heartbeat mixed with failing telemetry |
| **Pilot liberation** | Command lights cut; posture relaxes; clean air or warm light enters | Signal drop, then a quiet living sound |

Music combines distant industrial percussion, damaged radio texture, and small melodic fragments that suggest the pilots' lives before the war. Shelter scenes give those fragments room to breathe. Combat effects must remain intelligible over music.

## Horror intensity and emotional range

The default direction is grotesque body horror: warped food anatomy, exposed interfaces, embedded machinery, scar tissue, living organs, failed life support, and frightening biological adaptation. These features belong to the food animals themselves in every major character image. Give each alteration a mechanical or narrative purpose. The pilot's agency and physical response remain visible. Calm spaces and rescue beats give the horror emotional weight.

For presentation settings, plan a lower-intensity option that reduces exposed tissue detail, pulse effects, and flash frequency while preserving item function, enemy intent, and story information.

## Production asset targets

These are proposed working exports for the art vertical slice. The current prototype uses generated fused portraits for three playable pilots and five distinct enemy pilots, nine selectable frame stills with transparent cockpit cutouts, 31 item icons, a generated harvest-scar graft overlay, a unique Signal Warden still, and static splash and Ash Canteen arena images. The salvage icons extend the same visual grammar into heavy weapons, contaminated biology, armor, cooling, shielding, surgical hardware, repeated-action machinery, signal parasites, and reflective counterarmor. Harvested parts retain the readable original icon and gain a small crimson living graft mark across reward, storage, backpack, and combat views. The renderer places each pilot behind the frame's foreground cockpit rim; the Signal Warden's command core is masked as a pilot bay. Short chassis rumble and impact flashes support the action. Their sources and prompts are recorded in `../assets/pilots/README.md`, `../assets/pilots/enemies/README.md`, `../assets/frames/variants/README.md`, `../assets/items/README.md`, and `../assets/backgrounds/README.md`. Pose animation, modular gear visibility, and consistent production sprite sheets remain to be built.

| Asset | Working target | Must show |
|---|---|---|
| Pilot gameplay sprite | 192 × 192 transparent pixel art per key pose | Face, food identity, harness, consistent facing |
| Frame gameplay sprite | 384 × 384 transparent layered art | Cockpit, mount points, moving parts, damage states |
| Major equipment overlay | 128–256 px transparent | Attachment and active state |
| Backpack item icon | 96 × 96 source with footprint metadata | Functional silhouette at one-cell size |
| Status icon | 48 × 48 source | Shape read at small display size |
| Combat background | 2048 × 1280 master | Quiet central action zone and crop safety |
| Key art | 2400 px or larger on long side | Pilot/frame/world hierarchy and tone |

Keep source art, sliced runtime exports, and metadata separate. Name assets by character or region, role, state, view, and version, for example `bulwark_fire_sw_v01.png` or `ash-canteen_combat-bg_v01.webp`. Maintain a source note for any art reused from the parent project.

### Minimum animation package for the first finished pair

For one pilot and one frame: idle, move/approach, charge, fire, hit, block, overheat, repair, disable, and pilot ejection. These can be short keyframe sequences, but each needs a distinct pose change. Add separate equipment and effect layers so backpack changes can appear in battle without redrawing the whole frame.

## Review checklist

An art asset is ready for the vertical slice when:

1. The food-animal identity and frame role read at gameplay size and in grayscale.
2. The animal's own anatomy is visibly deformed and mechanically fused at three clear points.
3. Mechanical and biological components connect with understandable physical logic; a living face or gesture remains visible.
4. The asset has one controlled focal light and leaves room for combat/UI information.
5. Its materials and palette match the relevant faction and region.
6. Damage, strain, and liberation states are visually distinguishable.
7. The source file, runtime export, and reuse provenance are recorded.

## First art vertical slice

Build **grotesquely fused Toast Tortoise in Bulwark versus the signal-bound Maki Pup Corsair at the Ash Canteen**. This one scene exercises the entire bible: recognizable food animals with permanent body-machine fusion, practical frames, old food infrastructure, fallout atmosphere, battle damage, a clear backpack-linked cannon, and a visible rescue outcome. If the organic/mechanical seams read at gameplay size, it becomes the standard for the remaining cast and regions.
