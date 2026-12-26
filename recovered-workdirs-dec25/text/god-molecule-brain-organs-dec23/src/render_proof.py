import bpy, numpy as np, math, os
W="/home/hatch/workspace/god-molecule-brain-organs-dec23"
os.makedirs(f"{W}/proof/frames",exist_ok=True)
def decimate(v,f,cell):
    key=np.floor(v/cell).astype(np.int64)
    _,inv=np.unique(key,axis=0,return_inverse=True)
    nv=np.zeros((inv.max()+1,3)); cnt=np.zeros(inv.max()+1)
    np.add.at(nv,inv,v); np.add.at(cnt,inv,1); nv/=cnt[:,None]
    nf=inv[f]; keep=(nf[:,0]!=nf[:,1])&(nf[:,1]!=nf[:,2])&(nf[:,0]!=nf[:,2])
    return nv,nf[keep]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'
sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='BOTH'
sc.render.resolution_x=1280; sc.render.resolution_y=720
world=bpy.data.worlds.new("W"); sc.world=world; world.color=(0.05,0.06,0.09)
cam=bpy.data.cameras.new("cam"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co
def make(name,verts,faces,col):
    me=bpy.data.meshes.new(name); me.from_pydata(verts.tolist(),[],faces.tolist()); me.update()
    a=me.color_attributes.new(name="Col",type='FLOAT_COLOR',domain='POINT')
    cols=np.tile(np.array(col,np.float32),(len(verts),1))
    a.data.foreach_set("color",np.hstack([cols,np.ones((len(verts),1),np.float32)]).ravel())
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob
CHARS=[("mars",-0.39,(0.25,0.45,0.95)),("peanut",0.0,(0.92,0.55,0.58)),("kevin",0.37,(0.85,0.42,0.45))]
objs={}  # (char,kind)->(obj,rest_verts)
for char,xoff,brain_col in CHARS:
    d=np.load(f"{W}/rig/{char}_head_interior.npz")
    cols={"cerebrum":brain_col,"cerebellum":tuple(c*0.75 for c in brain_col),
          "brainstem":(0.85,0.65,0.5),"deep_organs":(0.98,0.62,0.2),
          "ventricles_csf":(0.2,0.85,0.9),"cranial_nerves":(0.95,0.85,0.25),
          "arteries":(0.9,0.08,0.08),"skull":(0.82,0.76,0.62),
          "jugular_veins_kevin":(0.15,0.25,0.9)}
    for kind,col in cols.items():
        if kind+"_verts" not in d or kind=="jugular_veins_kevin": continue
        v=d[kind+"_verts"].astype(float); f=d[kind+"_faces"]
        # display frame: x lateral, y depth(front-)-> blender y back+, z up ; front faces -y
        v=np.stack([v[:,0],v[:,1],v[:,2]],1)
        if kind=="skull":  # cutaway: keep left half only
            keep=v[f].mean(1)[:,1]>0.0; f=f[keep]
        cell=0.0028 if kind in("cerebrum","arteries","deep_organs") else 0.003
        v,f=decimate(v,f,cell)
        v=v+np.array([xoff,0,0])
        objs[(char,kind)]=(make(f"{char}_{kind}",v,f,col),v,col)
        print(char,kind,len(v),len(f))
def set_verts(ob,verts):
    ob.data.vertices.foreach_set("co",verts.astype(np.float32).ravel()); ob.data.update()
def look(pos,center,lens=50):
    from mathutils import Vector
    co.location=pos; cam.lens=lens
    co.rotation_euler=Vector(np.array(center)-np.array(pos)).to_track_quat('-Z','Y').to_euler()
FRAMES=96
for fr in range(FRAMES):
    t=fr/24.0
    beat=max(0.0,math.sin(2*math.pi*1.15*t))**3  # heartbeat ~69bpm
    shake=math.sin(2*math.pi*2.2*(t-2.0))*math.exp(-1.1*max(0,t-2.0)) if t>2.0 else 0.0
    for (char,kind),(ob,rest,col) in objs.items():
        xoff=dict((c,x) for c,x,_ in CHARS)[char]
        v=rest.copy()
        if kind!="skull":
            pulse=1.0+0.014*beat if kind in("cerebrum","cerebellum","deep_organs","arteries") else 1.0+0.006*beat
            c=np.array([xoff,0,0.01]); v=c+(v-c)*pulse
            v[:,0]+=0.006*shake; v[:,2]+=0.004*abs(shake)  # brain lag/jiggle inside skull
        set_verts(ob,v)
        if kind=="arteries":  # blood pulse brightness wave
            bright=0.75+0.55*beat
            a=ob.data.color_attributes["Col"]
            cols=np.tile(np.array([min(1,col[0]*bright),col[1],col[2]],np.float32),(len(rest),1))
            a.data.foreach_set("color",np.hstack([cols,np.ones((len(rest),1),np.float32)]).ravel())
    ang=math.radians(-28+56*(0.5-0.5*math.cos(2*math.pi*t/5.0)))
    look([1.5*math.sin(ang),-1.5*math.cos(ang),0.22],[0,0,-0.02])
    sc.render.filepath=f"{W}/proof/frames/f{fr:03d}.png"
    bpy.ops.render.render(write_still=True)
print("done",FRAMES)
