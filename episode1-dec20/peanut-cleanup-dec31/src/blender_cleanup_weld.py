import bpy, bmesh
bpy.ops.wm.open_mainfile(filepath='god-molecule-peanut-eye-dec23/rig/peanut_eye_rig.blend')
o=bpy.data.objects['Peanut']; me=o.data
bpy.context.view_layer.objects.active=o; o.select_set(True)
print('BEFORE',len(me.vertices),len(me.polygons))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.delete_loose(use_verts=True,use_edges=True,use_faces=False)
print('delete_loose done')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.00001)   # DUP-SEAM merge by distance
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.dissolve_degenerate(threshold=0.00001)  # SLIVER-TRI
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)  # FLIPPED-NORMAL
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY',ngon_method='BEAUTY')
bpy.ops.object.mode_set(mode='OBJECT')
print('MID',len(me.vertices),len(me.polygons))
# HARD-WEIGHTS
for v in me.vertices:
    v.select=(abs(v.co.x)<0.19 and -0.40<v.co.z<-0.10 and v.co.y<-0.12)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=0.5,repeat=10,expand=0.0)
print('WEIGHT_SMOOTH ok')
bpy.ops.object.mode_set(mode='OBJECT')
o.active_shape_key_index=0
bpy.ops.wm.save_as_mainfile(filepath='peanut_cleanup_weld.blend')
print('SAVED final',len(me.vertices),len(me.polygons))
