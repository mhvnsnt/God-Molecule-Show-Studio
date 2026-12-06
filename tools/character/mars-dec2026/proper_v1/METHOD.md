# Mars head — proper v1 (STEP 1 ONLY: clean crack-free head, no mouth/eyes)

Clean rebuild of the Mars statue head from the full clean Tripo source, Blender
5.2.4 only. No trimesh / fast-simplification / derive_mars_lod2.py anywhere in
this job. Nothing pushed to GitHub. All files under
`derived/proper_v1/` (paths below are relative to `god-molecule/stream2/`).

## Deliverables

- `derived/proper_v1/MARS_LOD2_proper.blend` (12 MB, sha256
  `2504ad2c…666b84`) — the clean head. Object `MARS_LOD2_proper`.
- `derived/proper_v1/MARS_LOD2_proper.glb` (15 MB, sha256
  `e0dac3ac…47d`) — same head exported as glTF. Note: the exporter
  triangulates, so the GLB reads 189,362 verts / 322,068 tris (every quad
  becomes 2 tris, verts split at UV seams). Same shape, same size.
- `derived/proper_v1/proper_basecolor_2048.png` (2.8 MB) +
  `proper_normal_2048.png` (2.1 MB) — baked maps, also packed inside the .blend.
- Renders (all Cycles CPU, 32 samples, 960×720, lens 85, same cameras for
  head and source — front `(0.0, -2.2, 0.452)`, three-quarter
  `(-1.262, -1.802, 0.452)`):
  - `proper_solidblue_front.png`, `proper_solidblue_threequarter.png`
  - `proper_textured_front.png`, `proper_textured_threequarter.png`
  - `source_solidblue_front.png`, `source_solidblue_threequarter.png`
  - `source_textured_front.png`, `source_textured_threequarter.png`

## Method (exact)

Tool: `blender/blender-5.2.4-linux-x64/blender` (Blender 5.2.4 LTS),
headless `-b --factory-startup`. Scripts are in `derived/proper_v1/`.

### 1. Plain Blender Decimate — FAILED (as expected)

- Script: `rederive_lod2_blender.py` (unchanged), Decimate COLLAPSE
  ratio 0.0515, UVs/materials preserved, texture images unloaded to save RAM.
- Output: `decimate_only.blend` / `.glb` — 128,795 verts / 112,517 faces,
  UVMap present, material `tripo_mat_…` present.
- Measured with bmesh (`measure_topo.py`): **boundary 165,361**,
  non-manifold 219,912, signed volume 0.2041 m³ (source is 0.2566 — 20% low).
  Bounds match the source, but the surface is torn: Decimate preserves the
  source's torn topology. FAILED. Not delivered as clean.

### 2. Weld + fill holes on the decimated mesh — FAILED

- Script: `weld_fill_attempt.py` — merge by distance 1 mm, then Fill Holes
  (all loops), then a second merge pass. Blender standard tools only.
- Measured after each step (bmesh):
  - before: boundary 165,361 / non-manifold 219,912 / vol 0.2041
  - after merge 1 mm: boundary 146,248 / non-manifold 186,898 / vol 0.2047
  - after fill holes: boundary 25,890 / non-manifold 42,719 / vol 0.2356
  - after 2nd merge: boundary 25,757 / non-manifold 42,433 / vol 0.2356
- Fill Holes closed most loops but left ~26k boundary edges and 42k
  non-manifold edges, and the volume is still 8% low. The source is too torn
  (417k boundary edges) for weld/fill to repair. FAILED. Saved as
  `weld_fill_attempt.blend` for the record only.

### 3. Blender voxel remesh — PASSED

- Script: `stepB_remesh.py` — fresh import of the full source, Remesh
  modifier, VOXEL mode, **voxel size 0.0055**, adaptivity 0.0,
  `use_remove_disconnected = False`; then recalculate normals outside +
  smooth shading. Blender standard scan-cleanup step, not the broken exporter.
- Source re-measured first (same bmesh method): 1,114,516 verts /
  1,940,858 faces, **boundary 417,564**, non-manifold 417,564, volume
  0.2566 m³, bounds 0.9786 × 0.9772 × 0.8439 m. The source itself is not
  watertight — that is why a naive shrink keeps the cracks.
- After remesh: **161,032 verts / 161,034 faces, boundary 0,
  non-manifold 0**, volume 0.2569 m³ (**+0.12% vs source**), bounds
  0.9778 × 0.9761 × 0.8434 m (within 0.1% of source). Saved as
  `_work_remeshed.blend`.

### 4. Texture restore — bake from source (two bugs found and fixed)

- First bake (D, `stepD_bake.py`: Smart UV Project + Cycles selected-to-active
  bake, DIFFUSE colour-only + NORMAL tangent, 2048 px, max ray 0.005 m,
  no cage, margin 16 px) produced a **black texture**. Root causes found by
  measurement, not guessing:
  - **Bug 1 — degenerate UVs.** Smart UV Project ran while the imported
    source mesh was still selected alongside the target, so Blender ran it
    in multi-object edit mode and the target's UVs collapsed to total area
    0.0001 (islands = hairline slivers). Reproduced in isolation
    (`uv_isolate.py`): source left selected → area 0.0001; deselect-all
    first → area 0.0803. Fix: `select_all(DESELECT)` before selecting the
    target. This bug is also in the earlier v3_clean `_stepD_bake.py` — its
    baked PNGs are byte-identical to my first broken bake (same black
    result, never visually checked there).
  - **Bug 2 — GENERATED bake images go black on reload.** Images made with
    `bpy.data.images.new()` are `source=GENERATED`; their pixels are not
    reloaded from the filepath when the .blend reopens, so Cycles sampled a
    black buffer even after the bake itself was good. Fix (`stepD3_fix_material.py`):
    load the saved PNGs with `bpy.data.images.load()` (source=FILE),
    re-point the material's texture nodes, set normal map to Non-Color,
    and **pack** both images into the .blend.
- Re-bake (D4, `stepD4_rebake.py`): same 2048 px maps, but with a **cage
  (extrusion 0.01 m), max ray distance 0.02 m, 4 samples**. The first bake
  had missed where the remeshed surface sits >5 mm from the source — the
  nose tip and dread tips baked black. After the cage bake, painted-pixel
  coverage went 16.8% → 25.8% of the map. Material rebuilt as FILE+packed
  images in the same script. Final material: `MARS_proper` (Principled,
  Roughness 0.65, Metallic 0.0, basecolor sRGB + normal map).

## Final numbers (re-measured on the delivered .blend, `step6_measure_final.log`)

| | verts | faces | boundary | non-manifold | volume | bounds (m) |
|---|---|---|---|---|---|---|
| Full source (re-measured) | 1,114,516 | 1,940,858 | 417,564 | 417,564 | 0.2566 | 0.9786 × 0.9772 × 0.8439 |
| Plain Decimate | 128,795 | 112,517 | 165,361 | 219,912 | 0.2041 | 0.9784 × 0.9774 × 0.8442 |
| Weld + fill holes | 108,996 | 161,538 | 25,757 | 42,433 | 0.2356 | — |
| **proper v1 (final)** | **161,032** | **161,034** | **0** | **0** | **0.2569** | **0.9778 × 0.9761 × 0.8434** |

UV: one layer `UVMap`, total UV area 0.0803 of the 0–1 square (Smart UV
Project, scale-to-bounds). Material `MARS_proper`, images FILE + packed.

## A/B proof (looked at with my own eyes)

- Solid blue, same cameras: proper head shows **no black crack lines, no
  torn edges, no black holes** in front or three-quarter. Source solid blue
  is also crack-free (the cracks were never in the source geometry — they
  came from the torn decimation). PASS.
- Textured, same cameras: proper head is blue all over, white slit eyes,
  forehead triangle mark, brows/moustache shading — face-region mean RGB
  (66, 112, 159) vs source (62, 111, 179). The black nose patch from the
  first bake is gone after the cage re-bake. PASS on cracks; see honest
  issues below.

## Honest list — what is still not perfect

- **Softer than the source.** Voxel remesh at 0.0055 melts fine detail:
  the forehead triangle's little circles are blobby, eyelid creases and skin
  pores are much softer, and the dreads are smoother and partly fused
  together (in the three-quarter solid-blue view the left dread clumps are
  visibly melted into each other). The face reads correctly; the fine
  carved detail does not survive at this voxel size.
- **Texture is blotchy on the face and dark in the dread tangles.** Smart UV
  Project shattered the head into hundreds of tiny islands, so the face
  texture is a little speckled/mottled compared with the source's smooth
  skin, and some deep dread tangles are still dark (partly shadow, partly
  bake misses the cage did not fully reach). The nose, cheeks, forehead and
  eyes are correctly coloured; the dreads are the weakest part.
- **Baked normal map is nearly flat** (mean ~128,128,253) — the remesh +
  bake did not carry the source's fine surface relief into the normal map,
  so most surface detail in the render comes from the geometry and the
  colour map, not the normal map.
- **Framing crops the top of the dreads and the chin** in the front renders
  (same framing as the source renders — the head is just big in frame at
  lens 85 / distance 2.2 m). Widen the framing for later proof shots.
- No mouth, eyes, teeth, rig, or Scene 001 work was done — Step 1 only.
  The head is a solid statue head with painted white slit eyes, as in the
  source. No rigging was done in this job.

## Notes for the next step

- The clean head to build on is `MARS_LOD2_proper.blend`, object
  `MARS_LOD2_proper` (161,032 verts, quads, boundary 0).
- Do NOT re-run `stepD_bake.py` (the first bake script) as-is: it has the
  multi-object-selection UV bug and the GENERATED-image bug. `stepD2_bake.py`
  (fixed selection) + `stepD3_fix_material.py`, or the combined
  `stepD4_rebake.py`, are the correct versions.
- `MARS_LOD2_proper.blend1` is Blender's automatic backup of the pre-D4
  save; the deliverable is the `.blend` (Dec 6, 16:09).
- One service restart interrupted the first D2 bake run mid-normal-bake;
  the redo ran clean afterwards. No work was lost.
