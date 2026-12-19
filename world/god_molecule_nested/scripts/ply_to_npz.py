"""Rebuild god_molecule_world.npz from the landed 3DGS .ply.

The Dec 18 world round landed the .ply + anchors json but not the .npz that
render_world.py needs. This inverts build_world.py's ply encoding exactly:
f_dc = (srgb - 0.5)/SH0, opacity = logit(opa), scale_i = log(scale).
Usage: python3 ply_to_npz.py <world.ply> <world.json> <out.npz>
"""
import json, sys
import numpy as np

ply, js, out = sys.argv[1:4]
with open(ply, 'rb') as f:
    hdr = b''
    while b'end_header\n' not in hdr:
        hdr += f.readline()
    off = f.tell()
names = ["x", "y", "z", "nx", "ny", "nz", "f_dc_0", "f_dc_1", "f_dc_2",
         "opacity", "scale_0", "scale_1", "scale_2",
         "rot_0", "rot_1", "rot_2", "rot_3"]
rec = np.memmap(ply, dtype=[(n, "<f4") for n in names], mode='r', offset=off)
SH0 = 0.28209479177387814
srgb = np.clip(np.stack([rec[f"f_dc_{i}"] for i in range(3)], 1) * SH0 + 0.5, 0, 1)
col = np.where(srgb <= 0.04045, srgb / 12.92,
               ((srgb + 0.055) / 1.055) ** 2.4).astype(np.float32)
pos = np.stack([rec[n] for n in "xyz"], 1).astype(np.float32)
scale = np.exp(np.stack([rec[f"scale_{i}"] for i in range(3)], 1)).astype(np.float32)
opa = (1 / (1 + np.exp(-rec["opacity"]))).astype(np.float32)
quat = np.stack([rec[f"rot_{i}"] for i in range(4)], 1).astype(np.float32)
counts = list(json.load(open(js))["counts"].values())
lvl = np.concatenate([np.full(c, i, np.int8) for i, c in enumerate(counts)])
assert len(lvl) == len(pos), (len(lvl), len(pos))
np.savez_compressed(out, pos=pos, col=col, scale=scale, quat=quat, opa=opa, level=lvl)
print("NPZ", out, len(pos), "splats, levels", counts)
