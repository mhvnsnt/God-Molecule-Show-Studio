import bpy, bmesh, sys
from mathutils import Vector
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']
bpy.context.view_layer.objects.active=o; o.select_set(True)
# --- 1. inner lip roll: extrude mouth boundary loop twice (Blender extrude_region_move)
for ring,(dy,xshrink,zpull) in enumerate([(0.010,0.94,0.25),(0.014,0.90,0.35)]):
    o.active_shape_key_index=0
    bpy.context.tool_settings.mesh_select_mode=(False,True,False)
    n_before=len(o.data.vertices)
    bpy.ops.object.mode_set(mode='EDIT')
    bm=bmesh.from_edit_mesh(o.data)
    bm.edges.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    # mouth boundary: boundary edges in mouth box
    sel=0
    for e in bm.edges:
        c=(e.verts[0].co+e.verts[1].co)/2
        e.select=(len(e.link_faces)==1 and abs(c.x)<0.13 and -0.30<c.z<-0.23 and c.y<-0.25)
        sel+=e.select
    bmesh.update_edit_mesh(o.data)
    print('ring',ring,'boundary edges selected',sel,'verts before',len(o.data.vertices))
    sel_edges=[e for e in bm.edges if e.select]
    ret=bmesh.ops.extrude_edge_only(bm,edges=sel_edges)
    for v in [g for g in ret['geom'] if isinstance(g,bmesh.types.BMVert)]: v.co.y+=dy
    bmesh.update_edit_mesh(o.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    # new verts are appended; adjust all shape keys by same offset (preserve deltas)
    # identify new verts: those selected in edit mode -> use vertex select flag
    new=[v.index for v in o.data.vertices if v.select]
    print('ring',ring,'new verts',len(new))
    for i in new:
        base=o.data.vertices[i].co
        off=Vector((base.x*(xshrink-1),0,(-0.267-base.z)*zpull))
        for kb in o.data.shape_keys.key_blocks:
            kb.data[i].co+=off
        o.data.vertices[i].co+=off
    # copy weights: extrude already copies vertex groups in Blender; verify mouth_roi
    # deselect all
    for v in o.data.vertices: v.select=False
print('verts after roll',len(o.data.vertices))
# --- 2. delta discontinuity repair: blend mouth-key deltas toward edge-neighbor
# mean only where short-edge delta jump is large (tear drivers). Basis untouched.
import numpy as np
me=o.data; n=len(me.vertices)
basis=np.empty(n*3); me.vertices.foreach_get('co',basis); basis=basis.reshape(-1,3)
me.calc_loop_triangles()
T=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
el=np.linalg.norm(basis[E[:,0]]-basis[E[:,1]],axis=1)
roi=(np.abs(basis[:,0])<0.19)&(basis[:,2]>-0.40)&(basis[:,2]<-0.10)&(basis[:,1]<-0.12)
short=E[(el<0.002)&roi[E[:,0]]&roi[E[:,1]]]
print('delta repair short ROI edges',len(short))
keys=['jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile','dimpler',
 'upper_lip_raise','lower_lip_depress','lip_tighten','cheek_puff','cheek_suck','frown',
 'coll_jaw_open','coll_mouth_AA','coll_mouth_OH','coll_mouth_OO','coll_mouth_EE','coll_mouth_MM','coll_mouth_FV',
 'coll_smile','coll_upper_lip_raise','coll_lower_lip_depress','coll_lip_tighten','coll_dimpler',
 'coll_cheek_puff','coll_cheek_suck','coll_frown','coll_jaw_open_x_mouth_AA','coll_jaw_open_x_mouth_OH',
 'coll_mouth_AA_x_upper_lip_raise','coll_mouth_EE_x_smile','coll_mouth_MM_x_cheek_puff','coll_jaw_open_x_smile',
 'coll_mouth_OO_x_cheek_suck','coll_mouth_FV_x_lower_lip_depress','coll_jaw_open_x_mouth_OO','coll_jaw_open_x_mouth_EE',
 'coll_jaw_open_x_mouth_MM','coll_jaw_open_x_mouth_FV','coll_mouth_AA_x_smile','coll_mouth_OH_x_upper_lip_raise',
 'coll_jaw_open_x_upper_lip_raise','coll_mouth_AA_x_cheek_suck','coll_mouth_OO_x_smile','coll_mouth_EE_x_dimpler',
 'coll_jaw_open_x_mouth_OO_b','coll_jaw_open_x_mouth_AA_b','coll_jaw_open_x_mouth_OH_b','coll_jaw_open_x_smile_b',
 'coll_corner_smooth','jawline','nostril_flare','brow_lower','chin_raise']
for kname in keys:
    kb=o.data.shape_keys.key_blocks.get(kname)
    if not kb: continue
    P=np.empty(n*3); kb.data.foreach_get('co',P); P=P.reshape(-1,3)
    D=P-basis
    for it in range(6):
        jump=np.linalg.norm(D[short[:,0]]-D[short[:,1]],axis=1)
        bad=short[jump>0.003]
        if len(bad)==0: break
        acc=np.zeros_like(D); cnt=np.zeros(n)
        np.add.at(acc,bad[:,0],D[bad[:,1]]); np.add.at(cnt,bad[:,0],1)
        np.add.at(acc,bad[:,1],D[bad[:,0]]); np.add.at(cnt,bad[:,1],1)
        m=cnt>0
        D[m]=0.5*D[m]+0.5*(acc[m]/cnt[m,None])
    kb.data.foreach_set('co',(basis+D).ravel())
print('delta repair done keys',len(keys))
# --- 3. weight smooth ROI (Blender vertex_group_smooth)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
try:
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=0.5,repeat=5,expand=0.0)
    print('weight smooth done')
except Exception as e:
    print('weight smooth failed',e)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('saved',out)
