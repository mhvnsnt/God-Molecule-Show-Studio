# God Molecule — animals walking backward FIXED + HQ quality upgrade (Dec 23, 2026)

**NOT APPROVED — owner verdict pending.** Signed: Muse Fringe.
Base = procedural-fix pack (PR #138). Episode 1 untouched, Kevin
static_v6_approved unchanged, Mars floating head + double-head feature
kept, planet colours DEFAULT regular (noncanonical only key C),
0 GTA/NMS files held/used/claimed.

## Root cause (measured, not guessed)

Every animal model's head points native **+Z** in Godot space
(probe renders: red sphere at +Z end, blue at −Z; heads at red for
all 36 mover species — sole exception low-poly-butterfly, head −Z).
Old movement code assumed Godot-convention −Z forward:

- grazers + crawlers: `node.rotation.y = heading + PI` while velocity
  `dir = (sin heading, 0, cos heading)` → head exactly opposite travel.
- birds: `look_at(pos + vel)` points −Z along velocity → head (+Z)
  exactly opposite travel.
- dragonflies `rotation.y = t*1.7 + phase` and butterflies/bees
  `rotation.y = sin(...) * 1.2`: spin unrelated to velocity.

Not the GLB quaternion/rotation_euler issue: these are plain Node3D
roots and rotation writes took effect — with the wrong sign.

## Fix

- `yaw = atan2(dir.x, dir.z) + FORWARD_OFFSET[species]` (offset 0 for
  +Z heads, PI for butterfly), applied to grazers, crawlers, birds
  (with pitch/bank), dragonflies and butterflies/bees (yaw from the
  analytic derivative of their flight paths).
- Legacy mode (`--legacy-facing`) reproduces the old backward walk +
  flat material for the BEFORE segment/stills only.

## Gate: facing · velocity per animal per moving frame, 900 frames

- BEFORE (old formula): worst min dot **−1.000**, mean −1.000 for all
  heading/look_at species; dragonfly/bee/butterfly mean ≈ 0 (spin).
- AFTER: worst min dot **0.9999998**, every one of 36 species
  min ≥ 0.999999 (law = 1). Files: `proof/gate/facing_gate_*.json`.

## Quality upgrade — current kept, raised in place, better added alongside

- Current animals **kept** (original GLBs untouched on disk as
  fallback). Scene now loads HQ re-prep from the same held CC0
  sources: decimation budget **6k → 15k tris** (blue crab 8k → 20k),
  textures **512 → 1024**. Deer/zebra/wolf sources are genuinely
  low-poly (1.3–2.1k tris, vertex colour) — unchanged, labelled.
- **Added alongside** at HQ: cheetah, mountain lion, wallaroo
  (hop bob), penguin (waddle roll), owl (bird flock), burmese
  python, brown tarantula, desert scorpion (foreground crawlers).
- Material/animation in place: creature shader quality mode adds rim
  sheen, procedural detail breakup, height AO, foot-lift gait curve,
  body bob, head/tail sway; stride frequency matched to ground speed
  (no skating); soft blob contact shadows under every land animal.
- Fox (rig Walk), horse + stork/parrot/flamingo (morph) unchanged
  source animation; static-source bodies still use computed
  diagonal-pair leg swing, labelled honestly.

## Proof

- `god-molecule-animal-facing-dec23.mp4` — BEFORE backward segment,
  then AFTER head-first same herd, new species named in frame, 8 fps
  normal speed (dt = 1/8), CPU llvmpipe, HUD off.
- `god-molecule-animal-facing-dec23-contact.jpg` — same-position
  before/after side-by-side (only facing + quality toggled) + gate.
- `god-molecule-animal-facing-dec23-probe.jpg` — native head
  direction probe (red = +Z).

## Honest limits

- Hippo/crocodile/mantis source models are upright cartoon bodies;
  kept as-is (owner order: keep current), now walking head-first.
- Python source is a coiled pose; it glides as a coil.
- Proof render is CPU 720x405 upscaled; no realtime fps claimed.
- Landing: pack staged locally; git execution-risk check stopped
  repo work in the old clone — needs owner yes for a fresh clone +
  push to mhvnsnt/God-Molecule-Show-Studio main (one batched push).

## Ranked next

1. Owner verdict on facing + HQ look; fix named defects only.
2. True skeletal rigs for hero fauna; GPU Forward+ pass for fps,
   volumetric fog, FFT ocean.
3. Swim set (held clownfish/goldfish/mantis-shrimp) in the water ring.

— Muse Fringe
