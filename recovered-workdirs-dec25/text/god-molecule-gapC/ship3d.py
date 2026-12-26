import json,math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
BASE=os.path.expanduser("~/workspace/god-molecule-pulls/ship/hero-4060b-spaceship")
RASTER=os.path.expanduser("~/workspace/spawn-quality-wave2/raster")
g=json.load(open(os.path.join(BASE,"spaceship_core.gltf")))
BIN=open(os.path.join(BASE,g["buffers"][0]["uri"]),"rb").read()
def acc(i):
    a=g["accessors"][i]; bv=g["bufferViews"][a["bufferView"]]
    dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
    n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]
    return np.frombuffer(BIN,dtype=dt,count=a["count"]*n,
        offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).copy()
def quat_m(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
local=[]
for n in g["nodes"]:
    if "matrix" in n:
        local.append(np.array(n["matrix"],float).reshape(4,4).T)
    else:
        M=np.eye(4)
        M[:3,:3]=quat_m(n.get("rotation",[0,0,0,1]))*np.array(n.get("scale",[1,1,1]),float)
        M[:3,3]=n.get("translation",[0,0,0]); local.append(M)
parent={}
for i,n in enumerate(g["nodes"]):
    for c in n.get("children",[]): parent[c]=i
world=[None]*len(local)
def Wd(i):
    if world[i] is None: world[i]=Wd(parent[i])@local[i] if i in parent else local[i]
    return world[i]
world=[Wd(i) for i in range(len(local))]
POS=[];NRM=[];IDX=[];COL=[];off=0
for ni,n in enumerate(g["nodes"]):
    if "mesh" not in n: continue
    m=g["meshes"][n["mesh"]]
    if m.get("name","").endswith("Backdrop"): continue
    for pr in m["primitives"]:
        mat=g["materials"][pr["material"]]
        if "area_light" in mat.get("name",""): continue
        pos=acc(pr["attributes"]["POSITION"]).astype(np.float64)
        nrm=acc(pr["attributes"]["NORMAL"]).astype(np.float64)
        idx=acc(pr["indices"]).astype(np.int64).ravel()
        M=world[ni]
        pos=pos@M[:3,:3].T+M[:3,3]
        nrm=nrm@M[:3,:3].T
        nrm/=np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-9)
        col=np.array(mat.get("pbrMetallicRoughness",{}).get("baseColorFactor",[1,1,1,1])[:3],float)
        if mat.get("name")=="Glass": col=np.array([0.35,0.12,0.16])
        POS.append(pos);NRM.append(nrm);IDX.append(idx+off)
        COL.append(np.tile(np.sqrt(np.clip(col,0,1)),(len(pos),1)));off+=len(pos)
POS=np.concatenate(POS);NRM=np.concatenate(NRM);IDX=np.concatenate(IDX);COL=np.concatenate(COL)
ctr=(POS.max(0)+POS.min(0))/2; POS=POS-ctr
scale=2.0/max(POS.max(0)-POS.min(0)); POS*=scale
print("ship verts",len(POS),"tris",len(IDX)//3,"bbox",np.round(POS.max(0)-POS.min(0),2),flush=True)
def render(yaw_deg,pitch_deg=12,W=640,H=360):
    yaw=math.radians(yaw_deg); pitch=math.radians(pitch_deg)
    Ry=np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]])
    Rx=np.array([[1,0,0],[0,math.cos(pitch),-math.sin(pitch)],[0,math.sin(pitch),math.cos(pitch)]])
    R=Rx@Ry
    sp=POS@R.T; sn=NRM@R.T
    key=np.array([-.42,.74,.62]);key/=np.linalg.norm(key)
    fill=np.array([.55,.35,.65]);fill/=np.linalg.norm(fill)
    rimd=np.array([.35,.45,-.82]);rimd/=np.linalg.norm(rimd)
    light=.30+.68*np.clip(sn@key,0,None)+.22*np.clip(sn@fill,0,None)
    edge=np.clip((np.abs(sn[:,2])-.035)/.285,0,1);edge=1-edge*edge*(3-2*edge)
    rim=edge*.30*(.35+.65*np.clip(sn@rimd,0,None))
    col=np.clip(COL*light[:,None]+np.array([.55,.75,1.0])*rim[:,None],0,1)
    focal=300.0*W/640; dist=3.2; d=dist-sp[:,2]
    sx=W/2+sp[:,0]/d*focal; sy=H/2-sp[:,1]/d*focal
    tv=np.stack([sx,sy,d,col[:,0]*255,col[:,1]*255,col[:,2]*255],axis=1).astype(np.float32)
    T=tv[IDX].reshape(-1,18)
    hdr=np.array([W,H,len(T)],dtype=np.int32)
    out=subprocess.run([RASTER],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
    fig=np.frombuffer(out,np.uint8).reshape(H,W,3)
    mask=fig.sum(2)>0
    rgba=np.zeros((H,W,4),np.uint8);rgba[:,:,:3]=fig;rgba[:,:,3]=mask*255
    im=Image.fromarray(rgba,"RGBA")
    bb=im.split()[3].getbbox()
    return im.crop(bb) if bb else im
if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "sweep"
    here=os.path.dirname(os.path.abspath(__file__))
    if mode=="sweep":
        ims=[]
        for yaw in range(0,360,45):
            spr=render(yaw); spr.thumbnail((320,180))
            bg=Image.new("RGBA",(320,180),(16,14,36,255))
            bg.alpha_composite(spr,((320-spr.size[0])//2,(180-spr.size[1])//2))
            ImageDraw.Draw(bg).text((8,6),f"yaw {yaw}",fill=(255,255,0))
            ims.append(bg); print("yaw",yaw,spr.size,flush=True)
        sheet=Image.new("RGB",(640,720))
        for i,im in enumerate(ims): sheet.paste(im.convert("RGB"),((i%2)*320,(i//2)*180))
        sheet.save(os.path.join(here,"ship-yaw-sweep.png")); print("sweep done")
    else:
        for yaw in [int(x) for x in sys.argv[2:]]:
            spr=render(yaw,12,854,480)
            spr.save(os.path.join(here,f"ship3d-yaw{yaw}.png")); print(yaw,spr.size)
