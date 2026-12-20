# God Molecule gap chunk lane C

Sequential order, each chunk playable and verified before the next. Total 52.0s.
All 640x360, 15fps, H.264 + AAC, faststart (moov before mdat), decode checked.
Music: held Nosferatu t01 (`god-molecule-promo-v4/nosferatu-t01.mp3`) low bed,
volume 0.32, different offsets per chunk (62s / 96s / 130s). Title text only
"God Molecule" at each chunk end, no subtitle, no em dash anywhere.

## Chunk 01, 18.0s, 2.67MB
`your_files/god-molecule-gapC-chunk01-dec19.mp4`
Leonida inside quality2 `LeonidaCity` (held layout, extruded buildings,
traffic and pedestrians in system, 31 to 39 cars and 31 to 36 peds per plate).
Ship is the held hero ship glTF (455,912 tris) rasterised at real angles:
side yaw180, back three-quarter yaw225, straight back yaw270 receding,
side yaw0 opposite over the low traffic crop. Ship moves through the city
with banking, engine trail, scale change.

## Chunk 02, 18.0s, 3.99MB
`your_files/god-molecule-gapC-chunk02-dec19.mp4`
Western Heart arena built as 3D geometry (ring, apron, checker canvas,
posts, ropes, stepped crowd tiers with bobbing crowd, side stands, truss),
camera parallax sway, foreground ropes in front of the fighters.
Pantera GLB actual clips: intro_a, t3_dash_fwd, t3_light, t3_block,
t3_medium, t3_sidestep_a, t3_heavy, win_a, neutral.
Cape GLB actual clips: idle_r6_clothsim, stance_jojo_point_r7,
stance_jojo_leanback_armsfolded_r7, walk_clean_r6_clothsim,
stance_hunchforward_armsfolded_r7, campy walk_r7, wave_r7.
Mars leaves in the ship rising out of the arena in the first seconds
(no Mars body model in the cameo GLBs, ship departure only).
Spacing gate keeps fighter centres at least 118px apart, knockback on hits.
Cape cloth from the clothsim clips and cape morphs.

## Chunk 03, 16.0s, 1.92MB
`your_files/god-molecule-gapC-chunk03-dec19.mp4`
Cape dance, new orbiting angle (back three-quarter to side to front
three-quarter), inside quality2 seeded Surface environment (violet_ocean
seed 7331, water, flora, fauna, moving camera plates). Dance poses from the
held cameo dance keys on idle_default_masc, beat bounce, lateral travel
through the environment, colour orbs per pose.

## Honest limits
City and surface environments render as plates every 0.6s / 0.8s with a
push-in between plates because full per-frame city rendering was too slow
under shared CPU load. Characters and ship move at full 15fps.
Cape mesh vertex-cluster decimated for render speed (body 104k to 12.5k
tris, cape 25.5k to 6.7k tris), textures and cloth morphs kept.
Arena crowd is billboard figures on 3D tiers, not skinned crowd models.
Scripts: render_gapC.py, ship3d.py in this folder.
