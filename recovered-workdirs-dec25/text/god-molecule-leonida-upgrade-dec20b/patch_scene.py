import pathlib
p = pathlib.Path.home()/"workspace/god-molecule-leonida-upgrade-dec20b/godot/main.gd"
s = p.read_text()

# --- add shader + material factory after col_mat ---
shader_code = '''
# Dual-scale anti-tile ground shader (Dec20 Leonida upgrade):
# two rotated scales blended by world noise kills big square tile seams;
# wet puddle mask from noise lowers roughness for sky/lamp reflection.
const GROUND_SHADER := """
shader_type spatial;
render_mode specular_schlick_ggx;
uniform sampler2D tex_a : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor_a : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rough_a : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tex_b : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float scale_a = 6.0;
uniform float scale_b = 9.0;
uniform vec3 tint_a = vec3(1.0);
uniform vec3 tint_b = vec3(1.0);
uniform float mix_b = 0.35;
uniform float wet = 0.6;
uniform float rough_mul = 0.9;
varying vec3 wp;
float hash(vec2 q){ return fract(sin(dot(q, vec2(127.1,311.7))) * 43758.5453); }
float vnoise(vec2 q){
	vec2 i = floor(q); vec2 f = fract(q); f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
		mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y);
}
vec3 dual(sampler2D t, vec2 base, float sc, float blend){
	vec2 r = mat2(vec2(0.8,-0.6),vec2(0.6,0.8)) * base;
	vec3 c1 = texture(t, base/sc).rgb;
	vec3 c2 = texture(t, r/(sc*3.7) + vec2(0.37,0.73)).rgb;
	return mix(c1, c2, blend);
}
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz; }
void fragment(){
	float n_big = vnoise(wp.xz*0.018) * 0.65 + vnoise(wp.xz*0.09) * 0.35;
	float n_mid = vnoise(wp.xz*0.35);
	vec3 ca = dual(tex_a, wp.xz, scale_a, clamp(n_big*1.4-0.2,0.0,1.0)) * tint_a;
	vec3 cb = dual(tex_b, wp.xz + 31.7, scale_b, clamp(n_mid*1.3-0.15,0.0,1.0)) * tint_b;
	float fb = clamp(mix_b + (n_big-0.5)*0.9, 0.0, 1.0);
	vec3 alb = mix(ca, cb, fb);
	float rough = dual(rough_a, wp.xz, scale_a, 0.5).r * rough_mul;
	vec2 ruv = mat2(vec2(0.8,-0.6),vec2(0.6,0.8)) * wp.xz;
	vec3 n1 = texture(nor_a, wp.xz/scale_a).rgb;
	vec3 n2 = texture(nor_a, ruv/(scale_a*3.7) + vec2(0.37,0.73)).rgb;
	NORMAL_MAP = mix(n1, n2, clamp(n_big*1.4-0.2,0.0,1.0));
	NORMAL_MAP_DEPTH = 0.85;
	float pud = smoothstep(0.62, 0.78, vnoise(wp.xz*0.22) * 0.7 + vnoise(wp.xz*0.8) * 0.3) * wet;
	alb *= mix(1.0 - wet*0.28, 0.45, pud);
	ALBEDO = alb;
	ROUGHNESS = mix(clamp(rough,0.08,1.0), 0.04, pud);
	SPECULAR = mix(0.35, 1.0, pud);
	METALLIC = 0.0;
}
"""
var ground_mats: Array = []
func ground_mat(diff: String, nor: String, rough: String, diff_b: String,
		scale_a: float, tint_a: Color, tint_b: Color, mix_b: float,
		wet: float, rough_mul: float) -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = GROUND_SHADER
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("tex_a", tex(diff))
	m.set_shader_parameter("nor_a", tex(nor))
	m.set_shader_parameter("rough_a", tex(rough))
	m.set_shader_parameter("tex_b", tex(diff_b))
	m.set_shader_parameter("scale_a", scale_a)
	m.set_shader_parameter("scale_b", scale_a * 1.6)
	m.set_shader_parameter("tint_a", Vector3(tint_a.r, tint_a.g, tint_a.b))
	m.set_shader_parameter("tint_b", Vector3(tint_b.r, tint_b.g, tint_b.b))
	m.set_shader_parameter("mix_b", mix_b)
	m.set_shader_parameter("wet", wet)
	m.set_shader_parameter("rough_mul", rough_mul)
	ground_mats.append(m)
	return m
'''
anchor = "# merged quad builder: arrays per surface"
assert anchor in s
s = s.replace(anchor, shader_code + "\n" + anchor)

# --- Surf: add tangents so NORMAL_MAP works on merged quads ---
s = s.replace("""	var c := PackedColorArray()""",
"""	var c := PackedColorArray()
	var tan := PackedFloat32Array()""")
s = s.replace("""		for k in 4:
			n.append(nor)
			c.append(col)""",
"""		var tng := (b - a).normalized()
		for k in 4:
			n.append(nor)
			c.append(col)
			tan.append_array([tng.x, tng.y, tng.z, 1.0])""")
s = s.replace("""		arr[Mesh.ARRAY_COLOR] = c""",
"""		arr[Mesh.ARRAY_COLOR] = c
		arr[Mesh.ARRAY_TANGENT] = tan""")

# --- environment: HDRI sky, glow, shadows, fog, exposure ---
old_env = s[s.index("func _build_env()"):s.index("func _build_city()")]
new_env = '''func _build_env() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	# CC0 Poly Haven industrial_sunset_puresky 2k HDRI (pulled Dec20, manifest in pulls/)
	var sky := Sky.new()
	var pano := PanoramaSkyMaterial.new()
	pano.panorama = tex("res://assets/sunset_sky_2k.hdr")
	pano.energy_multiplier = 0.85
	sky.sky_material = pano
	sky.process_mode = Sky.PROCESS_MODE_AUTOMATIC
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.sky_rotation = Vector3(0, deg_to_rad(115.0), 0)
	env.background_energy_multiplier = 0.9
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.75
	env.ambient_light_sky_contribution = 0.85
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.12
	env.tonemap_white = 1.1
	env.glow_enabled = true
	env.glow_intensity = 0.45
	env.glow_strength = 0.9
	env.glow_bloom = 0.06
	env.fog_enabled = true
	env.fog_light_color = Color(0.72, 0.46, 0.42)
	env.fog_light_energy = 0.75
	env.fog_sun_scatter = 0.35
	env.fog_density = 0.00065
	env.fog_sky_affect = 0.55
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.05
	env.adjustment_saturation = 1.12
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-24, -115, 0)
	sun.light_color = Color(1.0, 0.58, 0.36)
	sun.light_energy = 2.1
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 420.0
	sun.shadow_blur = 1.4
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-50, 60, 0)
	fill.light_color = Color(0.45, 0.58, 0.95)
	fill.light_energy = 0.32
	add_child(fill)
	# reflection probe over hero street: wet asphalt/puddles pick up lamps+sky
	var probe := ReflectionProbe.new()
	probe.size = Vector3(170, 60, 170)
	probe.origin_offset = Vector3(0, 8, 0)
	probe.intensity = 0.85
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	add_child(probe)
	# ground: CC0 aerial_grass_rock + held CC0 brown_mud_03, dual-scale anti-tile
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(2200, 2200)
	pm.subdivide_width = 8
	pm.subdivide_depth = 8
	g.mesh = pm
	g.position.y = -0.25
	g.material_override = ground_mat("res://assets/grass_diff.jpg",
		"res://assets/grass_nor.jpg", "res://assets/grass_rough.jpg",
		"res://assets/mud_diff.jpg", 7.0, Color(0.62, 0.72, 0.52),
		Color(0.55, 0.48, 0.40), 0.30, 0.45, 0.95)
	add_child(g)
	print("GATE ground=grass_mud_dual_scale hdri_sky=industrial_sunset_puresky_cc0 glow=on sun_shadows=on probe=on")

'''
s = s.replace(old_env, new_env)

# --- city materials: roads/sidewalk dual-scale shader, roof hack removed ---
s = s.replace('''	var roof := pbr("roof wet concrete PBR triplanar", "res://assets/concrete_diff.jpg",
		"res://assets/concrete_rough.jpg", "", "", 9.0, 0.32, 0.0, 0.12)
	roof.albedo_color = Color(2.4, 2.2, 1.9)
	roof.emission_enabled = true
	roof.emission_texture = tex("res://assets/concrete_diff.jpg")
	roof.emission = Color(0.55, 0.48, 0.40)
	roof.emission_energy_multiplier = 0.55''',
'''	var roof := pbr("roof wet concrete PBR triplanar", "res://assets/concrete_diff.jpg",
		"res://assets/concrete_rough.jpg", "res://assets/concrete_nor.jpg", "", 9.0, 0.30, 0.0, 0.08)
	roof.albedo_color = Color(0.85, 0.82, 0.78)''')
s = s.replace('''	var asphalt := pbr("wet asphalt_03 CC0 PBR triplanar", "res://assets/asphalt_diff.jpg",
		"res://assets/asphalt_rough.jpg", "res://assets/asphalt_nor.jpg", "", 7.0, 0.20, 0.0, 0.30)
	var walk := pbr("sidewalk wet concrete PBR triplanar", "res://assets/concrete_diff.jpg",
		"res://assets/concrete_rough.jpg", "res://assets/concrete_nor.jpg", "", 9.0, 0.38, 0.0, 0.10)''',
'''	# wet roads/sidewalks: dual-scale anti-tile shader over held CC0 asphalt_03/concrete
	var asphalt := ground_mat("res://assets/asphalt_diff.jpg",
		"res://assets/asphalt_nor.jpg", "res://assets/asphalt_rough.jpg",
		"res://assets/mud_diff.jpg", 6.0, Color(0.72, 0.74, 0.80),
		Color(0.30, 0.28, 0.26), 0.10, 0.95, 0.42)
	var walk := ground_mat("res://assets/concrete_diff.jpg",
		"res://assets/concrete_nor.jpg", "res://assets/concrete_rough.jpg",
		"res://assets/grass_diff.jpg", 5.0, Color(0.80, 0.80, 0.82),
		Color(0.42, 0.52, 0.36), 0.08, 0.65, 0.55)''')

# --- ground detail: grass blades, bushes, curbs, verges ---
detail = '''
var blade_mat: ShaderMaterial
func _build_ground_detail() -> void:
	# grass verges along hero road (raised strips, brighter grass shader)
	var verge := ground_mat("res://assets/grass_diff.jpg",
		"res://assets/grass_nor.jpg", "res://assets/grass_rough.jpg",
		"res://assets/mud_diff.jpg", 4.5, Color(0.78, 0.95, 0.62),
		Color(0.50, 0.44, 0.36), 0.16, 0.5, 0.9)
	var vs := Surf.new()
	var curb := Surf.new()
	var s0 := -80.0
	while s0 < 80.0:
		for off in [11.6, -11.6]:
			var a := road_pos(s0, off - 1.4)
			var b := road_pos(s0, off + 1.4)
			var c := road_pos(s0 + 8.0, off + 1.4)
			var d := road_pos(s0 + 8.0, off - 1.4)
			vs.quad(Vector3(a.x, GZ + 0.04, a.y), Vector3(b.x, GZ + 0.04, b.y),
				Vector3(c.x, GZ + 0.04, c.y), Vector3(d.x, GZ + 0.04, d.y), Color.WHITE)
		for off in [10.05, -10.05]:
			var p := road_pos(s0 + 4.0, off)
			curb.box(Vector3(p.x, GZ + 0.07, p.y), Vector3(0.28, 0.16, 8.0), Color.WHITE)
		s0 += 8.0
	add_child(vs.build(verge))
	add_child(curb.build(col_mat(Color(0.42, 0.43, 0.46), 0.35, 0.05)))
	# instanced grass blades on verges: procedural blade silhouettes, wind sway
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var quad := QuadMesh.new()
	quad.size = Vector2(0.55, 0.6)
	quad.center_offset = Vector3(0, 0.3, 0)
	mm.mesh = quad
	var n_blades := 6000
	mm.instance_count = n_blades
	for i in n_blades:
		var off := (11.6 + rng.randf_range(-1.3, 1.3)) * (1.0 if i % 2 == 0 else -1.0)
		var p := road_pos(rng.randf_range(-78, 78), off)
		var basis := Basis.from_euler(Vector3(0, rng.randf_range(0, TAU), 0)).scaled(
			Vector3.ONE * rng.randf_range(0.7, 1.35))
		mm.set_instance_transform(i, Transform3D(basis, Vector3(p.x, GZ + 0.03, p.y)))
		mm.set_instance_color(i, Color(rng.randf_range(0.25, 0.5),
			rng.randf_range(0.55, 0.9), rng.randf_range(0.18, 0.35)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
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
	mmi.material_override = blade_mat
	add_child(mmi)
	# bushes along verges
	var bush_mats := [col_mat(Color(0.05, 0.20, 0.07), 0.8),
		col_mat(Color(0.08, 0.26, 0.09), 0.8), col_mat(Color(0.04, 0.15, 0.10), 0.85)]
	var n_bush := 0
	var bs := -72.0
	while bs < 76.0:
		for off in [12.6, -12.6]:
			if rng.randf() < 0.72:
				var p := road_pos(bs + rng.randf_range(-2, 2), off + rng.randf_range(-0.5, 0.5))
				var b := MeshInstance3D.new()
				var sm := SphereMesh.new()
				sm.radius = rng.randf_range(0.55, 0.95)
				sm.height = sm.radius * 1.5
				sm.radial_segments = 10
				sm.rings = 6
				b.mesh = sm
				b.material_override = bush_mats[n_bush % 3]
				b.position = Vector3(p.x, GZ + sm.radius * 0.55, p.y)
				b.scale = Vector3(1.25, 0.8, 1.0)
				add_child(b)
				n_bush += 1
		bs += 6.5
	print("GATE grass_blades=", n_blades, " bushes=", n_bush, " verges_curbs=hero_road")

'''
s = s.replace("func _build_cars() -> void:", detail + "func _build_cars() -> void:")
s = s.replace("\t_build_street_props()\n", "\t_build_street_props()\n\t_build_ground_detail()\n")
# wind time uniform
s = s.replace("\t# rain fall wrap\n",
"\tif blade_mat: blade_mat.set_shader_parameter(\"u_time\", tt)\n\t# rain fall wrap\n")
p.write_text(s)
print("patched", len(s))
