import re,os
P=os.path.expanduser("~/workspace/god-molecule-godot-world-v2-dec21/project/main.gd")
s=open(P).read()
def rep(a,b,cnt=1):
    global s
    assert a in s, a[:90]
    s=s.replace(a,b,cnt)

rep("## God Molecule realtime playable world v3:","## God Molecule realtime playable world v2-quality (lane C): denser\n## chunked LOD forest, grass-forward ground, storm front + mist,\n## water reflection/foam, streaming telemetry, biome transitions.\n## Characters untouched (parallel lane). Prior v3:")
rep("var weather_scale_base := 1.0",
"""var weather_scale_base := 1.0
var forest_chunks: Array = []
var tree_counts := {"near": 0, "mid": 0, "far": 0}
var stream_stats := {"chunks_total": 0, "chunks_active": 0, "instances_active": 0, "instances_culled": 0, "tris_active": 0, "tris_culled": 0, "updates": 0}
var storm_puffs: Array = []
var mist_puffs: Array = []
var storm_mat: StandardMaterial3D
var mist_mat: StandardMaterial3D
var storm_strength := 0.0
var biome_from: Dictionary = {}
var biome_to: Dictionary = {}
var biome_t := 1.0
var hud_base := ""
const LOD_TRIS := [12858, 3177, 276]""")
rep("const PROOF_SEG := 16","const PROOF_SEG := 12")
rep("\t_build_clouds()","\t_build_clouds()\n\t_build_storm()")
# terrain grass-forward
rep('terrain.material.set_shader_param("auto_slope", 8)','terrain.material.set_shader_param("auto_slope", 2.2) # rock only on steep faces; grass owns foreground slope')
rep('terrain.material.set_shader_param("blend_sharpness", 0.97)','terrain.material.set_shader_param("blend_sharpness", 0.55) # soft grass/rock ecotone, no hard rock slab edge')
rep("plane.subdivide_width = 140","plane.subdivide_width = 180")
rep("plane.subdivide_depth = 140","plane.subdivide_depth = 180")

# replace flora function
start=s.index("func _build_flora_fauna() -> void:")
end=s.index("func _load_char(")
new_flora='''func _build_flora_fauna() -> void:
\t_find_clearing()
\tvar rng := RandomNumberGenerator.new()
\t# Clustered forest scatter (lane C): grove centres + gaussian falloff,
\t# slope rejection, 8m spacing grid, clearing kept open at 26m.
\t# Tiers by distance to clearing: LOD0 12858 tris near, LOD1 3177 mid,
\t# LOD2 276 far (build_lod2.py recluster of same CC0 island_tree_02).
\t# Mid/far are split into 160m streaming chunks (see _update_streaming).
\trng.seed = 777
\tvar centres: Array = []
\tfor i in 52:
\t\tvar a := rng.randf() * TAU
\t\tvar r := sqrt(rng.randf()) * 430.0
\t\tcentres.append(Vector3(cos(a) * r, 0, sin(a) * r))
\tvar tiers: Array = [[], [], []]
\tvar caps := [24, 170, 520]
\tvar spacing := {}
\tvar tries := 0
\twhile tries < 90000 and (tiers[0].size() < caps[0] or tiers[1].size() < caps[1] or tiers[2].size() < caps[2]):
\t\ttries += 1
\t\tvar c: Vector3 = centres[rng.randi() % centres.size()]
\t\tvar pos := c + Vector3(rng.randfn(0.0, 34.0), 0, rng.randfn(0.0, 34.0))
\t\tif Vector2(pos.x, pos.z).length() > 470.0:
\t\t\tcontinue
\t\tif pos.distance_to(Vector3(clearing.x, 0, clearing.z)) < 26.0:
\t\t\tcontinue
\t\tpos.y = terrain.data.get_height(pos)
\t\tif pos.y < 2.5 or pos.y > 52.0:
\t\t\tcontinue
\t\tvar slope := absf(terrain.data.get_height(pos + Vector3(6, 0, 0)) - terrain.data.get_height(pos - Vector3(6, 0, 0))) + absf(terrain.data.get_height(pos + Vector3(0, 0, 6)) - terrain.data.get_height(pos - Vector3(0, 0, 6)))
\t\tif slope > 8.5:
\t\t\tcontinue
\t\tvar cell := Vector2i(int(floor(pos.x / 8.0)), int(floor(pos.z / 8.0)))
\t\tvar clash := false
\t\tfor dx in [-1, 0, 1]:
\t\t\tfor dz in [-1, 0, 1]:
\t\t\t\tvar k := cell + Vector2i(dx, dz)
\t\t\t\tif spacing.has(k):
\t\t\t\t\tfor q in spacing[k]:
\t\t\t\t\t\tif Vector2(pos.x - q.x, pos.z - q.z).length() < 7.0:
\t\t\t\t\t\t\tclash = true
\t\tif clash:
\t\t\tcontinue
\t\tvar d := pos.distance_to(clearing)
\t\tvar tier := 0 if d < 150.0 else (1 if d < 400.0 else 2)
\t\tif tiers[tier].size() >= caps[tier]:
\t\t\tcontinue
\t\ttiers[tier].append(pos)
\t\tif not spacing.has(cell):
\t\t\tspacing[cell] = []
\t\tspacing[cell].append(pos)
\ttree_counts = {"near": tiers[0].size(), "mid": tiers[1].size(), "far": tiers[2].size()}
\tvar tex_names := ["island_tree_02_diff_1k.jpg", "island_tree_02_leaves_diff_1k.jpg", "island_tree_02_branches_diff_1k.jpg"]
\tvar lod_meshes: Array = []
\tfor lod in 3:
\t\tvar mesh := _tree_mesh(lod)
\t\tfor surf in mesh.get_surface_count():
\t\t\tvar mat := ShaderMaterial.new()
\t\t\tmat.shader = load("res://tree_sway.gdshader")
\t\t\tmat.set_shader_parameter("albedo_tex", load("res://assets/island_tree_02/textures/" + tex_names[surf]))
\t\t\tif surf == 1:
\t\t\t\tmat.set_shader_parameter("alpha_cut", 0.35)
\t\t\tmesh.surface_set_material(surf, mat)
\t\t\ttree_mats.append(mat)
\t\tlod_meshes.append(mesh)
\tfor tier in 3:
\t\tvar spots: Array = tiers[tier]
\t\tif tier == 0:
\t\t\t_add_tree_chunk(lod_meshes[0], spots, tier, rng, clearing)
\t\telse:
\t\t\tvar chunks := {}
\t\t\tfor pos in spots:
\t\t\t\tvar k := Vector2i(int(floor(pos.x / 160.0)), int(floor(pos.z / 160.0)))
\t\t\t\tif not chunks.has(k):
\t\t\t\t\tchunks[k] = []
\t\t\t\tchunks[k].append(pos)
\t\t\tfor k in chunks:
\t\t\t\tvar centre := Vector3((float(k.x) + 0.5) * 160.0, clearing.y, (float(k.y) + 0.5) * 160.0)
\t\t\t\t_add_tree_chunk(lod_meshes[tier], chunks[k], tier, rng, centre)
\tprint("GM_FLORA clustered_trees near=", tiers[0].size(), " mid=", tiers[1].size(), " far=", tiers[2].size(), " total=", tiers[0].size() + tiers[1].size() + tiers[2].size(), " chunks=", forest_chunks.size(), " lod_tris=12858/3177/276 tries=", tries)
\tvar bird_mesh := SphereMesh.new()
\tbird_mesh.radius = 0.5
\tbird_mesh.height = 0.7
\tvar bird_mat := StandardMaterial3D.new()
\tbird_mat.albedo_color = Color(0.08, 0.08, 0.12)
\tbird_mesh.material = bird_mat
\tfor i in 24:
\t\tvar b := MeshInstance3D.new()
\t\tb.mesh = bird_mesh
\t\tb.scale = Vector3(1.8, 0.5, 0.7)
\t\tadd_child(b)
\t\tbirds.append(b)
\tprint("GM_BIRDS ", birds.size())

func _add_tree_chunk(mesh: Mesh, spots: Array, tier: int, rng: RandomNumberGenerator, centre: Vector3) -> void:
\tvar mm := MultiMesh.new()
\tmm.transform_format = MultiMesh.TRANSFORM_3D
\tmm.use_colors = true
\tmm.mesh = mesh
\tmm.instance_count = spots.size()
\tmm.custom_aabb = AABB(centre - Vector3(220, 160, 220), Vector3(440, 320, 440))
\tfor i in spots.size():
\t\tvar sc := rng.randf_range(3.4, 5.4) * (1.12 if tier == 2 else 1.0)
\t\tvar b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.92, 1.18), sc))
\t\tmm.set_instance_transform(i, Transform3D(b, spots[i] + Vector3(0, -0.15, 0)))
\t\tvar v := rng.randf_range(0.72, 1.14)
\t\tmm.set_instance_color(i, Color(v, v * rng.randf_range(0.9, 1.08), v * rng.randf_range(0.85, 1.0)))
\t\tif tier == 0:
\t\t\ttree_spots.append([spots[i], 0.16 * sc])
\tvar mmi := MultiMeshInstance3D.new()
\tmmi.multimesh = mm
\tmmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tmmi.visibility_range_end = [0.0, 460.0, 900.0][tier]
\tmmi.visibility_range_end_margin = 60.0
\tadd_child(mmi)
\tforest_chunks.append({"node": mmi, "centre": centre, "tier": tier, "count": spots.size(), "tris": spots.size() * LOD_TRIS[tier], "range": [100000.0, 460.0, 900.0][tier]})

func _update_streaming() -> void:
\t# Chunk streaming/culling telemetry: mid chunks stream out past 460m,
\t# far past 900m; near tier always resident. Counts are exact instances
\t# and triangles resident vs culled at the current camera.
\tif cam == null:
\t\treturn
\tvar active := 0
\tvar inst_a := 0
\tvar inst_c := 0
\tvar tris_a := 0
\tvar tris_c := 0
\tfor ch in forest_chunks:
\t\tvar on: bool = cam.global_position.distance_to(ch["centre"]) < float(ch["range"])
\t\t(ch["node"] as MultiMeshInstance3D).visible = on
\t\tif on:
\t\t\tactive += 1
\t\t\tinst_a += int(ch["count"])
\t\t\ttris_a += int(ch["tris"])
\t\telse:
\t\t\tinst_c += int(ch["count"])
\t\t\ttris_c += int(ch["tris"])
\tstream_stats = {"chunks_total": forest_chunks.size(), "chunks_active": active, "instances_active": inst_a, "instances_culled": inst_c, "tris_active": tris_a, "tris_culled": tris_c, "updates": int(stream_stats["updates"]) + 1}

func _build_storm() -> void:
\t# Volumetric-ish weather within Compatibility: layered soft alpha
\t# storm-front puffs advecting downwind at registry wind, plus a low
\t# ground-mist ring. No true volumetrics in Compatibility/llvmpipe;
\t# labelled as such in telemetry. Depth-write off, unshaded.
\tstorm_mat = StandardMaterial3D.new()
\tstorm_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
\tstorm_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\tstorm_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
\tstorm_mat.albedo_color = Color(0.55, 0.6, 0.68, 0.16)
\tmist_mat = StandardMaterial3D.new()
\tmist_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
\tmist_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\tmist_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
\tmist_mat.albedo_color = Color(0.85, 0.9, 0.92, 0.07)
\tvar rng := RandomNumberGenerator.new()
\trng.seed = 9091
\tfor i in 16:
\t\tvar m := SphereMesh.new()
\t\tm.radius = 1.0
\t\tm.height = 1.4
\t\tm.radial_segments = 12
\t\tm.rings = 7
\t\tm.material = storm_mat
\t\tvar c := MeshInstance3D.new()
\t\tc.mesh = m
\t\tc.scale = Vector3(rng.randf_range(55, 100), rng.randf_range(13, 24), rng.randf_range(34, 62))
\t\tvar a := rng.randf() * TAU
\t\tvar r := rng.randf_range(170, 430)
\t\tc.position = clearing + Vector3(cos(a) * r, rng.randf_range(48, 92), sin(a) * r)
\t\tc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\t\tadd_child(c)
\t\tstorm_puffs.append(c)
\tfor i in 26:
\t\tvar m2 := SphereMesh.new()
\t\tm2.radius = 1.0
\t\tm2.height = 1.2
\t\tm2.radial_segments = 10
\t\tm2.rings = 5
\t\tm2.material = mist_mat
\t\tvar c2 := MeshInstance3D.new()
\t\tc2.mesh = m2
\t\tc2.scale = Vector3(rng.randf_range(22, 46), rng.randf_range(3.5, 7), rng.randf_range(15, 30))
\t\tvar a2 := rng.randf() * TAU
\t\tvar r2 := rng.randf_range(38, 135)
\t\tc2.position = clearing + Vector3(cos(a2) * r2, rng.randf_range(2.5, 8.5), sin(a2) * r2)
\t\tc2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\t\tadd_child(c2)
\t\tmist_puffs.append(c2)
\tprint("GM_STORM puffs=", storm_puffs.size(), " mist=", mist_puffs.size(), " mode=layered_alpha_compatibility")

func _capture_visual() -> Dictionary:
\treturn {"sky_top": sky_mat.sky_top_color, "sky_hor": sky_mat.sky_horizon_color,
\t\t"fog_col": env.fog_light_color, "fog_density": env.fog_density,
\t\t"ambient": env.ambient_light_energy, "sun_col": sun.light_color,
\t\t"sun_energy": sun.light_energy, "cloud_a": cloud_mat.albedo_color.a,
\t\t"grass_tint": grass_asset.albedo_color, "rock_tint": rock_asset.albedo_color,
\t\t"water_deep": water_mat.get_shader_parameter("deep_color"),
\t\t"water_shallow": water_mat.get_shader_parameter("shallow_color"),
\t\t"foam": water_mat.get_shader_parameter("foam_amount"),
\t\t"storm_col": storm_mat.albedo_color, "mist_col": mist_mat.albedo_color}

func _apply_visual(d: Dictionary) -> void:
\tsky_mat.sky_top_color = d["sky_top"]
\tsky_mat.sky_horizon_color = d["sky_hor"]
\tsky_mat.ground_horizon_color = d["sky_hor"]
\tenv.fog_light_color = d["fog_col"]
\tenv.fog_density = d["fog_density"]
\tenv.ambient_light_energy = d["ambient"]
\tsun.light_color = d["sun_col"]
\tsun.light_energy = d["sun_energy"]
\tcloud_mat.albedo_color = Color(1, 1, 1, d["cloud_a"])
\tgrass_asset.albedo_color = d["grass_tint"]
\trock_asset.albedo_color = d["rock_tint"]
\twater_mat.set_shader_parameter("deep_color", d["water_deep"])
\twater_mat.set_shader_parameter("shallow_color", d["water_shallow"])
\twater_mat.set_shader_parameter("foam_amount", d["foam"])
\twater_mat.set_shader_parameter("sky_color", d["sky_hor"])
\tstorm_mat.albedo_color = d["storm_col"]
\tmist_mat.albedo_color = d["mist_col"]

func _lerp_visual(a: Dictionary, b: Dictionary, t: float) -> Dictionary:
\tvar out := {}
\tfor k in b:
\t\tif b[k] is Color:
\t\t\tout[k] = (a[k] as Color).lerp(b[k], t)
\t\telse:
\t\t\tout[k] = lerpf(float(a[k]), float(b[k]), t)
\treturn out

'''
s=s[:start]+new_flora+s[end:]

# apply_preset: capture from at start, storm/water params, transition at end
rep("\tvar wind_rad := deg_to_rad(float(p[\"wind_dir_deg\"]))",
"\tvar visual_from := _capture_visual() if not biome_to.is_empty() else {}\n\tvar wind_rad := deg_to_rad(float(p[\"wind_dir_deg\"]))")
rep('\twater_mat.set_shader_parameter("foam_amount", clampf(0.15 + float(p["whitecap_fraction"]) * 9.0, 0.15, 0.95))',
'''\twater_mat.set_shader_parameter("foam_amount", clampf(0.15 + float(p["whitecap_fraction"]) * 9.0, 0.15, 0.95))
\twater_mat.set_shader_parameter("sky_color", _col(pal["sky_horizon"]))
\twater_mat.set_shader_parameter("sun_dir", Vector3(0.45, 0.78, 0.35).normalized())
\twater_mat.set_shader_parameter("glint_strength", clampf(0.5 + float(pal["sun_energy"]) * 0.45, 0.6, 1.2))
\tstorm_strength = clampf(float(p["humidity"]) * 0.65 + rate_storm(p) + float(p["wind_ms"]) / 60.0, 0.05, 1.0)
\tstorm_mat.albedo_color = Color(_col(pal["fog"]).lerp(Color(0.32, 0.34, 0.4), 0.45), clampf(0.05 + storm_strength * 0.2, 0.06, 0.27))
\tmist_mat.albedo_color = Color(_col(pal["fog"]).lerp(Color.WHITE, 0.35), clampf(0.03 + float(p["humidity"]) * 0.09, 0.04, 0.13))''')
# rate_storm helper before apply_preset
rep("func apply_preset(idx: int) -> void:",
"""func rate_storm(p: Dictionary) -> float:
\treturn clampf(float(p["precip_rate_mm_h"]) * 0.035, 0.0, 0.3)

func apply_preset(idx: int) -> void:""")
rep('\thud.text = "God Molecule','\thud_base = "God Molecule')
rep("Kevin approved rig + Mars floating head ... CC0 trees/PBR ground",
"Kevin approved rig + Mars floating head ... CC0 forest LOD chunks ... storm front")
# transition finish before applied_log.append
rep("\tapplied_log.append({",
"""\tbiome_to = _capture_visual()
\tif visual_from.is_empty() or shots_all:
\t\tbiome_from = biome_to
\t\tbiome_t = 1.0
\telse:
\t\tbiome_from = visual_from
\t\tbiome_t = 0.0
\t\t_apply_visual(biome_from)
\tapplied_log.append({""")
rep('"cloud_drift_ms": p["cloud_drift_ms"], "gravity_ms2": p["gravity_ms2"]})',
'"cloud_drift_ms": p["cloud_drift_ms"], "gravity_ms2": p["gravity_ms2"], "storm_strength": storm_strength, "biome_transition_s": 0.5 if proof_cycle else 1.8})')

# telemetry
rep('"trees": "polyhaven_cc0_island_tree_02_lod0_12858tris_x20_lod1_3177tris_x100",',
'''"trees": "polyhaven_cc0_island_tree_02_clustered_lod0_12858_lod1_3177_lod2_276",
\t\t"tree_counts": tree_counts, "streaming": stream_stats,
\t\t"storm": {"mode": "layered_alpha_puffs_compatibility_not_true_volumetric", "puffs": storm_puffs.size(), "mist_puffs": mist_puffs.size(), "strength": storm_strength},
\t\t"ground_blend": "auto_slope_2.2_blend_sharpness_0.55_grass_forward",
\t\t"water": "gerstner_registry+fresnel_sky_reflection+sun_glint+detail_normal+crest_and_shore_foam_lace",
\t\t"biome_transition": "visual_palette_fog_sun_water_storm_lerp_1.8s_playable_0.5s_proof_registry_exact_at_end",''')

# _process additions: after clouds drift block insert storm/mist/biome/stream/hud
rep("\t# Kevin walks a clearing circle",
"""\t# Storm front advects downwind at 0.45x registry wind, wraps upwind;
\t# ground mist drifts slowly. Biome visual transition lerps palette,
\t# fog, sun, water and storm colours; registry physics is exact at end.
\tvar storm_v := Vector3(cos(wind_rad), 0, sin(wind_rad)) * float(p["wind_ms"]) * 0.45
\tfor c in storm_puffs:
\t\tc.position += storm_v * delta
\t\tif Vector2(c.position.x - clearing.x, c.position.z - clearing.z).length() > 540.0:
\t\t\tc.position -= storm_v.normalized() * 950.0
\tfor c in mist_puffs:
\t\tc.position += storm_v * 0.16 * delta
\t\tif Vector2(c.position.x - clearing.x, c.position.z - clearing.z).length() > 175.0:
\t\t\tc.position -= storm_v.normalized() * 320.0
\tif biome_t < 1.0:
\t\tbiome_t = clampf(biome_t + delta / (0.5 if proof_cycle else 1.8), 0.0, 1.0)
\t\tvar bt := biome_t * biome_t * (3.0 - 2.0 * biome_t)
\t\t_apply_visual(_lerp_visual(biome_from, biome_to, bt))
\tif frame_count % 30 == 1:
\t\t_update_streaming()
\tif frame_count % 15 == 0 and hud_base != "":
\t\thud.text = hud_base + "\\nforest %d trees ... chunks %d/%d active ... %dk tris resident %dk culled ... storm %d%%" % [int(tree_counts["near"]) + int(tree_counts["mid"]) + int(tree_counts["far"]), int(stream_stats["chunks_active"]), int(stream_stats["chunks_total"]), int(stream_stats["tris_active"]) / 1000, int(stream_stats["tris_culled"]) / 1000, int(round(storm_strength * 100.0))]
\t# Kevin walks a clearing circle""")
open(P,'w').write(s)
print("patched",len(s))
