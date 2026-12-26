"""God Molecule brain/organs/blood pack (Dec 23).
Real anatomy only: BodyParts3D 4.0 (DBCLS).
- Brain (114 named structures) + cranial skull: held interior_skull_brain.obj
  (BP3D-derived, sha256 in registry).
- Head arteries (138 parts) + internal jugular veins: freshly pulled official
  isa_BP3D_4.0_obj_99.zip (sha256 ac7d9ab0... matches prior lane registry),
  names via official isa_parts_list_e.txt Representation IDs.
Floating heads (Mars/Peanut): vessels clipped at skull-base plane z>=1460mm,
no spine/neck/lower body, no spinal cord below skull base.
Kevin: same intracranial set + jugular/carotid continuity stubs to body.
Frame out: metres, x=lateral(left+), y=depth(front-), z=up, origin brain centre.
"""
import numpy as np, json, zipfile, re, hashlib, os
W = "/home/hatch/workspace/god-molecule-brain-organs-dec23"
ISA = "/tmp/bp3d/isa.zip"; PARTS = "/tmp/bp3d/isa_parts_list_e.txt"
INTERIOR = "/home/hatch/workspace/god-molecule-wave5-gnm/data/interior_skull_brain.obj"
SKULL_BASE_Z = 1460.0  # mm, BP3D frame

def parse_obj(text):
    verts, faces = [], []
    for line in text.splitlines():
        if line.startswith("v "): verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            idx = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
            for i in range(1, len(idx) - 1): faces.append([idx[0], idx[i], idx[i + 1]])
    return np.array(verts), np.array(faces)

def merge(items):
    vs, fs, off = [], [], 0
    for v, f in items:
        vs.append(v); fs.append(f + off); off += len(v)
    return np.vstack(vs), np.vstack(fs)

# ---- brain + skull from held interior obj (GNM frame m: x lat, y up, z fwd)
# Convert to BP3D-like mm frame: x lat, y depth(front- = -z_fwd), z up.
# Scale/offset solved from skull bones shared with isa pack (frontal FJ3200).
groups = {}; allv = []; cur = None
for line in open(INTERIOR):
    if line.startswith("o "): cur = line[2:].strip(); groups.setdefault(cur, [])
    elif line.startswith("v "): allv.append([float(x) for x in line.split()[1:4]])
    elif line.startswith("f ") and cur:
        idx = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
        for i in range(1, len(idx) - 1): groups[cur].append([idx[0], idx[i], idx[i + 1]])
allv = np.array(allv)
print("interior groups", len(groups), "verts", len(allv), "bbox", allv.min(0), allv.max(0))

z = zipfile.ZipFile(ISA)
names = {}
for l in open(PARTS):
    p = l.rstrip("\n").split("\t")
    if len(p) >= 3: names[p[1]] = p[2]
def isa(fid):
    data = z.read(f"isa_BP3D_4.0_obj_99/{fid}.obj")
    t = data.decode(errors="ignore")
    bp = re.search(r"Representation ID : (\S+)", t).group(1)
    v, f = parse_obj(t)
    return v, f, bp, hashlib.sha256(data).hexdigest()

# frontal bone in both frames -> affine (uniform scale + offset, axis permute)
fv_isa, _, _, _ = isa("FJ3200")
gname = [g for g in groups if "FJ3200" in g][0]
gf = np.array(groups[gname]); used = np.unique(gf)
fv_gnm = allv[used]  # x lat, y up, z fwd (m)
# candidate mapping gnm->bp3d mm: X=ax*x+ox, Y=-az*z+oy, Z=ay*y+oz ; solve per axis from bbox
def axis_fit(src_lo, src_hi, dst_lo, dst_hi):
    a = (dst_hi - dst_lo) / (src_hi - src_lo); return a, dst_lo - a * src_lo
ax, ox = axis_fit(fv_gnm[:,0].min(), fv_gnm[:,0].max(), fv_isa[:,0].min(), fv_isa[:,0].max())
az = (fv_isa[:,1].max()-fv_isa[:,1].min())/(fv_gnm[:,2].max()-fv_gnm[:,2].min()); oy = fv_isa[:,1].min() + az*fv_gnm[:,2].max()
ay, oz = axis_fit(fv_gnm[:,1].min(), fv_gnm[:,1].max(), fv_isa[:,2].min(), fv_isa[:,2].max())
print("axis scales", ax, ay, az, "offsets", ox, oy, oz)
def gnm_to_bp3d(v):
    return np.stack([ax*v[:,0]+ox, -az*v[:,2]+oy, ay*v[:,1]+oz], 1)

DEEP = ["thalamus","hippocampus","amygdala","hypothalamus","pituitary","pineal",
        "caudate","putamen","globus","mammillary","habenula","fornix","corpus_callosum",
        "anterior_commissure","posterior_commissure","internal_capsule","septum",
        "stria","tuber_cinereum","optic_chiasm"]
STEM = ["midbrain","pons","medulla","peduncle","colliculus","geniculate"]
CSF = ["ventricle","aqueduct","foramen","choroid_plexus"]  # central_canal dropped: spinal cord below skull base
NERVE = ["nerve","optic_tract"]
def classify(g):
    n = g.lower()
    if n.startswith("skull_"): return "skull"
    if "cerebellum" in n or "tentorium" in n: return "cerebellum"
    if any(k in n for k in CSF): return "ventricles_csf"
    if any(k in n for k in NERVE): return "cranial_nerves"
    if any(k in n for k in STEM): return "brainstem"
    if any(k in n for k in DEEP): return "deep_organs"
    return "cerebrum"
parts_reg = []
buckets = {}
for g, fl in groups.items():
    if not fl or "central_canal" in g.lower(): continue
    f = np.array(fl); used = np.unique(f); pos = {int(u): i for i, u in enumerate(used)}
    v = gnm_to_bp3d(allv[used]); f = np.vectorize(pos.get)(f)
    kind = classify(g)
    buckets.setdefault(kind, []).append((v, f))
    parts_reg.append({"part": g, "kind": kind, "source": "held interior_skull_brain.obj (BodyParts3D)",
                      "verts": int(len(v)), "faces": int(len(f))})
anatomy = {k: merge(v) for k, v in buckets.items()}
for k, (v, f) in anatomy.items():
    print(k, len(v), len(f), "bbox", v.min(0).round(0), v.max(0).round(0))

# ---- arteries: scan isa pack, head region, clip at skull base
arteries, veins_kevin = [], []
for n in z.namelist():
    if not n.endswith(".obj"): continue
    fid = n.split("/")[-1][:-4]
    if fid == "FJ1844": continue  # duplicate basilar representation
    data = z.read(n); t = data.decode(errors="ignore")
    m = re.search(r"Representation ID : (\S+)", t)
    if not m: continue
    name = names.get(m.group(1), "?")
    is_art = "artery" in name
    is_jug = "internal jugular vein" in name
    if not (is_art or is_jug): continue
    v, f = parse_obj(t)
    if is_jug:
        veins_kevin.append((v, f))
        parts_reg.append({"part": name, "kind": "vein_kevin_only", "file": fid + ".obj",
                          "representation": m.group(1), "sha256": hashlib.sha256(data).hexdigest(),
                          "verts": int(len(v)), "faces": int(len(f))})
        continue
    c = v.mean(0)
    if not (c[2] > 1420 and abs(c[0]) < 100 and -200 < c[1] < 20): continue
    if "spinal" in name: continue  # no cord/spine route in floating heads
    # clip below skull base (floating-head law; Kevin stubs drawn from same cut)
    keep = v[:, 2] >= SKULL_BASE_Z
    if keep.sum() < 10: continue
    fkeep = keep[f].all(1)
    if fkeep.sum() < 5: continue
    used = np.unique(f[fkeep]); pos = {int(u): i for i, u in enumerate(used)}
    v2, f2 = v[used], np.vectorize(pos.get)(f[fkeep])
    arteries.append((v2, f2))
    parts_reg.append({"part": name, "kind": "artery", "file": fid + ".obj",
                      "representation": m.group(1), "sha256": hashlib.sha256(data).hexdigest(),
                      "verts": int(len(v2)), "faces": int(len(f2)),
                      "clipped_below_skull_base_mm": SKULL_BASE_Z})
anatomy["arteries"] = merge(arteries)
anatomy["jugular_veins_kevin"] = merge(veins_kevin)
print("artery parts", len(arteries), "verts", len(anatomy["arteries"][0]))
print("jugular verts", len(anatomy["jugular_veins_kevin"][0]))

# ---- normalise: origin at brain centre, metres
brain_v = np.vstack([anatomy[k][0] for k in
                     ["cerebrum","cerebellum","brainstem","deep_organs"]])
centre = (brain_v.min(0) + brain_v.max(0)) / 2
print("brain centre mm", centre, "size mm", brain_v.max(0)-brain_v.min(0))
def norm(v): return (v - centre) / 1000.0

CHARS = {"mars":   {"scale": 1.55, "jugular": False},
         "peanut": {"scale": 1.30, "jugular": False},
         "kevin":  {"scale": 1.00, "jugular": True}}
os.makedirs(f"{W}/rig", exist_ok=True)
gate = {"skull_base_clip_mm": SKULL_BASE_Z, "brain_centre_mm": centre.tolist(),
        "brain_size_mm": (brain_v.max(0)-brain_v.min(0)).tolist(), "characters": {}}
for char, cfg in CHARS.items():
    s = cfg["scale"]
    store, obj_lines = {}, ["# God Molecule %s head interior: brain+skull+arteries" % char,
                            "# BodyParts3D 4.0 (c) The Database Center for Life Science",
                            "# CC BY 4.0 current archive licence; OBJ headers CC BY-SA 2.1 Japan",
                            "# units metres, x lateral(left+), y depth(front-), z up"]
    off = 1
    for kind, (v, f) in anatomy.items():
        if kind == "jugular_veins_kevin" and not cfg["jugular"]: continue
        vv = norm(v) * s
        store[kind + "_verts"] = vv.astype(np.float32)
        store[kind + "_faces"] = f.astype(np.int32)
        obj_lines.append(f"o {char}_{kind}")
        obj_lines += [f"v {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}" for p in vv]
        obj_lines += [f"f {a+off} {b+off} {c+off}" for a, b, c in f]
        off += len(vv)
    np.savez_compressed(f"{W}/rig/{char}_head_interior.npz", **store)
    open(f"{W}/rig/{char}_head_interior.obj", "w").write("\n".join(obj_lines) + "\n")
    # gate: brain+arteries inside skull bbox (expanded 6mm*s), nothing below clip
    sk = norm(anatomy["skull"][0]) * s
    lo, hi = sk.min(0) - 0.006*s, sk.max(0) + 0.006*s
    inside = {}
    for kind in ["cerebrum","cerebellum","brainstem","deep_organs","arteries"]:
        vv = store[kind + "_verts"]
        inside[kind] = float(((vv >= lo) & (vv <= hi)).all(1).mean())
    min_z = float(min(store[k][:,2].min() for k in store if k.endswith("_verts")
                      and not k.startswith("jugular")))
    gate["characters"][char] = {"scale": s, "inside_skull_bbox_frac": inside,
        "min_z_m_excl_jugular": min_z,
        "counts": {k: int(len(v)) for k, v in store.items() if k.endswith("_verts")}}
    print(char, gate["characters"][char])
json.dump(gate, open(f"{W}/rig/gate.json", "w"), indent=1)
json.dump({"parts": parts_reg}, open(f"{W}/registry/parts_registry.json", "w"), indent=1)
print("parts registered", len(parts_reg))
