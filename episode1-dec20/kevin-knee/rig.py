"""Minimal FK rig reconstructed from kevin_rig.npz / mars_rig.npz meta.
Blender pose convention: bone.matrix = parent.matrix @ rest_local @ basis,
basis = Euler XYZ (R = Rz @ Ry @ Rx) with optional translation.
Rest pose reproduces bone_rest exactly; leg sagittal rotations are pure
local-Z, so sign derivation is independent of Euler order."""
import json, math
import numpy as np

def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]], float)
def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]], float)
def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]], float)

class Rig:
    def __init__(self, path):
        d = np.load(path, allow_pickle=True)
        self.meta = json.loads(str(d["meta"]))
        self.bones = self.meta["bones"]
        self.bidx = {b: i for i, b in enumerate(self.bones)}
        self.parents = self.meta["bone_parent"]
        self.rest = d["bone_rest"].astype(np.float64)
        self.rest_inv = np.array([np.linalg.inv(m) for m in self.rest])
        self.rest_local = []
        for i, p in enumerate(self.parents):
            if p is None:
                self.rest_local.append(self.rest[i])
            else:
                self.rest_local.append(self.rest_inv[self.bidx[p]] @ self.rest[i])
        self.rest_local = np.array(self.rest_local)
        self.parts = []
        for pi, pm in enumerate(self.meta["parts"]):
            part = {"basis": d[f"p{pi}_basis"], "tri": d[f"p{pi}_tri"],
                    "lv": d[f"p{pi}_lv"], "cols": d[f"p{pi}_cols"],
                    "vn": d[f"p{pi}_vn"], "mw": d[f"p{pi}_mw"],
                    "W": d[f"p{pi}_weights"].astype(np.float32), "meta": pm,
                    "keys": {}}
            for ki, kname in enumerate(pm.get("keys", [])):
                part["keys"][kname] = (d[f"p{pi}_key{ki}_idx"], d[f"p{pi}_key{ki}_delta"])
            self.parts.append(part)

    def pose_matrices(self, pose, locs=None):
        out = np.zeros((len(self.bones), 4, 4))
        for i, b in enumerate(self.bones):
            e = pose.get(b, (0, 0, 0))
            basis = np.eye(4)
            basis[:3, :3] = Rz(e[2]) @ Ry(e[1]) @ Rx(e[0])
            if locs and b in locs:
                basis[:3, 3] = locs[b]
            p = self.parents[i]
            if p is None:
                out[i] = self.rest_local[i] @ basis
            else:
                out[i] = out[self.bidx[p]] @ self.rest_local[i] @ basis
        return out

    def joint(self, pose, bone):
        return self.pose_matrices(pose)[self.bidx[bone]][:3, 3]
