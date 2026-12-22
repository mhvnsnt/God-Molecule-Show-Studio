extends MeshInstance3D
# L1 thought-lake / L2 planet-ocean: animated normal shader plane, flow from dressing.json.
@export var flow := 0.3
func _process(d): position.y += sin(Time.get_ticks_msec()*0.001)*0.0002*flow
