# God Molecule — procedural rectangles/squares + flat fauna/flora audit (Dec 23, 2026)

**Verdict: NOT clean.** The world proofs still read procedural in plain sight.
The single worst offenders, visible in every planet/universe frame, are the
brown Door Tender box slab, the diagonal god-ray bands, the flat water band,
the primitive tan grazer, and the sphere-and-cone NPCs. The flora-fauna layer
adds real 3D animal bodies on top, but they are mostly static, flat-coloured
and unrigged, and it does **not** remove any Lane E rectangle underneath.

Labeled image (circular pins only — **no square crop windows, no rectangle
outlines**, full 16:9 frames):
`god-molecule-procedural-rectangles-flat-audit-dec23-labeled.jpg`

## What was eye-checked

- `god-molecule-worlds-laneE-dec23-proof.mp4` — 8.17 s, 854×480, 49 frames.
  Frames pulled at 1 fps and eye-checked: t≈0 Luph-73, t≈1 Thokaor-23,
  t≈2 Lukaph-62, t≈3 Nightmare draft universe, t≈4–7 Gaussian-splat dive.
  Plus Lane E contact, universes contact, LOD/side-by-side sheets.
- `god-molecule-flora-fauna-dec23.mp4` — 9 s, 6 planets. Frames at 1 fps
  eye-checked (Luph-73 ×2, Simidr-19, Thokaor-23 ×2, Ylaeio-2, Lukaph-62 ×2,
  Ekmi-9), plus flora-fauna contact and 48-model creatures contact.
- Code/registry cross-check: `god-molecule-worlds-laneE-dec23/project/main.gd`
  + `shaft/mist/water.gdshader`, `registry/WORLD_SAVES_REGISTRY_DEC23.json`,
  `god-molecule-flora-fauna-dec23/FLORA_FAUNA_REGISTRY_DEC23.json` (41 species,
  277 fauna + 360 flora instances across 6 planets, 36 Spore composites).

Pin numbers below match the labeled image.

## A. Procedural rectangles / squares / flat bands in the world

| # | Item (count) | Where it shows | Why it is procedural (code) | Upgrade replacement |
|---|---|---|---|---|
| 4 | **Door Tender — plain brown vertical slab** (×1, every planet + every draft universe) | Left of frame, all frames A/B/C; red slab in Nightmare. Eye/knob are on the far side, so camera sees a blank board; duty plaque truncated behind trees | `BoxMesh 1.25×2.5×0.22`, flat `_mat(Color(0.42,0.26,0.15))`, no texture (`main.gd _build_npcs`, i==2, pos −15,0,1) | Modelled living door at house/waiter standard: frame, bevelled panels, hinges, wood PBR (albedo/normal/rough), eye-knocker + brass knob on camera side, feet/arms, idle sway; LOD0/1/2. Duty carved/painted on the door, not a floating plaque |
| 2 | **God-ray shafts — diagonal translucent bands with straight edges** (×8) | Slanting stripes across sky **and** ground in every frame; hardest in Angelic/Oasis/Nightmare; bottom ends visibly terminate mid-ground | `CylinderMesh` cones (r 0.55→2.1, h 30) + additive `shaft.gdshader`; report itself admits "shafts read as visible wedges in stills" | Real volumetric fog + sun shafts (Forward+/GPU), or remove. No visible cone geometry; shafts only where canopy occludes sun, soft depth fade, no straight silhouette, no ground termination line |
| 3 | **Water — flat coloured band + ruler-straight horizon** (×1) | Cyan (Luph/Ylaeio/Ekmi), violet (Thokaor), pink (Lukaph/Desires), purple-grey (Nightmare) strip behind tree line; no wave silhouette, shore foam ring does not break it | `PlaneMesh 700×700`, 96×96 subdiv, Gerstner shader only; FFT ocean NOT executed (no Vulkan ICD); foam is a radial `smoothstep` ring in shader | FFT/Gerstner ocean with normal detail, depth-based shore foam following actual terrain contour, refraction, horizon haze blend into sky; per-planet colour from registry kept. Gate: no straight horizon line at proof camera |
| 11 | **Mist patches — pale rectangular slabs lying on ground/trees** (×16) | Light diagonal/horizontal patches over clearing (clearest flora-fauna Thokaor frame, left-centre; pin 11 panel A) | `PlaneMesh` squares 22–44 m, radial-falloff `mist.gdshader` — shader hides corners at glancing angles only; edges read when patch crosses dark trees | Volumetric/height fog, or many small soft billboard puffs with noise alpha and depth fade; never one 22–44 m square. Gate: no straight patch edge against trees |
| 9 | **Butterfly wings — solid-colour rectangles** (30 butterflies = 60 wing planes) | Tiny orange/yellow/purple/blue squares scattered at flower height; unmistakable in Nightmare (yellow/orange/purple chips, panel C) and bottom-left panel A | `PlaneMesh 0.42×0.34`, flat `_mat` colour, cull-disabled (`_build_fauna`) | Shaped wing alpha texture (real wing silhouette + veins/pattern, alpha-scissor), slight camber/bend, body with head/antennae/legs; or instanced real butterfly model (already held in flora-fauna registry) with flap rig. Far LOD = shaped impostor, never a rectangle |
| 9 | **Dragonfly wings — translucent rectangles** (24 × 4 = 96 planes) | Small clear chips over shore/clearing; less visible than butterflies only because alpha 0.35 | `PlaneMesh 0.55×0.14` ×4, flat translucent material | Shaped veined wing alpha cards, iridescent shader, segmented abdomen/thorax/head with compound eyes; blur-disc only at speed with radial alpha |
| 9 | **Falling leaves — flat diamond chips** (×36) | Green/yellow flat chips mid-air and at frame edges | 4-vertex diamond `ArrayMesh`, unshaded solid `Color(0.45,0.55,0.18)` (`_build_leaves`) | Leaf-shaped alpha texture matching planet flora, double-sided PBR-ish shading, bend/twist in shader, colour variation per planet |
| — | **Rain streaks — tiny box sticks** (650–900 particles; rain planets) | Fine vertical dashes, subtle at 854 px but geometric on zoom | Rain = `BoxMesh 0.018×0.42×0.018` particle mesh; snow/dust/ash = low-poly spheres | Camera-facing streak sprites with soft alpha + motion stretch, splash rings on ground/water; snow/dust soft round sprites, not faceted spheres |
| — | **Ground island — 280×280 m square heightfield, tiled texture** (×1) | Whole clearing: repeating grass/rock tiling, flat colour wash per planet (yellow Simidr, orange Lukaph, red Desires, neon Mad), shore is a smooth ring, no paths/rocks detail at Kevin scale | Procedural `ArrayMesh` heightfield 128×128 + 1k grass/rock PBR tinted per planet (`_ground_mesh`, `ground.gdshader`) | Sculpted/seeded terrain with multi-layer splat PBR (grass/dirt/rock/sand/wet shore), macro variation + detail normals to kill tiling, scattered real rocks/props breaking the ring; keep registry palette as tint, not flat wash |
| 8 | **Fern/grass alpha-card stars** (fern ×160, grass ×210, rock ×65, dead trunk ×8 = 443 props) | Dark spiky star/X silhouettes stamped on ground everywhere; no thickness, identical stamp repeated | Scanned CC0 GLBs (`fern_02`, `grass_medium_01`) decimated; foliage is alpha cards — real source, flat read at proof camera, one species each | 3–5 species per planet from registry flora, denser clumping with scale/rotation/hue variance, wind sway, alpha-scissor + normal detail, LOD fade (not hard cull); near-camera hero plants fully modelled |
| 10 | **Island trees — one species, dark alpha canopy blobs** (×544: LOD0 34 / LOD1 170 / LOD2 340) | Uniform dark tree ring on every planet; far LOD2 canopy = flat blob, trunk hair-thin; same silhouette 544 times | Single `island_tree_02` GLB, 3 LODs, canopy tinted per planet (`_scatter_trees`) | Per-planet tree set (registry flora: quiver tree, pachira, shrub… + scanned CC0), trunk/canopy PBR, canopy alpha with depth, LOD cross-fade, silhouette variety; far impostors shaped, never blob cards |
| 1 | **HUD text block** (presentation, not world) | 5 lines top-left covering sky + Mars heads in every frame; flora-fauna line runs off right edge ("…F b") at 854 px | `Label` HUD, font 19, no wrap/background (`_update_hud`) | Proof renders HUD-off (telemetry in caption/report); in-game HUD small, wrapped, safe-area. Never let HUD cover Mars/Kevin in proof |
| — | **Splat-dive white square outline marker** (t≈5 s, Kevin-house level) | Literal white square outline floating right of centre in blue point cloud | Dive UI/marker drawn over CPU splat preview | Remove marker or use circular reticle; true rasterizer (Spark/gsplat) per Lane E ranked-next #4 |
| — | **Splat-dive dotted rectangular slab** (t≈6 s, inside-Kevin-head level) + straight-line lattice/hexagon outlines (t≈7 s) | Teal dotted bar bottom-right; wireframe triangles/hexagons | CPU preview renderer, point discs, concept-lattice line geometry — labelled honestly in report, still flat/procedural on screen | Real splat rasterizer + modelled lattice; no line-art geometry in final cut |
| 14 | **Creatures-contact stage** (presentation only) | Huge flat green trapezoid plane + blue sky band, 48 models tiny, name labels overlapping/illegible (panel D) | Inspect-render stage, not a planet | Neutral studio backdrop, models large in frame in batches, name under each panel, front/side/back — same proof standard as roster candidates |
| — | Contact-sheet black title bars / empty black panel (universes sheet) | Presentation only | Sheet layout | Caption under panels; no empty panels. Not a world defect |

**Not counted:** 3× `BoxOccluder3D` (invisible, culling only — correct use of
boxes); Mars floating head + double-head feature and Kevin (owner material,
blue/small in proof is a known inherited defect, not a rectangle); HDRI sky
(real CC0, though shaft bands stripe across it).

**Draft universes (empty/liminal/nightmare/angelic/oasis/desires/mad):**
same geometry re-tinted only — Door slab, grazer, Bell disc, shafts, water
band and coloured chips appear in all seven, including "The Empty". Tint is
not a universe. Each needs its own geometry/props/fauna pass or stays draft.

## B. Flat procedural animals / fauna (Lane E layer — still under flora-fauna)

All built in `main.gd` from `_ball()` SphereMesh + CylinderMesh + PlaneMesh
with flat `_mat()` colours. No texture, no rig, no species identity.

| Item (count) | Where / read | Why flat | Upgrade replacement |
|---|---|---|---|
| **Grazers ×12** (pin 7) | Foreground tan animal every frame; from rear reads headless — sphere rump, 4 stick cylinder legs, no ears/muzzle/eyes visible, no fur | Sphere body (0.95×0.85×1.7) + sphere head + cylinder legs/tail, 2 flat hide colours; legs never move, only head-bob | Rigged quadruped per planet (deer/argali/zebra-class real models already in flora-fauna registry), PBR hide, gait cycle + graze IK, ears/tail anim, herd variance, LOD0/1/2 + shaped impostor. Delete primitive herd once real herd is in — do not stack both |
| **Birds ×18** | Tiny dark dashes in sky; no head/tail/feather read | 2 single-triangle wings + stretched sphere, unshaded near-black | Rigged bird (eagle/blue-jay/hornbill/owl/parrot models held) with feather alpha cards, flap+glide cycle, per-planet species; far LOD shaped silhouette |
| **Butterflies ×30 / dragonflies ×24** | See rectangles #9 above | Rectangle wing planes + sphere body | Shaped alpha wings / real models (butterfly + bee + mantis held), segmented bodies |
| **Beetles ×20** | Dark ovals on ground; no legs, elytra split or antennae | 2 spheres, glossy flat material; "scuttle" is a bob | Real dung-beetle model (held) or modelled beetle: elytra, 6 articulated legs, antennae, PBR shell; leg-cycle anim |
| **Pollen/firefly motes ×90** | Yellow dots; acceptable as motes, faceted on zoom | 6-segment emissive spheres | Soft additive sprites with radial falloff, size attenuation |
| **NPCs ×4** (pins 4/5/6): Rain Carrier, Lantern Keeper, Door Tender, Bell Cousin | Pink cone-cap disc on blue droplet (Rain), yellow sphere+cone (Lantern, mostly off-frame right), brown slab (Door), yellow flattened sphere on grey cylinder disc reading as hat/UFO (Bell) | All `_ball` spheres + `CylinderMesh` cones/discs, flat colours, billboard `Label3D` duty plaques floating/truncated | Sculpt/model each at living-house/vulture-waiter standard (that style language, real geometry): droplet body with refraction + bucket, lantern cage + glass + flame, modelled door (above), cast-metal bell with clapper/rope; duty printed/carved on body; bob/sway kept, add blink/gesture. LOD + distance fade |

## C. Flora-fauna layer — real models, still flat reads

Real 3D bodies (48 GLBs: 41 fauna species + 7 Poly Haven flora), so these are
**not** procedural primitives — but eye-check + registry say they still read
flat, and must not be called finished fauna:

- **Static, unrigged, flat-coloured:** Mint.gg CC0 bodies (hippo, elephant,
  giraffe, zebra, deer, argali, tapir, wallaroo, cheetah, mountain lion,
  jackal, wolf, bear, crocodile, python, frog, penguin, ostrich, eagle,
  blue jay, hornbill, owl, clownfish, goldfish, dunkleosteus, mosasaurus,
  plesiosaur, butterfly, bee, dung beetle, scorpion, tarantula, snail,
  orchid mantis) + Smithsonian blue crab/mantis shrimp. Decimated ~6k tris,
  cartoon flat colour, **no leg articulation** — gait is whole-body
  bob/roll/pitch (registry `honest_limits`). Pin 12: tapir/hippo read as
  smooth toys. Upgrade: rig + gait per body plan (quadruped/bird/fish/bug),
  PBR skin/fur/feather detail, eye shine, LOD chain; only fox (rigged) and
  horse/flamingo/stork/parrot (morph) animate from source today.
- **White/flat-silhouette reads in creatures contact (pin 15):** stork
  (white flat bird shape), mantis shrimp (white slab), orchid mantis (white),
  parrot (tiny green star), horse (flat brown side profile), goldfish/eagle
  (flat T/profile), shrub (dotted line), dandelion/pachira aquatics (dots) —
  tint/material/scale failures, several flora near-invisible. Upgrade:
  per-model material fix + scale audit, re-shoot contact large with names.
- **Spore composites ×36** (6/planet, pin 13): real body + 2 appendage species
  at sockets + hue tint — blue hippo-type body reads toy-like; appendages
  unblended at socket. Upgrade: blend/skirt geometry at sockets, matched PBR,
  genome-driven proportions, rig inherited from body plan.
- **Aquatic species placement:** clownfish/goldfish/dunkleosteus/mosasaurus/
  plesiosaur/mantis shrimp/blue crab in rosters (e.g. Luph-73 clownfish ×6,
  goldfish ×5) — must be verified swimming in water volume, not grounded on
  the clearing; proof camera is too high/far to confirm. Gate on close shot.
- **Flora ×360 instances** (pachira, calathea, anthurium, shrub, dandelion,
  quiver tree, crystalline iceplant per planet): real Poly Haven models but
  tiny at proof camera, no sway, single-species stamps like Lane E props.
  Upgrade: scale/density per registry, wind sway from `flora_sway_hz`,
  per-planet sets, near hero specimens.
- **Scale/camera:** creatures small at r=33/+15 m proof camera; several
  planets' fauna barely identifiable. Proof needs close fauna shots, not
  only the wide clearing.

## D. Ranked fix order

1. **Door Tender slab + NPC primitive set** — modelled house/waiter-standard
   inhabitants; kills the worst rectangle in every frame.
2. **God-ray cones + mist squares out** — volumetric fog/shafts or nothing;
   no straight-edged atmosphere geometry.
3. **Primitive grazer/bird/beetle/butterfly/dragonfly layer deleted** once
   rigged real-model fauna replaces it (never both herds stacked).
4. **Water horizon + shore** — FFT/detail normals, terrain-following foam,
   horizon haze; no flat band.
5. **Wing/leaf shaped alpha** — no PlaneMesh rectangle visible at any LOD.
6. **Tree/fern/grass variety + LOD fade** — per-planet species, no single
   stamp 544/210/160 times, no hard cull pop.
7. **Flora-fauna rig/PBR pass** — leg articulation, material fixes for
   white/flat models, aquatic placement proof, close-up proof shots.
8. **Proof hygiene** — HUD off in proof renders, creatures contact re-shot
   large with names, splat marker removed, universes get real geometry or
   stay labelled draft.

Gate for re-proof: zero visible BoxMesh/PlaneMesh rectangles, zero
sphere-and-cylinder animals, silhouette check at proof camera + one close
shot per fauna/flora class, side-by-side against this audit's panels.
