import bpy, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
blend=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=blend)
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
poses={'rest':{},'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
'OO':{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},'EE':{'mouth_EE':0.9,'smile':0.6,'dimpler':0.7,'jaw_open':0.15}}
for name,pose in poses.items():
    for p in props: ao[p]=float(pose.get(p,0.0))
    dg=bpy.context.evaluated_depsgraph_get()
    teeth=bpy.data.objects['GNM_Teeth'].evaluated_get(dg)
    tree=BVHTree.FromObject(teeth,dg)
    skin=bpy.data.objects['Peanut'].evaluated_get(dg)
    me=skin.to_mesh()
    inside=0; total=0
    for v in me.vertices:
        co=skin.matrix_world@v.co
        if abs(co.x)<0.13 and -0.34<co.z<-0.20 and co.y<-0.25:
            total+=1
            # ray +Y, count crossings parity via nearest hit normal dot
            loc,norm,idx,dist=tree.ray_cast(co,Vector((0,1,0)))
            if loc and norm.y>0: inside+=1
    print(f'LIP-TEETH {name} lipROI {total} insideTeeth {inside}')
    skin.to_mesh_clear()
