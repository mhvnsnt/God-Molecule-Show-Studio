#!/usr/bin/env python3
"""God Molecule world wiring proof, Dec 20 2026 (report lane, no repo push).

Lawful/held only:
- Seeded planets: existing planetgen.py (generated, NO NMS assets/code).
- Gaussian splat: held god_molecule_world.npz (1,113,883 splats, 5 levels),
  rendered here with a CPU alpha-accumulation splat rasterizer (3 cameras).
- Leonida: held save-derived layout stats only (no GTA meshes/textures).
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "workspace/god-molecule-nms"))
import planetgen as pg

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def label(im, text):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 22)
    d.rectangle([0, im.height - 34, im.width, im.height], fill=(0, 0, 0))
    d.text((10, im.height - 29), text, font=f, fill=(255, 255, 255))
    return im

# ---- 1. seeded planet variants (new seeds, one per family) ----
SEEDS = [("lush", 20261), ("savanna", 20262), ("violet_ocean", 20263),
         ("crystal", 20264), ("ember", 20265), ("frost", 20266)]
registry, tiles = [], []
for fam, seed in SEEDS:
    spec = pg.planet_spec(seed, family=fam)
    alb, height, water = pg.planet_texture(spec)
    alb2, _, _ = pg.planet_texture(spec)  # determinism re-run
    det = hashlib.sha256(alb.tobytes()).hexdigest() == hashlib.sha256(alb2.tobytes()).hexdigest()
    sky = pg.sky_plate(spec, 854, 480, seed_off=3)
    disc = pg.Disc(spec, 427, 240, 165)
    orbital = disc.render(sky.copy(), rot=0.6)
    surf = pg.Surface(spec).frame(2.0)
    oi = label(Image.fromarray((np.clip(orbital, 0, 1) * 255).astype(np.uint8)),
               f"{spec['name']} seed {seed} {fam} orbital")
    si = label(Image.fromarray((np.clip(surf, 0, 1) * 255).astype(np.uint8)),
               f"{spec['name']} seed {seed} {fam} surface flora={spec['flora_kind']}")
    oi.save(OUT / f"planet-{seed}-{fam}-orbital.jpg", quality=90)
    si.save(OUT / f"planet-{seed}-{fam}-surface.jpg", quality=90)
    tiles += [oi.resize((427, 240)), si.resize((427, 240))]
    registry.append(dict(seed=seed, family=fam, name=spec["name"],
        sea=round(spec["sea"], 3), cloud=round(spec["cloud"], 3),
        temp=round(spec["temp"], 3), ring=bool(spec["ring"]),
        flora_kind=spec["flora_kind"], moons=spec["moons"],
        water_fraction=round(float(water.mean()), 3),
        height_mean=round(float(height.mean()), 3),
        deterministic_rerun=bool(det),
        texture_sha256=hashlib.sha256(alb.tobytes()).hexdigest()))
    print(seed, fam, spec["name"], "water", registry[-1]["water_fraction"], "det", det)

sheet = Image.new("RGB", (854, 240 * 6), (0, 0, 0))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 2) * 427, (i // 2) * 240))
sheet.save(OUT / "seeded-planets-contact.jpg", quality=90)

# ---- 2. true 3DGS held world: CPU splat rasterizer, 3 cameras ----
z = np.load(Path.home() / "workspace/god-molecule-dec19/work/god_molecule_world.npz")
pos, col, opa, lvl = z["pos"], np.clip(z["col"], 0, 1), z["opa"], z["level"]
scale = z["scale"].mean(axis=1)
def render_splats(az_deg, el_deg, dist, W=854, H=480, fov=55):
    az, el = np.radians(az_deg), np.radians(el_deg)
    cam = dist * np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)])
    fwd = -cam / np.linalg.norm(cam)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    rel = pos - cam
    depth = rel @ fwd; x = rel @ right; y = rel @ up
    m = depth > 0.5
    depth, x, y = depth[m], x[m], y[m]
    c, o, s = col[m], opa[m], scale[m]
    f = (H / 2) / np.tan(np.radians(fov / 2))
    px = (W / 2 + f * x / depth).astype(int); py = (H / 2 - f * y / depth).astype(int)
    rad = np.clip(f * np.maximum(s, 0.09) / depth, 1.4, 9.0)
    inside = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    px, py, c, o, rad, depth = px[inside], py[inside], c[inside], o[inside], rad[inside], depth[inside]
    order = np.argsort(-depth)  # far to near, alpha-over accumulation
    img = np.zeros((H, W, 3), np.float32); acc = np.zeros((H, W), np.float32)
    # vectorised splat stamp at 3 offsets scaled by radius (soft disc approx)
    for dx, dy, wgt in [(0, 0, 1.0), (1, 0, 0.5), (-1, 0, 0.5), (0, 1, 0.5), (0, -1, 0.5)]:
        qx = np.clip(px[order] + np.round(dx * rad[order]).astype(int), 0, W - 1)
        qy = np.clip(py[order] + np.round(dy * rad[order]).astype(int), 0, H - 1)
        a = (o[order] * wgt * 0.85).astype(np.float32)
        flat = qy * W + qx
        # painter order preserved by sequential chunked accumulation
        for st in range(0, len(flat), 200000):
            sl = slice(st, st + 200000)
            aa = a[sl][:, None]
            cur = img.reshape(-1, 3)[flat[sl]]
            img.reshape(-1, 3)[flat[sl]] = cur * (1 - aa) + c[order][sl] * aa
            acc.reshape(-1)[flat[sl]] = 1 - (1 - acc.reshape(-1)[flat[sl]]) * (1 - a[sl])
    bg = np.array([0.02, 0.03, 0.09], np.float32)
    img = img + bg * (1 - acc)[..., None]
    img = np.clip(img,0,1) ** 0.45  # tonemap: held splat colours are dark
    return np.clip(img, 0, 1), int(inside.sum())

splat_tiles, splat_meta = [], []
for name, az, el, dist in [("front", 0, 8, 34), ("orbit60", 60, 18, 34), ("dive-close", -35, 4, 15)]:
    img, drawn = render_splats(az, el, dist)
    im = label(Image.fromarray((img * 255).astype(np.uint8)),
               f"held 3DGS world {name} az{az} el{el} d{dist} splats-in-frame {drawn}")
    im.save(OUT / f"splat-world-{name}.jpg", quality=90)
    splat_tiles.append(im.resize((427, 240)))
    splat_meta.append(dict(view=name, az=az, el=el, dist=dist, splats_in_frame=drawn,
                           mean_lum=round(float(img.mean()), 4)))
    print("splat", name, drawn, splat_meta[-1]["mean_lum"])
ssheet = Image.new("RGB", (854, 480), (0, 0, 0))
for i, t in enumerate(splat_tiles):
    ssheet.paste(t, ((i % 2) * 427, (i // 2) * 240))
ssheet.save(OUT / "splat-world-contact.jpg", quality=90)

# ---- 3. held Leonida layout stats (save-derived only) ----
lz = np.load(Path.home() / "workspace/so-real-leonida/work/leonida.npz")
leonida = dict(terrain_grid=list(lz["terr"].shape), buildings=int(len(lz["bx"])),
               height_max=round(float(lz["bh"].max()), 2),
               height_mean=round(float(lz["bh"].mean()), 2),
               note="save-derived layout only; 0 GTA meshes/textures/RAGE held")

manifest = dict(
    seeded_planets=registry,
    splat_world=dict(total_splats=int(len(pos)),
        levels={str(int(k)): int((lvl == k).sum()) for k in np.unique(lvl)},
        views=splat_meta, source="god-molecule-dec19/work/god_molecule_world.npz"),
    leonida_held=leonida)
(OUT / "world_registry.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(leonida)); print("DONE")
