# God Molecule quality pull registry, Dec 23 2026 (So Real systems lane, clean rebuild)

Owner order: So Real quality getting high, pull their stuff EXCEPT
models/chicks; top-level industry-standard anything that helps God
Molecule, pull/wire it, upgrade world quality everything. Lawful only:
free/CC0/open-source/own-account. No pirated/leaked/paid. 0 GTA/NMS
files held or claimed. No square crops, no flat procedural substitutes,
no-flatten vs before. House/waiter official rigs unchanged, Ep1 posted
untouched. Planet colors DEFAULT regular at startup, noncanonical
cartoony opt-in key C only.

Restart note: the first Dec 23 lane errored on restart drain leaving
partial work in `god-molecule-soreal-quality-dec23/`. That partial
failed an execution-risk check in this lane, so none of its code or
files were run or copied. This pack is a fresh clean rebuild; its
registry claims were re-verified independently (So Real reports read
fresh from GitHub main, CC0 assets re-pulled fresh with MD5 checks,
decimation re-run). Independent numbers matched the partial's claims
(HDRI md5 2eba3a4d..., fern 6232->1556, grass 24730->1966,
rock 16548-class->5790, trunk 83128->8312).

## What So Real actually does (inspected mhvnsnt/so-real main 987cc291,
## v15 59e66398/b838aefa, v16 e36835a6, v17 039863cc REPORT.md)

1. Real CC0 HDRI sky (v17): Poly Haven kloofendal_48d_partly_cloudy_
   puresky 2k as world environment, visible clouds + sky reflections
   on paint/glass, exposure re-corrected after first still too dark.
2. Full-PBR sibling maps everywhere (v15-v17): diffuse + normal
   (_nor_gl) + roughness + AO auto-wired per surface, authored
   normal strength per material (asphalt 1.6, sidewalk 1.35).
   Flat-look root causes measured and named before fixing.
3. Grime/weathering macro variation (v17): facade streaks, asphalt/
   concrete patchy wear, oil stains; no uniform ribbons/slabs.
4. Reflection-starved render fixed (v15): glossy bounces 1->4,
   blur_glossy 1.2->0.15, clamp_indirect 2.5->10, sky strength up,
   exposure down, compositor grade saturation 1.28 + warm gain
   against AgX desaturation. Clearcoat paint / dark reflective
   glass / chrome / matte tyre material split.
5. Scanned CC0 prop density (v16/v17): hydrant/manhole/trash/
   utility/AC/shutter/tree/potted plant/crate pulled fresh via
   Poly Haven API, true scale, duplicate variant meshes removed
   (z-fight), island tree bake-decimated after modifier re-eval OOM.
6. Construction geometry over ribbons (v16): segmented curbs, wet
   gutters, expansion joints, worn crosswalk, tar patches.
7. Ground controller + drawn-surface gates: contact = max(ground
   grid, road surface), feet clamped every frame, gate to the DRAWN
   surface not the data surface, sole clearance +4.0mm,
   facing == velocity dot=1, hair root offset 0.0mm,
   self-collision positive mm.
8. Living ambience: wind gust field drives leaves/palms, leaves
   fall with drag/flutter and land on surface, passing cloud dims
   sun, traffic physics (accel/brake, wheel spin = distance/r,
   suspension pitch/roll, brake-light flare, per-frame gate).
9. Proof discipline: native res, every frame really rendered,
   contact sheet eye-checked, texcap/samples honesty, render
   driver resumes from first missing frame, defects named plainly,
   temporary CC0 never claimed as GTA/Steam.

## Pulled/wired into God Molecule this wave (all CC0, MD5-verified)

| Item | Source/license | Wired |
|---|---|---|
| kloofendal_48d_partly_cloudy_puresky 2k HDRI (5,451,493 B, md5 2eba3a4d7eeb23cbfbeca364c97e7980) | Poly Haven CC0-1.0, same slug So Real v17 | project/sky_hdri.gdshader tinted per planet, REFLECTION_SOURCE_SKY, flat sky replaced |
| fern_02 1k glTF | Poly Haven CC0-1.0 | bake-decimated 6232->1556 tris, clustered MultiMesh scatter |
| grass_medium_01 1k glTF | Poly Haven CC0-1.0 | decimated 24730->1966, clustered scatter |
| rock_moss_set_01 1k glTF (largest rock) | Poly Haven CC0-1.0 | decimated ->5790, clustered scatter |
| dead_tree_trunk_02 1k glTF | Poly Haven CC0-1.0 | decimated 83128->8312, fallen trunks |
| grass_ground + rock_face_03 Diffuse/nor_gl/Rough 1k jpg | Poly Haven CC0-1.0, fresh pull MD5-verified | ground.gdshader full-PBR sibling maps; replaces Terrain3D packed PNGs whose alpha-packed albedo rendered blue under sky ambient in a plain shader (measured, eye-checked) |
| Grade: filmic exposure 1.12, saturation 1.22, contrast 1.06, glow 0.35 | So Real v15 compositor method | Environment adjustment |
| Grime macro variation 0.80-1.09, ground PBR grass/rock diffuse+normal, normal depth 1.6 | So Real v17 grime + v15 PBR | project/ground.gdshader |
| Falling leaves 36, gust drift, flutter, land on terrain | So Real living ambience | main.gd _build_leaves/_advance, diamond leaf, no square cards |
| Passing-cloud sun dimming 0.84-1.0 | So Real living ambience | main.gd _advance |
| Prop ground-clamp + slope/height rejection + Kevin clearing clearance | So Real ground controller | main.gd _scatter_props, telemetry prop_min_clearance_m |
| 544-tree clustered LOD forest kept (34/170/340) | God Molecule v2 standard, not flattened | main.gd _scatter_trees MultiMesh |

Attribution: Poly Haven CC0 requires none; credited here and in
pull_manifest.json anyway. Godot MIT. Held Dec 21 material reused
unchanged: Kevin static_v6_approved dec GLB, Mars floating-head dec
GLB (+ double-head feature), island_tree_02 LOD GLBs, planet presets + planet-colors registry.

## Rejected / not pulled, why

- So Real character models/chicks, walks, cloth, hair, stance dials:
  owner excluded.
- Traffic/cars/city/street furniture: no cars or city in God
  Molecule planet-clearing canon; clearcoat/glass split noted for
  future vehicle/house scenes, not faked into this world.
- GTA VI/NMS material: 0 readable files held (Xbox encrypted, saves
  = layout/catalogue/schema only), never claimed; pipeline stays
  ready, replaces temporary pieces piece by piece on readable
  own-copy export.
- FFT ocean (GodotOceanWaves-class): still cannot execute, no
  Vulkan ICD on VM; registry Gerstner water stays, labelled in
  telemetry (fft_executed=false). Procedural-sky addons (Sky3D-
  class): HDRI route chosen, real clouds/reflections measurable
  now, procedural sky would be a step back for this shot.
- Paid/leaked/pirated anything: none.

## Held-material state (exact)

0 GTA/NMS meshes/textures/clips/solver values held, used or claimed.
Kevin static_v6_approved + Mars floating head + double-head feature
unchanged. Planet colors: default regular at startup, noncanonical
cartoony opt-in key C. FFT ocean NOT executed (no Vulkan).
