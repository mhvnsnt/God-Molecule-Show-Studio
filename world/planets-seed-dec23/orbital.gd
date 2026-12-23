extends Node3D
const PlanetSeed := preload("res://planet_seed.gd")
## Orbital preview for seeded planets: sphere shader driven by the
## generated palette + continent seed + ocean fraction + ring flag.
## Preview only — surface truth is the main world scene (PBR props,
## flora/fauna, Gerstner water). Exactly 18,500,000,001 planets.

var out_dir := ""
var indices: Array = []

const SHADER := """
shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
uniform vec3 land : source_color;
uniform vec3 land_dark : source_color;
uniform vec3 ocean : source_color;
uniform vec3 shallow : source_color;
uniform vec3 atmo : source_color;
uniform float ocean_frac = 0.4;
uniform float seed_off = 0.0;
float hash(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7))) * 43758.5453); }
float noise(vec3 p){
	vec3 i = floor(p); vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),
	               mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
	           mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),
	               mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
void fragment(){
	vec3 p = NORMAL * 3.2 + seed_off;
	float n = noise(p)*0.55 + noise(p*2.3)*0.30 + noise(p*5.1)*0.15;
	float sea = ocean_frac;
	vec3 col = ocean;
	col = mix(col, shallow, smoothstep(sea-0.06, sea, n));
	col = mix(col, land, smoothstep(sea, sea+0.05, n));
	col = mix(col, land_dark, smoothstep(sea+0.22, sea+0.45, n)*0.6);
	float polar = smoothstep(0.78, 0.92, abs(NORMAL.y));
	col = mix(col, vec3(0.92,0.95,1.0), polar*0.75);
	float cloud = smoothstep(0.58, 0.85, noise(p*1.7 + 40.0));
	col = mix(col, vec3(1.0), cloud*0.45);
	ALBEDO = col;
	ROUGHNESS = mix(0.25, 0.85, smoothstep(sea, sea+0.05, n));
	float fres = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.6);
	EMISSION = atmo * fres * 0.85;
}
"""

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.trim_prefix("--out=")
		if a.begins_with("--seed-indices="):
			for part in a.trim_prefix("--seed-indices=").split(","):
				indices.append(int(part))
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.012, 0.016, 0.035)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.4, 0.55)
	env.ambient_light_energy = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = false
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-18, -42, 0)
	sun.light_energy = 1.6
	add_child(sun)
	var cam := Camera3D.new()
	cam.position = Vector3(0, 0.7, 7.2)
	add_child(cam)
	cam.look_at(Vector3.ZERO, Vector3.UP)
	# starfield points
	var stars := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = SphereMesh.new()
	(mm.mesh as SphereMesh).radius = 0.02
	(mm.mesh as SphereMesh).height = 0.04
	var smat := StandardMaterial3D.new()
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smat.albedo_color = Color(0.9, 0.93, 1.0)
	(mm.mesh as SphereMesh).material = smat
	mm.instance_count = 500
	var rng := RandomNumberGenerator.new()
	rng.seed = 18500000001 % 2147483647
	for i in 500:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-1, 1), rng.randf_range(-1, -0.2)).normalized()
		mm.set_instance_transform(i, Transform3D(Basis(), dir * 40.0))
	stars.multimesh = mm
	add_child(stars)
	var sphere := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 2.0
	sm.height = 4.0
	sm.radial_segments = 96
	sm.rings = 64
	sphere.mesh = sm
	add_child(sphere)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 2.62
	tm.outer_radius = 3.38
	tm.rings = 96
	tm.ring_segments = 4
	ring.mesh = tm
	ring.rotation_degrees = Vector3(64, 0, -14)
	var rmat := StandardMaterial3D.new()
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.albedo_color = Color(0.85, 0.8, 0.7, 0.20)
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tm.material = rmat
	add_child(ring)
	var shader := Shader.new()
	shader.code = SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	sm.material = mat
	var hud := Label.new()
	hud.position = Vector2(16, 12)
	hud.add_theme_font_size_override("font_size", 22)
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	var layer := CanvasLayer.new()
	layer.add_child(hud)
	add_child(layer)
	for idx in indices:
		var p: Dictionary = PlanetSeed.preset_for_godot(idx)
		var pal: Dictionary = p["palette"]
		mat.set_shader_parameter("land", Color(pal["grass"][0], pal["grass"][1], pal["grass"][2]) * 1.5)
		mat.set_shader_parameter("land_dark", Color(pal["canopy"][0], pal["canopy"][1], pal["canopy"][2]) * 1.3)
		mat.set_shader_parameter("ocean", Color(pal["water_deep"][0], pal["water_deep"][1], pal["water_deep"][2]) * 1.6)
		mat.set_shader_parameter("shallow", Color(pal["water_shallow"][0], pal["water_shallow"][1], pal["water_shallow"][2]))
		mat.set_shader_parameter("atmo", Color(pal["sky_top"][0], pal["sky_top"][1], pal["sky_top"][2]))
		mat.set_shader_parameter("ocean_frac", p["ocean_fraction"])
		mat.set_shader_parameter("seed_off", float(PlanetSeed.hash32(idx, 424242) % 1000) / 37.0)
		ring.visible = bool(p["ringed"])
		sphere.rotation.y = float(idx % 628) / 100.0
		hud.text = "%s  %s  %s  planet %s of 18,500,000,001" % [
			p["name"], p["biome"], p["address_code"],
			_num(idx + 1)]
		for k in 3:
			await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(out_dir + "/orbital_" + p["name"] + ".png")
		print("ORBITAL ", p["name"], " idx=", idx)
	print("ORBITAL DONE")
	get_tree().quit()

func _num(n: int) -> String:
	var s := str(n)
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return s + out
