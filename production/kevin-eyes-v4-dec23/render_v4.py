"""Kevin eyes v4 renderer: v3 pose/object builders, v4 additions, color
override (inpainted painted eye), z-buffer proof render."""
import sys, numpy as np, json, math
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23")
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-skinfix-dec23")
import render_v3 as R3
# swap additions to v4
add=np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/kevin_v4_additions.npz")
R3.add=add
cut=set(add["head_aperture_cut_tris"].tolist())
R3.head_faces=np.array([R3.V[i] for i in range(len(R3.tri)) if i not in cut])
vc=R3.vc.copy()
vc[add["head_col_override_idx"]]=add["head_col_override_cols"].astype(float)
R3.vc=vc
head_pose=R3.head_pose; face_objects=R3.face_objects; head=R3.head; V=R3.V
from render_zbuffer import render_z
