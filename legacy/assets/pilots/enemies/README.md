# Enemy pilot portraits

Five distinct food-animal pilots were generated with the built-in image generation tool on 3 October 2026. Each is an RGBA PNG with transparent corners, used both as a close-up portrait and inside its enemy frame's cockpit. The existing `../toast-tortoise-fused-v1.png` was supplied as a **style reference only**. The portraits are concept-level game art; production animation is still needed.

| Enemy pilot | File | Original generated source |
| --- | --- | --- |
| Cinder Rat | `cinder-rat-v1.png` | `C:/Users/Will/.codex/generated_images/01a0f127-bee1-7c31-b948-28d0d4439616/exec-d2b7d09c-cbc6-4136-9f73-096a04694c93.png` |
| Maki Pup | `maki-pup-v1.png` | `C:/Users/Will/.codex/generated_images/01a0f127-bee1-7c31-b948-28d0d4439616/exec-9cefb18d-942c-454b-b6fb-cbeea702ee7f.png` |
| Butterback | `butterback-v1.png` | `C:/Users/Will/.codex/generated_images/01a0f127-bee1-7c31-b948-28d0d4439616/exec-7613db3f-9a7f-44cb-af72-f3260ddedf70.png` |
| Bramble Bat | `bramble-bat-v1.png` | `C:/Users/Will/.codex/generated_images/01a0f127-bee1-7c31-b948-28d0d4439616/exec-4e35894a-d09e-458e-bb5c-5fc231e12778.png` |
| Ration Hare | `ration-hare-v1.png` | `C:/Users/Will/.codex/generated_images/01a0f127-bee1-7c31-b948-28d0d4439616/exec-e2155948-ae9e-4a82-afdf-3c3dfeab2ca5.png` |

## Prompt set

Every portrait used this shared prompt:

> Use the reference ONLY for the established game's visual style: sharply readable high-resolution pixel art, dense grimy biomechanical detail, grotesque food-animal fusion, rusted scrap armor, surgical ports, living tissue threaded through cables. Create ONE distinct enemy food-animal pilot as an isolated three-quarter bust/upper body portrait, face large and expressive in the central upper half for a tiny mech cockpit crop. No mech frame, no scene, no ground, no text, no border. Genuine transparent background and clean silhouette.

Each call then added one subject brief:

- **Cinder Rat:** A small ash-gray rat fused to charred cracker/ration crust, with a copper ear dish, amber retinal implant, brass respirator, and red feeder cables; wary scavenger expression.
- **Maki Pup:** A dog pup fused with a torn seaweed sushi roll and exposed pale rice tissue, cyan sonar eye, surgical jaw straps, brine tubes, and signal filaments; frightened but defiant.
- **Butterback:** A stocky bear cub fused with scorched butter and bread crust armor, riveted cheek guard, gold coolant sacs, amber optic, and grease-stained respirator; exhausted but resolute.
- **Bramble Bat:** A mutated blackberry bat with a berry-flesh crown, torn membrane ears, cybernetic struts, violet optical graft, and vascular wires; predatory and sharp.
- **Ration Hare:** A once gentle white rabbit fused with a decaying ration bar and command lattice, cracked ceramic crown, crimson neural needles, cable nerves, one red command optic, and one terrified organic eye.

The Signal Warden still is preserved as `../../frames/signal-warden-v1.png`. At runtime its central command core is masked into a small cockpit, with Ration Hare composited behind the aperture and a lit rim drawn over it. This keeps the existing boss silhouette while making its living pilot visible.
