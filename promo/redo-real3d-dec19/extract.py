"""Extract evaluated-rest geometry + shape deltas + weights + bone data for numpy skinning.
Usage: blender -b FILE --python extract.py -- MODE OUT.npz   MODE=mars|kevin"""
import bpy, sys, json
import numpy as np
a=sys.argv[sys.argv.index("--")+1:]; MODE,OUT=a[0],a[1]
if MODE=="mars":
    ARM="MARS_rig_v2"; PARTS=["MARS_LOD2_proper","MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
else:
    ARM="KEVIN_rig"; PARTS=["KEVIN_body","KEVIN_head","KEVIN_TEETH_UPPER","KEVIN_TEETH_LOWER","KEVIN_GUMS_UPPER","KEVIN_GUMS_LOWER","KEVIN_TONGUE","KEVIN_MOUTH_SOCK"]
arm=bpy.data.objects[ARM]

def mat_colour(mat):
    if mat is None: return (0.5,0.5,0.5),None
    img=None; base=(0.5,0.5,0.5)
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                base=tuple(n.inputs['Base Color'].default_value[:3])
                sock=n.inputs['Base Color']; seen=set()
                while sock.links and sock.links[0].from_node.name not in seen:
                    src=sock.links[0].from_node; seen.add(src.name)
                    if src.type=='TEX_IMAGE' and src.image: img=src.image; break
                    nxt=None
                    for inp in src.inputs:
                        if inp.links: nxt=inp; break
                    if nxt is None: break
                    sock=nxt
            if n.type=='EMISSION': base=tuple(x*2.4 for x in n.inputs['Color'].default_value[:3])
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB': img=n.image
    return base,img

def eval_mesh(obj):
    dg=bpy.context.evaluated_depsgraph_get(); ev=obj.evaluated_get(dg); me=ev.to_mesh()
    V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3).astype(np.float64)
    me.calc_loop_triangles()
    tri=np.array([[l for l in t.loops] for t in me.loop_triangles],np.int32)
    lv=np.array([l.vertex_index for l in me.loops],np.int32)
    N=np.zeros(len(me.loops)*3); me.loops.foreach_get("normal",N); N=N.reshape(-1,3)
    mw=np.array(ev.matrix_world)
    cols=None
    return V,tri,lv,N,mw,me,ev

def part_cols(obj,me):
    cols=np.zeros((len(me.loops),3),np.float32)
    uv=me.uv_layers.active.data if me.uv_layers.active else None
    tint=me.color_attributes.get("lid_tint"); lidw=me.color_attributes.get("lid_w")
    mats=[mat_colour(m) for m in me.materials] or [((0.5,)*3,None)]; cache={}
    for p in me.polygons:
        base,img=mats[p.material_index] if p.material_index<len(mats) else ((0.5,)*3,None)
        if img is not None and img.name not in cache:
            w,h=img.size; cache[img.name]=np.array(img.pixels[:],np.float32).reshape(h,w,4)
        for li in p.loop_indices:
            if img is not None and uv is not None:
                px=cache[img.name]; h,w=px.shape[:2]; u,v=uv[li].uv
                c=px[min(h-1,max(0,int(v*h))),min(w-1,max(0,int(u*w))),:3]
                cols[li]=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
            else: cols[li]=base
            if tint is not None and lidw is not None:
                vi=me.loops[li].vertex_index; wgt=lidw.data[vi].color[0]
                if wgt>0: cols[li]=cols[li]*(1-wgt)+np.array(tint.data[vi].color[:3])*wgt
    return cols

# rest pose zero
for pb in arm.pose.bones:
    pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
if "jaw_open" in arm: arm["jaw_open"]=0.0
for n in PARTS:
    o=bpy.data.objects[n]
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks: kb.value=0.0
bpy.context.view_layer.update()

data={}; meta={"arm":ARM,"parts":[],"bones":[b.name for b in arm.data.bones],
  "bone_parent":[b.parent.name if b.parent else None for b in arm.data.bones],
  "arm_mw":np.array(arm.matrix_world).tolist()}
data["bone_rest"]=np.array([np.array(b.matrix_local) for b in arm.data.bones])
data["bone_pose_rest"]=np.array([np.array(arm.pose.bones[b.name].matrix) for b in arm.data.bones])
# drivers/constraints info
meta["constraints"]={pb.name:[(c.type,c.name) for c in pb.constraints] for pb in arm.pose.bones if pb.constraints}
try:
    ad=arm.animation_data
    meta["drivers"]=[(d.data_path,d.array_index,d.driver.expression if d.driver else None) for d in ad.drivers] if ad else []
except Exception as e: meta["drivers"]=str(e)

for pi,n in enumerate(PARTS):
    o=bpy.data.objects[n]
    V,tri,lv,N,mw,me,ev=eval_mesh(o)
    cols=part_cols(o,me)
    # vertex normals (avg loop)
    vn=np.zeros((len(V),3)); np.add.at(vn,lv,N); ln=np.linalg.norm(vn,axis=1,keepdims=True); vn/=np.maximum(ln,1e-9)
    ev.to_mesh_clear()
    p=f"p{pi}_"
    data[p+"basis"]=V.astype(np.float32); data[p+"tri"]=tri; data[p+"lv"]=lv
    data[p+"cols"]=cols; data[p+"vn"]=vn.astype(np.float32); data[p+"mw"]=mw
    data[p+"mpi"]=np.array(o.matrix_parent_inverse)
    keys=[k.name for k in o.data.shape_keys.key_blocks[1:]] if o.data.shape_keys else []
    # weights: evaluated verts; if count matches source verts use vgroups, else single-group/rigid
    vg=[g.name for g in o.vertex_groups]
    W=np.zeros((len(V),len(meta["bones"])),np.float32)
    if len(V)==len(o.data.vertices) and vg:
        for vi,v in enumerate(o.data.vertices):
            for g in v.groups:
                bn=vg[g.group]
                if bn in meta["bones"]: W[vi,meta["bones"].index(bn)]+=g.weight
    elif len(vg)==1 and vg[0] in meta["bones"]:
        W[:,meta["bones"].index(vg[0])]=1.0
    data[p+"weights"]=W
    meta["parts"].append(dict(name=n,parent_type=o.parent_type,parent_bone=o.parent_bone,
        mods=[m.type for m in o.modifiers],keys=keys,vgroups=vg,nv=int(len(V)),nloop=int(len(lv)),ntri=int(len(tri)),
        wsum_min=float(W.sum(1).min()) if len(V) else 0,wsum_max=float(W.sum(1).max()) if len(V) else 0))
    # shape deltas evaluated at rest pose
    for ki,kname in enumerate(keys):
        kb=o.data.shape_keys.key_blocks[kname]; kb.value=1.0
        bpy.context.view_layer.update()
        V2,_,_,_,_,me2,ev2=eval_mesh(o); ev2.to_mesh_clear()
        kb.value=0.0; bpy.context.view_layer.update()
        d=(V2-V).astype(np.float32)
        idx=np.where(np.abs(d).max(1)>1e-7)[0].astype(np.int32)
        data[f"{p}key{ki}_idx"]=idx; data[f"{p}key{ki}_delta"]=d[idx]
        print("KEY",n,kname,"moved",len(idx),"max",float(np.abs(d).max()) if len(d) else 0,flush=True)
    print("PART",n,len(V),len(lv),len(tri),"bounds",V.min(0),V.max(0),flush=True)
    # ORAL-RIG FIX 2026-12-19: bone-parented + armature-weighted = double
    # head/jaw transform in Blender evaluated mesh itself (mouth floats out
    # on turns). Renderer must use SINGLE deform path for such parts
    # (prep_skin.py/rig.py); gate = oral_gate.py. Flag them loudly here.
    if o.parent_type=="BONE" and W.sum()>0:
        print("DOUBLE_DEFORM",n,"parent_bone",o.parent_bone,"weighted: renderer single-path required",flush=True)

# posed validation frames: set pose, export evaluated world verts + pose bone matrices + mws
def set_pose(spec):
    for pb in arm.pose.bones: pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    if "jaw_open" in arm: arm["jaw_open"]=spec.get("jaw_open",0.0)
    for n in PARTS:
        o=bpy.data.objects[n]
        if o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks: kb.value=spec.get("keys",{}).get(kb.name,0.0)
    for bn,rot in spec.get("bones",{}).items():
        if bn in arm.pose.bones: arm.pose.bones[bn].rotation_euler=rot
    bpy.context.view_layer.update()
if MODE=="mars":
    tests=[dict(jaw_open=0.6,keys={"AA":0.8,"blink_L":1.0,"blink_R":1.0,"tongue_up":0.8},bones={"head":(0.1,0.05,0.3),"eye.L":(0.1,0,0.2),"eye.R":(0.1,0,0.2),"dread_L":(0.2,0,-0.15)}),
           dict(jaw_open=0.25,keys={"OH":1.0,"smile":0.5},bones={"head":(-0.08,-0.04,-0.35),"neck":(0.03,0,0.1),"dread_T":(-0.2,0,0.1)})]
else:
    tests=[dict(jaw_open=0.5,keys={"AA":0.6,"blink_L":1.0,"blink_R":1.0},bones={}),
           dict(jaw_open=0.0,keys={},bones={})]
meta["tests"]=tests
for ti,spec in enumerate(tests):
    set_pose(spec)
    data[f"test{ti}_pose"]=np.array([np.array(arm.pose.bones[b.name].matrix) for b in arm.data.bones])
    for pi,n in enumerate(PARTS):
        o=bpy.data.objects[n]; V,tri,lv,N,mw,me,ev=eval_mesh(o); ev.to_mesh_clear()
        world=V@mw[:3,:3].T+mw[:3,3]
        data[f"test{ti}_p{pi}_world"]=world.astype(np.float32)
        data[f"test{ti}_p{pi}_mw"]=mw
    print("TEST",ti,"jaw bone rot",list(arm.pose.bones['jaw'].rotation_euler) if 'jaw' in arm.pose.bones else None,flush=True)
set_pose({})
data["meta"]=np.array(json.dumps(meta))
np.savez_compressed(OUT,**data)
print("SAVED",OUT)
