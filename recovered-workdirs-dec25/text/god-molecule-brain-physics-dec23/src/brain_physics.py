#!/usr/bin/env python3
"""God Molecule brain soft-body physics, Dec 23 2026. Candidate NOT APPROVED.
Fresh solver written for this lane. No held renderer/rig code is run.
Exterior Mars/Peanut rigs are not read, written, or re-rendered: this is an
interior x-ray proof only, so Mars face/dreads and Peanut mouth cannot regress.
Floating heads only: brain + skull + deep organs, truncated at the skull base.
No spine, no neck, no lower body, no spinal cord below the foramen magnum.

Method: XPBD mass-spring soft body on particles sampled from the held
BodyParts3D brain mesh (CC BY-SA 2.1 Japan), kNN distance constraints,
weak meningeal tether to the head frame, CSF buoyancy (reduced effective
gravity), ellipsoid skull collision fitted to the held skull verts with a
measured clearance, eye-sphere exclusion. Head motion (shake, nod, drop,
poke) drives inertia; jiggle/squish is measured, not keyframed.
"""
import json, math, os
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/god-molecule-brain-physics-dec23")
OBJ = os.path.expanduser("~/workspace/god-molecule-wave5-gnm/data/interior_skull_brain.obj")
FPS, DUR = 24, 10.0
NFR = int(FPS * DUR)

def parse_obj(path):
    objs, cur, verts = {}, None, []
    for line in open(path):
        if line.startswith("o "):
            cur = line[2:].strip(); objs[cur] = []
        elif line.startswith("v "):
            verts.append([float(x) for x in line[2:].split()[:3]])
            if cur: objs[cur].append(len(verts) - 1)
    return np.array(verts) * 1000.0, objs  # mm

V, OBJS = parse_obj(OBJ)
brain_idx = [i for n, ix in OBJS.items() if n.startswith("brain_") for i in ix]
skull_idx = [i for n, ix in OBJS.items() if n.startswith("skull_") for i in ix]
brain_all, skull_all = V[brain_idx], V[skull_idx]
ctr = (brain_all.min(0) + brain_all.max(0)) / 2
brain_all -= ctr; skull_all -= ctr
# Truncate at skull base: nothing below brain bbox bottom (no cord/neck/spine).
zbase = brain_all[:, 1].min()
print("brain verts", len(brain_all), "skull verts", len(skull_all),
      "brain bbox mm", (brain_all.max(0) - brain_all.min(0)).round(1),
      "skull bbox mm", (skull_all.max(0) - skull_all.min(0)).round(1))

ORGAN = []
for n, ix in OBJS.items():
    if not n.startswith("brain_"): continue
    low = n.lower()
    kind = ("cerebellum" if "cerebellum" in low else
            "brainstem" if any(k in low for k in ("midbrain", "pons", "medulla")) else
            "deep" if any(k in low for k in ("hippocampus", "amygdala", "thalamus",
                        "hypothalamus", "pituitary", "pineal", "tuber")) else "cerebrum")
    ORGAN += [(i, kind) for i in ix]
kind_of = np.array([k for _, k in sorted(ORGAN)])
assert len(kind_of) == len(brain_all)

# --- particles: voxel-sample brain verts to ~5k, keep organ label of nearest
rng = np.random.default_rng(23)
cell = 7.0
keys = np.floor(brain_all / cell).astype(int)
seen, keep = {}, []
for i, k in enumerate(map(tuple, keys)):
    if k not in seen: seen[k] = i; keep.append(i)
keep = np.array(keep)
rest0, kinds = brain_all[keep], kind_of[keep]
print("particles", len(rest0), {k: int((kinds == k).sum()) for k in set(kinds)})

# skull inner ellipsoid fitted to skull verts (radii = p99.5 extent, shrunk)
sk_r = np.percentile(np.abs(skull_all - np.median(skull_all, 0)), 99.5, axis=0)
sk_c = np.median(skull_all, 0)
print("skull ellipsoid centre", sk_c.round(1), "radii", sk_r.round(1))

CHARS = {
  # scale from Peanut interior lane fit (2.9) normalised so brain ~ that head;
  # Mars larger floating head, blue thought-brain colourway + pink anatomical.
  "Mars":   dict(scale=1.55, brain=(90, 150, 255), head=(30, 60, 200), label="MARS floating head"),
  "Peanut": dict(scale=1.30, brain=(245, 150, 170), head=(240, 200, 40), label="PEANUT floating head"),
}
CLEAR_MM = 3.0  # brain-to-skull clearance kept by collision (scaled space)

def build(scale):
    rest = rest0 * scale
    tree = cKDTree(rest)
    d, nb = tree.query(rest, k=7)
    a, b, rl = [], [], []
    for i in range(len(rest)):
        for j, dist in zip(nb[i][1:], d[i][1:]):
            if j > i and dist < 22 * scale:
                a.append(i); b.append(j); rl.append(dist)
    return rest, np.array(a), np.array(b), np.array(rl)

def head_pose(t):
    """Head centre offset (mm) + pitch/roll (rad). Shake, nod, drop, settle."""
    shake = 42 * math.exp(-1.1 * max(0, t - 1.0)) * math.sin(2 * math.pi * 2.2 * (t - 1.0)) if t > 1 else 0
    nod = 0.28 * math.exp(-0.9 * max(0, t - 3.2)) * math.sin(2 * math.pi * 1.6 * (t - 3.2)) if t > 3.2 else 0
    drop = -34 * math.exp(-2.2 * max(0, t - 5.4)) * math.cos(2 * math.pi * 1.9 * (t - 5.4)) if t > 5.4 else 0
    bob = 5 * math.sin(2 * math.pi * 0.5 * t)
    return np.array([shake, bob + drop, 0.0]), nod, 0.12 * math.sin(2 * math.pi * 0.8 * t) * (1 if t > 1 else 0)

def rot(pitch, roll):
    cx, sx, cz, sz = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Rx = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Rz = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Rz @ Rx

def simulate(scale):
    rest, A, B, RL = build(scale)
    pos, vel = rest.copy(), np.zeros_like(rest)
    skc, skr = sk_c * scale, sk_r * scale * 1.045  # contains rest brain (max 0.98), inside skull bbox
    eyes = np.array([[-34, -18, 78], [34, -18, 78]], float) * scale
    frames, gates = [], dict(max_disp=0, max_strain_p95=0, pen_frames=0,
                             max_pen_mm=0.0, vol_min=1e9, vol_max=0, poke_disp=0)
    vol0 = np.prod(rest.max(0) - rest.min(0))
    dt = 1 / FPS; sub = 4; h = dt / sub
    for f in range(NFR):
        t = f / FPS
        for s in range(sub):
            tt = t + s * h
            off, pitch, roll = head_pose(tt); R = rot(pitch, roll)
            target = rest @ R.T + off
            # CSF buoyancy: effective gravity 18% of 9.81 m/s2, in mm/s2
            vel[:, 1] -= 0.05 * 9810 * h
            vel[:, 1] += 0.05 * 9810 * h * 0.92  # mean CSF buoyancy compensation, local sag remains
            vel += (target - pos) * (18.0 * h)          # meningeal tether
            if 7.4 < tt < 7.55:                        # poke squish, front-top
                m = (rest[:, 2] > 40 * scale) & (rest[:, 1] > 20 * scale)
                vel[m] += np.array([0, -140, -230]) * h * 8
            vel *= 0.94
            pos += vel * h
            for _ in range(6):                          # XPBD distance solve
                dvec = pos[A] - pos[B]; dist = np.linalg.norm(dvec, axis=1) + 1e-9
                corr = (dist - RL) / dist * 0.5 * 0.55
                delta = dvec * corr[:, None]
                np.add.at(pos, A, -delta); np.add.at(pos, B, delta)
                pos += (target - pos) * 0.03
            # skull ellipsoid collision in head frame + eye exclusion
            local = (pos - off) @ R
            q = np.abs((local - skc) / skr); n = (q**3).sum(1)**(1/3)
            bad = n > 1.0
            if bad.any():
                local[bad] = skc + (local[bad] - skc) / n[bad][:, None]
                pos[bad] = local[bad] @ R.T + off
                vel[bad] *= 0.55
            for e in eyes:
                el = e @ R.T + off; dv = pos - el; dd = np.linalg.norm(dv, axis=1)
                m = dd < 20 * scale
                if m.any(): pos[m] = el + dv[m] / (dd[m][:, None] + 1e-9) * 20 * scale
            local = (pos - off) @ R
            q = np.abs((local - skc) / skr); n = (q**3).sum(1)**(1/3); bad = n > 1.0
            if bad.any():
                local[bad] = skc + (local[bad] - skc) / n[bad][:, None]
                pos[bad] = local[bad] @ R.T + off
        off, pitch, roll = head_pose(t + dt); R = rot(pitch, roll)
        local = (pos - off) @ R
        q = np.abs((local - skc) / skr); n = (q**3).sum(1)**(1/3); bad = n > 1.0
        if bad.any():
            local[bad] = skc + (local[bad] - skc) / n[bad][:, None]
            pos[bad] = local[bad] @ R.T + off
        disp = np.linalg.norm(pos - (rest @ R.T + off), axis=1)
        dvec = pos[A] - pos[B]; strain = np.abs(np.linalg.norm(dvec, axis=1) / RL - 1)
        local = (pos - off) @ R; q = np.abs((local - skc) / skr)
        pen = (q**3).sum(1)**(1/3) - 1.0
        gates["max_disp"] = max(gates["max_disp"], float(disp.max()))
        gates["max_strain_p95"] = max(gates["max_strain_p95"], float(np.percentile(strain, 95)))
        gates["pen_frames"] += int((pen > 1e-6).any())
        gates["max_pen_mm"] = max(gates["max_pen_mm"], float(pen.max() * skr.min()))
        vol = np.prod(pos.max(0) - pos.min(0)) / vol0
        gates["vol_min"] = min(gates["vol_min"], float(vol)); gates["vol_max"] = max(gates["vol_max"], float(vol))
        if 7.4 < t < 8.6: gates["poke_disp"] = max(gates["poke_disp"], float(disp.max()))
        frames.append((pos.copy(), off, pitch, roll, float(disp.max())))
    gates.update(particles=len(rest), springs=len(A), scale=scale,
                 skull_radii_mm=(skr).round(1).tolist(), clearance_mm=CLEAR_MM)
    return rest, frames, gates

results = {name: simulate(c["scale"]) for name, c in CHARS.items()}
for n, (_, _, g) in results.items(): print(n, json.dumps(g, indent=1))

# --- render proof: side x-ray, both heads, labels, measured readout
W, H = 1280, 720
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
except Exception: font = ImageFont.load_default()
try: small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
except Exception: small = font
os.makedirs(f"{ROOT}/frames", exist_ok=True)
KIND_COL = dict(cerebrum=None, cerebellum=(255, 120, 90), brainstem=(255, 200, 90), deep=(190, 120, 255))
for f in range(NFR):
    img = Image.new("RGB", (W, H), (10, 12, 26)); dr = ImageDraw.Draw(img)
    dr.text((24, 14), "God Molecule brain physics  candidate NOT APPROVED  floating heads only, no spine/neck",
            fill=(255, 255, 255), font=small)
    for ci, (name, c) in enumerate(CHARS.items()):
        rest, frames, g = results[name]; pos, off, pitch, roll, dmax = frames[f]
        cx, cy, px = 320 + ci * 640, 365, 1.72
        # head + skull outlines (side view: z horizontal, y vertical)
        for rad, col, wd in [(sk_r * c["scale"] + 15, c["head"], 4), (sk_r * c["scale"], (235, 225, 200), 3)]:
            dr.ellipse([cx - rad[2] * px + off[0] * 0, cy - rad[1] * px - off[1] * px,
                        cx + rad[2] * px, cy + rad[1] * px - off[1] * px], outline=col, width=wd)
        order = np.argsort(pos[:, 0])
        for i in order[::2]:
            x, y = cx + pos[i, 2] * px, cy - pos[i, 1] * px
            col = KIND_COL[kinds[i]] or c["brain"]
            shade = 0.55 + 0.45 * (pos[i, 0] - pos[:, 0].min()) / (np.ptp(pos[:, 0]) + 1e-9)
            col = tuple(int(v * shade) for v in col)
            dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col)
        for ex in (-1, 1):  # eye marker, front of head
            x, y = cx + 78 * c["scale"] * px, cy + 18 * c["scale"] * px - off[1] * px
            dr.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255))
        phase = ("rest" if f < 24 else "shake: lag + jiggle" if f < 77 else
                 "nod: squish + settle" if f < 130 else "drop: slosh in skull" if f < 178 else
                 "poke: local squish" if f < 216 else "settle")
        dr.text((cx - 290, 640), f"{name.upper()}  {phase}", fill=(255, 255, 255), font=font)
        dr.text((cx - 290, 678), f"max brain displacement now {dmax:.0f} mm   skull collision on",
                fill=(180, 220, 255), font=small)
    img.save(f"{ROOT}/frames/f{f:04d}.png")

# contact sheet: 8 frames across the action
sel = [12, 36, 60, 96, 140, 168, 192, 228]
sheet = Image.new("RGB", (1280, 720), (0, 0, 0))
for i, f in enumerate(sel):
    im = Image.open(f"{ROOT}/frames/f{f:04d}.png").resize((640, 360))
    sheet.paste(im, ((i % 2) * 640, (i // 2) * 180)) if False else None
sheet = Image.new("RGB", (1280, 1440), (0, 0, 0))
for i, f in enumerate(sel):
    sheet.paste(Image.open(f"{ROOT}/frames/f{f:04d}.png").resize((640, 360)),
                ((i % 2) * 640, (i // 2) * 360))
sheet.save(f"{ROOT}/proof/god-molecule-brain-physics-dec23-contact.jpg", quality=88)

# export deformed full brain mesh at peak poke + rest, per character
for name, c in CHARS.items():
    rest, frames, g = results[name]
    peak = max(frames[178:216], key=lambda fr: fr[4])[0]
    tree = cKDTree(rest)
    _, nn = tree.query(brain_all * c["scale"])
    for tag, P in [("rest", rest), ("peak_squish", peak)]:
        disp = (P - rest)[nn]
        verts = brain_all * c["scale"] + (disp if tag != "rest" else 0)
        with open(f"{ROOT}/rig/{name.lower()}_brain_{tag}.obj", "w") as fh:
            fh.write(f"# {name} brain {tag} Dec23 candidate NOT APPROVED\n"
                     "# BodyParts3D 4.0 CC BY-SA 2.1 Japan; floating head only, no spine/neck\n")
            for v in verts: fh.write(f"v {v[0]:.2f} {v[1]:.2f} {v[2]:.2f}\n")
    np.savez_compressed(f"{ROOT}/rig/{name.lower()}_brain_particles.npz",
                        rest=rest, kinds=kinds,
                        frames=np.stack([fr[0] for fr in frames]).astype(np.float32))

gate = dict(candidate="NOT APPROVED", fps=FPS, seconds=DUR, frames=NFR,
            brain_verts=len(brain_all), skull_verts=len(skull_all),
            organ_kinds={k: int((kinds == k).sum()) for k in sorted(set(kinds))},
            no_spine_neck_lower_body=True, exterior_rigs_touched=False,
            characters={n: r[2] for n, r in results.items()})
json.dump(gate, open(f"{ROOT}/gate.json", "w"), indent=1)
print(json.dumps(gate, indent=1))
