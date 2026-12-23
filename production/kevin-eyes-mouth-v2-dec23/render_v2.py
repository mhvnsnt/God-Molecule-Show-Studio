import bpy, numpy as np, json, math, os, sys
W="/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
add=np.load(f"{W}/kevin_v2_additions.npz")
extra=np.load(f"{W}/kevin_v2_organs.npz") if os.path.exists(f"{W}/kevin_v2_organs.npz") else None
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float)
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
tri=d["p1_tri"]; V=lv[tri]; cut=set(add["head_aperture_cut_tris"].tolist())
head_faces=np.array([V[i] for i in range(len(tri)) if i not in cut])
jaw_w=d["p1_weights"][:,bones.index("Jaw")].astype(float)
pivot=d["bone_rest"][bones.index("Jaw")][:3,3].astype(float)
def jaw_rot(p,ang,w=None):
    q=p-pivot; ct,st=np.cos(ang),np.sin(ang); r=q.copy()
    r[:,0]=ct*q[:,0]+st*q[:,2]; r[:,2]=-st*q[:,0]+ct*q[:,2]
    if w is not None: r=q*(1-w[:,None])+r*w[:,None]
    return r+pivot
def key_delta(name):
    ki=meta["parts"][1]["keys"].index(name); delta=np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]]=d[f"p1_key{ki}_delta"]; return delta
def head_pose(blink=0,aa=0,oh=0,ee=0,jaw=0,wf=0):
    p=head.copy(); p[add["lid_drape_idx"]]+=add["lid_drape_delta"].astype(float)
    if blink:
        for s in "LR": p[add[f"blink_whole_{s}_idx"]]+=blink*add[f"blink_whole_{s}_delta"].astype(float)
    if aa: p+=aa*key_delta("AA")
    if oh: p+=oh*key_delta("OH")
    if ee: p+=ee*key_delta("EE")
    if wf:
        for k in ["brow_raise","nostril_flare","cheek_raise","jawline_tense"]:
            p[add[f"wf_{k}_idx"]]+=wf*add[f"wf_{k}_delta"].astype(float)
    if jaw: p=jaw_rot(p,jaw,jaw_w)
    return p
def part_data(i,jaw=0,extra_delta=None):
    p=d[f"p{i}_basis"].astype(float); c=d[f"p{i}_cols"].astype(float); l=d[f"p{i}_lv"]; t=d[f"p{i}_tri"]
    cc=np.zeros((len(p),3)); n=np.zeros(len(p)); np.add.at(cc,l,c); np.add.at(n,l,1); cc/=n[:,None]
    if extra_delta is not None: p=p+extra_delta
    if jaw and meta["parts"][i]["name"] in ("KEVIN_TEETH_LOWER","KEVIN_GUMS_LOWER","KEVIN_TONGUE"): p=jaw_rot(p,jaw)
    return p,l[t],cc
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'
sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='BOTH'
sc.render.resolution_x=900; sc.render.resolution_y=700
world=bpy.data.worlds.new("W"); sc.world=world; world.color=(0.08,0.09,0.12)
cam=bpy.data.cameras.new("cam"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co
def make_obj(name,verts,faces,cols_):
    me=bpy.data.meshes.new(name); me.from_pydata(verts.tolist(),[],faces.tolist()); me.update()
    a=me.color_attributes.new(name="Col",type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set("color",np.hstack([cols_,np.ones((len(cols_),1))]).astype(np.float32).ravel())
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob
def set_verts(ob,verts): ob.data.vertices.foreach_set("co",verts.astype(np.float32).ravel()); ob.data.update()
def look(pos,center,lens=55):
    from mathutils import Vector
    co.location=pos; cam.lens=lens
    co.rotation_euler=Vector(np.array(center)-np.array(pos)).to_track_quat('-Z','Y').to_euler()
objs={}
objs['head']=make_obj('head',head,head_faces,vc)
half=np.array([f for f in head_faces if head[f].mean(0)[1]<0.004])
objs['head_half']=make_obj('head_half',head,half,vc)
for s in "LR":
    objs[f'eye{s}']=make_obj(f'eye{s}',add[f"eye_{s}_verts"].astype(float),add[f"eye_{s}_faces"],add[f"eye_{s}_cols"].astype(float))
    objs[f'rim{s}']=make_obj(f'rim{s}',add[f"lid_rim_{s}_verts"].astype(float),add[f"lid_rim_{s}_faces"],add[f"lid_rim_{s}_cols"].astype(float))
for i in range(2,7):
    p,f,c=part_data(i); objs[f'p{i}']=make_obj(meta["parts"][i]["name"],p,f,c)
objs['sock']=make_obj('gnm_sock',add["gnm_sock_verts"].astype(float),add["gnm_sock_faces"],add["gnm_sock_cols"].astype(float))
if extra is not None:
    for name in extra.files:
        if name.endswith("_verts"):
            base=name[:-6]
            if f"{base}_faces" in extra.files and f"{base}_cols" in extra.files:
                objs[base]=make_obj(base,extra[name].astype(float),extra[f"{base}_faces"],extra[f"{base}_cols"].astype(float))
if 'skull' in objs:
    skv=extra['skull_verts'].astype(float); skf=extra['skull_faces']
    objs['skull_half']=make_obj('skull_half',skv,np.array([f for f in skf if skv[f].mean(0)[1]<0.002]),extra['skull_cols'].astype(float))
body=d["p0_basis"].astype(float); blv=d["p0_lv"]; bcols=d["p0_cols"].astype(float)
bvc=np.zeros((len(body),3)); n=np.zeros(len(body)); np.add.at(bvc,blv,bcols); np.add.at(n,blv,1); bvc/=n[:,None]
objs['body']=make_obj('body',body,blv[d["p0_tri"]][::6],bvc)
def walk_body(ph):
    p=body.copy(); Wm=d["p0_weights"].astype(float)
    for leg,sgn in [("Left",1),("Right",-1)]:
        hip=d["bone_rest"][bones.index(leg+"UpLeg")][:3,3].astype(float)
        w=np.clip(Wm[:,bones.index(leg+"UpLeg")]+Wm[:,bones.index(leg+"Leg")]+Wm[:,bones.index(leg+"Foot")],0,1)
        ang=sgn*0.5*np.sin(ph); q=p-hip; ct,st=np.cos(ang),np.sin(ang); r=q.copy()
        r[:,0]=ct*q[:,0]+st*q[:,2]; r[:,2]=-st*q[:,0]+ct*q[:,2]
        p=p*(1-w[:,None])+(r+hip)*w[:,None]
    return p
BLINK=[0]
def show(names):
    for k,ob in objs.items(): ob.hide_render=k not in names
    if BLINK[0]>0.4:
        for s_ in "LR": objs[f'rim{s_}'].hide_render=True
def pose(blink=0,aa=0,oh=0,ee=0,jaw=0,wf=0,tongue_key=None):
    BLINK[0]=blink
    hp=head_pose(blink,aa,oh,ee,jaw,wf); set_verts(objs['head'],hp); set_verts(objs['head_half'],hp)
    for i in range(2,7):
        ed=add[tongue_key+"_delta"].astype(float) if (meta["parts"][i]["name"]=="KEVIN_TONGUE" and tongue_key) else None
        p,f,c=part_data(i,jaw,ed); set_verts(objs[f'p{i}'],p)
FACE=['head','eyeL','eyeR','p2','p3','p4','p5','p6','sock']+[k for k in objs if k in ('soft_palate','uvula','pharynx','hard_palate')]
def render(path):
    sc.render.filepath=path; bpy.ops.render.render(write_still=True); print("RENDER",path)
os.makedirs(f"{W}/proof",exist_ok=True)
if not os.environ.get("FRAMES_ONLY"):
    pose(); show(FACE); look([0.58,0,0.77],[0.03,0,0.75],55); render(f"{W}/proof/v2_01_rest.png")
    pose(blink=1); render(f"{W}/proof/v2_02_blink.png")
    pose(aa=1,jaw=0.26,wf=1,tongue_key="tongue_up"); look([0.58,0,0.75],[0.03,0,0.73],55); render(f"{W}/proof/v2_03_talk.png")
    pose(); look([0.34,0.11,0.80],[0.10,0.027,0.778],70); render(f"{W}/proof/v2_04_eye_close.png")
    pose(); look([0.30,0.34,0.80],[0.08,0.01,0.77],60); render(f"{W}/proof/v2_05_eye_side.png")
    pose(aa=1,jaw=0.30,tongue_key="tongue_up"); show(['p2','p3','p4','p5','p6']+[k for k in objs if k in ('soft_palate','uvula','pharynx','hard_palate')])
    look([0.42,0.30,0.74],[0.07,0,0.695],60); render(f"{W}/proof/v2_06_mouth_interior.png")
    if 'brain' in objs:
        pose(); show(['head_half','skull_half','brain','eyeL']); look([0.55,0.50,0.88],[0,0,0.78],55); render(f"{W}/proof/v2_07_cutaway.png")
    pose(); set_verts(objs['body'],walk_body(1.2)); show(['body','head','eyeL','eyeR'])
    look([3.2,0,0.1],[0,0,0.05],50); render(f"{W}/proof/v2_08_walk.png")
if os.environ.get("STILLS_ONLY"): raise SystemExit
sc.render.resolution_x=448; sc.render.resolution_y=336
sc.display.shading.show_cavity=False
os.makedirs(f"{W}/proof/frames",exist_ok=True)
for i in range(40):
    t=i/8
    if t<1.5:
        pose(blink=max(0,1-abs(t-0.75)/0.3)); show(FACE); look([0.58,0,0.77],[0.03,0,0.75],55)
    elif t<3.5:
        a=0.5+0.5*np.sin((t-1.5)*6); pose(aa=a,jaw=0.04+0.14*a,wf=a,tongue_key="tongue_up"); show(FACE); look([0.58,0,0.75],[0.03,0,0.73],55)
    elif t<4.5:
        pose(oh=1,jaw=0.18,wf=0.6,tongue_key="tongue_groove"); show(FACE); look([0.50,0.20,0.76],[0.05,0,0.72],60)
    elif t<5.5:
        pose(aa=1,jaw=0.30,tongue_key="tongue_out"); show(['p2','p3','p4','p5','p6']+[k for k in objs if k in ('soft_palate','uvula','pharynx','hard_palate')])
        look([0.42,0.30,0.74],[0.07,0,0.695],60)
    elif t<6.5 and 'brain' in objs:
        pose(); show(['head_half','skull_half','brain','eyeL']); look([0.55,0.50,0.88],[0,0,0.78],55)
    else:
        pose(blink=max(0,1-abs(t-7.2)/0.25)); set_verts(objs['body'],walk_body((t-6.5)*5)); show(['body','head','eyeL','eyeR']); look([3.2,0,0.1],[0,0,0.05],50)
    render(f"{W}/proof/frames/f{i:03d}.png")
print("DONE")
