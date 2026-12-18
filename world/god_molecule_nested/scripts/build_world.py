"""God Molecule nested world as one Gaussian-splat scene (Dec 18 round 3, v1).

Levels, each living inside the one before (Mars-world units, metres-ish):
  L0  Mars's head statue (surface splats sampled from MARS_proper_v2.glb) in the canon starfield
  L1  inside Mars's head: "Kevin's district" - dome sky, floating islands, thought towers,
      neuron filaments, Kevin's little house, and Kevin himself (splats sampled from his statue)
  L2  inside Kevin's head: a thought-world (tiny planet with orbiting thought bubbles)
  L3  inside one bubble: a concept lattice (icosahedra edges, light ribbons)
  L4  inside the concept: the God Molecule, N,N-dimethyltryptamine, as atom splats + bond splats
Writes world/data/god_molecule_world.npz (+ per-level counts) and a standard 3DGS .ply
(x y z nx ny nz f_dc_0..2 opacity scale_0..2 rot_0..3; degree-0 colour), so any
Gaussian-splat viewer can open it.
Everything is generated from seeds and measured anchors; nothing placed by hand
except the level layout constants below (the design).
"""
import numpy as np, json, sys, os
D = "/home/user/work/world/data/"; rng = np.random.default_rng(1919)
SH0 = 0.28209479177387814
def hexrgb(h): h = h.lstrip("#"); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
STAR = [hexrgb(h) for h in ("#5BBCF9", "#F7A5F8", "#B9FAFC", "#6173F4")]
LV = {}
def add(level, P, C, r, opa=0.9, flat=None):
    P = np.atleast_2d(P).astype(np.float64); n = len(P)
    C = np.broadcast_to(np.asarray(C, float), (n, 3)).copy()
    r = np.broadcast_to(np.asarray(r, float), (n,)).copy()
    sc = np.c_[r, r, r]; q = np.tile([1.0, 0, 0, 0], (n, 1))
    LV.setdefault(level, []).append(dict(pos=P, col=C, scale=sc, quat=q, opa=np.broadcast_to(np.asarray(opa, float), (n,)).copy()))
def sphere_pts(n):
    v = rng.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1)[:, None]
# ---------- L0: Mars head + starfield ----------
m = np.load(D + "mars_head.npz"); LV["L0"] = [dict(pos=m["pos"].astype(float), col=m["col"].astype(float), scale=m["scale"].astype(float) * 1.7, quat=m["quat"].astype(float), opa=np.ones(len(m["pos"])))]
# HEAD_C/R1 come from the largest sphere that fits inside Mars's skin (measured: centre (0, .15, .425), r .294)
m_sel = (m["col"].max(1) > 0.03) & (m["col"].min(1) < 0.6); Q = m["pos"][m_sel][::10].astype(float); best = (0, None)
for yy in np.linspace(-0.15, 0.2, 15):
    for zz in np.linspace(0.3, 0.65, 15):
        c_ = np.array([0.0, yy, zz]); r_ = np.linalg.norm(Q - c_, axis=1).min()
        if r_ > best[0]: best = (r_, c_)
HEAD_C = best[1]; R_IN = best[0]
keep = np.linalg.norm(LV["L0"][0]["pos"] - HEAD_C, axis=1) > R_IN  # inner statue parts (mouth lining, eye backs) would show inside the district
LV["L0"][0] = {k_: v_[keep] for k_, v_ in LV["L0"][0].items()}
d = sphere_pts(40000) * rng.uniform(6, 22, 40000)[:, None]
add("L0", d, np.array([STAR[i] for i in rng.integers(0, 4, 40000)]) * rng.uniform(1.5, 6, 40000)[:, None], rng.uniform(0.006, 0.03, 40000) * np.linalg.norm(d, axis=1) / 10, 1.0)
for k in range(5):  # faint nebula clouds
    c0 = sphere_pts(1)[0] * rng.uniform(9, 16); n = 6000
    add("L0", c0 + rng.normal(size=(n, 3)) * rng.uniform(1, 2.5), STAR[k % 4] * 0.25, rng.uniform(0.08, 0.25, n), 0.08)
# ---------- L1: inside Mars's head ----------
R1 = R_IN * 0.92
dome = sphere_pts(60000) * (R1 * rng.uniform(0.97, 1.0, 60000))[:, None]
glow = 0.02 + 0.06 * (dome[:, 2] / R1 + 1) / 2
add("L1", HEAD_C + dome, np.outer(glow, [0.35, 0.45, 1.0]) + np.array([STAR[i] for i in rng.integers(0, 4, 60000)]) * (rng.random(60000) < 0.015)[:, None] * 3, 0.0035, 0.6)
ISL = [(np.array([0, 0, -0.10]), 0.075)] + [(np.array([np.cos(a) * 0.2, np.sin(a) * 0.2, rng.uniform(-0.12, 0.10)]), rng.uniform(0.02, 0.045)) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False) + 0.3]
for c, rad in ISL:
    n = int(40000 * rad / 0.075)
    u = rng.random(n); ang = rng.random(n) * 2 * np.pi; rr = rad * np.sqrt(u)
    depth = (1 - (rr / rad) ** 2) * rad * 0.6 * rng.random(n)  # rock underside
    P = np.c_[rr * np.cos(ang), rr * np.sin(ang), -depth]
    col = np.where((depth < rad * 0.02)[:, None], [0.05, 0.09, 0.06], [0.06, 0.04, 0.05]) * rng.uniform(0.7, 1.3, n)[:, None]
    add("L1", HEAD_C + c + P, col, rad * 0.03, 0.95)
    for t in range(int(rad / 0.006)):  # thought towers: stacked glowing rings
        a2 = rng.random() * 2 * np.pi; r2 = rad * 0.85 * np.sqrt(rng.random())
        if c[2] == -0.10 and r2 < 0.03: continue
        base = HEAD_C + c + [r2 * np.cos(a2), r2 * np.sin(a2), 0]; h = rng.uniform(0.01, 0.05) * (rad / 0.05)
        z = rng.random(1500) * h; th = rng.random(1500) * 2 * np.pi; w = 0.002 + 0.002 * rng.random()
        add("L1", base + np.c_[w * np.cos(th), w * np.sin(th), z], STAR[rng.integers(0, 4)] * (1.5 + 2 * (np.sin(z / h * 12) > 0.6))[:, None] * 0.6, 0.0005, 0.95)
for k in range(60):  # neuron filaments between islands
    a_, b_ = rng.choice(len(ISL), 2, replace=False); p0 = HEAD_C + ISL[a_][0]; p1 = HEAD_C + ISL[b_][0]
    mid = (p0 + p1) / 2 + rng.normal(size=3) * 0.05; t = np.linspace(0, 1, 400)[:, None]
    P = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * mid + t ** 2 * p1 + rng.normal(size=(400, 3)) * 0.0008
    add("L1", P, STAR[k % 4] * rng.uniform(1, 4, 400)[:, None] * (rng.random(400) < 0.4)[:, None] + 0.02, 0.0008, 0.8)
# Kevin + his house on the main island
KEV_H = 0.04; ks = KEV_H / 1.80; FEET = HEAD_C + np.array([0.01, -0.012, -0.10])
k = np.load(D + "kevin.npz"); kp = k["pos"].astype(float)
yaw = np.deg2rad(-75); Rz = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])  # Kevin faces +X -> turn toward the camera path (-Y)
KP = (kp - [0, 0, kp[:, 2].min()]) @ Rz.T * ks + FEET
add("L1", KP, k["col"].astype(float), k["scale"][:, 0].astype(float) * ks * 1.8, 1.0)
KEV_HEAD = FEET + (np.array([0.03, 0, 1.62]) @ Rz.T) * ks
house = FEET + np.array([0.035, 0.03, 0])
n = 25000; f = rng.integers(0, 5, n); u, v = rng.random(n), rng.random(n); W, Hh = 0.03, 0.022
P = np.select([f[:, None] == 0, f[:, None] == 1, f[:, None] == 2, f[:, None] == 3],
              [np.c_[u * W, 0 * u, v * Hh], np.c_[u * W, 0 * u + W, v * Hh], np.c_[0 * u, u * W, v * Hh], np.c_[0 * u + W, u * W, v * Hh]],
              np.c_[u * W, v * W, Hh + (0.5 - np.abs(u - 0.5)) * 0.015])
col = np.where((f == 4)[:, None], [0.25, 0.05, 0.05], [0.55, 0.5, 0.42])
win = (f == 0) & (np.abs(u - 0.7) < 0.12) & (np.abs(v - 0.55) < 0.18)
door = (f == 0) & (np.abs(u - 0.3) < 0.09) & (v < 0.5)
col[win] = [3.0, 2.0, 0.8]; col[door] = [0.12, 0.07, 0.04]
add("L1", house + P - [0.0, 0.0, 0], col, 0.0006, 0.98)
add("L1", house + [0.0, -0.004, 0.026], [6, 4, 1.5], 0.0015, 1.0)  # porch light
# ---------- L2: inside Kevin's head - a thought world ----------
R2 = 0.0009; C2 = KEV_HEAD + np.array([0, 0.0004, 0.0002])
s_ = sphere_pts(30000)  # Kevin's skull sky: the inside of his head is a night sky, not flesh
add("L2", C2 + s_ * R2 * 1.75, np.outer(0.02 + 0.05 * (s_[:, 2] + 1) / 2, [0.6, 0.35, 1.0]) + np.array([STAR[i] for i in rng.integers(0, 4, 30000)]) * (rng.random(30000) < 0.02)[:, None] * 3, R2 * 0.02, 0.95)
pl = sphere_pts(30000); h = (np.sin(pl[:, 0] * 9) + np.sin(pl[:, 1] * 7 + 1) + np.sin(pl[:, 2] * 11)) / 3
land = h > 0.05
add("L2", C2 + pl * (R2 * 0.45 * (1 + 0.04 * np.clip(h, 0, 1)))[:, None], np.where(land[:, None], [0.08, 0.25, 0.06], [0.02, 0.08, 0.35]), R2 * 0.012, 1.0)
add("L2", C2 + sphere_pts(8000) * R2 * 0.5, [0.2, 0.4, 1.0], R2 * 0.01, 0.15)  # atmosphere
BUB = []
for i in range(7):
    a = i / 7 * 2 * np.pi; c = C2 + R2 * 0.85 * np.array([np.cos(a), np.sin(a), 0.25 * np.sin(3 * a)]); rb = R2 * rng.uniform(0.10, 0.16)
    BUB.append((c, rb)); s = sphere_pts(5000)
    add("L2", c + s * rb, STAR[i % 4] * (0.6 + 1.5 * (np.abs(s[:, 2]) > 0.92))[:, None], rb * 0.04, 0.35)
    add("L2", C2 + (np.linspace(0, 1, 300)[:, None] * (c - C2)), STAR[i % 4] * 1.5, R2 * 0.004, 0.5)  # thread to the planet
# ---------- L3: inside one bubble - a concept lattice ----------
C3, R3 = BUB[0][0], BUB[0][1] * 0.8
phi = (1 + 5 ** 0.5) / 2
ico = np.array([[-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0], [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi], [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1]], float)
ico /= np.linalg.norm(ico[0]); E = [(i, j) for i in range(12) for j in range(i + 1, 12) if abs(np.linalg.norm(ico[i] - ico[j]) - 1.0515) < 0.05]
for sc_, col in ((0.9, STAR[2]), (0.55, STAR[1]), (0.3, STAR[0])):
    for i, j in E:
        t = np.linspace(0, 1, 120)[:, None]; add("L3", C3 + (ico[i] * (1 - t) + ico[j] * t) * R3 * sc_, col * 2, R3 * 0.006, 0.95)
t = np.linspace(0, 6 * np.pi, 3000)
for k in range(3):
    rib = np.c_[np.cos(t + k * 2.1) * (0.4 + 0.2 * np.sin(t * 0.5)), np.sin(t + k * 2.1) * (0.4 + 0.2 * np.sin(t * 0.5)), (t / (6 * np.pi) - 0.5) * 1.4]
    add("L3", C3 + rib * R3, STAR[k + 1] * 1.2, R3 * 0.004, 0.6)
# ---------- L4: the God Molecule (N,N-DMT, C12H16N2), approximate 3D geometry ----------
# indole ring (planar) + ethyl chain + N(CH3)2; bond lengths ~1.4 A, scaled so the molecule spans ~0.5 R3
A = {}
hexr = [np.array([np.cos(a), np.sin(a), 0]) * 1.40 for a in np.deg2rad(np.arange(0, 360, 60) + 30)]
for i, p in enumerate(hexr): A[f"C{i}"] = ("C", p)
c3a, c7a = hexr[0], hexr[5]   # fused bond shared with the pyrrole
e = c7a - c3a; mid = (c3a + c7a) / 2; out = mid / np.linalg.norm(mid)
A["N1"] = ("N", c7a + (out * 1.15 + e * 0.35)); A["C2p"] = ("C", mid + out * 2.0); A["C3p"] = ("C", c3a + (out * 1.15 - e * 0.35))
A["Ca"] = ("C", A["C3p"][1] + np.array([0.9, 0.6, 0.8])); A["Cb"] = ("C", A["Ca"][1] + np.array([0.3, 0.9, -0.9]))
A["Nd"] = ("N", A["Cb"][1] + np.array([0.9, 0.6, 0.6])); A["Me1"] = ("C", A["Nd"][1] + np.array([1.3, -0.3, 0.5])); A["Me2"] = ("C", A["Nd"][1] + np.array([0.2, 1.3, -0.5]))
B = [("C0", "C1"), ("C1", "C2"), ("C2", "C3"), ("C3", "C4"), ("C4", "C5"), ("C5", "C0"), ("C5", "N1"), ("N1", "C2p"), ("C2p", "C3p"), ("C3p", "C0"),
     ("C3p", "Ca"), ("Ca", "Cb"), ("Cb", "Nd"), ("Nd", "Me1"), ("Nd", "Me2")]
Hs = []
for nm, (el, p) in list(A.items()):  # hydrogens on carbons with < 3 heavy neighbours (approximate)
    nb = [b for b in B if nm in b]
    need = {"C": 4 - len(nb) - (1 if nm.startswith("C") and nm[1:].isdigit() or nm in ("C2p", "C3p") else 0)}.get(el, 1 if nm == "N1" else 0)
    for h in range(max(0, need)):
        Hs.append(p + sphere_pts(1)[0] * 1.09)
cent = np.mean([p for _, p in A.values()], 0); S4 = R3 * 0.5 / 9.0
C4 = C3
CPK = {"C": [0.08, 0.08, 0.09], "N": [0.15, 0.25, 1.4], "H": [1.2, 1.2, 1.2]}
RAD = {"C": 0.77, "N": 0.75, "H": 0.37}
for nm, (el, p) in A.items():
    s = sphere_pts(1500); add("L4", C4 + (p - cent) * S4 + s * RAD[el] * S4 * 0.6, np.array(CPK[el]) * (0.7 + 0.6 * (s[:, 2] > 0.3))[:, None] + 0.05, RAD[el] * S4 * 0.12, 1.0)
for p in Hs:
    s = sphere_pts(400); add("L4", C4 + (p - cent) * S4 + s * RAD["H"] * S4 * 0.6, CPK["H"], RAD["H"] * S4 * 0.15, 1.0)
for a_, b_ in B:
    t = np.linspace(0, 1, 160)[:, None]; add("L4", C4 + ((A[a_][1] * (1 - t) + A[b_][1] * t) - cent) * S4, [0.6, 0.6, 0.65], 0.12 * S4, 1.0)
add("L4", C4 + rng.normal(size=(20000, 3)) * S4 * 3.2, [0.25, 0.35, 1.2], S4 * 0.08, 0.05)  # electron haze
# ---------- write ----------
out = {k: np.concatenate([np.concatenate([x[f] for x in LV[k]]) for k in LV]) for k in ("pos", "col", "scale", "quat", "opa")} if False else None
cat = lambda f: np.concatenate([np.concatenate([x[f] for x in LV[k]]) for k in LV])
pos, col, sca, quat, opa = (cat(f) for f in ("pos", "col", "scale", "quat", "opa"))
lvl = np.concatenate([np.full(sum(len(x["pos"]) for x in LV[k]), i) for i, k in enumerate(LV)])
anchors = dict(HEAD_C=HEAD_C.tolist(), R1=R1, FEET=FEET.tolist(), KEV_HEAD=KEV_HEAD.tolist(), C2=C2.tolist(), R2=R2, RB=float(BUB[0][1]), C3=C3.tolist(), R3=R3, C4=C4.tolist(), S4=S4, house=house.tolist())
np.savez_compressed(D + "god_molecule_world.npz", pos=pos.astype(np.float32), col=col.astype(np.float32), scale=sca.astype(np.float32), quat=quat.astype(np.float32), opa=opa.astype(np.float32), level=lvl.astype(np.int8))
json.dump(dict(anchors=anchors, counts={k: int(sum(len(x["pos"]) for x in LV[k])) for k in LV}, total=int(len(pos))), open(D + "god_molecule_world.json", "w"), indent=1)
# 3DGS ply (binary little endian). Colour: f_dc = (rgb - 0.5)/SH0 on the display-referred (sRGB-encoded, clamped) colour
srgb = np.clip(np.where(col <= 0.0031308, col * 12.92, 1.055 * np.clip(col, 0, None) ** (1 / 2.4) - 0.055), 0, 1)
fdc = (srgb - 0.5) / SH0
op = np.clip(opa, 1e-4, 1 - 1e-4); lo = np.log(op / (1 - op))
ls = np.log(np.maximum(sca, 1e-9))
rec = np.zeros(len(pos), dtype=[(n, "<f4") for n in ("x", "y", "z", "nx", "ny", "nz", "f_dc_0", "f_dc_1", "f_dc_2", "opacity", "scale_0", "scale_1", "scale_2", "rot_0", "rot_1", "rot_2", "rot_3")])
for i, n in enumerate("xyz"): rec[n] = pos[:, i]
for i in range(3): rec[f"f_dc_{i}"] = fdc[:, i]; rec[f"scale_{i}"] = ls[:, i]
rec["opacity"] = lo
for i in range(4): rec[f"rot_{i}"] = quat[:, i]
hdr = "ply\nformat binary_little_endian 1.0\nelement vertex %d\n" % len(rec) + "".join(f"property float {n}\n" for n in rec.dtype.names) + "end_header\n"
with open(D + "god_molecule_world.ply", "wb") as fh: fh.write(hdr.encode()); fh.write(rec.tobytes())
print("WORLD", json.dumps(dict(counts={k: int(sum(len(x["pos"]) for x in LV[k])) for k in LV}, total=int(len(pos)), ply_mb=round(os.path.getsize(D + "god_molecule_world.ply") / 1e6, 1), anchors=anchors)))
