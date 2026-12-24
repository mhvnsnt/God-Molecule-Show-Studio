# God Molecule — procedural audit fix, all 12 items (Dec 23, 2026)

**NOT APPROVED — owner verdict pending.** Episode 1 posted cut untouched.
Kevin static_v6_approved unchanged, Mars floating head + double-head
feature kept, planet colours DEFAULT regular (noncanonical cartoony
only on key C), 0 GTA/NMS files held/used/claimed. Lawful CC0/open
held assets only (Poly Haven CC0, Mint.gg CC0, Smithsonian CC0 crab,
Khronos Fox CC-BY 4.0, three.js morph birds/horse tinted). No paid,
no pirated game files. Base = approved So Real-quality / Lane E world.

## The 12 audit items, plainly

1. **HUD words covering Mars** — HUD OFF by default and in proof
   (telemetry `hud_visible_in_proof: false`); key H toggles in game,
   font 13. Plain labels in the proof video are burned in by the
   proof script, not scene HUD.
2. **Sunbeam stripes** — shaft cones DELETED (`shafts: 0` in
   telemetry). Volume = exponential fog + sun scatter + soft mist.
   Compatibility renderer has no volumetric fog; labelled honestly.
3. **Flat water strip** — Gerstner-style 4-wave water with analytic
   normals, horizontal crest pinch, wavy angular shore-foam band,
   whitecaps, fresnel sky reflection, sun sparkle, horizon haze that
   melts distant water into sky. FFT ocean NOT executed (no Vulkan
   ICD on this VM), labelled in telemetry and video label.
4. **Door Tender** — modelled arched door (Blender extruded profile +
   bevel): frame posts/arch, 4 moulded recessed panels, wood-grain
   texture, brass knob + rosette + keyhole facing camera, iron
   hinges with screws, one big eye (iris/pupil/glint), mouth, tube
   arms with hands/fingers, legs + boots. Duty plaque kept.
5. **Rain Carrier** — lathed ceramic vessel (painted rain-drop
   texture), rim, handles, eyes/cheeks/mouth, scalloped umbrella
   with ribs + hanging glass rain drops, bucket, arms/feet.
6. **Bell Cousin + Lantern Keeper** — lathed brass bell with bands,
   studs, crown loop, visible clapper, rope + tassel, eyes, arms,
   feet. Lantern: lathed base/top, 6 cage ribs, glass, emissive
   flame, handle, real OmniLight, eyes, arms, feet.
7. **Fake grazer/birds/beetles** — ball herd, stick birds and ball
   beetles DELETED. Real models: 12 quadruped species + rigged Fox
   (source Walk) + morph Horse (source gallop) + mantis; 18 real
   birds (stork/parrot/flamingo flap from source morphs, eagle/
   blue-jay/hornbill real bodies gliding); dung beetle/snail/crab/
   frog crawlers. Facing = velocity, wander/graze states kept.
8. **Fern/grass star stamps** — 8 scanned plant kinds (fern, grass,
   calathea, anthurium, shrub, dandelion, iceplant + moss rocks),
   non-uniform varied scale, wind-sway vertex shader on instances.
9. **Butterfly/dragonfly/leaf rectangles** — real butterfly + bee
   models with wing-bend flap shader; modelled dragonfly (segmented
   abdomen, compound eyes, antennae, 6 legs, 4 shaped veined
   transparent wings that flap); falling leaves are pointed-oval
   outline meshes with vein texture + stem colours. No rectangles.
10. **Same tree x544** — tree species set: island tree (3 LODs) +
    quiver tree + pachira + dead trunks, non-uniform scale/rotation
    per instance, per-planet canopy tint. Counts in telemetry
    (`trees` by species). Far counts trimmed for CPU proof render;
    species mix is the fix, density can rise on GPU.
11. **Mist square patches** — 80 small soft puffs (3–8.5 m), radial
    alpha reaching exactly 0 before the quad edge, drifting; plus
    real exponential fog. No square patches.
12. **Real animals stiff/white/flat** — Fox rig walk + Horse morph
    gallop + bird morph flap from source; static-source quadrupeds
    get computed diagonal-pair leg swing in `creature.gdshader`
    (leg-band vertices swing fore/aft + lift, body still) plus gait
    bob/roll and graze pitch. White originals tinted to species
    colour: stork warm white, parrot green, flamingo pink, horse
    brown, mantis pink-green, hippo/elephant grey. Named close-up
    segments in proof video (hippo/elephant/tapir, fox/horse/mantis).

## Gate

`gate_check.py`: HUD off, shafts 0, no BoxMesh in scene code, tree
species >= 5, plant kinds >= 7, grazer species >= 14, birds 18,
mist puffs >= 60, FFT honestly false, GTA/NMS 0, palette default
regular, proof frames = 235. See `proof/gate_metrics.json`.

## Honest defects / limits

- Static-source Mint/Smithsonian bodies have no skeleton: leg swing
  is a computed vertex gait, not true joint articulation. Only Fox
  (rig) and Horse/Stork/Parrot/Flamingo (morph) animate from source.
  Eagle/blue-jay/hornbill glide (no source flap).
- FFT ocean not executed (no Vulkan); Gerstner + foam + haze proxy.
  Water horizon is softened, still a visible band on some planets.
- Compatibility renderer: no volumetric fog; fog + mist puffs proxy.
- Proof video is 235 captured frames at 8 fps, normal speed
  (dt = 1/8 per frame), 720x405 upscaled — CPU llvmpipe render,
  no realtime fps claimed. Glow off in movie render for cost.
- Mars head still renders blue/small at wide camera (inherited
  decimated vertex-colour state, unchanged this wave); Kevin static
  posed mesh in Godot. Grass reads bright yellow-green.
- NPCs are modelled in Blender for this wave (lathe/extrude/tube
  construction with textures), not scanned assets; owner eye decides
  if they meet living-house/vulture-waiter quality.

## Proof

- `god-molecule-procedural-fix-dec23.mp4` — 29.4 s labelled tour,
  every item named in frame, normal speed.
- `god-molecule-procedural-fix-dec23-contact.jpg` — 11 labelled panels.
- `god-molecule-procedural-fix-dec23-sidebyside.jpg` — before/after wide.
- Pack: project source + shaders + build/patch/proof scripts +
  telemetry + gate + MANIFEST.sha256. Large GLB/HDRI binaries hashed
  in manifest, re-pull/rebuild routes in registry notes.

## Ranked next

1. Owner verdict on NPC quality + water band; fix named defects only.
2. GPU Forward+ pass: volumetric fog, FFT ocean executed, real fps,
   restore full tree/prop density + glow.
3. True skeletal rigs for hero fauna (hippo/elephant/tapir) to
   replace vertex-gait; Mars/Kevin colour + skeletal talk/walk.
