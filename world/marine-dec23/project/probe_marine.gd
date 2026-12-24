extends Node3D
# Marine facing probe (Muse Fringe Dec 23): each species rotation 0.
# RED sphere = local +Z end, BLUE = local -Z end. Head at RED => +Z.
var species := ["koi-fish","pufferfish","betta-fish","lionfish","yellow-tang","parrotfish","discus-fish","clownfish","goldfish","swordfish","sailfish","halibut","hammerhead-shark","tiger-shark","spotted-eagle-ray","green-sea-turtle","bottlenose-dolphin","spinner-dolphin","narwhal","manatee","cuttlefish","giant-squid","great-white-shark","whale-shark","giant-manta-ray","humpback-whale","sperm-whale","beluga-whale","orca","common-octopus","moon-jellyfish","box-jellyfish","hermit-crab","shrimp","red-crab","fiddler-crab","horseshoe-crab","sand-dollar","brain-coral","staghorn-coral","sea-anemone","dunkleosteus-armored-fish","cartoon-mosasaurus","cartoon-plesiosaur","mantis_shrimp","blue_crab","cartoon-crocodile","cartoon-hippo","low-poly-penguin","low-poly-frog"]
var out_dir := ""
var camera: Camera3D
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.trim_prefix("--out=")
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.72, 0.84, 0.92)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.95
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	add_child(sun)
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
func _capture(path: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("CAPTURED ", path)
func _run() -> void:
	for s in species:
		var path: String = "res://assets/marine/" + s + ".glb"
		if not ResourceLoader.exists(path):
			print("MISSING ", s)
			continue
		var n: Node3D = load(path).instantiate()
		n.scale = Vector3.ONE * 2.0
		add_child(n)
		var red := _marker(Vector3(0, 0, 1.25), Color(1, 0.1, 0.1), 0.13)
		var blue := _marker(Vector3(0, 0, -1.25), Color(0.1, 0.2, 1), 0.13)
		camera.position = Vector3(4.2, 0.6, 0)
		camera.look_at(Vector3.ZERO, Vector3.UP)
		await _capture(out_dir + "/probe_" + s + "_side.png")
		camera.position = Vector3(0.01, 4.6, 0.01)
		camera.look_at(Vector3.ZERO, Vector3(0, 0, -1))
		await _capture(out_dir + "/probe_" + s + "_top.png")
		n.queue_free()
		red.queue_free()
		blue.queue_free()
		await RenderingServer.frame_post_draw
	print("PROBE MARINE DONE")
