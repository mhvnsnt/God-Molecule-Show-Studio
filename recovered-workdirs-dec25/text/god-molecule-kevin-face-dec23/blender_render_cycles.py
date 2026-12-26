import bpy, numpy as np, json, math, os, sys
W="/home/hatch/workspace/god-molecule-kevin-face-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
add=np.load(f"{W}/kevin_face_candidate_additions.npz")
head=d["p1_basis"].astype(np.float64); lv=d["p1_lv"]; cols=d["p1_cols"]
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
tri=d["p1_tri"]; V=lv[tri]; cut=set(add["head_aperture_cut_tris"].tolist())
head_faces=np.array([V[i] for i in range(len(tri)) if i not in cut])
jaw_w=d["p1_weights"][:,bones.index("Jaw")].astype(np.float64)
pivot=d["bone_rest"][bones.index("Jaw")][:3,3].astype(np.float64)
def jaw_rot(p,ang,w=None):
    q=p-pivot; ct,st=np.cos(ang),np.sin(ang); r=q.copy()
    r[:,0]=ct*q[:,0]+st*q[:,2]; r[:,2]=-st*q[:,0]+ct*q[:,2]
    if w is not None: r=q*(1-w[:,None])+r*w[:,None]
    return r+pivot
def key_delta(name):
    ki=meta["parts"][1]["keys"].index(name); delta=np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]]=d[f"p1_key{ki}_delta"]; return delta
def head_pose(blink=0,aa=0,jaw=0,wf=0):
    p=head.copy()
    if blink:
        for s in "LR": p[add[f"blink_whole_{s}_idx"]]+=blink*add[f"blink_whole_{s}_delta"]
    if aa: p+=aa*key_delta("AA")
    if wf:
        for k in ["brow_raise","nostril_flare","cheek_raise","jawline_tense"]:
            p[add[f"wf_{k}_idx"]]+=wf*add[f"wf_{k}_delta"]
    if jaw: p=jaw_rot(p,jaw,jaw_w)
    return p
def part_data(i,jaw=0,extra=None):
    p=d[f"p{i}_basis"].astype(np.float64); c=d[f"p{i}_cols"]; l=d[f"p{i}_lv"]; t=d[f"p{i}_tri"]
    cc=np.zeros((len(p),3)); n=np.zeros(len(p)); np.add.at(cc,l,c); np.add.at(n,l,1); cc/=n[:,None]
    if extra is not None: p=p+extra
    if jaw and meta["parts"][i]["name"] in ("KEVIN_TEETH_LOWER","KEVIN_GUMS_LOWER","KEVIN_TONGUE"): p=jaw_rot(p,jaw)
    return p,l[t],cc

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='VERTEX'
scene.display.shading.show_cavity=True; scene.display.shading.cavity_type='BOTH'
scene.render.resolution_x=720; scene.render.resolution_y=540
scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world; world.color=(0.35,0.38,0.45)
sun=bpy.data.lights.new('sun','SUN'); sun.energy=3.0; so=bpy.data.objects.new('sun',sun); scene.collection.objects.link(so); so.rotation_euler=(0.9,0.2,0.6)
cam=bpy.data.cameras.new("cam"); cam_obj=bpy.data.objects.new("cam",cam); scene.collection.objects.link(cam_obj); scene.camera=cam_obj
def make_obj(name,verts,faces,cols_):
    me=bpy.data.meshes.new(name); me.from_pydata(verts.tolist(),[],faces.tolist()); me.update()
    attr=me.color_attributes.new(name="Col",type='FLOAT_COLOR',domain='POINT')
    rgba=np.hstack([cols_,np.ones((len(cols_),1))]).astype(np.float32)
    attr.data.foreach_set("color",rgba.ravel())
    ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob)
    mat=bpy.data.materials.new(name+'_m'); mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    vc_node=nt.nodes.new('ShaderNodeVertexColor'); vc_node.layer_name='Col'
    diff=nt.nodes.new('ShaderNodeBsdfDiffuse'); outn=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(vc_node.outputs['Color'],diff.inputs['Color']); nt.links.new(diff.outputs[0],outn.inputs['Surface'])
    me.materials.append(mat); return ob
def set_verts(ob,verts):
    ob.data.vertices.foreach_set("co",verts.astype(np.float32).ravel()); ob.data.update()
def look(cam_pos,center,lens=50):
    cam_obj.location=cam_pos; cam.lens=lens
    direction=np.array(center)-np.array(cam_pos)
    # Kevin coords: x fwd, y lateral, z up -> Blender same axes, camera looks -Z local
    rot=math.atan2(direction[1],direction[0])
    # use track: compute euler via matrix
    from mathutils import Vector
    cam_obj.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()

objs={}
objs['head']=make_obj('head',head,head_faces,vc)
half_faces=np.array([f for f in head_faces if head[f].mean(0)[1]<0.004])
objs['head_half']=make_obj('head_half',head,half_faces,vc)
for s in "LR": objs[f'eye{s}']=make_obj(f'eye{s}',add[f"eye_{s}_verts"].astype(float),add[f"eye_{s}_faces"],add[f"eye_{s}_cols"].astype(float))
for i in range(2,8):
    p,f,c=part_data(i); objs[f'p{i}']=make_obj(meta["parts"][i]["name"],p,f,c)
for name in ["palate","throat","uvula","brain"]:
    objs[name]=make_obj(name,add[f"{name}_verts"].astype(float),add[f"{name}_faces"],add[f"{name}_cols"].astype(float))
skv=add['skull_verts'].astype(float); skf=np.array([f for f in add['skull_faces'] if skv[f].mean(0)[1]<0.002])
objs['skull']=make_obj('skull',skv,skf,add['skull_cols'].astype(float))
# body decimated faces
body=d["p0_basis"].astype(np.float64); blv=d["p0_lv"]; bcols=d["p0_cols"]; btri=d["p0_tri"]
bvc=np.zeros((len(body),3)); n=np.zeros(len(body)); np.add.at(bvc,blv,bcols); np.add.at(n,blv,1); bvc/=n[:,None]
objs['body']=make_obj('body',body,blv[btri][::6],bvc)
def walk_body(ph):
    p=body.copy(); Wm=d["p0_weights"].astype(np.float64)
    for leg,sgn in [("Left",1),("Right",-1)]:
        hip=d["bone_rest"][bones.index(leg+"UpLeg")][:3,3].astype(float)
        w=np.clip(Wm[:,bones.index(leg+"UpLeg")]+Wm[:,bones.index(leg+"Leg")]+Wm[:,bones.index(leg+"Foot")],0,1)
        ang=sgn*0.5*np.sin(ph); q=p-hip; ct,st=np.cos(ang),np.sin(ang); r=q.copy()
        r[:,0]=ct*q[:,0]+st*q[:,2]; r[:,2]=-st*q[:,0]+ct*q[:,2]
        p=p*(1-w[:,None])+(r+hip)*w[:,None]
    return p
def show(names):
    for k,ob in objs.items(): ob.hide_render=k not in names
def pose(blink=0,aa=0,jaw=0,wf=0,tongue_key=None,uvula=0):
    set_verts(objs['head'],head_pose(blink,aa,jaw,wf))
    for i in range(2,8):
        extra=add[tongue_key+"_delta"].astype(float) if (meta["parts"][i]["name"]=="KEVIN_TONGUE" and tongue_key) else None
        p,f,c=part_data(i,jaw,extra); set_verts(objs[f'p{i}'],p)
    set_verts(objs['uvula'],add["uvula_verts"].astype(float)+uvula*add["uvula_sway_fwd_delta"].astype(float))
FACE=['head','eyeL','eyeR','p2','p3','p4','p5','p6','p7','palate','uvula']
def render(path):
    scene.render.filepath=path; bpy.ops.render.render(write_still=True); print("RENDER",path)
os.makedirs(f"{W}/proof",exist_ok=True)
pose(); show(FACE); look([0.62,0,0.76],[0.02,0,0.74],55); render(f"{W}/proof/01_rest.png")
pose(blink=1); render(f"{W}/proof/02_blink.png")
pose(aa=1,jaw=0.22,wf=1,tongue_key="tongue_up",uvula=0.7); render(f"{W}/proof/03_talk.png")
pose(); look([0.36,0.12,0.81],[0.10,0.028,0.778],70); render(f"{W}/proof/04_eye_close.png")
pose(aa=1,jaw=0.30,tongue_key="tongue_up",uvula=1); show(['p2','p3','p4','p5','p6','p7','palate','throat','uvula'])
look([0.40,0.32,0.74],[0.06,0,0.69],60); render(f"{W}/proof/05_mouth_interior.png")
pose(); show(['head_half','skull','brain','eyeL'])
# cutaway via clipping: hide head tris y>0 by moving? use second head obj half
look([0.55,0.50,0.88],[0,0,0.78],55); render(f"{W}/proof/06_cutaway.png")
pose(); set_verts(objs['body'],walk_body(1.2)); show(['body','head','eyeL','eyeR'])
look([3.2,0,0.1],[0,0,0.05],50); render(f"{W}/proof/07_walk.png")
import os as _os
if _os.environ.get("STILLS_ONLY"): raise SystemExit
# video frames
os.makedirs(f"{W}/proof/frames",exist_ok=True)
for i in range(48):
    t=i/8
    if t<1.5:
        pose(blink=max(0,1-abs(t-0.75)/0.3)); show(FACE); look([0.62,0,0.76],[0.02,0,0.74],55)
    elif t<3.5:
        a=0.5+0.5*np.sin((t-1.5)*6); pose(aa=a,jaw=0.05+0.11*a,wf=a,tongue_key="tongue_up",uvula=a); show(FACE); look([0.62,0,0.74],[0.02,0,0.74],55)
    elif t<4.5:
        pose(aa=1,jaw=0.30,tongue_key="tongue_out",uvula=1); show(['p2','p3','p4','p5','p6','p7','palate','throat','uvula']); look([0.40,0.32,0.74],[0.06,0,0.69],60)
    elif t<5.5:
        pose(); show(['head_half','skull','brain','eyeL']); look([0.55,0.50,0.88],[0,0,0.78],55)
    else:
        pose(blink=max(0,1-abs(t-5.8)/0.25)); set_verts(objs['body'],walk_body((t-5.5)*5)); show(['body','head','eyeL','eyeR']); look([3.2,0,0.1],[0,0,0.05],50)
    render(f"{W}/proof/frames/f{i:03d}.png")
print("DONE")
