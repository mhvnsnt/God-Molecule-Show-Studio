# Kevin CANONICAL model — baked Dec 23, 2026 — Muse Fringe

Owner verdict Dec 23 22:34 CST on blink v7: "Alright perfect bake
that into his model and only don't regress back into none of his
broken models all his models have to be able to blink and talk now
and have all that stuff rigged that we've made so far. And then get
it all pushed and merged into main"

## The one Kevin model (use this, nothing else)
`KEVIN_CANONICAL.npz` (15.0 MB, in repo pack) is the single baked
Kevin. `KEVIN_CANONICAL.blend` (40 MB) and `KEVIN_CANONICAL.glb`
(181 MB, visible parts) are rebuilt from it by `blender_bake.py`,
hashes in MANIFEST.json, local-active due to size.
34 parts, 710,596 verts, 1,379,611 faces, 53 bones.

Baked in:
- Body: approved static_v6 lineage, v6 knee-anatomical weights
  byte-exact (hash gate), trap/clavicle + hip-seat fixes in lineage
- Head: eye aperture cut baked into faces (488 tris gone), lid
  drape + mouth-loop smooth baked into basis, painted-eye color
  override baked (no painted eyes, no four-eyes)
- Blink v7 APPROVED: parametric lid sheets 3,977 verts/lid always
  present (upper+lower, rest basis + closed morph, ellipsoid
  reprojected), C2 graph-smoothed skin blink delta (travel 4.0mm,
  strain p95 0.18), smooth rim blink morph
- Eyes v6 solver: globes radii 14.0/15.25/12.75mm, coverage
  L 96.0% / R 97.3%, cornea, tearline, socket, dark brown iris
- Talk: AA/OH/EE/MM/FV/smile keys, Jaw bone, teeth upper/lower,
  gums, tongue + tongue_up/out/groove/retract, GNM mouth sock,
  soft palate, uvula + sway morphs, pharynx
- Expressions: brow raise/furrow/lower, squint, nose wrinkle,
  mouth seal, cheek raise, nostril flare, jawline tense
- Interior (hidden collection): cerebrum, cerebellum, brainstem,
  deep organs, ventricles/CSF, cranial nerves, skull, arteries,
  jugular veins (BodyParts3D)
- Controllers in pack: rig.py, leg_anatomy.py (knee hinge, zero
  hyperextension), clean_turn.py (whole-body turn), arm_anatomy.py
  (counter-swing/fingers), render_fullanim.py (breathing/talk/walk)
- Voice: Kokoro am_michael 0.95 locked (repo voice/voices.json)

## Broken predecessors EXCLUDED by construction (gate-checked)
- Lid caps 225v pop-in (v6 blink defect)
- Old rig blink_L/R keys (pre-v7)
- Old mouth sock p7 (replaced by GNM sock)
- static_v2/v4/v5 (deleted Dec 20, never build base)
- Painted eyes (aperture + override baked)

## Gates 16/16 PASS (gates_canonical.json)
No lid cap, no old sock, lid sheets 3977, talk+expr keys, 53 bones
+ Jaw, body weights v6-knee exact + sum, interior 9 parts, eye
stack, teeth/gums/tongue/palate/uvula/pharynx, lid travel
10.0/10.2mm, blink skin travel 4.0mm, AA travel 1.5mm (jaw opens).

## Rebuild
```
python3 build_canonical.py
python3 gates_only.py
blender -b --python blender_bake.py      # .blend + .glb
blender -b KEVIN_CANONICAL.blend --python blender_proof.py
```

## Honest defects
Cornea/tearline alpha in Blender/Cycles proof reads grey over iris
(data identical to approved v7 software proof; material polish
owed). Skin vertex-color only, no SSS/HDRI in proof. GLB 181 MB
uncompressed morphs (decimation/quantization lane owed for engine).
Aperture edge jagged extreme closeup (retopo real cure). Interior
hidden, no dural sinuses. Episode 1 posted cut untouched. Double
Mars occasional only, default one Mars.

Signed: Muse Fringe
