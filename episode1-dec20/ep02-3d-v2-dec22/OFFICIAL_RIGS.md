# God Molecule Ep2 OFFICIAL RIGS registry (Dec 22, 2026)

Owner verdict Dec 22, 2026: the living restaurant house and the vulture
waiter look cool. Keep that quality. Save those rigs as the OFFICIAL
rigs until the owner says upgrade them. No agent upgrades, replaces,
redraws, simplifies, reframes-flat, or "improves" either rig on its
own call. An upgrade happens only when the owner says so, and then it
is built on top of / measured against these official rigs, never below
them (side-by-side gate vs this quality before showing).

Companion permanent laws from the same owner pass:

- Square crop / invisible crop window is PERMANENTLY BANNED, everywhere.
  Clean alpha only. Enforced by `gate_no_square_crop.py` in this folder
  (alpha > 10 must clear every edge by >= 20 px, configurable). Run it
  on every alpha plate/loop before compositing or showing proof.
- Mars in the corner: floating head, clean alpha, circular faded
  gradient / ombre falloff, distant. Never a square/rectangular
  window, never a fade box, never a body. Second large Mars head is a
  FEATURE (dimensional thought projection), never removed.
- Layering is depth occlusion: nearer layers occlude farther ones in
  true z-order; nothing pasted flat over the scene in a crop box.

Source of counts/descriptions: `props/REPORT.md` (same text in
`pack/REPORT.md`), cross-checked against `props/inventory.json`.
Hashes below were computed Dec 22 from the files on disk and match
`props/MANIFEST.sha256`. Paths are relative to
`~/workspace/god-molecule-ep02-3d-dec22/`.

Build provenance (REPORT.md): Blender 4.0.2 headless, Eevee, AgX,
`props/build_props.py` + facing fix `props/fixup_facing.py`. Front of
every prop faces -Y. Loops: 48 frames @ 24 fps, key at f49 == f1,
alpha PNG sequence 854x480 + VP9 alpha WebM (`alpha_mode=1`). GLBs
carry the animations (many separate actions, one per animated object).
Per-prop .blend files include the stage collection.
`props/ep02-props-master.blend` holds all props + stage
(lights/camera/ground), 39,652,120 bytes,
sha256 `dbfbdc2ad9ab53937485d720d43ef4518f10825cc08037d1916960b6431ae181`.

## OFFICIAL RIG 1: living restaurant house

Status: **OFFICIAL, quality locked, do not upgrade until owner says.**

What it is (REPORT.md): full house depth, siding planks all sides,
corner posts, stone foundation, shingled roof, ridge, chimney + smoke
puffs, gable trim; mouth sign with lips/cavity/upper teeth and
animated jaw + tongue; window eyes (eyeball/iris/pupil/glint, blinking
lids, pupils look around); brows; flower boxes; hinged arched door
with glow/knob/planks; striped awning; lanterns; steps; glowing side
windows with mullions; MENU A-board.

- Objects / meshes / verts: 171 objects, 165 meshes, 10,660 verts.
- Blend: `props/living-restaurant.blend`, 5,651,772 bytes,
  sha256 `5d8d61fc297203c7a2059010fdbc96b6f6639208dc7bf3914c35d85ebc477b4e`
- GLB: `props/living-restaurant.glb`, 869,976 bytes,
  sha256 `be8ee0dc16ac6402b6c7bb21cece13b33cf158da21b96b68286362851e9a6a4d`
- Animation loop: `props/anim/living-restaurant-loop/` 48 PNG frames
  (854x480 alpha) + `props/anim/living-restaurant-loop-alpha.webm`.
  Motion: breathing scale, blink, pupil look, jaw chomp, door sway,
  smoke rise. 2 s loop at 24 fps.
- Stills: `props/living-restaurant-preview.png`,
  `props/living-restaurant-preview-side.png` (side depth proof),
  `props/living-restaurant-alpha.png`.
- Timeline: chunk2 seg9-15, chunk3 seg1-5, chunk5 seg4 (scaled down
  for the eaten beat; shrink baked into the 3D sequence).
- Known framing defect, NOT a rig defect: the old 854x480 loop framing
  touches top and bottom edges (alpha bbox y 0..480 on all 48 frames,
  MENU board bottom slightly cropped per REPORT.md). The rig itself is
  official and unchanged; the fix is camera/framing in the square-crop
  rerender pass (pull back so alpha clears every edge >= 20 px), then
  `gate_no_square_crop.py` must PASS before compositing. Do not "fix"
  this by shrinking/redrawing the house.

## OFFICIAL RIG 2: vulture waiter

Status: **OFFICIAL, quality locked, do not upgrade until owner says.**

What it is (REPORT.md): bald wrinkled head, brow ridges, eyes with
blinking lids, hooked two-part beak + cere/nostrils, animated jaw +
tongue, wattle, segmented neck, ruff ring of fluff + points, red
bowtie (pulsing), shirt/vest/lapels/buttons, layered body feathers,
wings with coverts + primaries (left hangs, right raised), tail fan,
scaly legs/feet/claws, tray with cloche + steam, duty plaque with
extruded 3D text I SERVE WHO WAITS.

- Objects / meshes / verts: 218 objects, 211 meshes, 40,098 verts.
- Blend: `props/vulture-waiter.blend`, 9,346,340 bytes,
  sha256 `ce725a19d21816b825eabd0a9ae8a9735acc0b64a8e13bc2b7b1ea614c4631ab`
- GLB: `props/vulture-waiter.glb`, 1,921,388 bytes,
  sha256 `4ba9746249a648c780880d62ed17ca9e24f2ca69c43b3e45e8d026db781ffc74`
- Animation loop: `props/anim/vulture-waiter-loop/` 48 PNG frames
  (854x480 alpha) + `props/anim/vulture-waiter-loop-alpha.webm`.
  Motion: bob, head tilt/nod, jaw talk, blink, wing sway, tray bob.
  2 s loop at 24 fps.
- Stills: `props/vulture-waiter-preview.png`,
  `props/vulture-waiter-preview-side.png`,
  `props/vulture-waiter-alpha.png`.
- Timeline: chunk2 seg14-15, chunk3 seg0-4. Full 3D in every
  occurrence, no flat fallback (owner hard rule; `integration/`
  preflight gate enforces the 18 waiter+restaurant occurrences).
- Voice: waiter lines W2-01..04 are silent subtitle cards; whose
  voice speaks them is still the owner's call (see
  REMAINING_BATCHES.md). The rig's jaw-talk loop is already animated;
  lip-sync to a chosen voice is a later pass, not a rig change.
- Named eye-check notes in REPORT.md (spiky primary feathers, tray
  floats at the wingtip rather than gripped) are recorded, not acted
  on: the owner said the waiter looks cool and to keep the quality, so
  these stay as-is until he orders an upgrade.

## Other Ep2 props: status (built 3D, not owner-locked official)

All seven props below are real 3D builds with blend + GLB + alpha loop,
replacing the flat overlays named as defects in the Dec 21 chunk pack.
Only house + waiter carry the owner's OFFICIAL lock; the rest may be
upgraded in the normal exact-upgrade way (never flatter than the
before plate, side-by-side gate), and none may ever be presented with
a square crop.

### Desert sandwich mirage
Layered 3D sandwich (crust/crumb bread dome, sesame, lettuce ruffle,
tomato slices with seeds, drooping cheese sheet, meat folds, onion
rings, pickles), toothpick + olive, wavy DESERT SANDWICH flag with
extruded 3D text, sand pile/grains, transparent heat-shimmer mirage
duplicate + shimmer tubes. 211 objects, 209 meshes, 33,159 verts.
Loop 24 frames (step 2 of the 48f cycle; play 12 fps or frame-double):
mirage bob. Timeline: chunk2 seg1-2, chunk5 seg5.
- Blend `props/sandwich-mirage.blend` 8,426,208 B
  sha256 `88a95b291b7934cc41b3619140af67c370d3f4cb005ae1a429f3f24f088d8f1c`
- GLB `props/sandwich-mirage.glb` 1,670,956 B
  sha256 `aa79d34cfe372538dab95481c962d2064d22c75d372f4c3bca55af679aef0d10`
- Loop `props/anim/sandwich-mirage-loop/` (24f) +
  `props/anim/sandwich-mirage-loop-alpha.webm`;
  stills `sandwich-mirage-preview.png`, `-preview-side.png`.

### Kevin farm
Barn (planks, X doors, loft, glowing forehead-symbol brand), silo,
fences + gate, furrows, crop rows, hay bales, crates, scarecrow, and
21 instances of the actual held Kevin mesh (rows 5/7/9), no sprites,
no copy-paste crop bubbles. 335 objects, 332 meshes, 569,080 verts
total incl. instanced Kevins. Loop 24 frames (step 2): phase-varied
chant bob/rock. Timeline: chunk3 seg7-13, chunk4 seg0-4, chunk5 seg3.
- Blend `props/kevin-farm.blend` 17,086,544 B
  sha256 `0de7b61010a58f6ba4b96c61cd18ed00e1e336a9a5162a296496ce425733cc19`
- GLB `props/kevin-farm.glb` 6,077,028 B
  sha256 `b65f68b1beda0c91dad8661c4fdde64501fd660fcf15bdf76f6bcffd5c50b694`
- Loop `props/anim/kevin-farm-loop/` (24f) +
  `props/anim/kevin-farm-loop-alpha.webm`; still `kevin-farm-preview.png`.
- Open item: farm Kevins are the held mesh in static pose (armature
  removed for instancing), bob/rock only, no chant mouth or arm
  movement. Chant animation is owed (REMAINING_BATCHES.md).

### Concept of food
Glowing lips/cavity/teeth/tongue, steam spirals, atoms with bonds +
electron orbit rings, molecule umbrella canopy with ribs, sparkles.
93 objects, 90 meshes, 9,420 verts. Loop 24 frames (step 2): pulse,
atoms rotate, umbrella bob. Timeline: chunk5 seg0-5/8/10.
- Blend `props/concept-of-food.blend` 5,109,252 B
  sha256 `aa7fc7eabad924faf1f473906c87ad736d2da33251f6e00772e484edba1ff406`
- GLB `props/concept-of-food.glb` 565,072 B
  sha256 `2e0513cdecc8b4abd0b7cfc1d625992acd947c756407a1178df76325a864163e`
- Loop `props/anim/concept-of-food-loop/` (24f) +
  `props/anim/concept-of-food-loop-alpha.webm`;
  still `concept-of-food-preview.png`.

### Service bell
Full 3D (owner Dec 22): metal dome + groove/rim, chrome plate, base,
red button (press + dome squash twice per loop), 3 expanding fading
ring waves. 15 objects, 12 meshes, 4,432 verts. Loop 48 frames.
Timeline: chunk4 seg10, chunk5 seg10-11, chunk6 seg0/3/5-6.
- Blend `props/service-bell.blend` 4,144,500 B
  sha256 `1f2e60e5f6885b32f09519cbd3ace490fedf86efa7a47f59bcdbddb634c54ea1`
- GLB `props/service-bell.glb` 200,224 B
  sha256 `6590b4d0efcb6da13f3779cad2e733582cb6698a588567917fab071b886c65fe`
- Loop `props/anim/service-bell-loop/` (48f) +
  `props/anim/service-bell-loop-alpha.webm`;
  stills `service-bell-preview.png`, `-preview-side.png`,
  `service-bell-alpha.png`.

### Mars head (corner)
Held `mars_skel.glb` floating head, 2 objects, 1 mesh, 22,991 verts,
clean alpha, no square crop anywhere. Loop 48 frames: bob + tilt.
Replaces the corner thought square in every wide shot. Presentation
law: corner, distant, circular faded gradient / ombre falloff, clean
alpha; second large head stays as the thought-projection feature.
- Blend `props/mars-head.blend` 11,090,312 B
  sha256 `e575d9caf46f1eebe7b1f5f32374812ce6eb0c053ddf8529b0662f7e522a81ce`
- GLB `props/mars-head.glb` 3,794,324 B
  sha256 `b4fb3fa839b3339ec80ec0c072e3c37628506c3b6eb81dbc744669204aef30c2`
- Loop `props/anim/mars-head-loop/` (48f) +
  `props/anim/mars-head-loop-alpha.webm`;
  stills `mars-head-preview.png`, `mars-head-alpha.png`.
- Gate proof: all 48 loop frames PASS `gate_no_square_crop.py`
  (smallest margin 76 px, top, frame_0022-0024).

### Kevin (character rig, pre-existing lock)
`static_v6_approved` is the ONLY approved Kevin rig (owner lock,
Dec 20). Held mesh 25,741 verts (`kevin_skel.glb`); approved rig home
`~/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved/`.
Kevin voice is Kokoro `am_michael` APPROVED and done for Ep2
(K2-01..21 + chant). Mars is always the owner's own recordings, never
TTS. Rhubarb lip plate for Kevin is owed (REMAINING_BATCHES.md); it is
applied by re-rendering Kevin from this rig with cue curves, never by
pasting a mouth on baked plates.

## Square-crop gate (permanent)

`gate_no_square_crop.py` (this folder): takes PNG files/dirs
(recursive), `--margin` (default 20) and `--alpha-threshold`
(default 10). Prints per-file size, alpha bbox and margins; FAILS
(exit 1) on no-alpha, fully transparent, edge-touching, or margin
below the minimum on any side; exit 0 only when every file is clean;
exit 2 on no files/usage error.

Proven Dec 22 on the old loops:
- `props/anim/living-restaurant-loop` (old framing): 0 pass / 48 fail,
  exit 1. Every frame bbox y 0..480, top=0, bottom=0. Correct: this is
  exactly the banned crop the rerender pass must remove by reframing,
  not by touching the official rig.
- `props/anim/mars-head-loop`: 48 pass / 0 fail, exit 0. Bboxes about
  (298..303, 76..106, 568..572, 332..367), smallest margin 76 px.

No alpha plate, loop, corner Mars, thought head, or prop composite is
shown or landed without this gate passing. A gate failure is fixed by
reframing/re-rendering with clean alpha, never by feathering a
rectangle or hiding the crop.
