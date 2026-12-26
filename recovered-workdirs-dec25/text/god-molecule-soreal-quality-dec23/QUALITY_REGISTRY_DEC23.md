# God Molecule quality pull registry, Dec 23 2026 (So Real systems lane)

Owner order Dec 23: So Real quality getting high, pull their stuff EXCEPT
models/chicks; anything top-level industry standard that helps God
Molecule, pull/wire it, keep upgrading world/quality. Lawful only:
free/CC0/open-source/own-account. No pirated/leaked/paid. 0 GTA/NMS
files held or claimed. No square crops, no flat procedural substitutes,
no-flatten vs before. House/waiter official rigs unchanged, Ep1 posted
untouched, Ep2 v2 PR #115 untouched.

## What So Real actually does (inspected mhvnsnt/so-real main 039863cc v17,
## scene.py 1828 lines + v15/v16/v17 REPORT.md, read via GitHub API)

1. Real CC0 HDRI sky (v17): Poly Haven kloofendal_48d_partly_cloudy_puresky
   2k as world environment, visible clouds + sky reflections on paint/
   glass, exposure re-corrected after first still too dark.
2. Full-PBR sibling maps everywhere (v15-v17 tex_mat): diffuse + normal
   (_nor_gl) + roughness + AO auto-wired per surface, authored
   rough_scale/specular/coat/coat_rough/normal_strength per material
   (asphalt normal 1.6, sidewalk 1.35, facades 1.3). Flat look root
   causes measured and named before fixing.
3. Grime/weathering macro variation (v17 add_grime scale/amt, facade
   streak ramp multiply): no uniform ribbons/slabs.
4. Reflection-starved render fixed (v15): glossy bounces 1->4,
   blur_glossy 1.2->0.15, clamp_indirect 2.5->10, sky strength up,
   exposure down, compositor grade saturation 1.28 + warm gain against
   AgX desaturation. Clearcoat paint / dark reflective glass / chrome /
   matte tyres material split.
5. Scanned CC0 prop density (v16/v17): hydrant/manhole/trash/utility/
   AC/shutter/tree/potted plant/crate pulled fresh via Poly Haven API,
   placed at true scale, duplicate variant meshes removed (z-fight),
   island tree baked-decimated after modifier re-eval OOM.
6. Construction geometry over ribbons (v16): segmented curbs, wet
   gutters, expansion joints, worn crosswalk, tar patches.
7. Ground controller + drawn-surface gates (v3-v5 lesson): contact =
   max(ground grid, road surface), feet clamped every frame, gate to
   the DRAWN surface not the data surface (ankle-deep burial bug),
   sole clearance measured +4.0mm, facing == velocity dot=1, hair
   root offset 0.0mm, self-collision positive mm, blend joint delta.
8. Living ambience (v3/v4): wind gust field drives leaves/ball/palms,
   leaves fall with drag/flutter and land on surface, passing cloud
   dims sun, traffic physics (accel/brake, wheel spin = distance/r,
   suspension pitch/roll, brake-light flare, CARPHYS gate per frame).
9. Proof discipline: native res, every frame really rendered, contact
   sheet eye-checked, texcap/samples honesty per frame range, render
   driver resumes from first missing frame, defects named plainly,
   temporary CC0 never claimed as GTA/Steam.

## Pulled/wired into God Molecule this wave (all CC0, MD5-verified)

| Item | Source/license | Wired |
|---|---|---|
| kloofendal_48d_partly_cloudy_puresky 2k HDRI (5.45MB, md5 2eba3a4d) | Poly Haven CC0-1.0, same slug So Real v17 | project/sky_hdri.gdshader tinted per planet, REFLECTION_SOURCE_SKY, procedural flat sky replaced, cloud puffs faded to 0.05-0.13 alpha |
| fern_02 1k glTF | Poly Haven CC0-1.0 | baked-decimated 6232->1556 tris, 90 clustered instances |
| grass_medium_01 1k glTF | Poly Haven CC0-1.0 | decimated 24730->1966, 120 instances |
| rock_moss_set_01 1k glTF (largest rock) | Poly Haven CC0-1.0 | decimated 16548->5790, 45 instances |
| dead_tree_trunk_02 1k glTF | Poly Haven CC0-1.0 | decimated 83128->8312, 8 fallen trunks |
| Grade: filmic exposure 1.12, saturation 1.22, contrast 1.06, glow | So Real v15 compositor method | Environment adjustment |
| Grime macro variation widened 0.80-1.09, ground uv_scale grass 0.14->0.22 rock 0.09->0.14 | So Real v17 add_grime + v16 tile shrink | Terrain3D material/assets |
| Falling leaves 36, gust drift, flutter, land on terrain | So Real v3/v4 | _build_leaves/_update_leaves, diamond leaf, no square cards |
| Passing-cloud sun dimming 0.84-1.0 | So Real v3/v4 | _process sun_base * dim |
| Prop ground-clamp + slope/height rejection + Kevin circle clearance | So Real ground controller | _build_props, telemetry prop_min_clearance_m |

Attribution: Poly Haven CC0 requires none; credited here and in
pull_manifest.json anyway. Terrain3D MIT (already held), Godot MIT.

## Rejected / not pulled, why

- So Real character models/chicks, walks, cloth, hair: owner excluded.
- Traffic/cars/city/street furniture: no cars or city in God Molecule
  planet-clearing canon; clearcoat/glass split noted for future vehicle
  or house scenes, not faked into this world.
- GTA VI/NMS material: 0 readable files held (Xbox encrypted, saves =
  layout/catalogue/schema only), never claimed; OpenVI/SixNG pipeline
  stays ready, replaces temporary pieces piece by piece on readable
  own-copy export.
- Terrain3D: already wired (v2 world). GodotOceanWaves FFT: held MIT,
  still cannot execute (no Vulkan ICD on VM), Gerstner registry water
  stays, labelled. Sky3D MIT held: HDRI route chosen instead (real
  clouds/reflections measurable now; Sky3D procedural sky would be a
  step back from HDRI for this shot). ProtonScatter MIT held: own
  clustered scatter already gated, demo textures not redistributable.
  gsplat Apache-2.0 held: no capture source for nested splat yet,
  nothing to train on honestly.
- Paid/leaked/pirated anything: none.

## Held-material state (exact)

0 GTA/NMS meshes/textures/clips/solver values held, used or claimed.
Kevin static_v6_approved decimated + Mars floating head + double-head
feature unchanged. Planet colors: default regular at startup,
noncanonical cartoony opt-in key C. FFT ocean NOT executed (no Vulkan).
