import bpy,sys
bpy.ops.wm.open_mainfile(filepath="mars_src/MARS_FACE.blend")
m=bpy.data.objects["MARS_MESH"]
print([k.name for k in m.data.shape_keys.key_blocks])
print("vals nonzero",[ (k.name,k.value) for k in m.data.shape_keys.key_blocks if k.value!=0])
print("drivers", [d.data_path for d in (m.data.shape_keys.animation_data.drivers if m.data.shape_keys.animation_data else [])])
r=bpy.data.objects["MARS_RIG"]
for b in r.data.bones: print(b.name, tuple(round(x,3) for x in b.head_local), tuple(round(x,3) for x in b.tail_local))
import mathutils
print("bbox", [tuple(round(c,3) for c in (m.matrix_world@mathutils.Vector(v))) for v in (m.bound_box[0],m.bound_box[6])])
for n in ["MARS_EYE_L","MARS_EYE_R"]:
    o=bpy.data.objects[n]; print(n,[g.name for g in o.vertex_groups], o.data.materials[:] , o.active_material)
print("vgroups head",[g.name for g in m.vertex_groups][:40])
print("mats", [ (mt.name, mt.use_nodes) for mt in m.data.materials])
print(bpy.context.scene.render.engine, bpy.context.scene.world)
