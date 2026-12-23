import bpy, json, sys
import numpy as np
src=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=src)
ao=bpy.data.objects['PeanutRig']; props=[k for k in ao.keys() if isinstance(ao[k],float)]
def ev(name):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    o=bpy.data.objects[name]; eo=o.evaluated_get(dg); me=eo.to_mesh()
    v=np.array([tuple(eo.matrix_world@x.co) for x in me.vertices]); eo.to_mesh_clear(); return v
def pose(p):
    for k in props: ao[k]=float(p.get(k,0.0))
    ao.update_tag(); bpy.context.view_layer.update()
pose({}); skin0=ev('Peanut'); teeth0=ev('GNM_Teeth')
chin_i=int(np.argmin(skin0[:,2]+np.abs(skin0[:,0])*2))
upper_i=np.where(teeth0[:,2]>-0.26)[0]; lower_i=np.where(teeth0[:,2]<=-0.27)[0]
out={}
for name,p in [('jaw1',{'jaw_open':1}),('talk',{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5}),('AA',{'mouth_AA':1}),('blink',{'blink':1})]:
    pose(p); s=ev('Peanut'); t=ev('GNM_Teeth')
    out[name]=dict(chin_d_mm=[round(float(x)*1000,1) for x in (s[chin_i]-skin0[chin_i])],
      upper_teeth_max_move_mm=round(float(np.linalg.norm(t[upper_i]-teeth0[upper_i],axis=1).max())*1000,2),
      lower_teeth_dz_mm=round(float(np.median(t[lower_i,2]-teeth0[lower_i,2]))*1000,1),
      skin_keys=len(bpy.data.objects['Peanut'].data.shape_keys.key_blocks))
    print('JAWGATE',name,out[name],flush=True)
pose({})
json.dump(out,open('/home/hatch/workspace/god-molecule-peanut-eye-dec23/gate_jaw.json','w'),indent=1)
