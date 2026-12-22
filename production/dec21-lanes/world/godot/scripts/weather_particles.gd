extends GPUParticles3D
# Weather/particles per level: star dust, mist-rain+fireflies, night clouds, concept motes, electrons.
@export var density := 0.5
func _ready(): amount = int(2500*density)
