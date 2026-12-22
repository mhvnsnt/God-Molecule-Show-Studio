extends RigidBody3D
# Physics-breaking: fracture placeholder — on hard impact, split into shards (planet preset gravity from Godot physics pack).
@export var break_impulse := 4.0
func _integrate_forces(s):
	if s.get_contact_count()>0 and linear_velocity.length()>break_impulse: queue_free() # spawn shards in modelled-set pass
