extends Node3D
# Facing probe (Muse Fringe): each mover species at rotation 0.
# RED sphere = local +Z end, BLUE sphere = local -Z end.
# Side cam at +X, top cam above. Head toward RED => native forward +Z.
var species := ["cheetah","mountain-lion","wallaroo","low-poly-penguin",
	"low-poly-owl","burmese-python","brown-tarantula","desert-scorpion"]
var out_dir := ""
var camera: Camera3D

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.trim_prefix("--out=")
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.75, 0.82, 0.9)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.9
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	add_child(sun)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	ground.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.45, 0.6, 0.35)
	ground.material_override = gm
	add_child(ground)
	camera = Camera3D.new()
	camera.fov = 40
	add_child(camera)
	get_window().size = Vector2i(640, 480)
	await _run()
	get_tree().quit()

func _marker(pos: Vector3, c: Color, r: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = r
	sm.height = r * 2.0
	mi.mesh = sm
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mi.material_override = m
	mi.position = pos
	add_child(mi)
	return mi

func _aabb(node: Node) -> AABB:
	var box := AABB()
	var first := true
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		var b: AABB = m.global_transform * m.get_aabb()
		if first:
			box = b
			first = false
		else:
			box = box.merge(b)
	return box

func _capture(path: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(path)
	print("CAPTURED ", path)

func _run() -> void:
	var paths: Array = []
	for s in species:
		paths.append([s, "res://assets/creatures_hq/" + s + ".glb"])
	paths.append(["fox", "res://assets/creatures/fox.glb"])
	for entry in paths:
		var name: String = entry[0]
		var node: Node3D = load(entry[1]).instantiate()
		add_child(node)
		# play first anim briefly so morph/rig pose is representative
		for ap in node.find_children("*", "AnimationPlayer", true, false):
			var player := ap as AnimationPlayer
			var lst := player.get_animation_list()
			if lst.size() > 0:
				player.play(lst[0])
				player.seek(0.3, true)
		await get_tree().process_frame
		await get_tree().process_frame
		var box := _aabb(node)
		if name == "fox":
			box = AABB(Vector3(-0.6, 0, -0.9), Vector3(1.2, 1.0, 1.8))
		var center := box.get_center()
		var size := box.size
		var maxd: float = max(size.x, max(size.y, size.z))
		if maxd <= 0.0:
			maxd = 1.0
		var r := maxd * 0.09
		var red := _marker(Vector3(center.x, center.y, box.position.z + size.z + r * 1.5), Color(1, 0.1, 0.1), r)
		var blue := _marker(Vector3(center.x, center.y, box.position.z - r * 1.5), Color(0.1, 0.2, 1), r)
		print("SPECIES ", name, " aabb_pos=", box.position, " size=", size, " center=", center)
		# side view from +X
		camera.position = center + Vector3(maxd * 1.9, size.y * 0.15, 0)
		camera.look_at(center, Vector3.UP)
		await _capture(out_dir + "/" + name + "_side.png")
		# top view
		camera.position = center + Vector3(0.001, maxd * 1.9, 0)
		camera.look_at(center, Vector3(0, 0, -1))
		await _capture(out_dir + "/" + name + "_top.png")
		red.queue_free()
		blue.queue_free()
		node.queue_free()
		await get_tree().process_frame
	print("PROBE DONE")
