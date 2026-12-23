import bpy, numpy as np, json, math, os
from mathutils import Matrix, Vector
ROOT="/home/hatch/workspace/god-molecule-mars-restored-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
rw=np.load(f"{ROOT}/work/restored_weights.npz",allow_pickle=False)
sim=json.load(open(f"{ROOT}/work/sim_frames.json")); curves=np.array(sim["curves"])
NAMES=["root","neck","head","jaw","eye.L","eye.R"]+[f"dread{i:02d}_{s}" for i in range(18) for s in ("root","mid","tip")]
PRIOR_NAMES=["root","neck","head","jaw","eye.L","eye.R","dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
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

def armature(name,dread):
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
    if dread:
        for i in range(18):
            pts=[tuple(curves[i,s]) for s in range(3)]
            end=tuple(curves[i,2]+(curves[i,2]-curves[i,1])*0.8)
            bone(f"dread{i:02d}_root",pts[0],pts[1],"head")
            bone(f"dread{i:02d}_mid",pts[1],pts[2],f"dread{i:02d}_root")
            bone(f"dread{i:02d}_tip",pts[2],end,f"dread{i:02d}_mid")
    else:
        for n,h in [("dread_T",(0,0.02,0.6)),("dread_L",(-0.34,0.02,0.52)),("dread_R",(0.34,0.02,0.52)),
                    ("dread_BL",(-0.22,0.28,0.5)),("dread_BR",(0.22,0.28,0.5)),("dread_B",(0,0.34,0.42))]:
            bone(n,h,(h[0],h[1],h[2]-0.15),"head")
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in obj.pose.bones: pb.rotation_mode='QUATERNION'
    obj.pose.bones["jaw"].rotation_mode='XYZ'
    obj["jaw_open"]=0.0
    # PRIOR driver restored verbatim: rotation_euler.x = jaw_open*0.261799, location.z = -0.045*jaw_open
    for path,idx,expr in [("rotation_euler",0,"jaw_open * 0.261799"),("location",2,"-0.045 * jaw_open")]:
        fc=obj.pose.bones["jaw"].driver_add(path,idx); drv=fc.driver; drv.type='SCRIPTED'; drv.expression=expr
        var=drv.variables.new(); var.name="jaw_open"; var.type='SINGLE_PROP'
        var.targets[0].id=obj; var.targets[0].data_path='["jaw_open"]'
    return obj

def set_weights(obj,W,names):
    for bi,bn in enumerate(names):
        col=W[:,bi]; idx=np.where(col>1e-7)[0]
        if len(idx)==0: continue
        vg=obj.vertex_groups.new(name=bn)
        bins=np.round(col[idx]*100000).astype(np.int64)
        for b in np.unique(bins):
            vg.add(idx[bins==b].tolist(),float(b)/100000.0,'REPLACE')

def mesh_obj(name,pos,tri,vc,W,names,morphs,arm_obj,material=SKIN):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pos],[],[tuple(t) for t in tri]); me.update()
    exact=np.concatenate([vc,np.ones((len(vc),1),np.float32)],1).astype(np.float32)
    a=me.color_attributes.new(name="Col_prior_exact",type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set("color",exact.ravel())
    disp=np.clip(np.sqrt(np.clip(vc,0,4))*1.35,0,1)  # uniform display gamma, ALL verts, no hair/skin tint split
    d=np.concatenate([disp,np.ones((len(vc),1),np.float32)],1).astype(np.float32)
    b=me.color_attributes.new(name="Col_display",type='FLOAT_COLOR',domain='POINT')
    b.data.foreach_set("color",d.ravel()); me.color_attributes.active_color=b
    obj=bpy.data.objects.new(name,me); scene.collection.objects.link(obj)
    me.materials.append(material)
    if W is not None: set_weights(obj,W,names)
    if morphs:
        obj.shape_key_add(name="Basis")
        for kn,delta in morphs.items():
            sk=obj.shape_key_add(name=kn); sk.data.foreach_set("co",(pos+delta).astype(np.float32).ravel())
    mod=obj.modifiers.new("Armature",'ARMATURE'); mod.object=arm_obj; obj.parent=arm_obj
    return obj

def part_data(pi):
    pos=z[f"p{pi}_basis"].astype(np.float64); lv=z[f"p{pi}_lv"]; tri=lv[z[f"p{pi}_tri"]]
    cols=z[f"p{pi}_cols"].astype(np.float64); vc=np.zeros((len(pos),3))
    for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
    vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
    return pos,tri,vc

def build(prefix,arm_obj,W,names):
    pos,tri,vc=part_data(0)
    morphs={}
    for ki,kn in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        delta=np.zeros((len(pos),3)); delta[z[f"p0_key{ki}_idx"]]=z[f"p0_key{ki}_delta"]; morphs[kn]=delta
    objs=[mesh_obj(prefix+"MARS_head_dreads",pos,tri,vc,W,names,morphs,arm_obj)]
    part_names=["MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
    for pi in range(1,9):
        p,tr,v2=part_data(pi); pw=z[f"p{pi}_weights"].astype(np.float64)
        if names==NAMES:  # map prior 12 cols -> restored 60 (parts have only head/jaw/eye-parent; eyes rigid below)
            Wp=np.zeros((len(p),60)); Wp[:,:6]=pw[:,:6]
        else: Wp=pw
        morphs=None
        if pi==7:
            morphs={}
            tnames=["tongue_up","tongue_out"]+[f"gnm_tongue_{i:03d}" for i in range(8)]
            for ki,kn in enumerate(tnames):
                delta=np.zeros((len(p),3)); delta[z[f"p7_key{ki}_idx"]]=z[f"p7_key{ki}_delta"]; morphs[kn]=delta
        if pi in (1,2):  # eyes parented to eye bones in prior; rigid weight to that bone
            Wp=np.zeros((len(p),len(names))); Wp[:,4 if pi==1 else 5]=1.0
        objs.append(mesh_obj(prefix+part_names[pi-1],p,tr,v2,Wp,names,morphs,arm_obj,EYE if pi in (1,2) else SKIN))
    return objs

arm=armature("MARS_restored_rig",True)
objs=build("",arm,rw["W"].astype(np.float64),NAMES)
arm_prior=armature("MARS_prior_rig",False)
objs_prior=build("PRIOR_",arm_prior,z["p0_weights"].astype(np.float64),PRIOR_NAMES)
# background double-head FEATURE: restored copy, phase offset, silent
arm_bg=armature("MARS_double_head_bg",True)
objs_bg=build("BG_",arm_bg,rw["W"].astype(np.float64),NAMES)
arm_bg.location=(0.98,1.85,0.72); arm_bg.scale=(0.68,0.68,0.68); arm_bg.rotation_euler=(0,0,-0.25)

# lights/camera/world, workbench cavity OFF (cavity on decimated proxy accentuated dents)
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.015,0.01,0.05,1)
cam_d=bpy.data.cameras.new("Cam"); cam_d.lens=42
cam=bpy.data.objects.new("Cam",cam_d); scene.collection.objects.link(cam); scene.camera=cam
target=bpy.data.objects.new("Target",None); scene.collection.objects.link(target)
con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_cavity=False
sh.studiolight_rotate_z=0.6; sh.background_type='VIEWPORT'; sh.background_color=(0.02,0.015,0.06)
scene.display.render_aa='FXAA'; scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='PNG'

def set_pose(arm_obj,head_obj,jaw,keys):
    arm_obj["jaw_open"]=jaw
    kb=head_obj.data.shape_keys.key_blocks
    for k in kb: 
        if k.name!="Basis": k.value=keys.get(k.name,0.0)
    bpy.context.view_layer.update()

# ---- side-by-side stills: prior vs restored, same pose values
poses=[("rest_forehead",0.0,{},(0.35,-1.55,0.62),(0,-0.05,0.55)),
       ("talk_AA",0.55,{"AA":0.75},(0.30,-1.70,0.48),(-0.02,-0.05,0.40)),
       ("blink_smile",0.15,{"blink_L":1.0,"blink_R":1.0,"smile":0.6},(0.30,-1.70,0.52),(-0.02,-0.05,0.44))]
scene.render.resolution_x=640; scene.render.resolution_y=640
for label,jaw,keys,cloc,tloc in poses:
    cam.location=cloc; target.location=tloc
    for tag,a,o,other_a,other_o in [("prior",arm_prior,objs_prior,arm,objs),("restored",arm,objs,arm_prior,objs_prior)]:
        for x in other_o: x.hide_render=True
        other_a.hide_render=True
        for x in objs_bg: x.hide_render=True
        arm_bg.hide_render=True
        for x in o: x.hide_render=False
        a.hide_render=False
        set_pose(a,o[0],jaw,keys)
        scene.render.filepath=f"{ROOT}/proof/still_{label}_{tag}.png"
        bpy.ops.render.render(write_still=True)
        print("STILL",label,tag)
for x in objs_prior: x.hide_render=True
arm_prior.hide_render=True
for x in objs+objs_bg: x.hide_render=False
arm.hide_render=False; arm_bg.hide_render=False
set_pose(arm,objs[0],0.0,{}); set_pose(arm_bg,objs_bg[0],0.0,{})

# ---- bake animation (restored + bg), jaw via restored prior driver only
def bake(arm_obj,head_obj,tongue_obj,offset=0,talk=True,yaw_scale=1.0):
    rest={b.name:b.matrix_local.copy() for b in arm_obj.data.bones}
    parent={b.name:(b.parent.name if b.parent else None) for b in arm_obj.data.bones}
    C=Vector((0,0,0.42))
    for f in range(192):
        fr=sim["frames"][(f+offset)%192]
        yaw,pitch,bob=fr["yaw"]*yaw_scale,fr["pitch"],fr["bob"]
        roll=0.05*math.sin((f+offset)/24*2*math.pi*0.35)
        R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y')
        T=C+Vector((0,0,bob))-R@C
        P={"root":rest["root"],"neck":rest["neck"]}
        P["head"]=Matrix.Translation(T)@R@rest["head"]
        for en in ("eye.L","eye.R"): P[en]=P["head"]@rest["head"].inverted()@rest[en]
        Pparts=np.array(fr["particles_local"]); rots=np.array(fr["seg_rots"])
        for i in range(18):
            for s,sn in enumerate(("root","mid","tip")):
                bn=f"dread{i:02d}_{sn}"; Rb=Matrix(rots[i,s].tolist()).to_4x4()
                skin_m=Matrix.Translation(Vector(Pparts[i,s]))@Rb@Matrix.Translation(-Vector(curves[i,s]))
                P[bn]=P["head"]@rest["head"].inverted()@skin_m@rest[bn]
        scene.frame_set(f+1)
        for bn in NAMES:
            if bn=="jaw": continue  # driver owns jaw, exactly as prior
            pb=arm_obj.pose.bones[bn]; par=parent[bn]
            rest_local=(rest[par].inverted()@rest[bn]) if par else rest[bn]
            p_par=P[par] if par else Matrix.Identity(4)
            # jaw children: none in NAMES except via head; eye/dread parent head handled by P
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
        if "tongue_out" in tk:
            tk["tongue_out"].value=0.3*(fr["jaw_open"] if talk else 0.0)
            tk["tongue_out"].keyframe_insert("value",frame=f+1)
bake(arm,objs[0],objs[7])
bake(arm_bg,objs_bg[0],objs_bg[7],offset=60,talk=False,yaw_scale=0.35)
# camera path
keys=[(1,(0.85,-2.35,0.62),(0,0,0.44)),(60,(1.15,-2.1,0.60),(0,0,0.44)),
      (96,(2.0,-0.9,0.55),(0,0.05,0.42)),(120,(0.55,-2.0,0.56),(0,0,0.44)),
      (156,(0.32,-1.65,0.50),(-0.02,-0.05,0.42)),(192,(0.7,-2.2,0.60),(0,0,0.44))]
for fr,loc,tgt in keys:
    scene.frame_set(fr); cam.location=loc; target.location=tgt
    cam.keyframe_insert("location",frame=fr); target.keyframe_insert("location",frame=fr)
scene.render.resolution_x=768; scene.render.resolution_y=432
scene.render.filepath=f"{ROOT}/work/frames/frame_"
os.makedirs(f"{ROOT}/work/frames",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/work/mars_restored_rig_dec23.blend")
print("SAVED blend")
bpy.ops.object.select_all(action='DESELECT')
for o in [arm]+objs: o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=f"{ROOT}/work/mars_restored_rig_dec23.glb",export_format='GLB',
    use_selection=True,export_animations=True,export_morph=True,export_skins=True,export_yup=True)
print("SAVED glb")
