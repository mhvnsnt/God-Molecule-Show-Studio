import bpy, numpy as np
o=bpy.data.objects['Interior_Mouth']; me=o.data
n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
mat_of={}
for poly in me.polygons:
    for vi in poly.vertices: mat_of[vi]=poly.material_index
for i in range(n):
    m=mat_of.get(i,-1); x,y,z=co[i]
    if m==2:
        xmax=min(0.066+0.16*max(0.0,y+0.33),0.106)
        if abs(x)>xmax: co[i,0]=np.sign(x)*xmax
        if y<-0.312: co[i,1]=-0.312+(y+0.312)*0.3
        f=np.clip((-0.28-co[i,1])/0.04,0,1)
        if co[i,2]<-0.325: co[i,2]+=0.02*f
    elif m==4:
        if y<-0.30: co[i,1]=-0.30+(y+0.30)*0.3
        xmax=0.062+0.05*max(0.0,co[i,1]+0.30)
        if abs(x)>xmax: co[i,0]=np.sign(x)*xmax
        if co[i,2]<-0.34: co[i,2]=-0.34
me.vertices.foreach_set('co',co.ravel()); me.update()
bs=bpy.data.materials['Interior_Cheek'].node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(0.42,0.13,0.12,1)
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/god-molecule-interior-dec23/rig/peanut_interior_rig.blend')
print('FIX2 DONE')
