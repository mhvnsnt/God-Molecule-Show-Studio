# God Molecule Godot world v2-quality, lane C (Dec 21, 2026)

Base: god-molecule-godot-world-dec21 (PR #109, gate 91/91). Prior lane C
run errored on restart drain after shots; this finish kept its clustered
forest/storm/water work, added foreground framing + planet colors, and
completed proof/pack. Episode 1 posted cut untouched. Mars floating head
only, no body, second large background head is canon feature.
0 GTA/NMS material held, used, or claimed. CC0/open only.
Gate 99/99 (gate_check.py, includes registry-exact physics per preset).

## What changed vs PR #109
1. Denser forest LOD: clustered scatter (cluster centres + gaussian
   offsets, 7m spacing, slope/height rejection), caps 24/170/520,
   placed 24 near LOD0 (12,858 tris) + 170 mid LOD1 (3,177) + 340 far
   LOD2 (276, new cluster decimation of CC0 island_tree_02) + 10
   foreground framing LOD0 = 544 trees (was 120), 20 chunks.
2. Foreground balance: grass-forward ground (Terrain3D slots swapped,
   rock base / grass overlay, auto_slope 3.4, blend 0.55) plus 10
   deterministic LOD0 framing trees at clearing-edge/camera corners
   (height sampled, outside Kevin walk circle). Proof orbit pulled
   inside the framing ring (r 34 to 27) after first movie showed leaf
   shards crossing frame.
3. Weather/storm: storm front of 16 layered alpha puffs advecting
   downwind at 0.45x registry wind + 26 ground-mist puffs, alpha scaled
   by storm strength (humidity + precip rate + wind). Compatibility
   renderer: layered alpha, NOT true volumetric, labelled in telemetry.
   Precip counts/fall speeds registry-exact (gate-verified).
4. Water Compatibility: registry Gerstner components + fresnel sky
   reflection (sky_color uniform), sun glint, detail normal noise,
   crest foam + shore foam lace. FFT compute did NOT execute (no
   Vulkan ICD on VM); no realtime fps claimed (llvmpipe).
5. Culling telemetry: chunk streaming by camera distance (mid out past
   460m, far past 900m, near resident), exact instances/tris resident
   vs culled in HUD + telemetry. At clearing camera: 20/20 chunks,
   544 instances, 1,071k tris resident, 0 culled.
6. Biome transition: visual palette/fog/sun/water/storm colours lerp
   (smoothstep) 1.8s playable, 0.5s proof; registry physics exact at
   end of transition.
7. Planet colors wired: project/planet_colors_registry.json (from
   god-molecule-planet-colors-dec21) applied as NONCANONICAL
   INTENTIONAL designed presets, default on, key C toggles to the
   PR #109 palette. Sky zenith/horizon, fog, ground/ground-shadow
   (per-channel boosted tints so designed pink reads through PBR
   texture), flora tint, water colour from palette; physics untouched.
   HUD + telemetry label the noncanonical status. Pending owner verdict.

## Proof (eye-checked)
- contact.jpg: all 6 presets, same clearing camera. Pink/red ground +
  green/yellow-green skies read as designed on every planet; Kevin +
  Mars + double head + forest in every frame.
- sidebyside.jpg: PR #109 contact (top) vs lane C v2 (bottom).
- proof.mp4: 2.0s, 48 frames, 1280x720, 24fps, h264 faststart, decode
  verified (Ylaeio crystal, Luph rain, Lukaph ash, Ekmi snow, 12f
  each, biome transitions visible). proof_frames.jpg sampled.
- Playable: keys 1-6 planets, C planet colors, WASD/QE fly, drag look,
  Shift fast. Telemetry collision_max_penetration_m = 0.0.

## Honest defects
- Mars head renders blue (inherited vertex-colour state from PR #109
  decimation), Kevin small/dark at clearing camera, static posed mesh
  (no skeletal walk/talk in Godot), Mars rest pose, back-of-head late
  in proof orbit.
- Ground PBR detail washes out under saturated designed tints; trees
  read pale grey-green (flora tint multiplies leaf texture); water at
  horizon still white-striped; storm/mist puffs faint flat ellipses;
  clouds flat. Foreground slope centre still bare.
- No Vulkan: Compatibility/llvmpipe only, FFT ocean not executed,
  forest density capped for CPU rasteriser.

## Pack notes
pack/ = project source + tree LOD GLBs/textures + planet color
registry + gate/report/contact/sidebyside/proof frames/telemetry +
MANIFEST.sha256. Excluded: Terrain3D addon binaries, Kevin/Mars GLBs
(character lane, hashes in manifest), packed PBR pngs (rebuild/re-pull
per base lane), .godot import cache, proof avi + shot png intermediates
(swept after proof). No GitHub landing this lane.

Ranked next: 1 owner verdict on planet colors (canon or toggle-off
default); 2 GPU Forward+ FFT + denser forest + real fps; 3 Mars/Kevin
colour + skeletal walk/talk; 4 water horizon + storm volume look;
5 ground detail under designed tints.
