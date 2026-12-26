import pathlib
root = pathlib.Path.home()/"workspace/god-molecule-leonida-upgrade-dec20b"
p = root/"godot/main.gd"; s = p.read_text()

# UVs on merged quads (meters) -> facades/roofs drop triplanar (3x samples) for 1x UV PBR
s = s.replace("""	var tan := PackedFloat32Array()""",
"""	var tan := PackedFloat32Array()
	var uv := PackedVector2Array()""")
s = s.replace("""		var tng := (b - a).normalized()
		for k in 4:
			n.append(nor)
			c.append(col)
			tan.append_array([tng.x, tng.y, tng.z, 1.0])""",
"""		var tng := (b - a).normalized()
		var w := a.distance_to(b)
		var h := a.distance_to(d)
		uv.append_array([Vector2(0, h), Vector2(w, h), Vector2(w, 0), Vector2(0, 0)])
		for k in 4:
			n.append(nor)
			c.append(col)
			tan.append_array([tng.x, tng.y, tng.z, 1.0])""")
s = s.replace("""		var tng := (b - a).normalized()
		for k in 4:
			n.append(nor)
			c.append(cols[k])""",
"""		var tng := (b - a).normalized()
		var w := a.distance_to(b)
		var h := a.distance_to(d)
		uv.append_array([Vector2(0, h), Vector2(w, h), Vector2(w, 0), Vector2(0, 0)])
		for k in 4:
			n.append(nor)
			c.append(cols[k])""")
s = s.replace("""		arr[Mesh.ARRAY_TANGENT] = tan""",
"""		arr[Mesh.ARRAY_TANGENT] = tan
		arr[Mesh.ARRAY_TEX_UV] = uv""")
s = s.replace("\tm.uv1_triplanar = true\n", "\tm.uv1_triplanar = false\n")
s = s.replace("m.set('texture_repeat', 1)",
"m.set('texture_repeat', 1)\n\tm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS")

# ground shader: fewer samples (diff dual-scale, nor/rough/mud single), no aniso
s = s.replace("filter_linear_mipmap_anisotropic", "filter_linear_mipmap")
s = s.replace("""	vec3 cb = dual(tex_b, wp.xz + 31.7, scale_b, clamp(n_mid*1.3-0.15,0.0,1.0)) * tint_b;""",
"""	vec3 cb = texture(tex_b, (wp.xz + 31.7)/scale_b).rgb * tint_b;""")
s = s.replace("""	float rough = dual(rough_a, wp.xz, scale_a, 0.5).r * rough_mul;
	vec2 ruv = mat2(vec2(0.8,-0.6),vec2(0.6,0.8)) * wp.xz;
	vec3 n1 = texture(nor_a, wp.xz/scale_a).rgb;
	vec3 n2 = texture(nor_a, ruv/(scale_a*3.7) + vec2(0.37,0.73)).rgb;
	NORMAL_MAP = mix(n1, n2, clamp(n_big*1.4-0.2,0.0,1.0));""",
"""	float rough = texture(rough_a, wp.xz/scale_a).r * rough_mul;
	NORMAL_MAP = texture(nor_a, wp.xz/scale_a).rgb;""")

# omni streetlights 8 -> 4 spread along hero road (compatibility per-light cost)
s = s.replace("if li % 2 == 0 and nlights < 8:", "if li % 2 == 0 and li >= 2 and nlights < 4:")
# sun shadow 4 splits -> 2, shorter distance
s = s.replace("DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS", "DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS")
s = s.replace("sun.directional_shadow_max_distance = 420.0", "sun.directional_shadow_max_distance = 300.0")
# clouds fewer + 2-octave
s = s.replace("var n_cloud := 110", "var n_cloud := 64")
s = s.replace('float d = noise(q)*0.55 + noise(q*2.3)*0.3 + noise(q*5.1)*0.15;',
              'float d = noise(q)*0.65 + noise(q*2.3)*0.35;')
# reflection probe: drop (cost, sky reflection already on) - keep flag path harmless
s = s.replace('if not "--noprobe" in OS.get_cmdline_user_args(): add_child(probe)',
              'if "--probe" in OS.get_cmdline_user_args(): add_child(probe)')
p.write_text(s)

pg = root/"godot/project.godot"; g = pg.read_text()
g = g.replace("window/size/viewport_width=854", "window/size/viewport_width=640")
g = g.replace("window/size/viewport_height=480", "window/size/viewport_height=360")
pg.write_text(g)
print("patch3 ok")
