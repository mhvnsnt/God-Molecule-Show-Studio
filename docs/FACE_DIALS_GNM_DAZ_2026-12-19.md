# Face dials — GNM / DAZ-standard / Mars interior head (Dec 19 2026)

Owner order 15:03 CST: Google GNM + top-level face systems; nostril
flare/widen/open/extend, microexpressions, eyebrow lift, dials/keys;
DAZ Genesis/Genesis 9 dial standards; Tripo statue → DAZ-level real model
with brain cavity, skull, bones, hair movement, brain inside — actual
world/universe inside his head, Kevin living there, not a shell.

## Wired this wave
- Mars mesh shape keys added (`promo/redo-real3d-dec19/face_dials.py`,
  measured regions on Mars geometry, Gaussian falloff, max displacement
  10.7–18.1mm): nostrilFlare_L/R, browLift_L/R, browFurrow, noseWrinkle,
  cheekRaise_L/R, chinRaise — on top of existing blink_L/R, AA/OH/EE/MM,
  smile, tongue keys. Driven in promo v3 performance: brow lift on
  surprise, nostril flare + brow furrow + nose wrinkle on fears beat,
  cheek raise on smile beats.
- Google GNM v4 (Apache-2.0, HF google/gnm-v4): parametric head,
  identity/expression/pose disentangled, skin/eyes/teeth/gums/tongue;
  OpenXR variant 68 named blendshapes. Weights + dial registry + proof
  renders land under `face/gnm/` (see that README for hashes/names).
- DAZ Genesis 9 dial standard: held morphlib in XXXSL repos
  (genesis9_morphlib.glb) is the dial-taxonomy reference (per-region
  named dials, L/R split, 0..1 range); Mars dial names follow it.
  DAZ assets themselves are not copied into this repo.
- Interior head: Z-Anatomy (CC-BY-SA) skull/brain anatomy source +
  GNM internal anatomy (eyes/teeth/tongue) + existing nested splat
  world = Kevin's interior world. Interior proof + source/license in
  `face/interior/` (see README). Full skull/brain fitted inside Mars
  cranium with Kevin-scale interior set is the next build wave; this
  wave lands sources, registry, and proof, honestly labelled.

## Board
Face dials: 7 keys → 16 keys on Mars. GNM wired as reference/fitting
system. Interior head: sources landed, fitted interior set next.
Promo v3: clean title only, no-meta-text gate PASS.
