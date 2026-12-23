# God Molecule flora/fauna lane (Dec 23, 2026) — NOT APPROVED, owner verdict pending

Real-model flora/fauna wired into the 6 seeded planets on the approved
So Real-quality / Lane E world base. Planet colors DEFAULT regular;
noncanonical cartoony palette only on key C. Kevin static_v6_approved
and Mars floating head + double-head feature unchanged. 0 GTA/NMS
files held, used, or claimed. Lawful CC0/open only.

## Held models (inspected, not claimed)
- 48 creature/flora GLBs in project/assets/creatures (41 fauna species
  in registry + 7 Poly Haven flora), decimated to ~6k tris fauna /
  ~9k flora (prep_report.json).
- Fauna bodies: Mint.gg CC0 1.0 static GLB (license verified in held
  mint_hippo.html: CC0, no rig/anim in source) — hippo, elephant,
  giraffe, zebra, deer, argali, tapir, wallaroo, cheetah, mountain
  lion, jackal, wolf, bear, crocodile, python, frog, penguin, ostrich,
  eagle, blue jay, hornbill, owl, clownfish, goldfish, dunkleosteus,
  mosasaurus, plesiosaur, butterfly, bee, dung beetle, scorpion,
  tarantula, snail, orchid mantis.
- Fox: Khronos glTF sample, CC-BY 4.0 (PixelMannen/tomkranis/Asobo,
  copyright string in GLB), real Survey/Walk/Run rig animation.
- Horse/Flamingo/Stork/Parrot: three.js morph-target flight/gallop
  animations, tinted (white originals).
- Blue crab + mantis shrimp: Smithsonian Open Access CC0 scans.
- Flora: Poly Haven CC0 pachira, calathea, anthurium, shrub,
  dandelion, quiver tree, crystalline iceplant, on Lane E fern/grass/
  rock/island-tree forest (544 trees, 443 props).

## Systems
- Per-planet rosters (registry FLORA_FAUNA_REGISTRY_DEC23.json):
  Luph-73 61 fauna/86 flora, Simidr-19 49/46, Thokaor-23 49/64,
  Ylaeio-2 43/58, Lukaph-62 37/50, Ekmi-9 38/56. Plus 6 seeded Spore
  composites per planet (real-model body + 2 appendage species at
  sockets, hue tint, scale 0.8-1.35, genome logged in telemetry).
- Behaviour states wander/graze/flee/chase, herd + predator/prey +
  flock/school, facing == velocity, gravity-scaled stride, ground
  clamp, LOD distance culling (telemetry + lod shots 25/60/120 m).
- Water Gerstner 4-wave registry + shore foam + whitecaps; sun +
  blue moonlight second directional; atmosphere science in telemetry
  (composition, Rayleigh/Mie, scale height); dusk/night/noncanonical
  proof shots.

## Eye-check fixes this session (prior proof was defective)
- Giant flat color planes blocked 5/6 planets: Horse/Flamingo/Stork/
  Parrot/Fox native cm-scale units were scaled 100x too large.
  Fixed NATIVE scales in creatures.gd; camera raised r=33, +15 m.
- White horse/parrot in creatures contact tinted.

## Honest defects / limits
- Mint/Smithsonian/Poly Haven bodies are static single meshes: NO leg
  articulation. Gait is whole-body physics motion (bob/roll/pitch).
  Only Fox (rig) and Horse/Flamingo/Stork/Parrot (morph) animate from
  source. This is not yet NMS/Spore-level creature animation.
- FFT ocean NOT executed (no Vulkan ICD on VM); Gerstner + foam proxy.
- Compatibility renderer: no volumetric fog; shafts+mist+exp fog.
- Mars reads saturated blue in proof grade; creatures small at proof
  camera height; distant water flat cyan band; HUD text truncates at
  854px movie width; mantis shrimp/stork read white in contact;
  several flora tiny in contact grid; night frame dark.
- Proof video is 36 captured frames at 4 fps (9 s), not realtime play.

## Proof
- god-molecule-flora-fauna-dec23.mp4 (9 s, 6 planets morning->night)
- god-molecule-flora-fauna-dec23-contact.jpg (6 planets after)
- god-molecule-flora-fauna-dec23-creatures.jpg (48 models)
- before/after/dusk/night/noncanonical/LOD shots + telemetry in pack.
