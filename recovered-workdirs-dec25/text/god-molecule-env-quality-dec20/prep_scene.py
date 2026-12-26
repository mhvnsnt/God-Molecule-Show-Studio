import numpy as np, os, json, struct
from PIL import Image
D = os.path.expanduser("~/workspace/god-molecule-mountain-depth-dec20")
E = os.path.expanduser("~/workspace/god-molecule-env-quality-dec20")
HELD = os.path.expanduser("~/workspace/god-molecule-pulls/textures")
H = np.load(os.path.join(D, "heightfield.npy")); N = H.shape[0]
xs = np.linspace(-340, 340, N); ys = np.linspace(-50, 480, N)
X, Y = np.meshgrid(xs, ys)
verts = np.stack([X.ravel(), H.ravel(), Y.ravel()], 1).astype(np.float32)  # x, up, depth
dz, dx = np.gradient(H, ys, xs)
norm = np.stack([-dx.ravel(), np.ones(N * N), -dz.ravel()], 1)
norm = (norm / np.linalg.norm(norm, axis=1, keepdims=True)).astype(np.float32)
idx = np.arange(N * N).reshape(N, N)
a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
tris = np.stack([a, b, c, a, c, d], 1).reshape(-1, 3).astype(np.int32)

def tex_raw(path, size=1024):
    im = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
    return np.asarray(im, dtype=np.uint8)

textures = [
    tex_raw(f"{D}/assets/grass_path_3_diff_4k.jpg"),
    tex_raw(f"{D}/assets/forrest_ground_01_diff_4k.jpg"),
    tex_raw(f"{HELD}/rocky_terrain_03/rocky_terrain_03_diff_2k.jpg"),
    tex_raw(f"{D}/assets/models/fern_02/textures/fern_02_diff_2k.jpg"),
    tex_raw(f"{D}/assets/models/grass_medium_01/textures/grass_medium_01_diff_2k.jpg"),
    tex_raw(f"{E}/assets/fir_sapling/textures/fir_sapling_branches_diff_1k.jpg"),
    tex_raw(f"{E}/assets/fir_sapling/textures/fir_sapling_twigs_diff_1k.jpg"),
]

def gltf_meshes(slug, max_tris=2600):
    base = f"{D}/assets/models/{slug}"
    g = json.load(open(f"{base}/{slug}_2k.gltf"))
    buf = open(f"{base}/{slug}.bin", "rb").read()
    def acc(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        arr = np.frombuffer(buf, dtype=dt, count=a["count"] * ncomp, offset=off)
        return arr.reshape(a["count"], ncomp)
    # node world transforms (translation/rotation/scale or matrix)
    def node_mat(n):
        if "matrix" in n:
            return np.array(n["matrix"], float).reshape(4, 4).T
        T = np.eye(4); T[:3, 3] = n.get("translation", [0, 0, 0])
        q = n.get("rotation", [0, 0, 0, 1]); x, y, z, w = q
        R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                      [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                      [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
        S = np.diag([*n.get("scale", [1, 1, 1]), 1.0])
        M = T.copy(); M[:3, :3] = R @ S[:3, :3]
        return M
    parents = {}
    for i, n in enumerate(g["nodes"]):
        for ch in n.get("children", []):
            parents[ch] = i
    def world(i):
        M = node_mat(g["nodes"][i])
        while i in parents:
            i = parents[i]; M = node_mat(g["nodes"][i]) @ M
        return M
    out = []
    for ni, n in enumerate(g["nodes"]):
        if "mesh" not in n:
            continue
        M = world(ni)
        for p in g["meshes"][n["mesh"]]["primitives"]:
            pos = acc(p["attributes"]["POSITION"]).astype(np.float64)
            uv = acc(p["attributes"]["TEXCOORD_0"]).astype(np.float32)
            ind = acc(p["indices"]).ravel().astype(np.int32)
            if len(ind) // 3 > max_tris:
                continue
            pos = (M[:3, :3] @ pos.T).T + M[:3, 3]
            # gltf y-up, -z forward -> our x, up, depth(+z away): depth=-z
            pos[:, 2] *= -1
            pos[:, 0] -= (pos[:, 0].min() + pos[:, 0].max()) / 2
            pos[:, 2] -= (pos[:, 2].min() + pos[:, 2].max()) / 2
            pos[:, 1] -= pos[:, 1].min()
            out.append((pos.astype(np.float32), uv, ind))
    return out

def fir_meshes():
    base=f"{E}/assets/fir_sapling"; g=json.load(open(f"{base}/fir_sapling_1k.gltf"))
    buf=open(f"{base}/fir_sapling.bin","rb").read()
    def acc(i):
        a=g["accessors"][i]; bv=g["bufferViews"][a["bufferView"]]
        off=bv.get("byteOffset",0)+a.get("byteOffset",0)
        ncomp={"SCALAR":1,"VEC2":2,"VEC3":3}[a["type"]]
        dt={5126:np.float32,5123:np.uint16,5125:np.uint32}[a["componentType"]]
        return np.frombuffer(buf,dtype=dt,count=a["count"]*ncomp,offset=off).reshape(a["count"],ncomp)
    out=[]
    node=g["nodes"][0]  # fir_sapling_a
    for p in g["meshes"][node["mesh"]]["primitives"]:
        pos=acc(p["attributes"]["POSITION"]).astype(np.float64)
        uv=acc(p["attributes"]["TEXCOORD_0"]).astype(np.float32)
        ind=acc(p["indices"]).ravel().astype(np.int64)
        print("fir prim mat",p["material"],"verts",len(pos),"tris",len(ind)//3,"bbox",pos.min(0).round(2),pos.max(0).round(2))
        # vertex-cluster simplify
        cell=0.055 if p["material"]==1 else 0.03
        key=np.floor(pos/cell).astype(np.int64)
        uk,inv=np.unique(key,axis=0,return_inverse=True)
        nv=len(uk); npos=np.zeros((nv,3)); nuv=np.zeros((nv,2)); cnt=np.zeros(nv)
        np.add.at(npos,inv,pos); np.add.at(nuv,inv,uv); np.add.at(cnt,inv,1)
        npos/=cnt[:,None]; nuv/=cnt[:,None]
        ni=inv[ind].reshape(-1,3)
        ok=(ni[:,0]!=ni[:,1])&(ni[:,1]!=ni[:,2])&(ni[:,0]!=ni[:,2])
        ni=ni[ok]
        print("  simplified verts",nv,"tris",len(ni))
        out.append((npos, nuv.astype(np.float32), ni.ravel().astype(np.int32), 5+p["material"]))
    # normalize: center x/z, base y=0, height -> 1 (scaled at instance)
    allp=np.vstack([o[0] for o in out]); mn,mx=allp.min(0),allp.max(0)
    print("fir total bbox",mn.round(2),mx.round(2))
    res=[]
    for pos,uv,ind,tex in out:
        pos=pos.copy(); pos[:,0]-=(mn[0]+mx[0])/2; pos[:,2]=-(pos[:,2]-(mn[2]+mx[2])/2); pos[:,1]-=mn[1]
        pos/= (mx[1]-mn[1])
        res.append((pos.astype(np.float32),uv,ind,tex))
    return res
tree=fir_meshes()
fern = gltf_meshes("fern_02", 2600)
grass = gltf_meshes("grass_medium_01", 2600)
print("fern meshes", [(len(p), len(i)//3) for p, u, i in fern])
print("grass meshes", [(len(p), len(i)//3) for p, u, i in grass])
for name, ms in [("fern", fern), ("grass", grass)]:
    for p, u, i in ms:
        print(name, "bbox", p.min(0).round(2), p.max(0).round(2))

with open(os.path.join(E, "scene2.bin"), "wb") as f:
    f.write(struct.pack("<7i", N, len(verts), len(tris), len(textures), len(fern), len(grass), len(tree)))
    verts.tofile(f); norm.tofile(f); tris.tofile(f); H.astype(np.float32).tofile(f)
    for t in textures:
        t.tofile(f)
    for ms in (fern, grass):
        for p, u, i in ms:
            f.write(struct.pack("<2i", len(p), len(i)))
            p.tofile(f); u.tofile(f); i.tofile(f)
    for p, u, i, tex in tree:
        f.write(struct.pack("<3i", len(p), len(i), tex))
        p.tofile(f); u.tofile(f); i.tofile(f)
print("scene2.bin", os.path.getsize(os.path.join(E, "scene2.bin")))
