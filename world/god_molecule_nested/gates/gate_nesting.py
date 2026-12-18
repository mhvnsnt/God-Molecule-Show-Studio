"""GATE W1 - nesting. Every level must sit inside the level that holds it, so a
camera that dives in never meets a splat from the wrong world.
  L1 (inside Mars)        within R1 of HEAD_C, and no L0 splat within 0.98*R1 of HEAD_C
  L2 (inside Kevin's head) within 1.8*R2 of C2 (skull sky shell is 1.75*R2)
  L3 (a concept)          within 1.05*R3 of C3
  L4 (the molecule)       within R3 of C4
  every level's splats are smaller than 1/20 of their container
Usage: python gate_nesting.py world.npz world.json  -> prints JSON, exit 1 on FAIL."""
import json, sys
import numpy as np
d = np.load(sys.argv[1]); A = json.load(open(sys.argv[2]))["anchors"]
P, L, S = d["pos"].astype(np.float64), d["level"], d["scale"].astype(np.float64)
def dist(c, m): return np.linalg.norm(P[m] - np.asarray(c), axis=1)
R1, R2, R3 = A["R1"], A["R2"], A["R3"]
checks = {}
def chk(name, ok, **kv): checks[name] = dict(ok=bool(ok), **{k: float(v) for k, v in kv.items()})
d1 = dist(A["HEAD_C"], L == 1); chk("L1_inside_mars", d1.max() <= R1 * 1.001, max=d1.max(), limit=R1)
d0 = dist(A["HEAD_C"], L == 0); chk("L0_clear_of_interior", d0.min() >= 0.98 * R1, min=d0.min(), limit=0.98 * R1)
d2 = dist(A["C2"], L == 2); chk("L2_inside_kevin_head", d2.max() <= 1.8 * R2, max=d2.max(), limit=1.8 * R2)
d3 = dist(A["C3"], L == 3); chk("L3_inside_bubble", d3.max() <= 1.05 * R3, max=d3.max(), limit=1.05 * R3)
d4 = dist(A["C4"], L == 4); chk("L4_inside_concept", d4.max() <= R3, max=d4.max(), limit=R3)
cont = {1: R1, 2: R2, 3: R3, 4: R3}
for k, r in cont.items():
    s = np.exp(S[L == k]).max() if S.max() < 0 else S[L == k].max()
    chk(f"L{k}_splat_size", s <= r / 20, max=s, limit=r / 20)
out = dict(gate="W1_nesting", pass_=all(c["ok"] for c in checks.values()), checks=checks)
print(json.dumps(out, indent=1))
sys.exit(0 if out["pass_"] else 1)
