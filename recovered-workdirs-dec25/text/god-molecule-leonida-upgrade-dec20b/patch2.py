import pathlib
p = pathlib.Path.home()/"workspace/god-molecule-leonida-upgrade-dec20b/godot/main.gd"
s = p.read_text()

# fps / range args for chunked rendering
s = s.replace("const FPS := 24.0\nconst NF := 432",
"var FPS := 24.0\nvar NF := 432")
s = s.replace('''	for a in OS.get_cmdline_user_args():
		if a.begins_with("--frames="):
			max_frames = int(a.trim_prefix("--frames="))
		if a.begins_with("--start="):
			frame = int(a.trim_prefix("--start="))
			max_frames = frame + 2''',
'''	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fps="):
			FPS = float(a.trim_prefix("--fps="))
			NF = int(18.0 * FPS)
			max_frames = NF
		if a.begins_with("--frames="):
			max_frames = int(a.trim_prefix("--frames="))
		if a.begins_with("--start="):
			frame = int(a.trim_prefix("--start="))
			max_frames = frame + 2
		if a.begins_with("--range="):
			var parts := a.trim_prefix("--range=").split(":")
			frame = int(parts[0])
			max_frames = int(parts[1])''')
s = s.replace("\t_update(0.0)\n", "\t_update(frame / FPS)\n")

# restore D2 sky/grade (owner: D2 flatter than before, restore then upgrade above)
s = s.replace('''	# CC0 Poly Haven industrial_sunset_puresky 2k HDRI (pulled Dec20, manifest in pulls/)
	var sky := Sky.new()
	var pano := PanoramaSkyMaterial.new()
	pano.panorama = tex("res://assets/sunset_sky_2k.hdr")
	pano.energy_multiplier = 0.85
	sky.sky_material = pano
	sky.process_mode = Sky.PROCESS_MODE_AUTOMATIC''',
'''	# Restored D2 purple/orange procedural sky (richer than flat HDRI wash),
	# enriched sun disk; CC0 HDRI sunset kept in pulls as lighting reference.
	var sky := Sky.new()
	var ps := ProceduralSkyMaterial.new()
	ps.sky_top_color = Color(0.13, 0.11, 0.38)
	ps.sky_horizon_color = Color(0.92, 0.46, 0.34)
	ps.sky_curve = 0.09
	ps.sky_energy_multiplier = 1.25
	ps.ground_bottom_color = Color(0.08, 0.06, 0.15)
	ps.ground_horizon_color = Color(0.58, 0.30, 0.52)
	ps.ground_curve = 0.06
	ps.sun_angle_max = 24.0
	ps.sun_curve = 0.06
	sky.sky_material = ps''')
s = s.replace("env.sky_rotation = Vector3(0, deg_to_rad(115.0), 0)\n", "")
s = s.replace("env.background_energy_multiplier = 0.9", "env.background_energy_multiplier = 1.05")
s = s.replace("env.ambient_light_energy = 0.75", "env.ambient_light_energy = 0.62")
s = s.replace("env.tonemap_exposure = 1.12", "env.tonemap_exposure = 1.06")
s = s.replace("env.fog_light_color = Color(0.72, 0.46, 0.42)", "env.fog_light_color = Color(0.48, 0.30, 0.50)")
s = s.replace("env.fog_density = 0.00065", "env.fog_density = 0.0008")
s = s.replace('print("GATE ground=grass_mud_dual_scale hdri_sky=industrial_sunset_puresky_cc0 glow=on sun_shadows=on probe=on")',
'print("GATE ground=grass_mud_dual_scale sky=restored_procedural_enriched glow=on sun_shadows=on")')

# Surf gradient quad for AO skirt
s = s.replace("""	func box(center: Vector3, size: Vector3, col: Color) -> void:""",
"""	func quad_c(a: Vector3, b: Vector3, cc: Vector3, d: Vector3, cols: Array) -> void:
		var i := v.size()
		var nor := (b - a).cross(d - a).normalized()
		v.append_array([a, b, cc, d])
		var tng := (b - a).normalized()
		for k in 4:
			n.append(nor)
			c.append(cols[k])
			tan.append_array([tng.x, tng.y, tng.z, 1.0])
		idx.append_array([i, i + 1, i + 2, i, i + 2, i + 3])
	func box(center: Vector3, size: Vector3, col: Color) -> void:""")

# contact shadows + AO skirt in city build: collect during building loop
s = s.replace("\tvar rooftops := 0\n",
"\tvar rooftops := 0\n\tvar contact := Surf.new()\n\tvar skirt := Surf.new()\n\tvar n_contact := 0\n")
s = s.replace("""		surfs[4].quad(Vector3(x0, top, z1), Vector3(x1, top, z1), Vector3(x1, top, z0),
			Vector3(x0, top, z0), Color(0.62, 0.62, 0.65))""",
"""		surfs[4].quad(Vector3(x0, top, z1), Vector3(x1, top, z1), Vector3(x1, top, z0),
			Vector3(x0, top, z0), Color(0.62, 0.62, 0.65))
		# flush ground contact: AO contact shadow + dark base skirt (no floating)
		if near:
			n_contact += 1
			var gy: float = maxf(base, -0.22) + 0.03
			var ex := 1.6
			contact.quad(Vector3(x0 - ex, gy, z1 + ex), Vector3(x1 + ex, gy, z1 + ex),
				Vector3(x1 + ex, gy, z0 - ex), Vector3(x0 - ex, gy, z0 - ex), Color.WHITE)
			var dark := Color(0.02, 0.02, 0.04, 0.62)
			var clear := Color(0.02, 0.02, 0.04, 0.0)
			for k in 4:
				var a2: Vector2 = corners[k]
				var b2: Vector2 = corners[(k + 1) % 4]
				skirt.quad_c(Vector3(a2.x, base, a2.y), Vector3(b2.x, base, b2.y),
					Vector3(b2.x, base + 2.2, b2.y), Vector3(a2.x, base + 2.2, a2.y),
					[dark, dark, clear, clear])""")
s = s.replace('''	print("GATE buildings_in_crop=", buildings.size(), " rooftops_parapet_ac=", rooftops,
		" road_segs=", data["roads"].size())''',
'''	var contact_mat := StandardMaterial3D.new()
	contact_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	contact_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	contact_mat.albedo_color = Color(0.01, 0.01, 0.03, 0.42)
	contact_mat.no_depth_test = false
	add_child(contact.build(contact_mat))
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skirt_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skirt_mat.vertex_color_use_as_albedo = true
	skirt_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	add_child(skirt.build(skirt_mat))
	print("GATE buildings_in_crop=", buildings.size(), " rooftops_parapet_ac=", rooftops,
		" road_segs=", data["roads"].size(), " contact_shadow_ao_buildings=", n_contact)''')

# atmosphere systems: clouds, god rays, water, haze
atmo = '''
var atmo_mats: Array = []
func _shader_mat(code: String) -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = code
	var m := ShaderMaterial.new()
	m.shader = sh
	atmo_mats.append(m)
	return m

func _build_atmosphere() -> void:
	# clouds: instanced soft fbm billboards, sunset-lit (warm base, purple top)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var quad := QuadMesh.new()
	quad.size = Vector2(1, 0.42)
	mm.mesh = quad
	var n_cloud := 110
	mm.instance_count = n_cloud
	for i in n_cloud:
		var ang := rng.randf_range(0, TAU)
		var rad := rng.randf_range(380, 950)
		var pos := Vector3(cos(ang) * rad, rng.randf_range(150, 300), sin(ang) * rad)
		var sc := rng.randf_range(180, 420)
		var basis := Basis.from_euler(Vector3(0, -ang + PI / 2, 0)).scaled(Vector3(sc, sc, 1))
		mm.set_instance_transform(i, Transform3D(basis, pos))
		mm.set_instance_color(i, Color(rng.randf_range(0.8, 1.1),
			rng.randf_range(0.55, 0.8), rng.randf_range(0.6, 0.95), rng.randf_range(0.35, 0.7)))
	var clouds := MultiMeshInstance3D.new()
	clouds.multimesh = mm
	clouds.material_override = _shader_mat(
		"shader_type spatial; render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;\\n"
		+ "uniform float u_time = 0.0; varying vec4 icol; varying vec2 seed;\\n"
		+ "void vertex(){ icol = COLOR; seed = MODEL_MATRIX[3].xz * 0.01; VERTEX.x += sin(u_time*0.01 + seed.x) * 2.0; }\\n"
		+ "float hash(vec2 q){ return fract(sin(dot(q, vec2(127.1,311.7)))*43758.5453); }\\n"
		+ "float noise(vec2 q){ vec2 i=floor(q); vec2 f=fract(q); f=f*f*(3.0-2.0*f);"
		+ " return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }\\n"
		+ "void fragment(){ vec2 q = UV * vec2(5.0, 2.2) + seed;\\n"
		+ " float d = noise(q)*0.55 + noise(q*2.3)*0.3 + noise(q*5.1)*0.15;\\n"
		+ " vec2 c = UV - vec2(0.5, 0.45); float fall = smoothstep(0.55, 0.12, length(c*vec2(1.0,2.0)));\\n"
		+ " float a = smoothstep(0.42, 0.72, d) * fall * icol.a;\\n"
		+ " vec3 col = mix(vec3(1.0,0.52,0.36), vec3(0.42,0.34,0.62), UV.y) * icol.rgb;\\n"
		+ " ALBEDO = col; ALPHA = a; }")
	clouds.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(clouds)
	# god rays: additive slanted shafts along sun azimuth, subtle
	var rays := Surf.new()
	for i in 8:
		var p := road_pos(-90.0 + i * 26.0, -60.0)
		var top := Vector3(p.x, 150.0, p.y)
		var bot := Vector3(p.x + 85.0, 0.0, p.y + 30.0)
		var side := Vector3(9.0, 0, -14.0)
		rays.quad_c(top - side, top + side, bot + side, bot - side,
			[Color(1, 0.62, 0.38, 0.0), Color(1, 0.62, 0.38, 0.0),
			 Color(1, 0.62, 0.38, 0.10), Color(1, 0.62, 0.38, 0.10)])
	var ray_mat := StandardMaterial3D.new()
	ray_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ray_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ray_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	ray_mat.vertex_color_use_as_albedo = true
	ray_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ray_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var ray_mi := rays.build(ray_mat)
	ray_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ray_mi)
	# Leonida bay water: animated specular plane behind city, sun glint + foam edge
	var water := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1600, 520)
	pm.subdivide_width = 4
	pm.subdivide_depth = 4
	water.mesh = pm
	var wp := road_pos(0, 330)
	water.position = Vector3(wp.x, -0.05, wp.y)
	water.rotation.y = atan2(DIR.x, DIR.y) + PI / 2
	water.material_override = _shader_mat(
		"shader_type spatial; render_mode specular_schlick_ggx;\\n"
		+ "uniform float u_time = 0.0; varying vec3 wp;\\n"
		+ "void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz; }\\n"
		+ "void fragment(){ vec2 q = wp.xz;\\n"
		+ " float w1 = sin(q.x*0.55 + u_time*1.3) * sin(q.y*0.48 - u_time*1.1);\\n"
		+ " float w2 = sin(q.x*1.7 - u_time*2.0 + q.y*1.3);\\n"
		+ " NORMAL_MAP = vec3(0.5 + w1*0.14 + w2*0.05, 0.5 + w2*0.11, 1.0); NORMAL_MAP_DEPTH = 0.7;\\n"
		+ " float fres = pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 3.0);\\n"
		+ " ALBEDO = mix(vec3(0.015,0.07,0.11), vec3(0.85,0.42,0.34), fres*0.75);\\n"
		+ " ROUGHNESS = 0.06; SPECULAR = 1.0; METALLIC = 0.0; }")
	add_child(water)
	print("GATE clouds=", n_cloud, " god_ray_shafts=8 water_bay=animated_specular atmosphere=fog+sun_scatter")

'''
s = s.replace("func _build_cars() -> void:", atmo + "func _build_cars() -> void:")
s = s.replace("\t_build_ground_detail()\n", "\t_build_ground_detail()\n\t_build_atmosphere()\n")
s = s.replace('\tif blade_mat: blade_mat.set_shader_parameter("u_time", tt)\n',
'''\tif blade_mat: blade_mat.set_shader_parameter("u_time", tt)
	for m in atmo_mats: m.set_shader_parameter("u_time", tt)
''')

# car/ped contact blobs
s = s.replace('''		car.add_child(_box_node(Vector3(1.7, 0.02, 6.6), smear_m, Vector3(0, 0.05, 0)))''',
'''		car.add_child(_box_node(Vector3(1.7, 0.02, 6.6), smear_m, Vector3(0, 0.05, 0)))
		var blob_m := col_mat(Color(0.01, 0.01, 0.03, 0.5), 1.0)
		blob_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		blob_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		car.add_child(_box_node(Vector3(2.3, 0.015, 5.4), blob_m, Vector3(0, 0.035, 0)))''')
p.write_text(s)
print("patch2 ok", len(s))
