import numpy as np, os, json, struct
from PIL import Image
D = os.path.expanduser("~/workspace/god-molecule-mountain-depth-dec20")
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

fern = gltf_meshes("fern_02", 2600)
grass = gltf_meshes("grass_medium_01", 2600)
print("fern meshes", [(len(p), len(i)//3) for p, u, i in fern])
print("grass meshes", [(len(p), len(i)//3) for p, u, i in grass])
for name, ms in [("fern", fern), ("grass", grass)]:
    for p, u, i in ms:
        print(name, "bbox", p.min(0).round(2), p.max(0).round(2))

with open(os.path.join(D, "scene.bin"), "wb") as f:
    f.write(struct.pack("<6i", N, len(verts), len(tris), len(textures), len(fern), len(grass)))
    verts.tofile(f); norm.tofile(f); tris.tofile(f); H.astype(np.float32).tofile(f)
    for t in textures:
        t.tofile(f)
    for ms in (fern, grass):
        for p, u, i in ms:
            f.write(struct.pack("<2i", len(p), len(i)))
            p.tofile(f); u.tofile(f); i.tofile(f)
print("scene.bin", os.path.getsize(os.path.join(D, "scene.bin")))
