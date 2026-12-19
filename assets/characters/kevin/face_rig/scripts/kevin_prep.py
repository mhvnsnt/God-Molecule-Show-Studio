import numpy as np, sys
from PIL import Image
d = sys.argv[1]
m = np.load(d + "/kevin_mesh.npz"); f = np.load(d + "/kevin_frames.npz")
rest_inv = np.linalg.inv(m["rest"].astype(np.float64))
bone = f["bone"].astype(np.float64) @ rest_inv[None]  # pose * inv(rest)
tex = Image.open(d + "/kevin_color.png").convert("RGB")
tex.save(d + "/kevin_color_small.png")
arr = np.asarray(tex, np.uint8)
def w(name, a): a.tofile(d + "/" + name)
w("k_pos.bin", m["pos"].astype(np.float32)); w("k_uv.bin", m["uv"].astype(np.float32))
w("k_tri.bin", m["tri"].astype(np.int32)); w("k_w.bin", m["w"].astype(np.float32))
w("k_bi.bin", m["bi"].astype(np.int32)); w("k_sk.bin", m["sk"].astype(np.float32))
w("k_bone.bin", bone.astype(np.float32)); w("k_skv.bin", f["sk"].astype(np.float32))
w("k_tex.bin", arr)
meta = [len(m["pos"]), len(m["tri"]), len(m["bones"]), len(m["sknames"]),
        len(f["bone"]), arr.shape[1], arr.shape[0]]
open(d + "/kevin_bin_meta.txt", "w").write(" ".join(map(str, meta)))
print("META", meta, "sk", list(m["sknames"]))
