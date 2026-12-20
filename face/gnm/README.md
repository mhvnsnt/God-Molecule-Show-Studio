# God Molecule wave5 — Google GNM face system + interior head

Work dir only; parent integrates/lands. All renders are the **real GNM v4 mesh**
(17,821 verts / 35,324 tris) software-rasterised, flat-shaded, no texture/hair.
Authored dials are labelled `*auth` everywhere they appear.

## Proof (eye-checked)
- `proof/gnm_expression_sheet.png` — neutral, brow lift, brow furrow,
  nostril flare*, nose wrinkler, cheek raise+lip corner, jaw drop+tongue, blink
- `proof/gnm_nostril_closeup.png` — neutral / flare* / widen* / open* / wrinkler
- `proof/gnm_neutral_views.png` — front / 3-4 / side (real 3D mesh)
- `proof/gnm_dial_performance.mp4` — 6s dial performance (brow, nostril flare*,
  wrinkler+furrow, smile, jaw, blink), 108 frames @18fps
- `proof/interior_head_kevin_scale.png` — ghost skin+skull / sagittal cutaway /
  brain+ghost skull, cyan 85mm Kevin-**scale mannequin** (x-ray, NOT Kevin rig)
- `proof/gnm_measurements.json` — max displacement mm for every dial
- `mars_face_dial_registry.json` — 78 dials: Mars shape-key name <- GNM/OpenXR
  name, FACS AU, DAZ Genesis-style dial label, range, measured mm, micro use,
  microexpression presets, transfer-to-Mars recipe, licenses

## GNM v4 downloaded + verified (HF `google/gnm-v4`, Apache-2.0)
| file | bytes | sha256 (matches upstream `v4_0/checksums.sha256`) |
|---|---|---|
| `data/gnm_head.npz` | 53,838,789 | `89bfb586614cf9baf7afbbe552877d6e96ea9d1877117fb8d01ebca0b0a2fc44` |
| `data/gnm_openxr_head.npz` | 33,613,623 | `92b12b276fa9612c529ff58ff68847691ba31ec3551f498f8f7e32a5dc544229` |

Arrays: `template_vertex_positions (17821,3)`, `triangles (35324,3)`,
`quads (17662,4)` + UVs, `vertex_identity_basis`, `expression_basis`,
`skinning_weights`, `mirror_indices`, 46 `vertex_groups`
(skin, eyes/scleras/irises/pupils, teeth/gums/tongue, brow/nose/cheek/lip
regions…), joints `neck, head, left_eye, right_eye`,
components `skin, left_eye, right_eye, upper_teeth_and_gums,
lower_teeth_and_gums, tongue`.

### Expression names found — the nostril answer
- **Full set (383): NOT semantic.** `left_eye_region_000..099`,
  `right_eye_region_000..099`, `lower_face_region_000..149`, `tongue_mean`,
  `tongue_000..030`, `pupils_000`. Identity 253 (`head_000..169`,
  `eyes_000..002`, `teeth_000..079`). No named nostril/brow dial exists here.
- **OpenXR set (68): semantic FACS-style.** `brow_lowerer_l/r`,
  `inner_brow_raiser_l/r`, `outer_brow_raiser_l/r`, `cheek_raiser_l/r`,
  `nose_wrinkler_l/r`, `lip_corner_puller_l/r`, `jaw_drop`, `eyes_closed_l/r`,
  `eyes_look_*`, tongue set, etc. (full list in registry).
  **Its only nose dials are `nose_wrinkler_l/r` (AU9, max 10.58mm).**
- **There is no nostril flare/dilator (AU38) or compressor (AU39) in GNM,
  OpenXR, or ARKit.** DAZ Genesis 9 ecosystem does ship them (JW Face Control
  Expansion: "Nostril L/R More Open", "Nostril Up"; G9 FACS micro "NasalFlare")
  — naming standard only, no DAZ assets used.

### Authored nostril family (measured, on real GNM mesh)
Displacement field masked by GNM's own `nose_region` + `left`/`right` groups,
Gaussian around each alar wing (±18.5mm, bridge/tip faded still), recipe in
`scripts/render_gnm.py:nostril()`. At 1.0: flare max 4.51mm, widen 4.87mm,
open 4.41mm, extend 4.24mm, compress 3.07mm. **Nostril wing width
43.31mm neutral -> 48.35mm flare -> 49.47mm widen.** Same recipe re-runs on
Mars from his alar landmarks; gate = wing-width delta, zero bridge movement.

## Interior head (skull / brain / Kevin inside)
- Source: **BodyParts3D 4.0, © The Database Center for Life Science,
  CC BY-SA 2.1 Japan**, via brainlocation.com derived meshes
  (`data/brain.bin` 2,545,890 B sha256 `4e44e672…`, `data/skull.bin` 485,994 B
  sha256 `367913cf…`, + JSON manifests with FMA ids). Attribution + share-alike
  applies to derived interior meshes — keep them separately licensed in repo.
  (Note: DBCLS archive page now states CC BY 4.0 for the database; the derived
  meshes used here are explicitly offered CC BY-SA 2.1 JP, so that is what we
  honour. Older project pages still say BY-SA 2.1 JP — conflict recorded.)
- Skull = 8 brain-case bones: frontal FJ3200, parietal FJ3274/FJ3380,
  temporal FJ3281/FJ3386, occipital FJ3309, sphenoid FJ3394, ethmoid FJ3199.
  Brain = 128 named meshes (lobes/gyri, hippocampus, amygdala, thalamus,
  cerebellum, brainstem, ventricles…). Exported aligned into GNM metre frame
  (offset `[0,0.312,0.008]`, skull top = GNM cranial top) as
  `data/interior_skull_brain.obj` (11,871,228 B, named objects per structure).
- **Limits:** this derived set has NO facial bones / mandible / maxilla / hair /
  scalp / meninges. Full route for those: BodyParts3D part-of archive
  (`partof_BP3D_4.0_obj_99.zip`, 62MB, dbarchive.biosciencedbc.jp download page)
  or **Z-Anatomy** (CC BY-SA 4.0; `data/Z-Anatomy.zip` 86,734,957 B sha256
  `e0296885…` downloaded, contains 293MB `Startup.blend`; Blender 4.0.2 load
  timed out at 240s under current machine load — extraction still owed, and
  some Z-Anatomy components are NC-licensed, verify per-object).
  Mint.gg "Skull with Brain" CC0 was rejected: AI-generated, single fused mesh,
  not separable anatomy.
- Kevin: cyan figure is an 85mm scale mannequin proving cavity scale only.
  Real Kevin needs a carved cranial-cavity room set beside the brain (real
  brain fills the cavity), then his real rig placed in it.

## Tripo statue -> DAZ-level Mars (route, in registry)
Don't rig the statue. Fit GNM identity (126/253 dims) to Mars reference,
transfer expression deltas by correspondence into the 78 named shape keys,
re-author nostril family on his alar mask, move skin/texture/dreads onto GNM
topology, gaze via eye joints, blink via shape key. Oral-attachment gate
(teeth/tongue parented head/jaw, head-turn extremes, zero clipping) before
any proof is shown, per owner law.

## Scripts
`scripts/render_gnm.py`, `scripts/render_interior.py`,
`scripts/make_registry.py`, `scripts/list_zanatomy.py` (for the owed extraction).
Re-run: `python3 scripts/render_gnm.py && ffmpeg -framerate 18 -i proof/frames/f%04d.png …`
