#!/usr/bin/env python3
"""Living-world lane patch on copied dec20b main.gd. Assertive replacements."""
import pathlib
p = pathlib.Path(__file__).parent / "godot/main.gd"
s = p.read_text()
def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"NOT FOUND: {old[:120]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

# 1 globals
rep("var rng := RandomNumberGenerator.new()",
"""var rng := RandomNumberGenerator.new()
# --- living-world lane (Dec 20): NPC/traffic life, culling/LOD, env life ---
var birds: Array = []
var flags: Array = []
var palm_tops: Array = []
var grass_chunks: Array = []  # {node, center, count}
var tile_stats := {"tiles": 0, "near_tiles": 0, "far_tiles": 0, "buildings": 0,
	"near_buildings": 0, "far_buildings": 0, "road_tiles": 0}
var tile_centers: Array = []  # {center:Vector3, buildings:int, far:bool}
var bush_count := 0
const NPC_SPAWN_R := 280.0
const CAR_SPAWN_R := 300.0
const TILE_VIS_END := 780.0""")

# 2 Surf.build offset for spatial tiles (real frustum + visibility_range culling)
rep("""	func build(mat: Material) -> MeshInstance3D:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v""",
"""	func build(mat: Material, offset := Vector3.ZERO) -> MeshInstance3D:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		if offset != Vector3.ZERO:
			var vv := PackedVector3Array()
			vv.resize(v.size())
			for i in v.size():
				vv[i] = v[i] - offset
			arr[Mesh.ARRAY_VERTEX] = vv
		else:
			arr[Mesh.ARRAY_VERTEX] = v""")

# 3 ready: living env build
rep('	if not "--norain" in args: _build_rain()',
'''	if not "--norain" in args: _build_rain()
	_build_living_env()''')

# 4 city tiling + far LOD materials
rep("""	var surfs := [Surf.new(), Surf.new(), Surf.new(), Surf.new(), Surf.new()]""",
"""	# LOD: far tiles (>300m from hero) use simplified albedo-only facade/roof
	# materials (no normal/emission/roughness maps); near tiles full PBR.
	var far_facades := []
	for ch in ["a", "b", "c"]:
		far_facades.append(pbr("far LOD facade " + ch, "res://assets/facade_%s_diff.jpg" % ch,
			"", "", "", 13.0, 0.85, 0.0, 0.0))
	var far_roof := col_mat(Color(0.52, 0.47, 0.42), 0.9)
	# spatial tiles 128m: each tile MeshInstance gets visibility_range culling
	var tile_surfs := {}  # Vector2i -> [5 Surf]
	var tile_bcount := {}
	var contact_tiles := {}
	var skirt_tiles := {}""")
rep("""	var contact := Surf.new()
	var skirt := Surf.new()
	var n_contact := 0""",
"""	var n_contact := 0""")
# inside building loop: pick tile surfs
rep("""		var col: Color = palette[absi(int(b[0]) * 31 + int(b[1])) % palette.size()]""",
"""		var bcx := (x0 + x1) * 0.5
		var bcz := (z0 + z1) * 0.5
		var tkey := Vector2i(int(floor(bcx / 128.0)), int(floor(bcz / 128.0)))
		if not tile_surfs.has(tkey):
			tile_surfs[tkey] = [Surf.new(), Surf.new(), Surf.new(), Surf.new(), Surf.new()]
			tile_bcount[tkey] = 0
			contact_tiles[tkey] = Surf.new()
			skirt_tiles[tkey] = Surf.new()
		var surfs: Array = tile_surfs[tkey]
		tile_bcount[tkey] += 1
		var col: Color = palette[absi(int(b[0]) * 31 + int(b[1])) % palette.size()]""")
rep("			contact.quad(", "			contact_tiles[tkey].quad(")
rep("				skirt.quad_c(", "				skirt_tiles[tkey].quad_c(")
# build tiles instead of 5 merged
rep("""	var mats := [facades[0], facades[1], facades[2], store, roof]
	for i in 5:
		add_child(surfs[i].build(mats[i]))""",
"""	var mats := [facades[0], facades[1], facades[2], store, roof]
	var far_mats := [far_facades[0], far_facades[1], far_facades[2], far_facades[0], far_roof]
	for tkey in tile_surfs.keys():
		var center := Vector3(tkey.x * 128.0 + 64.0, 0, tkey.y * 128.0 + 64.0)
		var is_far := Vector2(center.x, center.z).length() > 300.0
		tile_stats["tiles"] += 1
		tile_stats["buildings"] += tile_bcount[tkey]
		if is_far:
			tile_stats["far_tiles"] += 1
			tile_stats["far_buildings"] += tile_bcount[tkey]
		else:
			tile_stats["near_tiles"] += 1
			tile_stats["near_buildings"] += tile_bcount[tkey]
		tile_centers.append({"center": center, "buildings": tile_bcount[tkey], "far": is_far})
		var use_mats: Array = far_mats if is_far else mats
		for i in 5:
			var sf: Surf = tile_surfs[tkey][i]
			if sf.v.size() == 0:
				continue
			var mi := sf.build(use_mats[i], center)
			mi.position = center
			mi.visibility_range_end = TILE_VIS_END
			mi.visibility_range_end_margin = 140.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			add_child(mi)""")
# roads tiled 256m
rep("""	for extra in [7.0, 0.0]:
		var sf := Surf.new()
		var zoff := 0.01 if extra > 0.0 else 0.03
		for r in data["roads"]:
			var wid: float = (widths[int(r[0])] + extra) / 2.0
			var p1 := Vector2(r[1], -r[2]); var p2 := Vector2(r[4], -r[5])
			var d := p2 - p1
			if d.length() < 0.5: continue
			var pp := Vector2(-d.y, d.x).normalized() * wid
			sf.quad(Vector3(p1.x + pp.x, r[3] + zoff, p1.y + pp.y),
				Vector3(p1.x - pp.x, r[3] + zoff, p1.y - pp.y),
				Vector3(p2.x - pp.x, r[6] + zoff, p2.y - pp.y),
				Vector3(p2.x + pp.x, r[6] + zoff, p2.y + pp.y), Color.WHITE)
		add_child(sf.build(walk if extra > 0.0 else asphalt))""",
"""	for extra in [7.0, 0.0]:
		var road_tiles := {}
		var zoff := 0.01 if extra > 0.0 else 0.03
		for r in data["roads"]:
			var wid: float = (widths[int(r[0])] + extra) / 2.0
			var p1 := Vector2(r[1], -r[2]); var p2 := Vector2(r[4], -r[5])
			var d := p2 - p1
			if d.length() < 0.5: continue
			var mid := (p1 + p2) * 0.5
			var rk := Vector2i(int(floor(mid.x / 256.0)), int(floor(mid.y / 256.0)))
			if not road_tiles.has(rk):
				road_tiles[rk] = Surf.new()
			var pp := Vector2(-d.y, d.x).normalized() * wid
			road_tiles[rk].quad(Vector3(p1.x + pp.x, r[3] + zoff, p1.y + pp.y),
				Vector3(p1.x - pp.x, r[3] + zoff, p1.y - pp.y),
				Vector3(p2.x - pp.x, r[6] + zoff, p2.y - pp.y),
				Vector3(p2.x + pp.x, r[6] + zoff, p2.y + pp.y), Color.WHITE)
		for rk in road_tiles.keys():
			var rc := Vector3(rk.x * 256.0 + 128.0, 0, rk.y * 256.0 + 128.0)
			var rmi := road_tiles[rk].build(walk if extra > 0.0 else asphalt, rc)
			rmi.position = rc
			rmi.visibility_range_end = 900.0
			rmi.visibility_range_end_margin = 160.0
			rmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			rmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(rmi)
			tile_stats["road_tiles"] += 1""")
# contact/skirt tiled
rep("""	add_child(contact.build(contact_mat))""",
"""	for tkey in contact_tiles.keys():
		if contact_tiles[tkey].v.size() == 0:
			continue
		var cc := Vector3(tkey.x * 128.0 + 64.0, 0, tkey.y * 128.0 + 64.0)
		var cmi := contact_tiles[tkey].build(contact_mat, cc)
		cmi.position = cc
		cmi.visibility_range_end = 420.0
		cmi.visibility_range_end_margin = 80.0
		cmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(cmi)""")
rep("""	add_child(skirt.build(skirt_mat))""",
"""	for tkey in skirt_tiles.keys():
		if skirt_tiles[tkey].v.size() == 0:
			continue
		var sc2 := Vector3(tkey.x * 128.0 + 64.0, 0, tkey.y * 128.0 + 64.0)
		var smi := skirt_tiles[tkey].build(skirt_mat, sc2)
		smi.position = sc2
		smi.visibility_range_end = 420.0
		smi.visibility_range_end_margin = 80.0
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(smi)""")
rep('''	print("GATE buildings_in_crop=", buildings.size(), " rooftops_parapet_ac=", rooftops,
		" road_segs=", data["roads"].size(), " contact_shadow_ao_buildings=", n_contact)''',
'''	print("GATE buildings_in_crop=", buildings.size(), " rooftops_parapet_ac=", rooftops,
		" road_segs=", data["roads"].size(), " contact_shadow_ao_buildings=", n_contact)
	print("LIVING_LOD tiles=", tile_stats["tiles"], " near_tiles=", tile_stats["near_tiles"],
		" far_lod_tiles=", tile_stats["far_tiles"], " near_buildings_full_pbr=", tile_stats["near_buildings"],
		" far_buildings_simplified=", tile_stats["far_buildings"],
		" road_tiles=", tile_stats["road_tiles"], " tile_vis_end=", TILE_VIS_END)''')

# 5 street props: visibility + per-palm sway tops + crosswalks
rep("""	var dash_mi := dash.build(col_mat(Color(0.9, 0.85, 0.6), 0.35, 0.0, 0.25))
	add_child(dash_mi)""",
"""	var dash_mi := dash.build(col_mat(Color(0.9, 0.85, 0.6), 0.35, 0.0, 0.25))
	dash_mi.visibility_range_end = 340.0
	dash_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dash_mi)
	# crosswalks: zebra stripes across hero road (crossing group uses s=2)
	var zebra := Surf.new()
	for cs in [2.0, -38.0, 42.0]:
		var off := -6.4
		while off < 6.6:
			var a := road_pos(cs - 1.5, off)
			var b := road_pos(cs + 1.5, off)
			var c := road_pos(cs + 1.5, off + 0.85)
			var d := road_pos(cs - 1.5, off + 0.85)
			zebra.quad(Vector3(a.x, GZ + 0.065, a.y), Vector3(b.x, GZ + 0.065, b.y),
				Vector3(c.x, GZ + 0.065, c.y), Vector3(d.x, GZ + 0.065, d.y), Color.WHITE)
			off += 1.7
	var zebra_mi := zebra.build(col_mat(Color(0.88, 0.88, 0.84), 0.4, 0.0, 0.12))
	zebra_mi.visibility_range_end = 340.0
	zebra_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(zebra_mi)""")
rep("""	add_child(pud.build(col_mat(Color(0.16, 0.22, 0.34), 0.03, 0.55)))""",
"""	var pud_mi := pud.build(col_mat(Color(0.16, 0.22, 0.34), 0.03, 0.55))
	pud_mi.visibility_range_end = 340.0
	pud_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pud_mi)""")
# palms: per-palm frond node pivoting at crown for sway
rep("""	s = -55.0
	while s < 65.0:
		for off in [9.5, -9.5]:
			var p := road_pos(s + rng.randf_range(-2, 2), off)
			trunk.box(Vector3(p.x, GZ + 3.75, p.y), Vector3(0.3, 7.5, 0.3), Color.WHITE)
			for k in 8:
				var a := k / 8.0 * TAU
				var tip := Vector3(p.x + cos(a) * 2.6, GZ + 6.9, p.y + sin(a) * 2.6)
				var top := Vector3(p.x, GZ + 7.7, p.y)
				var side := Vector3(-sin(a), 0, cos(a)) * 0.3
				leaf.quad(top - side, top + side, tip, tip, Color.WHITE)
		s += 13.0""",
"""	s = -55.0
	while s < 65.0:
		for off in [9.5, -9.5]:
			var p := road_pos(s + rng.randf_range(-2, 2), off)
			trunk.box(Vector3(p.x, GZ + 3.75, p.y), Vector3(0.3, 7.5, 0.3), Color.WHITE)
			var crown := Surf.new()
			for k in 8:
				var a := k / 8.0 * TAU
				var tip := Vector3(cos(a) * 2.6, -0.8, sin(a) * 2.6)
				var side := Vector3(-sin(a), 0, cos(a)) * 0.3
				crown.quad(-side, side, tip, tip, Color.WHITE)
			var crown_mi := crown.build(col_mat(Color(0.03, 0.16, 0.07), 0.5))
			crown_mi.material_override.cull_mode = BaseMaterial3D.CULL_DISABLED
			crown_mi.position = Vector3(p.x, GZ + 7.7, p.y)
			crown_mi.visibility_range_end = 300.0
			crown_mi.visibility_range_end_margin = 60.0
			add_child(crown_mi)
			palm_tops.append({"node": crown_mi, "phase": rng.randf_range(0, TAU)})
		s += 13.0""")
rep("""	add_child(pole.build(col_mat(Color(0.12, 0.13, 0.16), 0.5, 0.6)))
	add_child(bulb.build(col_mat(Color(1.0, 0.75, 0.45), 0.3, 0.0, 6.0)))
	add_child(trunk.build(col_mat(Color(0.16, 0.12, 0.09), 0.55)))
	var leaf_mat := col_mat(Color(0.03, 0.16, 0.07), 0.5)
	leaf_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	add_child(leaf.build(leaf_mat))""",
"""	for prop in [[pole, col_mat(Color(0.12, 0.13, 0.16), 0.5, 0.6)],
			[bulb, col_mat(Color(1.0, 0.75, 0.45), 0.3, 0.0, 6.0)],
			[trunk, col_mat(Color(0.16, 0.12, 0.09), 0.55)]]:
		var pmi: MeshInstance3D = prop[0].build(prop[1])
		pmi.visibility_range_end = 340.0
		pmi.visibility_range_end_margin = 60.0
		add_child(pmi)""")
rep('	print("GATE puddles=", npud, " streetlights_point=", nlights)',
'''	print("GATE puddles=", npud, " streetlights_point=", nlights,
		" crosswalks=3 palm_crowns_swaying=", palm_tops.size())''')

# 6 grass chunks with distance culling + bushes visibility
old_grass = s[s.index("\tvar mm := MultiMesh.new()\n\tmm.transform_format = MultiMesh.TRANSFORM_3D\n\tmm.use_colors = true"):
	s.index("\t# bushes along verges")]
new_grass = '''	var n_blades := 6000
	var n_chunks := 8
	var per_chunk := n_blades / n_chunks
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode cull_disabled;\\n" \\
		+ "uniform float u_time = 0.0;\\n" \\
		+ "varying vec3 icol;\\n" \\
		+ "void vertex(){ icol = COLOR.rgb; float sway = sin(u_time*1.7 + MODEL_MATRIX[3].x*0.35 + MODEL_MATRIX[3].z*0.27) * 0.09; VERTEX.x += sway * UV.y; VERTEX.z += sway * 0.6 * UV.y; }\\n" \\
		+ "void fragment(){ float x = UV.x; float blade = 0.0;\\n" \\
		+ " for(int k=0;k<5;k++){ float cx = 0.1 + float(k)*0.2; float w = 0.045*(1.0-UV.y*0.85); float lean = (float(k)-2.0)*0.05*UV.y; if(abs(x-cx-lean) < w) blade = 1.0; }\\n" \\
		+ " if(blade < 0.5) discard; ALBEDO = icol * (0.45 + UV.y*0.75); ROUGHNESS = 0.75; SPECULAR = 0.25; }"
	blade_mat = ShaderMaterial.new()
	blade_mat.shader = sh
	for ci in n_chunks:
		var s_lo := -80.0 + ci * 20.0
		var ctr2 := road_pos(s_lo + 10.0, 0)
		var center := Vector3(ctr2.x, GZ, ctr2.y)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		var quad := QuadMesh.new()
		quad.size = Vector2(0.55, 0.6)
		quad.center_offset = Vector3(0, 0.3, 0)
		mm.mesh = quad
		mm.instance_count = per_chunk
		for i in per_chunk:
			var off := (11.6 + rng.randf_range(-1.3, 1.3)) * (1.0 if i % 2 == 0 else -1.0)
			var p := road_pos(rng.randf_range(s_lo, s_lo + 20.0), off)
			var basis := Basis.from_euler(Vector3(0, rng.randf_range(0, TAU), 0)).scaled(
				Vector3.ONE * rng.randf_range(0.7, 1.35))
			mm.set_instance_transform(i, Transform3D(basis,
				Vector3(p.x, GZ + 0.03, p.y) - center))
			mm.set_instance_color(i, Color(rng.randf_range(0.25, 0.5),
				rng.randf_range(0.55, 0.9), rng.randf_range(0.18, 0.35)))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = blade_mat
		mmi.position = center
		mmi.visibility_range_end = 215.0
		mmi.visibility_range_end_margin = 55.0
		mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
		grass_chunks.append({"node": mmi, "center": center, "count": per_chunk})
'''
s = s.replace(old_grass, new_grass)
rep("""				b.scale = Vector3(1.25, 0.8, 1.0)
				add_child(b)""",
"""				b.scale = Vector3(1.25, 0.8, 1.0)
				b.visibility_range_end = 230.0
				b.visibility_range_end_margin = 50.0
				add_child(b)""")
rep('	print("GATE grass_blades=", n_blades, " bushes=", n_bush, " verges_curbs=hero_road")',
'''	bush_count = n_bush
	print("GATE grass_blades=", n_blades, " bushes=", n_bush, " verges_curbs=hero_road",
		" grass_chunks_culled=", grass_chunks.size(), " grass_vis_end=215")''')

p.write_text(s)
print("part1 ok", len(s.splitlines()))
