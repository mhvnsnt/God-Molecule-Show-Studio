import bpy, numpy as np, json, math, os
from mathutils import Matrix, Vector
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
st=np.load(f"{ROOT}/work/strands.npz",allow_pickle=False); guides=st["guides"]; K=len(guides)
wt=np.load(f"{ROOT}/work/weights.npz",allow_pickle=False)
sim=json.load(open(f"{ROOT}/work/sim_frames.json"))
NAMES=["root","neck","head","jaw","eye.L","eye.R"]+[f"strand{i:02d}_s{s}" for i in range(K) for s in range(4)]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; scene.render.fps=24; scene.frame_start=1; scene.frame_end=192
def mat(name,emit=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bsdf=m.node_tree.nodes["Principled BSDF"]
    vc=m.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col_prior_exact"
    m.node_tree.links.new(vc.outputs["Color"],bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value=0.55
    if emit:
        bsdf.inputs["Emission Color"].default_value=(1,1,1,1); bsdf.inputs["Emission Strength"].default_value=emit
    return m
SKIN=mat("MarsPriorExact"); EYE=mat("MarsGlowEyes",1.6)
def armature(name):
    arm=bpy.data.armatures.new(name); obj=bpy.data.objects.new(name,arm)
    scene.collection.objects.link(obj); bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(n,head,tail,parent=None):
        b=arm.edit_bones.new(n); b.head=head; b.tail=tail
        if parent: b.parent=arm.edit_bones[parent]
        b.use_connect=False
    bone("root",(0,0,0.42),(0,0,0.55)); bone("neck",(0,0,0.30),(0,0,0.42),"root")
    bone("head",(0,0,0.42),(0,0,0.62),"neck"); bone("jaw",(-0.03,-0.13,0.35),(-0.03,-0.30,0.22),"head")
    bone("eye.L",(-0.1485,-0.2185,0.4313),(-0.1485,-0.30,0.4313),"head")
    bone("eye.R",(0.1035,-0.2118,0.4475),(0.1035,-0.30,0.4475),"head")
    for i in range(K):
        for s in range(4):
            parent="head" if s==0 else f"strand{i:02d}_s{s-1}"
            bone(f"strand{i:02d}_s{s}",tuple(guides[i,s]),tuple(guides[i,s+1]),parent)
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in obj.pose.bones: pb.rotation_mode='QUATERNION'
    obj.pose.bones["jaw"].rotation_mode='XYZ'
    obj["jaw_open"]=0.0
    for path,idx,expr in [("rotation_euler",0,"jaw_open * 0.261799"),("location",2,"-0.045 * jaw_open")]:
        fc=obj.pose.bones["jaw"].driver_add(path,idx); drv=fc.driver; drv.type='SCRIPTED'; drv.expression=expr
        var=drv.variables.new(); var.name="jaw_open"; var.type='SINGLE_PROP'
        var.targets[0].id=obj; var.targets[0].data_path='["jaw_open"]'
    return obj
def set_weights_sparse(obj,verts,bones,ws):
    for bi,bn in enumerate(NAMES):
        sel=bones==bi
        if not sel.any(): continue
        vg=obj.vertex_groups.new(name=bn)
        idx=verts[sel]; col=ws[sel]
        bins=np.round(col*100000).astype(np.int64)
        for b in np.unique(bins):
            if b==0: continue
            vg.add(idx[bins==b].tolist(),float(b)/100000.0,'REPLACE')
def part_data(pi):
    pos=z[f"p{pi}_basis"].astype(np.float64); lv=z[f"p{pi}_lv"]; tri=lv[z[f"p{pi}_tri"]]
    cols=z[f"p{pi}_cols"].astype(np.float64); vc=np.zeros((len(pos),3))
    for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
    vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
    return pos,tri,vc
def mesh_obj(name,pos,tri,vc,arm_obj,material=SKIN):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pos],[],[tuple(t) for t in tri]); me.update()
    exact=np.concatenate([vc,np.ones((len(vc),1),np.float32)],1).astype(np.float32)
    a=me.color_attributes.new(name="Col_prior_exact",type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set("color",exact.ravel())
    disp=np.clip(np.sqrt(np.clip(vc,0,4))*1.35,0,1)
    d=np.concatenate([disp,np.ones((len(vc),1),np.float32)],1).astype(np.float32)
    b=me.color_attributes.new(name="Col_display",type='FLOAT_COLOR',domain='POINT')
    b.data.foreach_set("color",d.ravel()); me.color_attributes.active_color=b
    obj=bpy.data.objects.new(name,me); scene.collection.objects.link(obj)
    me.materials.append(material)
    mod=obj.modifiers.new("Armature",'ARMATURE'); mod.object=arm_obj; obj.parent=arm_obj
    return obj
def build(prefix,arm_obj):
    pos,tri,vc=part_data(0)
    head=mesh_obj(prefix+"MARS_head_dreads",pos,tri,vc,arm_obj)
    set_weights_sparse(head,wt["verts"],wt["bones"],wt["ws"].astype(np.float64))
    head.shape_key_add(name="Basis")
    for ki,kn in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        delta=np.zeros((len(pos),3)); delta[z[f"p0_key{ki}_idx"]]=z[f"p0_key{ki}_delta"]
        sk=head.shape_key_add(name=kn); sk.data.foreach_set("co",(pos+delta).astype(np.float32).ravel())
    objs=[head]
    part_names=["MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
    for pi in range(1,9):
        p,tr,v2=part_data(pi); pw=z[f"p{pi}_weights"].astype(np.float64)
        o=mesh_obj(prefix+part_names[pi-1],p,tr,v2,arm_obj,EYE if pi in (1,2) else SKIN)
        if pi in (1,2):
            vg=o.vertex_groups.new(name="eye.L" if pi==1 else "eye.R"); vg.add(list(range(len(p))),1.0,'REPLACE')
        else:
            vv=[];bb=[];ww=[]
            for col in (2,3):
                idx=np.where(pw[:,col]>0)[0]; vv.append(idx); bb.append(np.full(len(idx),col)); ww.append(pw[idx,col])
            set_weights_sparse(o,np.concatenate(vv),np.concatenate(bb),np.concatenate(ww))
        if pi==7:
            o.shape_key_add(name="Basis")
            for ki,kn in enumerate(["tongue_up","tongue_out"]+[f"gnm_tongue_{i:03d}" for i in range(8)]):
                delta=np.zeros((len(p),3)); delta[z[f"p7_key{ki}_idx"]]=z[f"p7_key{ki}_delta"]
                sk=o.shape_key_add(name=kn); sk.data.foreach_set("co",(p+delta).astype(np.float32).ravel())
        objs.append(o)
    return objs
arm=armature("MARS_strand_dread_rig"); objs=build("",arm)
arm_bg=armature("MARS_double_head_bg"); objs_bg=build("BG_",arm_bg)
arm_bg.location=(0.98,1.85,0.72); arm_bg.scale=(0.68,0.68,0.68); arm_bg.rotation_euler=(0,0,-0.25)
world=bpy.data.worlds.new("W"); scene.world=world
cam_d=bpy.data.cameras.new("Cam"); cam_d.lens=42
cam=bpy.data.objects.new("Cam",cam_d); scene.collection.objects.link(cam); scene.camera=cam
target=bpy.data.objects.new("Target",None); scene.collection.objects.link(target)
con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
scene.render.engine='CYCLES'; scene.cycles.samples=4; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
def bake(arm_obj,head_obj,tongue_obj,offset=0,talk=True,yaw_scale=1.0):
    rest={b.name:b.matrix_local.copy() for b in arm_obj.data.bones}
    parent={b.name:(b.parent.name if b.parent else None) for b in arm_obj.data.bones}
    C=Vector((0,0,0.42))
    for f in range(0,192,2):
        fr=sim["frames"][(f+offset)%192]
        yaw,pitch,bob,roll=fr["yaw"]*yaw_scale,fr["pitch"],fr["bob"],fr["roll"]
        R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y')
        T=C+Vector((0,0,bob))-R@C
        P={"root":rest["root"],"neck":rest["neck"]}
        P["head"]=Matrix.Translation(T)@R@rest["head"]
        for en in ("eye.L","eye.R"): P[en]=P["head"]@rest["head"].inverted()@rest[en]
        ploc=np.array(fr["particles_local"]); rots=np.array(fr["seg_rots"])
        for i in range(K):
            for s in range(4):
                bn=f"strand{i:02d}_s{s}"; Rb=Matrix(rots[i,s].tolist()).to_4x4()
                skin_m=Matrix.Translation(Vector(ploc[i,s]))@Rb@Matrix.Translation(-Vector(guides[i,s]))
                P[bn]=P["head"]@rest["head"].inverted()@skin_m@rest[bn]
        scene.frame_set(f+1)
        for bn in NAMES:
            if bn=="jaw": continue
            pb=arm_obj.pose.bones[bn]; par=parent[bn]
            rest_local=(rest[par].inverted()@rest[bn]) if par else rest[bn]
            p_par=P[par] if par else Matrix.Identity(4)
            basis=rest_local.inverted()@p_par.inverted()@P[bn]
            loc,quat,_=basis.decompose(); pb.location=loc; pb.rotation_quaternion=quat
            pb.keyframe_insert("location",frame=f+1); pb.keyframe_insert("rotation_quaternion",frame=f+1)
        arm_obj["jaw_open"]=fr["jaw_open"] if talk else 0.0
        arm_obj.keyframe_insert('["jaw_open"]',frame=f+1)
        kb=head_obj.data.shape_keys.key_blocks
        vals={"blink_L":fr["blink"],"blink_R":fr["blink"],**(fr["vis"] if talk else {})}
        for k in ("blink_L","blink_R","AA","OH","EE","MM","smile"):
            kb[k].value=vals.get(k,0.0); kb[k].keyframe_insert("value",frame=f+1)
        tk=tongue_obj.data.shape_keys.key_blocks
        tk["tongue_out"].value=0.3*(fr["jaw_open"] if talk else 0.0); tk["tongue_out"].keyframe_insert("value",frame=f+1)
    print("baked",arm_obj.name,flush=True)
bake(arm,objs[0],objs[7]); bake(arm_bg,objs_bg[0],objs_bg[7],offset=60,talk=False,yaw_scale=0.35)
keys=[(1,(0.85,-2.35,0.62),(0,0,0.44)),(60,(1.15,-2.1,0.60),(0,0,0.44)),
      (96,(2.0,-0.9,0.55),(0,0.05,0.42)),(120,(0.55,-2.0,0.56),(0,0,0.44)),
      (156,(0.32,-1.65,0.50),(-0.02,-0.05,0.42)),(192,(0.7,-2.2,0.60),(0,0,0.44))]
for fr,loc,tgt in keys:
    scene.frame_set(fr); cam.location=loc; target.location=tgt
    cam.keyframe_insert("location",frame=fr); target.keyframe_insert("location",frame=fr)
scene.render.resolution_x=768; scene.render.resolution_y=432
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/work/mars_strand_dreads_dec23.blend")
print("SAVED blend",flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in [arm]+objs: o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=f"{ROOT}/work/mars_strand_dreads_dec23.glb",export_format='GLB',
    use_selection=True,export_animations=True,export_morph=True,export_skins=True,export_yup=True)
print("SAVED glb")
