"""Build Godot assets: Kevin (static_v6_approved only) + Mars head (same
approved static, rig 0) decimated GLBs with vertex colours; Poly Haven
CC0 island_tree_02 cluster-decimated LOD GLBs; PBR ground packing for
Terrain3D (albedo RGB+height A, normal RGB+roughness A).
Cluster decimation: grid-cell averaging, degenerate tris dropped."""
import numpy as np, json, os, struct, math
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__)); PROJ=os.path.join(ROOT,"project","assets")
os.makedirs(PROJ,exist_ok=True)
report={}

def write_glb(path, prims):
    # prims: list of dict pos,nor,col(optional),uv(optional),idx,material(dict)
    bin_parts=[]; views=[]; accessors=[]; meshes_prim=[]; materials=[]
    def add_view(data):
        off=sum(len(b) for b in bin_parts)
        pad=(4-off%4)%4
        if pad: bin_parts.append(b"\0"*pad); off+=pad
        bin_parts.append(data); views.append({"buffer":0,"byteOffset":off,"byteLength":len(data)})
        return len(views)-1
    def add_acc(data,comp,typ,count,mn=None,mx=None):
        v=add_view(data); a={"bufferView":v,"componentType":comp,"type":typ,"count":count}
        if mn is not None: a["min"]=mn; a["max"]=mx
        accessors.append(a); return len(accessors)-1
    for p in prims:
        pos=p["pos"].astype(np.float32)
        attrs={"POSITION":add_acc(pos.tobytes(),5126,"VEC3",len(pos),pos.min(0).tolist(),pos.max(0).tolist())}
        if "nor" in p: attrs["NORMAL"]=add_acc(p["nor"].astype(np.float32).tobytes(),5126,"VEC3",len(pos))
        if "uv" in p: attrs["TEXCOORD_0"]=add_acc(p["uv"].astype(np.float32).tobytes(),5126,"VEC2",len(pos))
        if "col" in p: attrs["COLOR_0"]=add_acc(p["col"].astype(np.float32).tobytes(),5126,"VEC4",len(pos))
        idx=p["idx"].astype(np.uint32).ravel()
        ia=add_acc(idx.tobytes(),5125,"SCALAR",len(idx))
        materials.append(p["material"])
        meshes_prim.append({"attributes":attrs,"indices":ia,"material":len(materials)-1})
    gltf={"asset":{"version":"2.0","generator":"god-molecule build_assets.py"},
          "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":os.path.basename(path)}],
          "meshes":[{"primitives":meshes_prim}],"materials":materials,
          "accessors":accessors,"bufferViews":views,
          "buffers":[{"byteLength":sum(len(b) for b in bin_parts)}]}
    # external images referenced by material extras handled by caller via uri list
    if any("image_uri" in p for p in prims):
        gltf["images"]=[]; gltf["textures"]=[]
        for i,p in enumerate(prims):
            if "image_uri" in p:
                gltf["images"].append({"uri":p["image_uri"],"name":p["image_uri"]})
                gltf["textures"].append({"source":len(gltf["images"])-1})
                materials[i]["pbrMetallicRoughness"]["baseColorTexture"]={"index":len(gltf["textures"])-1}
    js=json.dumps(gltf).encode(); js+=b" "*((4-len(js)%4)%4)
    blob=b"".join(bin_parts); blob+=b"\0"*((4-len(blob)%4)%4)
    with open(path,"wb") as f:
        f.write(struct.pack("<III",0x46546C67,2,12+8+len(js)+8+len(blob)))
        f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II",len(blob),0x004E4942)); f.write(blob)
    print(path,os.path.getsize(path))

def cluster(pos,idx,cell,attrs):
    key=np.floor(pos/cell).astype(np.int64)
    # offset to positive
    key-=key.min(0)
    dims=key.max(0)+1
    code=(key[:,0]*dims[1]+key[:,1])*dims[2]+key[:,2]
    uniq,inv=np.unique(code,return_inverse=True)
    n=len(uniq); cnt=np.bincount(inv).astype(np.float64)
    out={}
    for name,arr in attrs.items():
        acc=np.zeros((n,arr.shape[1]),np.float64)
        for c in range(arr.shape[1]): acc[:,c]=np.bincount(inv,weights=arr[:,c])
        out[name]=(acc/cnt[:,None]).astype(np.float32)
    tri=inv[idx]
    keep=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])
    tri=tri[keep]
    # drop duplicate tris (sorted)
    s=np.sort(tri,axis=1); _,ui=np.unique(s,axis=0,return_index=True); tri=tri[np.sort(ui)]
    return out,tri

# ---------- Kevin + Mars from approved static ----------
D="/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved"
data=open(D+"/skin.bin","rb").read()
NV,NB,nk,nparts,nw,nkidx,nkv=np.frombuffer(data,np.int32,7)
off=28; basis=np.frombuffer(data,np.float32,NV*3,off).reshape(NV,3).astype(np.float64); off+=NV*12
vn=np.frombuffer(data,np.float32,NV*3,off).reshape(NV,3).astype(np.float64); off+=NV*12
woff=np.frombuffer(data,np.int32,NV+1,off); off+=(NV+1)*4
wbone=np.frombuffer(data,np.uint8,nw,off).astype(np.int64); off+=nw+(4-nw%4)%4
wval=np.frombuffer(data,np.float32,nw,off).astype(np.float64); off+=nw*4
parts=[]
for i in range(nparts):
    p=np.frombuffer(data,np.int32,4,off); mw=np.frombuffer(data,np.float32,16,off+16).reshape(4,4).astype(np.float64); off+=80
    parts.append((int(p[0]),int(p[1]),int(p[2]),int(p[3]),mw))
off+=nk*16+nkidx*4+nkidx*12
rest_inv=np.frombuffer(data,np.float32,NB*16,off).reshape(NB,4,4).astype(np.float64)
tri=np.fromfile(D+"/tri.bin",np.int32).reshape(-1,3)
lv=np.fromfile(D+"/lv.bin",np.int32); cols=np.fromfile(D+"/cols.bin",np.float32).reshape(-1,3).astype(np.float64)
vc=np.zeros((NV,3)); vcnt=np.zeros(NV)
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=NV)
vcnt=np.bincount(lv,minlength=NV); vc/=np.maximum(vcnt,1)[:,None]
vc=np.clip(np.sqrt(np.clip(vc,0,4))*1.45,0,1)  # linear-ish cols brightened for display

# FK: bone hierarchy/names from held rig meta; geometry/weights/rest from approved static
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
kev_meta=json.loads(str(np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)["meta"]))
bones=kev_meta["bones"]; parents=kev_meta["bone_parent"]; bidx={b:i for i,b in enumerate(bones)}
rest=np.array([np.linalg.inv(rest_inv[12+i]) for i in range(len(bones))])
rest_local=[]
for i,p in enumerate(parents):
    rest_local.append(rest[i] if p is None else np.linalg.inv(rest[bidx[p]])@rest[i])
poses=json.loads(open("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_poses.json").read()[6:])
pose=dict(poses["down"])  # arms down, approved pose set
# mid-stride legs (sagittal local-Z per rig convention), knees bent, arms swing added
pose.update({"LeftUpLeg":[0,0,0.42],"LeftLeg":[0,0,-0.55],"LeftFoot":[0,0,0.18],
             "RightUpLeg":[0,0,-0.38],"RightLeg":[0,0,-0.18],"RightFoot":[0,0,0.30],
             "Spine":[0,0,0.06],"Head":[0,0,-0.04]})
pm=np.zeros((len(bones),4,4))
for i,b in enumerate(bones):
    e=pose.get(b,(0,0,0)); bas=np.eye(4); bas[:3,:3]=Rz(e[2])@Ry(e[1])@Rx(e[0])
    pm[i]=rest_local[i]@bas if parents[i] is None else pm[bidx[parents[i]]]@rest_local[i]@bas
skin_mats=np.array([pm[i]@rest_inv[12+i] for i in range(len(bones))])

def posed_verts(rig_id):
    sel=[p for p in parts if p[3]==rig_id]
    vs=min(p[0] for p in sel); ve=max(p[1] for p in sel)
    pos=basis[vs:ve].copy(); nor=vn[vs:ve].copy()
    if rig_id==1:
        out=np.zeros_like(pos); nout=np.zeros_like(nor); wsum=np.zeros(len(pos))
        wstart,wstop=woff[vs],woff[ve]
        wv=np.repeat(np.arange(vs,ve),np.diff(woff[vs:ve+1]))-vs
        wb=wbone[wstart:wstop]-12; ww=wval[wstart:wstop]
        for b in range(len(bones)):
            m=wb==b
            if m.any():
                out[wv[m]]+=ww[m,None]*(basis[vs:ve][wv[m]]@skin_mats[b][:3,:3].T+skin_mats[b][:3,3])
                nout[wv[m]]+=ww[m,None]*(vn[vs:ve][wv[m]]@skin_mats[b][:3,:3].T)
                wsum[wv[m]]+=ww[m]
        m=wsum>0.01; pos[m]=out[m]/wsum[m,None]; nor[m]=nout[m]
    # part parent-bone parts (Mars eyes): rest pose, basis already world (mw identity checked)
    nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1e-9)
    # tris whose loops all inside range
    tvert=lv[tri]
    keep=(tvert.min(1)>=vs)&(tvert.max(1)<ve)
    t=tvert[keep]-vs
    return pos,nor,vc[vs:ve],t,vs,ve

for name,rig_id,cell in [("kevin",1,0.011),("mars",0,0.014)]:
    pos,nor,col,t,vs,ve=posed_verts(rig_id)
    print(name,"src verts",len(pos),"tris",len(t),"bounds",pos.min(0),pos.max(0))
    out,dt=cluster(pos,t,cell,{"pos":pos,"nor":nor,"col":col})
    p,n,c=out["pos"],out["nor"],out["col"]
    n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    # Blender -> Godot proper rotation: Xg=-Yb, Yg=Zb, Zg=-Xb ; ground at min Y
    gp=np.stack([-p[:,1],p[:,2],-p[:,0]],1); gn=np.stack([-n[:,1],n[:,2],-n[:,0]],1)
    gp[:,1]-=gp[:,1].min()
    col4=np.concatenate([c,np.ones((len(c),1),np.float32)],1)
    write_glb(os.path.join(PROJ,name+"_dec.glb"),
        [{"pos":gp,"nor":gn,"col":col4,"idx":dt,
          "material":{"name":name+"_vcol","pbrMetallicRoughness":{"metallic":0.0,"roughness":0.85}}}])
    report[name]={"src_verts":int(ve-vs),"src_tris":int(len(t)),"dec_verts":int(len(gp)),
                  "dec_tris":int(len(dt)),"cell_m":cell,"height_m":float(gp[:,1].max())}

# ---------- Poly Haven CC0 tree LODs ----------
tdir=os.path.join(PROJ,"island_tree_02")
g=json.load(open(os.path.join(tdir,"island_tree_02_1k.gltf")))
blob=open(os.path.join(tdir,"island_tree_02.bin"),"rb").read()
def acc_data(ai):
    a=g["accessors"][ai]; v=g["bufferViews"][a["bufferView"]]
    comp={5126:np.float32,5125:np.uint32,5123:np.uint16}[a["componentType"]]
    ncomp={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]
    arr=np.frombuffer(blob,comp,a["count"]*ncomp,v.get("byteOffset",0)+a.get("byteOffset",0))
    return arr.reshape(a["count"],ncomp) if ncomp>1 else arr
texmap=["textures/island_tree_02_diff_1k.jpg","textures/island_tree_02_leaves_diff_1k.jpg","textures/island_tree_02_branches_diff_1k.jpg"]
for lod,cell in [(0,0.085),(1,0.17)]:
    prims=[]; tot=0
    for pi,prim in enumerate(g["meshes"][0]["primitives"]):
        pos=acc_data(prim["attributes"]["POSITION"]).astype(np.float64)
        nor=acc_data(prim["attributes"]["NORMAL"]).astype(np.float64)
        uv=acc_data(prim["attributes"]["TEXCOORD_0"]).astype(np.float64)
        idx=acc_data(prim["indices"]).reshape(-1,3).astype(np.int64)
        out,dt=cluster(pos,idx,cell,{"pos":pos,"nor":nor,"uv":uv})
        n=out["nor"]; n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        mat={"name":g["materials"][prim["material"]]["name"],
             "pbrMetallicRoughness":{"metallic":0.0,"roughness":0.92},
             "doubleSided":True}
        prims.append({"pos":out["pos"],"nor":n,"uv":out["uv"],"idx":dt,"material":mat,
                      "image_uri":texmap[pi]})
        tot+=len(dt); print(f"tree lod{lod} prim{pi} {len(idx)}->{len(dt)} tris")
    write_glb(os.path.join(tdir,f"tree_lod{lod}.glb"),prims)
    report[f"tree_lod{lod}"]={"tris":int(tot),"cell_m":cell}

# ---------- PBR ground packing ----------
for slug in ["grass_ground","rock_face_03"]:
    diff=np.asarray(Image.open(os.path.join(PROJ,f"{slug}_diff_1k.jpg")).convert("RGB"))
    nor=np.asarray(Image.open(os.path.join(PROJ,f"{slug}_nor_gl_1k.jpg")).convert("RGB"))
    rough=np.asarray(Image.open(os.path.join(PROJ,f"{slug}_rough_1k.jpg")).convert("L"))
    alb=np.dstack([diff,255-rough]).astype(np.uint8)       # A = height approx
    nrm=np.dstack([nor,rough]).astype(np.uint8)            # A = roughness (Terrain3D)
    Image.fromarray(alb).save(os.path.join(PROJ,f"{slug}_alb_packed.png"))
    Image.fromarray(nrm).save(os.path.join(PROJ,f"{slug}_nor_packed.png"))
    print(slug,"packed",alb.shape)
json.dump(report,open(os.path.join(ROOT,"build_report.json"),"w"),indent=1)
print(json.dumps(report,indent=1))
