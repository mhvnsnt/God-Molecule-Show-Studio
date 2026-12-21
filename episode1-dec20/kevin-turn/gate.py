"""Turn-chain gate: shoulder-line + hip yaw must track head yaw."""
import sys, json, math
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-turn-dec20")
from rig import Rig
from turn_chain import apply_turn, apply_turn_before

k = Rig("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz")
poses = json.loads(open("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_poses.json").read()[6:])
down = {kk: tuple(v) for kk, v in poses["down"].items()}

def line_yaw(p, a, b):
    va = p[k.bidx[a]][:3, 3]; vb = p[k.bidx[b]][:3, 3]
    d = vb - va
    return math.degrees(math.atan2(d[0], d[1]))  # 0 = facing camera axis

def head_yaw(p):
    # head local +x (face forward) in world xy
    f = p[k.bidx["Head"]][:3, :3] @ np.array([1.0, 0, 0])
    return math.degrees(math.atan2(f[1], f[0]))

for label, fn in (("BEFORE head-only", apply_turn_before), ("AFTER whole-body", apply_turn)):
    for T in (0.5, 0.9, -0.9):
        p = k.pose_matrices(fn(down, T))
        sh = line_yaw(p, "LeftArm", "RightArm")
        hip = line_yaw(p, "LeftUpLeg", "RightUpLeg")
        print(f"{label} T={T:+.2f}rad head_yaw={head_yaw(p):7.1f}deg "
              f"shoulder_line={sh:7.1f}deg hip_line={hip:7.1f}deg")
print("GATE: AFTER shoulder_line must be >=50% of total turn and hip_line >10deg at T=0.9; BEFORE fails both.")
