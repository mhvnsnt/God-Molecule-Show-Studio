# God Molecule brain physics + saved splat Mars variant (Dec 23, 2026)

Candidate NOT APPROVED, pending owner verdict. Floating heads only.
No spine, no neck, no lower body was added to Mars or Peanut, and no
spinal cord below the skull base. Exterior rigs were not touched, so
Mars face/dreads and Peanut mouth cannot have regressed in this pack:
the proof is an interior x-ray only.

## 1. Saved named variant: Mars Gaussian Splat Nested Brain

Variant id `mars-splat-nested-brain-1113883-dec19`, registry entry in
`registry/mars-splat-nested-brain-1113883.json` (also copied into this pack).

- Held world: 1,113,883 Gaussian splats, 5 nested levels: universe/galaxy,
  planet, Mars head with the blue brain inside it, inside Mars head where
  Kevin lives, inside Kevin head, then the God Molecule and the atom.
- Held asset registered in place, not duplicated:
  `workspace/god-molecule-dec19/work/splats.bin`, 35,644,256 bytes.
  Count check: 35,644,256 / 32 bytes per splat = 1,113,883 exactly.
  sha256 e8ca6f9336b67433a0037477b8545a08a67f08ae89fa682409283d1f51aac211.
- Dec 23 explained cut (splat-explained lane) is the labeled normal-speed
  explainer for this variant. Honest distinction: that cut uses 1,884,732
  fresh generated splats across 9 labeled levels; it explains the held
  1,113,883 splat world, it is not a re-render of it.
- This variant does not replace the mesh Mars rig, face, or dreads.
- Held Dec 19 splat renderer code was NOT run: it failed an execution-risk
  check. Exact owner yes is needed before running held splat code or
  landing this pack to mhvnsnt/God-Molecule-Show-Studio main.

## 2. Brain soft-body physics (Mars + Peanut)

Fresh XPBD solver written for this lane (`src/brain_physics.py`), no held
code run. Real anatomy from the held BodyParts3D 4.0 mesh
(CC BY-SA 2.1 Japan, `interior_skull_brain.obj`): brain 140,904 verts,
skull 27,709 verts, brain bbox 140.8 x 171.9 x 180.0 mm before character
scale. Organs kept as separate particle groups: cerebrum, cerebellum,
brainstem (midbrain/pons/medulla, truncated at the skull base), and deep
organs (hippocampus, amygdala, thalamus, hypothalamus, pituitary, pineal).

- 5,553 soft-body particles sampled from the brain mesh, 15,787 kNN
  distance springs, XPBD solve, weak meningeal tether to the head frame,
  CSF buoyancy (effective gravity 5 percent, mean compensated so the
  brain does not sag out of place, local deformation remains).
- Skull collision: superellipsoid (exponent 3) fitted to the held skull
  verts, inflated 4.5 percent so the rest brain sits inside at max normalised radius 0.98, still inside the skull bbox. A plain ellipsoid falsely penetrated at the
  corners (593 rest particles outside); the superellipsoid contains the
  rest brain (max normalised radius 0.993) and matches a boxy cranium.
- Eye-sphere exclusion so the brain cannot push through the eyes.
- Mars scale 1.55, blue thought-brain colourway matching the splat
  variant; Peanut scale 1.30, pink anatomical brain. Same solver, so the
  method rolls to any floating-head character.
- Motion is driven, deformation is simulated, nothing is keyframed:
  rest, head shake (brain lags and jiggles), nod (squish and settle),
  drop (brain sloshes inside the skull), poke (local squish, skull
  collision stops it), settle. 10 seconds, 24 fps, 240 frames.

Gate numbers are in `gate.json` and summarised in the report that came
with this pack. Proof video and contact sheet are in this pack.
Deformed full brain meshes (rest + peak squish, both characters) and
particle caches are in `rig/` for wiring into the Blender/Godot rigs.

## Honest defects

- Proof render is a particle x-ray, not the finished textured head:
  exterior Mars/Peanut look is deliberately untouched in this lane.
- Skull collision is a fitted superellipsoid proxy, not the skull mesh
  itself; the skull mesh is exported in the source anatomy for the
  rig-integration pass.
- Brainstem ends at the skull base by design. If a future shot needs a
  visible cord stub inside the head, that is an owner call; nothing
  below the head exists in this pack.
- Not landed to the repo: held-code execution-risk check plus the
  standing exact-yes rule. Pack is staged and findable in
  `workspace/god-molecule-brain-physics-dec23/pack/`.
