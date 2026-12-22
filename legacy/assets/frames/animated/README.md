# Generated frame animation — v1

All nine playable variants use generated artwork with a continuous servo rig in combat, loadout, hangar selection, and salvage. Both player and rival frames use the same animation system with separate pilot portraits behind transparent cockpit apertures. The six-pose source sheets are retained, but live playback uses their stable neutral drawing to avoid armor and cockpit popping between different illustrations.

![In-game renderer preview](mech-animation-visible-v2.gif)

## Motion and integration

- Bulwark uses 8.4-pixel idle weapon-carriage travel, counter-moving shield pistons, and 2.4-pixel suspension travel at the internal game scale, with grounded feet.
- Nightwing wings rotate continuously around their roots with small hover trim.
- Tidewalker pumps and outer arm assemblies have approximately 12-pixel idle travel, while the cockpit remains rigid and supports stay planted. This makes Mender's motion visible at the actual combat portrait size.
- A connected 8×6 skin mesh keeps adjoining parts connected, with rigid cockpit motion and reduced influence toward grounded feet. The neutral aperture stays identical throughout; the separate pilot follows it with a small, damped impact lag.
- Playback uses the combat clock and each variant's rate. Windup, release, follow-through, recovery, heat exhaust, hit, and shutdown remain action-driven. Recoil builds over 45 ms and settles by 460 ms without the previous reverse oscillation. Body travel and tilt are reduced, and camera shake is smaller and uses the same pause/speed-aware clock.
- Player and enemy orientation still follow the original facing metadata. Mender and Condenser retain their native left-facing source art and are mirrored correctly for the player. Projectile origins use the same pose transform as the artwork.
- Pause freezes the clock; 2× scales it; reduced motion holds pose zero. Shutdown waits until the final-hit arrival. None of this consumes simulation randomness or changes equipment/combat values.
- The boss retains its existing procedural animation. A failed manifest or individual sheet falls back to the original procedural renderer, including its crewed cockpit.

This is a lightweight procedural rig over generated art, not a full set of separately authored attack clips. The source sheet's other five poses remain available for future art development. Gameplay effects supply attack identity and impact timing.

## Assets and provenance

The built-in image tool produced the pose sheets. Its exposed controls in this session did not include the documented GIF parameters, and the explicit GIF experiment returned one PNG. The preview above is therefore an encoded capture of the actual game renderer. [OpenAI GIF documentation](https://developers.openai.com/api/docs/guides/image-generation).

- `*-source-v1.png`: untouched accepted generated output; 1536×1024, three columns and two rows.
- `*-atlas-v1.png`: registered, transparent master sheet.
- `*-atlas-v1.webp`: lossless runtime encoding, about 16 MB across all nine sheets versus about 26 MB of atlas PNGs. Masters are not requested by the game.
- `manifest.json`: dimensions, durations, six cockpit rectangles and six muzzle points per variant.
- `mech-animation-visible-v2.gif`: 1000×400, 90 frames, 3 seconds at 30 fps; three representative mechs rendered with their separate pilots.
- [PROMPTS.md](PROMPTS.md): prompts, original tool filenames, and transparency correction provenance. Original variant illustrations remain unchanged in `../variants`.

## Reproduce and verify

From the repository root, with Node and Sharp installed (or `SHARP_PATH` pointing to the Sharp module directory):

```powershell
node tools/pack-mech-animation.mjs bulwark-bastion assets/frames/animated/bulwark-bastion-source-v1.png
node tests/generated-mechs.mjs
node tests/mechanical-animation.mjs
node tests/frame-direction.mjs
node tests/combat-feedback.mjs
```

The packaging tool rejects sheets without enclosed transparent cockpits. It preserves source pixels, slices and registers poses, writes master/runtime atlases, and updates the manifest. It never paints cockpit holes or synthesizes motion.

With the local server running on port 8174, generated-mechs verifies all nine sheets, transparent apertures, stable hull art, bounded frame-to-frame motion, planted feet, zero initial recoil jump, pause, reduced motion, final-hit timing, identical legacy/generated combat outcomes, and missing-manifest/sheet fallbacks. It also records a local render-time sample. The existing suites cover 2× speed, attack direction, effect arrival, boss rendering, and combat transitions. Screenshots are captured at 2560×1600, 1280×800, and 700×900 under `output/generated-mechs`. Narrow viewports still scale the game's existing text small; this pass does not redesign its layout.

To encode the preview after running generated-mechs (FFmpeg required):

```powershell
ffmpeg -y -framerate 30 -i output/generated-mechs/sequence/frame-%03d.png -filter_complex "[0:v]split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a" -loop 0 assets/frames/animated/mech-animation-visible-v2.gif
```
