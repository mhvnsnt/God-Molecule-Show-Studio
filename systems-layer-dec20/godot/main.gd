extends Node3D
# God Molecule Dec 20 exact-scope systems layer.
# Adds ONLY birds + rain + terrain + mountains (systems registry Dec 20)
# as a transparent 3D layer over an existing finished scene.
# Everything else in the existing scene stays exact: framing, Mars/Kevin,
# audio, subtitles, grade, resolution, fps. No creative additions.
# Native Godot systems (TCA clone quarantined, not run; boids algorithm
# written native 3D, MIT reference viniciusgerevini/godot-boids).

var frames_total := 206
var frame := 0
var variant := "violet"
var rng := RandomNumberGenerator.new()
var birds: Array = []
var rain_mm: MultiMesh
var rain_data: Array = []
var mountains_far: Node3D
var mountains_near: Node3D
var terrain_node: Node3D
var pal := {}

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--variant="):
			variant = a.trim_prefix("--variant=")
		if a.begins_with("--frames="):
			frames_total = int(a.trim_prefix("--frames="))
	rng.seed = 7331 if variant == "violet" else 7771
	if variant == "violet":
		pal = {"far": Color(0.58, 0.47, 0.70, 0.55), "near": Color(0.36, 0.28, 0.52, 0.92),
			"snow": Color(0.93, 0.89, 0.98, 0.95), "ground": Color(0.24, 0.32, 0.30, 1.0),
			"rock": Color(0.32, 0.36, 0.40, 1.0), "grass": Color(0.20, 0.55, 0.48, 1.0),
			"bird": Color(0.10, 0.07, 0.18, 0.92), "rain_a": 0.30, "ambient": Color(0.72, 0.66, 0.85)}
	else:
		pal = {"far": Color(0.46, 0.59, 0.67, 0.55), "near": Color(0.29, 0.42, 0.45, 0.92),
			"snow": Color(0.95, 0.97, 1.0, 0.95), "ground": Color(0.20, 0.40, 0.16, 1.0),
			"rock": Color(0.38, 0.38, 0.36, 1.0), "grass": Color(0.25, 0.55, 0.20, 1.0),
			"bird": Color(0.08, 0.10, 0.14, 0.92), "rain_a": 0.38, "ambient": Color(0.78, 0.85, 0.92)}
	get_viewport().transparent_bg = true
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = pal["ambient"]
	env.ambient_light_energy = 0.95
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, -32, 0)
	sun.light_energy = 1.15
	add_child(sun)
	var cam := Camera3D.new()
	cam.position = Vector3(0, 1.7, 10)
	cam.fov = 55.0
	add_child(cam)
	mountains_far = make_ridge(-34.0, 5.8 if variant == "lush" else 3.4, 13.5, pal["far"], 11)
	add_child(mountains_far)
	mountains_near = make_ridge(-26.0, 5.3 if variant == "lush" else 2.7, 11.5, pal["near"], 23)
	add_child(mountains_near)
	terrain_node = make_terrain()
	add_child(terrain_node)
	make_birds()
	make_rain()
	apply_frame(0.0)

func mat(c: Color, unshaded := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	if c.a < 0.999:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

func ridge_height(x: float, base: float, peak: float, seedv: int) -> float:
	var r := RandomNumberGenerator.new()
	r.seed = seedv
	var pts: Array = []
	for i in range(25):
		pts.append(r.randf())
	var u := clampf((x + 36.0) / 72.0, 0.0, 1.0) * 24.0
	var i := int(floor(u))
	var f := u - i
	var n: float = lerpf(pts[i], pts[min(i + 1, 24)], f * f * (3.0 - 2.0 * f))
	var valley := clampf(absf(x) / 9.0, 0.25, 1.0)
	return base + (peak - base) * (0.35 + 0.65 * n) * valley

func make_ridge(z: float, base: float, peak: float, col: Color, seedv: int) -> Node3D:
	var node := Node3D.new()
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	var norms := PackedVector3Array()
	var idx := PackedInt32Array()
	var steps := 44
	for span in [[-40.0, -6.0], [6.0, 40.0]]:
		for i in range(steps):
			var x0: float = lerpf(span[0], span[1], float(i) / steps)
			var x1: float = lerpf(span[0], span[1], float(i + 1) / steps)
			var h0 := ridge_height(x0, base + 2.2, peak, seedv)
			var h1 := ridge_height(x1, base + 2.2, peak, seedv)
			var a := verts.size()
			# front slope: peak line far, base line nearer camera and lower
			verts.append_array([Vector3(x0, base, z + 9.0), Vector3(x0, h0, z),
				Vector3(x1, h1, z), Vector3(x1, base, z + 9.0)])
			var shade := 0.78 + 0.38 * fmod(float(i * 37 + seedv), 5.0) / 4.0
			var cbase := Color(col.r * shade * 0.72, col.g * shade * 0.72, col.b * shade * 0.78, col.a)
			var c0: Color = pal["snow"] if h0 > peak * 0.88 else Color(col.r * shade, col.g * shade, col.b * shade, col.a)
			var c1: Color = pal["snow"] if h1 > peak * 0.88 else Color(col.r * shade, col.g * shade, col.b * shade, col.a)
			c0.a = col.a
			c1.a = col.a
			cols.append_array([cbase, c0, c1, cbase])
			for k in range(4):
				norms.append(Vector3(0, 0.55, 0.83).normalized())
			idx.append_array([a, a + 1, a + 3, a + 1, a + 2, a + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_COLOR] = cols
	arrays[Mesh.ARRAY_NORMAL] = norms
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := mat(Color(1, 1, 1, col.a), true)
	m.vertex_color_use_as_albedo = true
	mi.material_override = m
	node.add_child(mi)
	return node

func ground_h(x: float, z: float) -> float:
	var edge := clampf((absf(x) - 3.0) / 6.0, 0.0, 1.0)
	var near := clampf((z - 2.0) / 5.0, 0.0, 1.0)
	return -2.45 + edge * edge * 1.35 + near * 0.35 + 0.16 * sin(x * 1.7 + z * 2.3) * edge

func make_terrain() -> Node3D:
	var node := Node3D.new()
	for side in [-1.0, 1.0]:
		var verts := PackedVector3Array()
		var cols := PackedColorArray()
		var norms := PackedVector3Array()
		var idx := PackedInt32Array()
		var nx := 22
		var nz := 12
		for j in range(nz + 1):
			for i in range(nx + 1):
				var x: float = side * (4.2 + 7.0 * float(i) / nx)
				var z := 1.6 + 6.2 * float(j) / nz
				var h := ground_h(x, z)
				verts.append(Vector3(x, h, z))
				var c: Color = pal["ground"].lerp(pal["rock"], clampf((h + 1.6) / 1.6, 0.0, 1.0) * 0.65)
				cols.append(c)
				norms.append(Vector3(0, 1, 0))
		for j in range(nz):
			for i in range(nx):
				var a := j * (nx + 1) + i
				var b := a + nx + 1
				if side > 0.0:
					idx.append_array([a, b, a + 1, a + 1, b, b + 1])
				else:
					idx.append_array([a, a + 1, b, a + 1, b + 1, b])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_COLOR] = cols
		arrays[Mesh.ARRAY_NORMAL] = norms
		arrays[Mesh.ARRAY_INDEX] = idx
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		var m := mat(Color.WHITE)
		m.vertex_color_use_as_albedo = true
		m.roughness = 0.95
		mi.material_override = m
		node.add_child(mi)
	var rock_mesh := SphereMesh.new()
	rock_mesh.radius = 0.32
	rock_mesh.height = 0.5
	rock_mesh.radial_segments = 7
	rock_mesh.rings = 4
	rock_mesh.material = mat(pal["rock"])
	var tuft_mesh := CylinderMesh.new()
	tuft_mesh.top_radius = 0.0
	tuft_mesh.bottom_radius = 0.16
	tuft_mesh.height = 0.55
	tuft_mesh.radial_segments = 6
	tuft_mesh.material = mat(pal["grass"])
	for k in range(90):
		var side := -1.0 if k % 2 == 0 else 1.0
		var x: float = side * rng.randf_range(3.4, 10.6)
		var z := rng.randf_range(2.2, 7.4)
		var mi := MeshInstance3D.new()
		mi.mesh = rock_mesh if k % 3 == 0 else tuft_mesh
		var s := rng.randf_range(0.6, 1.7)
		mi.scale = Vector3(s, s * rng.randf_range(0.7, 1.2), s)
		mi.position = Vector3(x, ground_h(x, z) + 0.12 * s, z)
		mi.rotation.y = rng.randf_range(0, TAU)
		node.add_child(mi)
	return node

func wing_mesh(signv: float) -> ArrayMesh:
	var verts := PackedVector3Array([Vector3(0, 0, 0.10), Vector3(signv * 0.85, 0, -0.05),
		Vector3(signv * 0.30, 0, -0.22), Vector3(0, 0, -0.16)])
	var idx := PackedInt32Array([0, 1, 2, 0, 2, 3])
	var norms := PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = norms
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func make_birds() -> void:
	var wl := wing_mesh(-1.0)
	var wr := wing_mesh(1.0)
	var body_mesh := SphereMesh.new()
	body_mesh.radius = 0.13
	body_mesh.height = 0.24
	body_mesh.radial_segments = 8
	body_mesh.rings = 4
	for k in range(16):
		var b := Node3D.new()
		var m := mat(pal["bird"], true)
		var body := MeshInstance3D.new()
		body.mesh = body_mesh
		body.scale = Vector3(0.8, 0.7, 2.2)
		body.material_override = m
		b.add_child(body)
		var left := MeshInstance3D.new()
		left.mesh = wl
		left.material_override = m
		b.add_child(left)
		var right := MeshInstance3D.new()
		right.mesh = wr
		right.material_override = m
		b.add_child(right)
		add_child(b)
		var row := float(k / 2)
		var side := -1.0 if k % 2 == 0 else 1.0
		birds.append({"node": b, "left": left, "right": right,
			"off": Vector3(-row * 1.25, row * 0.28, side * row * 1.05),
			"phase": rng.randf_range(0, TAU), "scale": rng.randf_range(1.05, 1.55)})

func make_rain() -> void:
	var quad := BoxMesh.new()
	quad.size = Vector3(0.012, 0.42, 0.012)
	quad.material = mat(Color(0.85, 0.92, 1.0, pal["rain_a"]), true)
	rain_mm = MultiMesh.new()
	rain_mm.transform_format = MultiMesh.TRANSFORM_3D
	rain_mm.mesh = quad
	rain_mm.instance_count = 650
	for k in range(650):
		rain_data.append(Vector3(rng.randf_range(-12, 12), rng.randf_range(-2, 8), rng.randf_range(-7, 6)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = rain_mm
	add_child(mmi)

func apply_frame(t: float) -> void:
	var dur := float(frames_total) / 12.0
	var u := clampf(t / dur, 0.0, 1.0)
	mountains_far.position.x = lerpf(0.7, -0.7, u)
	mountains_near.position.x = lerpf(1.1, -1.1, u)
	terrain_node.position.x = lerpf(0.45, -0.45, u)
	var centre := Vector3(lerpf(-16.0, 16.0, u), 8.4 + 0.8 * sin(u * PI), -15.0)
	for bd in birds:
		var b: Node3D = bd["node"]
		var off: Vector3 = bd["off"]
		b.position = centre + off + Vector3(0, 0.16 * sin(t * 2.1 + bd["phase"]), 0)
		b.rotation.y = -PI / 2.0 + 0.08 * sin(t * 0.9 + bd["phase"])
		var s: float = bd["scale"]
		b.scale = Vector3(s, s, s)
		var flap := sin(t * 9.0 + bd["phase"]) * 0.42
		(bd["left"] as Node3D).rotation.z = flap
		(bd["right"] as Node3D).rotation.z = -flap
	var slant := Basis(Vector3(0, 0, 1), deg_to_rad(14.0))
	for k in range(rain_data.size()):
		var p: Vector3 = rain_data[k]
		var y := wrapf(p.y - t * 8.5, -2.0, 8.0)
		var x := wrapf(p.x - t * 2.1, -12.0, 12.0)
		rain_mm.set_instance_transform(k, Transform3D(slant, Vector3(x, y, p.z)))

func _process(_d: float) -> void:
	apply_frame(float(frame) / 12.0)
	frame += 1
	if frame >= frames_total:
		get_tree().quit()
