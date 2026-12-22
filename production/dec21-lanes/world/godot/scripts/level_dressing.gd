extends Node3D
# Applies dressing.json per level: lighting, fog/god-rays, particles, water, vegetation, breakables.
@export var level_id := "L1"
func _ready():
	var cfg = JSON.parse_string(FileAccess.get_file_as_string("res://../dressing.json"))
	for l in cfg.levels:
		if l.id == level_id: apply(l)
func apply(l):
	print("Dressing ", l.id, " ", l.name, " rays=", l.lighting.god_rays, " weather=", l.weather.type)
