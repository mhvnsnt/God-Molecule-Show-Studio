import bpy, bmesh
skin=bpy.data.objects['Peanut']
bpy.context.view_layer.objects.active=skin; skin.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bm=bmesh.from_edit_mesh(skin.data); bm.faces.ensure_lookup_table()
kill=[]
for f in bm.faces:
    c=f.calc_center_median()
    if 0.085<abs(c.x)<0.14 and c.y<-0.27 and -0.255<c.z<-0.22 and f.normal.y>0.2:
        kill.append(f)
print('duplicate shell faces kill',len(kill))
bmesh.ops.delete(bm,geom=kill,context='FACES')
bmesh.update_edit_mesh(skin.data)
# fill holes in dent region: select boundary edges there
bpy.ops.mesh.select_all(action='DESELECT')
bm=bmesh.from_edit_mesh(skin.data); bm.edges.ensure_lookup_table()
n=0
for e in bm.edges:
    c=(e.verts[0].co+e.verts[1].co)/2
    if len(e.link_faces)==1 and 0.07<abs(c.x)<0.16 and c.y<-0.24 and -0.27<c.z<-0.20:
        e.select=True; n+=1
print('boundary selected',n)
bmesh.update_edit_mesh(skin.data)
try:
    bpy.ops.mesh.fill_holes(sides=0)
    print('fill_holes done')
except Exception as ex: print('fill fail',ex)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/peanut-sockfit-jan2/peanut_sockfit_candidate3.blend')
