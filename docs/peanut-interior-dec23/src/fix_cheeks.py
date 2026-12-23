import bpy, numpy as np
o=bpy.data.objects['Interior_Mouth']; me=o.data
n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
mat_of={}
for poly in me.polygons:
    for vi in poly.vertices: mat_of[vi]=poly.material_index
# material order: palate0 throat1 cheek2 uvula3 floor4 root5
for i in range(n):
    m=mat_of.get(i,-1); x,y,z=co[i]
    if m==2:  # cheek: inset front column inside skin
        f=np.clip((-0.30-y)/0.055,0,1)
        co[i,0]=x*(1-0.20*f); co[i,1]=y+0.028*f
        if z<-0.33: co[i,2]=z+0.018*f
    elif m==4:  # floor front
        f=np.clip((-0.30-y)/0.05,0,1)
        co[i,0]=x*(1-0.12*f); co[i,1]=y+0.030*f; co[i,2]=z+0.006*f
me.vertices.foreach_set('co',co.ravel()); me.update()
print('cheek xmax front',co[(np.abs(co[:,0])>0.08)&(co[:,1]<-0.30)])
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/god-molecule-interior-dec23/rig/peanut_interior_rig.blend')
