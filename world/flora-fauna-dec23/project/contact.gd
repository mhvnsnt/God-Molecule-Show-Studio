extends Node3D
func _ready() -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.55,0.72,0.9); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.9,0.95,1.0); env.ambient_light_energy = 0.9
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50,-35,0); sun.light_energy = 1.6; add_child(sun)
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(80,80); ground.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.35,0.55,0.3); ground.material_override = gm; add_child(ground)
	var names := []
	var dir := DirAccess.open("res://assets/creatures")
	for f in dir.get_files():
		if f.ends_with(".glb"): names.append(f.trim_suffix(".glb"))
	names.sort()
	var cols := 8
	for i in names.size():
		var n: Node3D = load("res://assets/creatures/" + names[i] + ".glb").instantiate()
		var x := (i % cols) * 3.0 - 10.5; var z := (i / cols) * 3.2 - 8.0
		n.position = Vector3(x, 0, z)
		n.scale = Vector3.ONE * (0.012 if names[i] in ["horse","flamingo","stork","parrot","fox"] else 2.0)
		n.rotation_degrees.y = 25
		add_child(n)
		var tints := {"horse": Color(0.55,0.36,0.22), "flamingo": Color(0.98,0.55,0.68), "stork": Color(0.85,0.85,0.88), "parrot": Color(0.25,0.75,0.35)}
		if names[i] in tints:
			for mi in n.find_children("*", "MeshInstance3D", true, false):
				for si in mi.mesh.get_surface_count():
					var m := StandardMaterial3D.new(); m.albedo_color = tints[names[i]]; mi.set_surface_override_material(si, m)
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap and ap.get_animation_list().size() > 0:
			var a := ap.get_animation_list()[-1]; ap.play(a); ap.seek(0.4, true)
		var l := Label3D.new(); l.text = names[i]; l.font_size = 48; l.pixel_size = 0.004
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.position = Vector3(x, 2.35, z)
		l.modulate = Color(1,1,1); l.outline_size = 8; add_child(l)
	var cam := Camera3D.new(); cam.fov = 50; add_child(cam)
	cam.position = Vector3(0, 17, 19); cam.look_at(Vector3(0,0,-2), Vector3.UP)
	await get_tree().create_timer(1.2).timeout
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OS.get_cmdline_user_args()[0].trim_prefix("--out="))
	print("CONTACT ", names.size())
	get_tree().quit()
