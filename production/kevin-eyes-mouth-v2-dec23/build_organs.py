"""Real anatomical organs for Kevin v2: BodyParts3D 4.0 (CC BY-SA 2.1 Japan /
CC BY per LSDB archive) skull bones + soft-palate/pharynx muscles + uvular
muscle from official isa zip; pink brain from held BP3D interior obj.
Measured bbox fits to Kevin landmarks. No scratch ellipsoids."""
import numpy as np, json, zipfile, io, hashlib, os
W="/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
z=zipfile.ZipFile(f"{W}/bp3d_isa.zip")
def load_obj_text(text):
    verts=[]; faces=[]
    for line in text.splitlines():
        if line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            idx=[int(t.split("/")[0])-1 for t in line.split()[1:]]
            for i in range(1,len(idx)-1): faces.append([idx[0],idx[i],idx[i+1]])
    return np.array(verts),np.array(faces)
def bp3d(fid):
    name=f"isa_BP3D_4.0_obj_99/{fid}.obj"
    data=z.read(name)
    v,f=load_obj_text(data.decode(errors="ignore"))
    return v,f,hashlib.sha256(data).hexdigest()
def to_kevin(v):
    # BP3D mm: x lat(left+), y depth(front-), z up -> Kevin m: x fwd, y lat, z up
    return np.stack([-v[:,1],v[:,0],v[:,2]],1)/1000.0
def merge(items):
    vs=[];fs=[];off=0
    for v,f in items:
        vs.append(v); fs.append(f+off); off+=len(v)
    return np.vstack(vs),np.vstack(fs)
def bbox_fit(v,lo,hi):
    lo=np.array(lo,float);hi=np.array(hi,float)
    return lo+(v-v.min(0))*(hi-lo)/(v.max(0)-v.min(0))
registry=[]
SKULL={"FJ3200":"Frontal bone","FJ3274":"Left parietal bone","FJ3380":"Right parietal bone",
"FJ3281":"Left temporal bone","FJ3386":"Right temporal bone","FJ3309":"Occipital bone",
"FJ3394":"Sphenoid bone","FJ3199":"Ethmoid","FJ3287":"Left zygomatic bone","FJ3392":"Right zygomatic bone",
"FJ3272":"Left nasal bone","FJ3378":"Right nasal bone","FJ3273":"Left palatine bone","FJ3379":"Right palatine bone",
"FJ3395":"Vomer","FJ3269":"Left maxilla","FJ3375":"Right maxilla","FJ3289":"Mandible",
"FJ3263":"Left inferior nasal concha","FJ3369":"Right inferior nasal concha"}
items=[]
for fid,name in SKULL.items():
    v,f,h=bp3d(fid); items.append((to_kevin(v),f)); registry.append({"part":name,"file":fid+".obj","sha256":h,"verts":int(len(v)),"faces":int(len(f))})
skull_v,skull_f=merge(items)
# measured fit: cranial vault inside Kevin head skin (head z .72-.906, y +-0.11, x back -.155)
# target skull bbox: x -0.105..0.125 (face bones behind nose/lips), y +-0.082, z 0.655..0.885
skull_v=bbox_fit(skull_v,[-0.105,-0.082,0.655],[0.125,0.082,0.885])
# brain from held BP3D obj (GNM frame x lat,y up,z fwd, metres)
text=open("/home/hatch/workspace/god-molecule-wave5-gnm/data/interior_skull_brain.obj").read()
verts=[];faces=[];cur=None;voff=0
# parse with group tracking: faces reference global verts
allv=[]; brain_f=[]
for line in text.splitlines():
    if line.startswith("o "): cur=line[2:].strip()
    elif line.startswith("v "): allv.append([float(x) for x in line.split()[1:4]])
    elif line.startswith("f ") and cur and cur.startswith("brain_"):
        idx=[int(t.split("/")[0])-1 for t in line.split()[1:]]
        for i in range(1,len(idx)-1): brain_f.append([idx[0],idx[i],idx[i+1]])
allv=np.array(allv); brain_f=np.array(brain_f)
used=np.unique(brain_f); pos={int(u):i for i,u in enumerate(used)}
brain_v=allv[used]; brain_f=np.vectorize(pos.get)(brain_f)
brain_v=np.stack([brain_v[:,2],brain_v[:,0],brain_v[:,1]],1)  # to Kevin frame
brain_v=bbox_fit(brain_v,[-0.088,-0.066,0.735],[0.082,0.066,0.868])
registry.append({"part":"Brain (114 BP3D gyri/structures, held interior_skull_brain.obj)","verts":int(len(brain_v)),"faces":int(len(brain_f))})
# soft palate / uvula / pharynx muscle assembly (real BP3D muscles; mucosa surface = GNM sock)
SOFT={"FJ2762":"Uvular muscle","FJ2743":"Left palatopharyngeus","FJ2755":"Right palatopharyngeus",
"FJ2741":"Left levator veli palatini","FJ2753":"Right levator veli palatini",
"FJ2748":"Left tensor veli palatini","FJ2760":"Right tensor veli palatini"}
items=[]
for fid,name in SOFT.items():
    v,f,h=bp3d(fid); items.append((to_kevin(v),f)); registry.append({"part":name,"file":fid+".obj","sha256":h,"verts":int(len(v)),"faces":int(len(f))})
soft_v,soft_f=merge(items)
soft_v=bbox_fit(soft_v,[0.030,-0.030,0.688],[0.082,0.030,0.718])  # palate back of mouth, above tongue root
PHAR={"FJ2747":"Left superior pharyngeal constrictor","FJ2759":"Right superior pharyngeal constrictor",
"FJ2754":"Left middle pharyngeal constrictor","FJ2742":"Right middle pharyngeal constrictor",
"FJ2740":"Left inferior pharyngeal constrictor","FJ2752":"Right inferior pharyngeal constrictor"}
items=[]
for fid,name in PHAR.items():
    v,f,h=bp3d(fid); items.append((to_kevin(v),f)); registry.append({"part":name,"file":fid+".obj","sha256":h,"verts":int(len(v)),"faces":int(len(f))})
phar_v,phar_f=merge(items)
phar_v=bbox_fit(phar_v,[-0.005,-0.034,0.615],[0.055,0.034,0.715])  # throat behind sock, below palate
# uvula alone for sway proof: uvular muscle fitted hanging from soft palate back edge
uv_v,uv_f,h=bp3d("FJ2762"); uv_v=bbox_fit(to_kevin(uv_v),[0.044,-0.005,0.684],[0.056,0.005,0.708])
def cluster_decimate(v,f,cell=0.0016):
    key=np.floor(v/cell).astype(np.int64)
    _,inv=np.unique(key,axis=0,return_inverse=True)
    nv=np.zeros((inv.max()+1,3)); cnt=np.zeros(inv.max()+1)
    np.add.at(nv,inv,v); np.add.at(cnt,inv,1); nv/=cnt[:,None]
    nf=inv[f]; keep=(nf[:,0]!=nf[:,1])&(nf[:,1]!=nf[:,2])&(nf[:,0]!=nf[:,2])
    return nv,nf[keep]
skull_v,skull_f=cluster_decimate(skull_v,skull_f,0.0018)
brain_v,brain_f=cluster_decimate(brain_v,brain_f,0.0020)
soft_v,soft_f=cluster_decimate(soft_v,soft_f,0.0012)
phar_v,phar_f=cluster_decimate(phar_v,phar_f,0.0016)
out={
 "skull_verts":skull_v.astype(np.float32),"skull_faces":skull_f.astype(np.int32),
 "skull_cols":np.tile(np.array([0.62,0.55,0.42],np.float32),(len(skull_v),1)),
 "brain_verts":brain_v.astype(np.float32),"brain_faces":brain_f.astype(np.int32),
 "brain_cols":np.tile(np.array([0.80,0.38,0.44],np.float32),(len(brain_v),1)),
 "soft_palate_verts":soft_v.astype(np.float32),"soft_palate_faces":soft_f.astype(np.int32),
 "soft_palate_cols":np.tile(np.array([0.45,0.13,0.12],np.float32),(len(soft_v),1)),
 "pharynx_verts":phar_v.astype(np.float32),"pharynx_faces":phar_f.astype(np.int32),
 "pharynx_cols":np.tile(np.array([0.36,0.09,0.09],np.float32),(len(phar_v),1)),
 "uvula_verts":uv_v.astype(np.float32),"uvula_faces":uv_f.astype(np.int32),
 "uvula_cols":np.tile(np.array([0.52,0.16,0.15],np.float32),(len(uv_v),1)),
}
np.savez_compressed(f"{W}/kevin_v2_organs.npz",**out)
json.dump({"source":"BodyParts3D 4.0, (c) The Database Center for Life Science, CC BY-SA 2.1 Japan (LSDB archive lists CC BY); official isa_BP3D_4.0_obj_99.zip sha256 ac7d9ab0b3d75b4c75445f0f39e3782f309bbb321d2191f449773107ae504793; brain via held interior_skull_brain.obj (same BP3D source)",
 "gnm":"Google GNM donor (Apache-2.0) eyeballs + mouth sock; Kevin teeth/gums/tongue already GNM donor split",
 "parts":registry,
 "counts":{k:int(len(v)) for k,v in out.items() if k.endswith("_verts")}},
 open(f"{W}/organ_registry.json","w"),indent=1)
print({k:len(v) for k,v in out.items() if k.endswith("_verts")})
print("skull bbox",skull_v.min(0),skull_v.max(0))
print("brain bbox",brain_v.min(0),brain_v.max(0))
