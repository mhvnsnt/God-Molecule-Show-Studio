# God Molecule Ep2 3D upgrade assets, Dec 22 2026

Lawful CC0/free only. No pirated game files, no paid. Do not render from this lane; assets only.
Full per-file bytes + sha256 + source + license: `MANIFEST.json` (30 asset entries, 63,445,127 bytes, 164 files on disk incl. manifest/readme).

## Farm Kevins rule (owner follow-up)
Farm Kevins must be actual approved 3D Kevin instanced, not assets/sprites.
- Approved rig: `~/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved/` (cols.bin/lv.bin/skin.bin/tri.bin/skin.json)
- Godot GLB: `~/workspace/god-molecule-godot-world-v2-dec21/project/assets/kevin_dec.glb` (1,740,216 bytes, sha256 ca93141ff02474e182b648a8bad51bacfc6225a52da27a0405a6d604e13d06a8)
- Mars GLB beside it: `mars_dec.glb` (1,482,740 bytes)
Instance that Kevin mesh (MultiMesh/instancing, per-instance phase/bob) for farm rows. Do NOT use `kevin-sprite.png` rows from the Ep2 chunk pack.

## Held before this pull (checked first, not re-downloaded)
- Kevin/Mars GLBs above; island_tree_02 LOD GLBs + 1k textures, grass_ground/rock_face_03 packed PNGs in god-molecule-godot-world-v2-dec21/project/assets/
- fence_planks.glb: `~/workspace/god-molecule-pulls/systems/scatter/addons/proton_scatter/demos/assets/models/fence_planks.glb`
- modular_chainlink_fence 1k glTF+textures: `~/workspace/universal-walk-leonida-v13/work/assets/modular_chainlink_fence/`
- Poly Haven 2k textures asphalt_03/brown_mud_03/rocky_terrain_03 in `~/workspace/god-molecule-pulls/textures/`
- World v3/v4 manifests list 2k leafy_grass/cracked_red_ground/coral_ground_02/rock_face/red_dirt_mud_01/snow_02, but those texture files are not in the local world dirs (manifest only).
- vulture.wav SFX only; no vulture model was held.
- NOT held: any sandwich/burger/bread/cheese/tomato/lettuce/restaurant/barn/wheat/corn/crop/vulture/waiter/farm/food 3D model (filename scan of god-molecule*/so-real*/3d-show*: 0 relevant hits). Ep2 chunk props were flat drawn overlays.

## Pulled now
- `polyhaven/desert-sandwich/` CC0 1k glTF: hamburger_buns, food_apple_01, food_avocado_01, yellow_onion, carrot_cake, carved_wooden_plate, wooden_cutting_board
- `polyhaven/restaurant/` CC0 1k glTF: dining_table (checkered cloth), dining_chair_02, outdoor_table_chair_set_01 (diner/cafe), standing_chalkboard_01 (menu sign), CashRegister_01, Chandelier_01, rollershutter_window_01 (manager window)
- `polyhaven/farm/` CC0 1k glTF: wooden_crate_01, wine_barrel_01, grass_medium_01, seeding_tray_01, wicker_basket_01
- `polyhaven/desert/` CC0 1k glTF: rock_07, dead_quiver_branch_01, cheiridopsis_succulent
- `polyhaven/textures/` CC0 1k PBR (Diffuse/nor_gl/Rough/arm): red_sand, wood_planks (barn/fence, tint red in engine), farm_furrows, clay_roof_tiles, brick_wall_02, interior_tiles
- `kenney-food-kit/sandwich-ingredients/` CC0 GLB: sandwich (nodes lettuce/meat/bun/bun, separable layers), bread, cheese, cheese-cut, tomato, tomato-slice, cabbage (lettuce stand-in, label honestly), bacon, meat-patty, egg-cooked, onion, carrot, corn, plate-dinner, burger, burger-cheese + Textures/colormap.png (keep relative path). Low-poly layer shapes for giant mirage build/retexture; Poly Haven food is the PBR hero.
- `vulture-waiter/turkey-vulture.glb` CC BY 4.0 (NOT CC0, credit required): rigged, animations Idle/Walk/Peck/Call/Fly/Glide verified in file, copyright field in GLB. Bow tie/tray to add in build.

## Honest gaps
- No small high-quality CC0 restaurant/barn building shell on Poly Haven (facades 16.5-17.6MB at 1k, skipped). Build shell in-engine from brick/tiles/wood_planks/roof_tiles/window + props above.
- No Poly Haven wheat/corn/cheese/tomato/lettuce PBR model. Kenney corn/cheese/tomato/cabbage + farm_furrows + grass_medium cover shapes/ground.
- Mint CC0 griffon vulture found, not pulled: static AI-generated statue, no rig.
