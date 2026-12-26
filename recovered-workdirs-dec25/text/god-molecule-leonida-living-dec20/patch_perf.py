#!/usr/bin/env python3
"""Perf trim: same living systems, fewer draw calls / shadow casters.
1.5 shared CPUs + llvmpipe + parallel lanes: draw calls are the budget."""
import pathlib
p = pathlib.Path(__file__).parent / "godot/main.gd"
s = p.read_text()
def rep(old, new):
    global s
    assert old in s, old[:100]
    s = s.replace(old, new, 1)

# building tiles 128 -> 256 (fewer draws, still real spatial culling/LOD)
rep("var tkey := Vector2i(int(floor(bcx / 128.0)), int(floor(bcz / 128.0)))",
    "var tkey := Vector2i(int(floor(bcx / 256.0)), int(floor(bcz / 256.0)))")
s = s.replace("tkey.x * 128.0 + 64.0", "tkey.x * 256.0 + 128.0")
s = s.replace("tkey.y * 128.0 + 64.0", "tkey.y * 256.0 + 128.0")
# far tiles: no shadow casting (shadow camera only 300m anyway)
rep("""			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			add_child(mi)""",
"""			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			if is_far:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)""")
# road tiles 256 -> 512
s = s.replace("int(floor(mid.x / 256.0)), int(floor(mid.y / 256.0))",
              "int(floor(mid.x / 512.0)), int(floor(mid.y / 512.0))")
s = s.replace("rk.x * 256.0 + 128.0", "rk.x * 512.0 + 256.0")
s = s.replace("rk.y * 256.0 + 128.0", "rk.y * 512.0 + 256.0")
# palm crowns no shadow
rep("""			crown_mi.visibility_range_end_margin = 60.0
			add_child(crown_mi)""",
"""			crown_mi.visibility_range_end_margin = 60.0
			crown_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(crown_mi)""")
# bushes -> one MultiMesh (was ~30 draws)
i = s.index("\t# bushes along verges")
j = s.index("\tbush_count = n_bush", i)
s = s[:i] + '''	# bushes along verges: one MultiMesh draw, distance-culled as a whole
	var bush_mm := MultiMesh.new()
	bush_mm.transform_format = MultiMesh.TRANSFORM_3D
	bush_mm.use_colors = true
	var bush_sphere := SphereMesh.new()
	bush_sphere.radius = 0.75
	bush_sphere.height = 1.12
	bush_sphere.radial_segments = 10
	bush_sphere.rings = 6
	bush_mm.mesh = bush_sphere
	var bush_xforms := []
	var bs := -72.0
	while bs < 76.0:
		for off in [12.6, -12.6]:
			if rng.randf() < 0.72:
				var p := road_pos(bs + rng.randf_range(-2, 2), off + rng.randf_range(-0.5, 0.5))
				var r := rng.randf_range(0.55, 0.95)
				bush_xforms.append([Vector3(p.x, GZ + r * 0.55, p.y), r])
		bs += 6.5
	bush_mm.instance_count = bush_xforms.size()
	var bush_cols := [Color(0.05, 0.20, 0.07), Color(0.08, 0.26, 0.09), Color(0.04, 0.15, 0.10)]
	for bi in bush_xforms.size():
		var bx: Array = bush_xforms[bi]
		var bsc: float = bx[1] / 0.75
		bush_mm.set_instance_transform(bi, Transform3D(
			Basis.from_scale(Vector3(1.25 * bsc, 0.8 * bsc, bsc)), bx[0]))
		bush_mm.set_instance_color(bi, bush_cols[bi % 3])
	var bush_mmi := MultiMeshInstance3D.new()
	bush_mmi.multimesh = bush_mm
	var bush_mat := col_mat(Color.WHITE, 0.85)
	bush_mat.vertex_color_use_as_albedo = true
	bush_mmi.material_override = bush_mat
	bush_mmi.visibility_range_end = 260.0
	bush_mmi.visibility_range_end_margin = 60.0
	bush_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bush_mmi)
	var n_bush := bush_xforms.size()
''' + s[j:]
# cars: drop smear + pool (blob + cone stay), 22 -> 20 (5/5/5/5)
rep("var n_in_lane := 6 if li % 2 == 0 else 5", "var n_in_lane := 5")
i = s.index("\t\tvar smear_m :=")
j = s.index("\t\tvar blob_m :=", i)
s = s[:i] + s[j:]
i = s.index("\t\tvar pool_m :=")
j = s.index("\t\tvar wheels := []", i)
s = s[:i] + s[j:]
# peds: hide micro meshes (boots/straps/body-hide), keep body/hair/bikini
rep("""		if ch is MeshInstance3D:
			var mi := ch as MeshInstance3D
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF""",
"""		if ch is MeshInstance3D:
			var mi := ch as MeshInstance3D
			var lname := mi.name.to_lower()
			if "strap" in lname or "body-hide" in lname or "boots" in lname or "underband" in lname:
				mi.visible = false
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF""")
# peds 30 -> 24 (14 walk, 6 cross, 4 idle)
rep("for i in 18:\n\t\tvar pd: Dictionary = mk.call()\n\t\tvar side",
    "for i in 14:\n\t\tvar pd: Dictionary = mk.call()\n\t\tvar side")
rep("pd[\"s0\"] = -78.0 + i * 8.6", "pd[\"s0\"] = -78.0 + i * 11.0")
rep("""	for i in 6:
		var pd: Dictionary = mk.call()
		var pair := i / 2""",
"""	for i in 4:
		var pd: Dictionary = mk.call()
		var pair := i / 2""")
rep('''	print("GATE crowd_rigged_walkers=", peds.size(),
		" npc_walkers=18 npc_crosswalk=6 npc_idle=6 tint_scale_speed=varied")''',
'''	print("GATE crowd_rigged_walkers=", peds.size(),
		" npc_walkers=14 npc_crosswalk=6 npc_idle=4 tint_scale_speed=varied")''')
# birds 24 -> 16
s = s.replace("Vector3(300, 132, 60), 13]", "Vector3(300, 132, 60), 9]")
s = s.replace("Vector3(-300, 110, -40), 11]]", "Vector3(-300, 110, -40), 7]]")
# flag poles merged into one Surf draw
rep("""	var n_flag := 0
	var fs := -58.0""",
"""	var n_flag := 0
	var poles := Surf.new()
	var fs := -58.0""")
rep("""			var pole := _box_node(Vector3(0.09, 7.6, 0.09), pole_m,
				Vector3(p.x, GZ + 3.8, p.y))
			pole.visibility_range_end = 300.0
			add_child(pole)""",
"""			poles.box(Vector3(p.x, GZ + 3.8, p.y), Vector3(0.09, 7.6, 0.09), Color.WHITE)""")
rep("""		fs += 15.0
	var n_awn := 0""",
"""		fs += 15.0
	var poles_mi := poles.build(pole_m)
	poles_mi.visibility_range_end = 300.0
	poles_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(poles_mi)
	var n_awn := 0""")
p.write_text(s)
print("perf ok", len(s.splitlines()))
