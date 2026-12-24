#!/usr/bin/env python3
"""God Molecule upgrade lane C scene builder (Dec 20).
Held material only, honest labels:
- Leonida: held layout/footprints (so-real-leonida leonida.npz, 40,750
  footprints + heights) and held road/coast lines (lines.json). NO GTA
  meshes/textures held or used. Facades are generated window-grid textures,
  ground is held CC0 asphalt (Poly Haven asphalt_03).
- Terrain: seeded heightfield, held CC0 rocky_terrain_03 / brown_mud_03.
- Ship: held CC0 4060.b Spaceship glTF (thecali), vertex-cluster decimated
  from 455,562 tris for CPU raster, material colours from the glTF, held
  CC0 blue_metal_plate diffuse. Real mesh, orbited in 3D, no preview plate.
Output: mesh.bin per scene (tri soup, vertex = x y z u v r g b emis tex),
shared tex/ RGBA raw 512x512 atlas textures.
"""
import json, math, os, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ROOT, "tex")
os.makedirs(TEX, exist_ok=True)
rng = np.random.default_rng(20261220)

# texture ids
FACADE_A, FACADE_B, FACADE_C, FACADE_D = 0, 1, 2, 3
ASPHALT, CONCRETE, MUD, ROCK = 4, 5, 6, 7
WATER, METAL, PLANET, ROOF = 8, 9, 10, 11
FOLIAGE, FROND, CANOPY, CLOUD = 12, 13, 14, 15
GLOW, GRASS = 16, 17
NTEX = 18
ALPHA_TEX = {FOLIAGE, FROND, CANOPY, CLOUD, GLOW, GRASS}

def save_tex(i, im):
    im = im.convert("RGBA").resize((512, 512), Image.LANCZOS)
    im.save(os.path.join(TEX, f"tex{i:02d}.png"))
    open(os.path.join(TEX, f"tex{i:02d}.raw"), "wb").write(im.tobytes())

def noise_img(base, amp, seed, blur=2):
    r = np.random.default_rng(seed)
    a = r.random((128, 128)).astype(np.float32)
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    n = np.asarray(im).astype(np.float32) / 255.0
    out = np.clip(np.array(base, np.float32)[None, None, :] * (1 - amp + 2 * amp * n[..., None]), 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8))

def facade(base, win_lit, win_dark, seed, cols=8, rows=16, stripe=None, glass=False):
    im = noise_img(base, 0.16, seed, 1).convert("RGB")
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed + 7)
    cw, ch = 512 / cols, 512 / rows
    for j in range(rows):
        if stripe and j % 4 == 3:
            d.rectangle([0, j * ch, 512, (j + 1) * ch], fill=stripe)
        for i in range(cols):
            x0, y0 = i * cw + cw * 0.18, j * ch + ch * 0.16
            x1, y1 = (i + 1) * cw - cw * 0.18, (j + 1) * ch - ch * 0.22
            lit = r.random() < (0.55 if glass else 0.42)
            c = win_lit if lit else win_dark
            if lit and r.random() < 0.3: c = (255, 214, 150)
            d.rectangle([x0, y0, x1, y1], fill=c)
            d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=(30, 30, 36), width=2)
            if not glass:  # sill shadow
                d.rectangle([x0 - 2, y1, x1 + 2, y1 + 3], fill=(40, 38, 40))
    # grime streaks
    for _ in range(60):
        x = r.integers(0, 512); y = r.integers(0, 400); ln = r.integers(30, 140)
        d.line([x, y, x, y + ln], fill=(52, 50, 52), width=int(r.integers(1, 4)))
    return im

def build_textures():
    save_tex(FACADE_A, facade((0.62, 0.52, 0.42), (255, 196, 110), (38, 48, 66), 11))
    save_tex(FACADE_B, facade((0.30, 0.42, 0.55), (190, 225, 255), (24, 40, 60), 22, cols=10, rows=20, glass=True))
    save_tex(FACADE_C, facade((0.78, 0.66, 0.55), (255, 205, 130), (52, 58, 70), 33, stripe=(150, 90, 80)))
    save_tex(FACADE_D, facade((0.42, 0.34, 0.32), (255, 180, 100), (30, 34, 44), 44, cols=6, rows=12))
    cc0 = "/home/hatch/workspace/god-molecule-pulls/textures"
    save_tex(ASPHALT, Image.open(f"{cc0}/asphalt_03/asphalt_03_diff_2k.jpg"))
    save_tex(MUD, Image.open(f"{cc0}/brown_mud_03/brown_mud_03_diff_2k.jpg"))
    save_tex(ROCK, Image.open(f"{cc0}/rocky_terrain_03/rocky_terrain_03_diff_2k.jpg"))
    save_tex(CONCRETE, noise_img((0.55, 0.54, 0.52), 0.22, 55, 1))
    save_tex(ROOF, noise_img((0.30, 0.29, 0.30), 0.30, 66, 1))
    # water: layered ripple noise, blue-green with bright glints
    r = np.random.default_rng(77)
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    w = 0.5 + 0.5 * np.sin(xx * 0.11 + 3 * np.sin(yy * 0.05)) * np.sin(yy * 0.13 + 2 * np.sin(xx * 0.04))
    glint = np.clip(w - 0.78, 0, 1) ** 2 * 3
    img = np.dstack([0.05 + 0.10 * w + glint * 0.7, 0.22 + 0.18 * w + glint * 0.8,
                     0.34 + 0.20 * w + glint])
    save_tex(WATER, Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
    save_tex(METAL, Image.open("/home/hatch/workspace/god-molecule-pulls/ship/textures/"
                               "blue_metal_plate_4k/blue_metal_plate_diff_4k.jpg"))
    # planet equirect: seeded continents, ice caps, cloud swirls
    r = np.random.default_rng(8881)
    def fbm(w, h, seed, octs=6):
        out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
        for o in range(octs):
            gw, gh = 4 * 2 ** o, 2 * 2 ** o
            g = np.random.default_rng(seed + o).random((gh + 1, gw)).astype(np.float32)
            g[-1] = g[0]
            im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
            # wrap seam blend
            a = np.asarray(im).astype(np.float32) / 255.0
            out += amp * a; tot += amp; amp *= 0.55
        return out / tot
    cont = fbm(512, 512, 8881, 8); moist = fbm(512, 512, 4242, 7)
    lat = np.abs(np.linspace(-1, 1, 512))[:, None] * np.ones((1, 512))
    img = np.zeros((512, 512, 3), np.float32)
    ocean = np.array([0.04, 0.20, 0.42]); shallow = np.array([0.10, 0.45, 0.55])
    land = np.array([0.13, 0.40, 0.20]); dry = np.array([0.48, 0.42, 0.26])
    m = cont > 0.565
    img[:] = ocean; img[cont > 0.535] = shallow
    img[m] = land * (1 - moist[m][:, None]) + dry * moist[m][:, None]
    img[lat > 0.94] = (0.92, 0.95, 1.0)
    cloud = np.clip(fbm(512, 512, 999) - 0.55, 0, 1) * 1.6
    img = img * (1 - cloud[..., None] * 0.75) + cloud[..., None] * 0.75
    save_tex(PLANET, Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
    # alpha foliage sprites
    def sprite(draw_fn):
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), im); return im
    def canopy(d, im):
        r = np.random.default_rng(5)
        for _ in range(900):
            x, y = r.normal(256, 120), r.normal(256, 110)
            if (x - 256) ** 2 / 240 ** 2 + (y - 256) ** 2 / 220 ** 2 > 1: continue
            rad = r.uniform(14, 42); g = r.uniform(0.35, 0.75)
            shade = max(0.35, 1.15 - y / 512)
            d.ellipse([x - rad, y - rad * 0.8, x + rad, y + rad * 0.8],
                      fill=(int(30 * g * shade), int((120 * g + 40) * shade), int(40 * g * shade), 235))
    save_tex(CANOPY, sprite(canopy))
    def frond(d, im):
        r = np.random.default_rng(6)
        for k in range(9):
            ang = -math.pi / 2 + (k - 4) * 0.38
            for s in range(26):
                u = s / 25; x = 256 + math.cos(ang) * u * 240
                y = 430 + math.sin(ang) * u * 300 + u * u * 130
                ln = 46 * (1 - u * 0.7)
                for sgn in (-1, 1):
                    d.line([x, y, x + sgn * ln * 0.8, y + ln * 0.55],
                           fill=(34, 130, 52, 240), width=5)
    save_tex(FROND, sprite(frond))
    def grass(d, im):
        r = np.random.default_rng(7)
        for _ in range(260):
            x = r.uniform(60, 452); h = r.uniform(120, 330); lean = r.uniform(-50, 50)
            g = r.uniform(0.4, 1.0)
            d.line([x, 512, x + lean, 512 - h], fill=(int(50 * g), int(140 * g), int(45 * g), 255), width=6)
        for _ in range(26):  # flowers
            x, y = r.uniform(80, 432), r.uniform(180, 420)
            c = [(255, 120, 180), (255, 220, 90), (190, 140, 255)][int(r.integers(0, 3))]
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c + (255,))
    save_tex(GRASS, sprite(grass))
    save_tex(FOLIAGE, sprite(canopy))
    def cloud(d, im):
        r = np.random.default_rng(8)
        for _ in range(46):
            x, y = r.normal(256, 130), r.normal(256, 55); rad = r.uniform(36, 96)
            d.ellipse([x - rad, y - rad * 0.45, x + rad, y + rad * 0.45], fill=(255, 255, 255, 60))
    save_tex(CLOUD, sprite(cloud).filter(ImageFilter.GaussianBlur(14)))
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    dist = np.sqrt((xx - 256) ** 2 + (yy - 256) ** 2) / 256
    a = np.clip(1 - dist, 0, 1) ** 2.2
    glow = np.dstack([np.ones_like(a), np.ones_like(a), np.ones_like(a), a])
    save_tex(GLOW, Image.fromarray((glow * 255).astype(np.uint8)))

class Mesh:
    def __init__(self): self.v = []
    def tri(self, a, b, c, uv=((0, 0), (1, 0), (0, 1)), col=(1, 1, 1), emis=0.0, tex=-1,
            cols=None):
        for i, p in enumerate((a, b, c)):
            cc = cols[i] if cols else col
            self.v.append([p[0], p[1], p[2], uv[i][0], uv[i][1], cc[0], cc[1], cc[2], emis, tex])
    def quad(self, a, b, c, d, uv=((0, 0), (1, 0), (1, 1), (0, 1)), col=(1, 1, 1), emis=0.0,
             tex=-1, cols=None):
        # a-b-c-d around
        self.tri(a, b, c, (uv[0], uv[1], uv[2]), col, emis, tex,
                 [cols[0], cols[1], cols[2]] if cols else None)
        self.tri(a, c, d, (uv[0], uv[2], uv[3]), col, emis, tex,
                 [cols[0], cols[2], cols[3]] if cols else None)
    def box(self, cx, cy, z0, sx, sy, sz, col=(1, 1, 1), emis=0.0, tex=-1, uv_scale=1.0,
            roof_col=None, roof_tex=None, yaw=0.0):
        cs, sn = math.cos(yaw), math.sin(yaw)
        def P(dx, dy, dz):
            return (cx + dx * cs - dy * sn, cy + dx * sn + dy * cs, z0 + dz)
        hx, hy = sx / 2, sy / 2
        corners = [P(-hx, -hy, 0), P(hx, -hy, 0), P(hx, hy, 0), P(-hx, hy, 0)]
        top = [P(-hx, -hy, sz), P(hx, -hy, sz), P(hx, hy, sz), P(-hx, hy, sz)]
        for i in range(4):
            j = (i + 1) % 4
            wdt = sx if i % 2 == 0 else sy
            u = max(0.35, wdt / 24.0 * uv_scale); vv = max(0.35, sz / 48.0 * uv_scale)
            self.quad(corners[i], corners[j], top[j], top[i],
                      uv=((0, 0), (u, 0), (u, vv), (0, vv)), col=col, emis=emis, tex=tex)
        self.quad(top[0], top[1], top[2], top[3],
                  uv=((0, 0), (sx / 18, 0), (sx / 18, sy / 18), (0, sy / 18)),
                  col=roof_col or col, emis=0.0,
                  tex=ROOF if roof_tex is None else roof_tex)
    def save(self, path):
        a = np.array(self.v, np.float32)
        with open(path, "wb") as f:
            f.write(struct.pack("<i", len(a) // 3)); f.write(a.tobytes())
        return len(a) // 3

def ribbon(mesh, pts, width, z, col, tex, uv_rep=0.08, emis=0.0):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * width / 2, dx / ln * width / 2
        mesh.quad((x0 - nx, y0 - ny, z), (x0 + nx, y0 + ny, z),
                  (x1 + nx, y1 + ny, z), (x1 - nx, y1 - ny, z),
                  uv=((0, 0), (1, 0), (1, ln * uv_rep), (0, ln * uv_rep)),
                  col=col, tex=tex, emis=emis)

# ---------------------------------------------------------------- Leonida
def build_leonida():
    d = np.load("/home/hatch/workspace/so-real-leonida/work/leonida.npz")
    bx, by, bw, bd, bh, bgz = d["bx"], d["by"], d["bw"], d["bd"], d["bh"], d["bgz"]
    cx, cy = -650.0, -950.0
    m = Mesh(); r = np.random.default_rng(613)
    # ground: 90m blocks, wet asphalt streets, concrete/grass/plaza blocks
    R = 1150
    for gx in range(int(cx - R), int(cx + R), 45):
        for gy in range(int(cy - R), int(cy + R), 45):
            if math.hypot(gx - cx, gy - cy) > R: continue
            hsh = abs(math.sin(gx * 12.9898 + gy * 78.233) * 43758.5453) % 1
            street = (abs(gx % 180) < 45) or (abs(gy % 180) < 45)
            if street:
                col, tex = (0.42, 0.44, 0.50), ASPHALT      # wet dark asphalt
            elif hsh < 0.45:
                col, tex = (0.62, 0.60, 0.58), CONCRETE
            elif hsh < 0.72:
                col, tex = (0.30, 0.48, 0.28), MUD          # green block
            else:
                col, tex = (0.72, 0.62, 0.52), CONCRETE     # plaza
            m.quad((gx, gy, -0.15), (gx + 45, gy, -0.15), (gx + 45, gy + 45, -0.15),
                   (gx, gy + 45, -0.15), uv=((0, 0), (6, 0), (6, 6), (0, 6)), col=col, tex=tex)
    # held road ribbons + lane paint
    lines = json.load(open("/home/hatch/workspace/so-real-leonida/work/lines.json"))
    segs = []
    def walk(o):
        if isinstance(o, list):
            if len(o) == 2 and all(isinstance(p, list) and len(p) == 3 and
                                   all(isinstance(c, (int, float)) for c in p) for p in o):
                segs.append(o); return
            for x in o: walk(x)
    walk(lines["roads"])
    nroad = 0
    road_pts = []
    for (x0, y0, z0), (x1, y1, z1) in segs:
        if math.hypot((x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy) > 1050: continue
        ribbon(m, [(x0, y0), (x1, y1)], 11, 0.02, (0.36, 0.38, 0.44), ASPHALT)
        ribbon(m, [(x0, y0), (x1, y1)], 0.35, 0.06, (0.95, 0.85, 0.45), -1, emis=0.12)
        road_pts.append(((x0 + x1) / 2, (y0 + y1) / 2, math.atan2(y1 - y0, x1 - x0)))
        nroad += 1
    # buildings from held footprints
    dist = np.hypot(bx - cx, by - cy)
    idx = np.where(dist < 1080)[0]
    idx = idx[np.argsort(dist[idx])]
    facades = [FACADE_A, FACADE_B, FACADE_C, FACADE_D]
    tints = [(1.0, 0.92, 0.82), (0.85, 0.92, 1.05), (1.05, 0.85, 0.80), (0.9, 0.9, 0.95),
             (1.02, 0.98, 0.88), (0.88, 1.0, 0.92)]
    neon = [(1, 0.25, 0.6), (0.2, 0.9, 1), (1, 0.75, 0.2), (0.6, 0.3, 1), (0.2, 1, 0.6)]
    nb = 0
    for i in idx:
        h = float(max(bh[i], 4)); wdt = float(max(bw[i], 7)); dep = float(max(bd[i], 7))
        z0 = float(min(max(bgz[i], -2), 4))
        tex = facades[int(r.integers(0, 4))] if h > 14 else facades[int(r.integers(0, 4))]
        tint = tints[int(r.integers(0, len(tints)))]
        m.box(float(bx[i]), float(by[i]), z0, wdt, dep, h, col=tint, emis=0.5, tex=tex,
              roof_col=(0.55, 0.52, 0.50))
        nb += 1
        if dist[i] < 620:  # near detail: rooftop plant, water tower, neon sign, awning
            if r.random() < 0.55:
                m.box(float(bx[i]) + r.uniform(-wdt / 4, wdt / 4),
                      float(by[i]) + r.uniform(-dep / 4, dep / 4), z0 + h,
                      r.uniform(3, 7), r.uniform(3, 7), r.uniform(1.5, 3.5),
                      col=(0.6, 0.6, 0.62), tex=CONCRETE)
            if r.random() < 0.30 and h > 18:
                sx = float(bx[i]) + wdt / 2 + 0.4
                c = neon[int(r.integers(0, len(neon)))]
                m.quad((sx, by[i] - dep * 0.3, z0 + h * 0.45), (sx, by[i] + dep * 0.3, z0 + h * 0.45),
                       (sx, by[i] + dep * 0.3, z0 + h * 0.72), (sx, by[i] - dep * 0.3, z0 + h * 0.72),
                       col=c, emis=1.6, tex=-1)
            if r.random() < 0.4:
                m.box(float(bx[i]), float(by[i]) - dep / 2 - 1.6, z0 + 3.2, wdt * 0.8, 3.2, 0.35,
                      col=neon[int(r.integers(0, len(neon)))], emis=0.25, tex=-1, roof_tex=-1)
    # palms + streetlights along held roads (near), puddles
    npalm = nlight = 0
    for (x, y, ang) in road_pts:
        if math.hypot(x - cx, y - cy) > 700: continue
        if r.random() < 0.16:
            px, py = x + math.cos(ang + 1.57) * 8, y + math.sin(ang + 1.57) * 8
            lean = r.uniform(-0.12, 0.12); ph = r.uniform(8, 13)
            m.box(px, py, 0, 0.55, 0.55, ph, col=(0.45, 0.36, 0.28), tex=MUD, roof_tex=-1)
            for k in range(3):
                a = k * math.pi / 3 + r.uniform(0, 0.5)
                dx, dy = math.cos(a) * 4.6, math.sin(a) * 4.6
                m.quad((px - dx, py - dy, ph - 0.4), (px + dx, py + dy, ph - 0.4),
                       (px + dx, py + dy, ph + 3.4), (px - dx, py - dy, ph + 3.4),
                       col=(0.9, 1.0, 0.9), tex=FROND)
            npalm += 1
        if r.random() < 0.20:
            px, py = x + math.cos(ang - 1.57) * 6.5, y + math.sin(ang - 1.57) * 6.5
            m.box(px, py, 0, 0.28, 0.28, 7.5, col=(0.25, 0.26, 0.3), tex=-1, roof_tex=-1)
            m.box(px, py, 7.5, 0.9, 0.9, 0.5, col=(1.0, 0.82, 0.55), emis=2.2, tex=-1, roof_tex=-1)
            nlight += 1
        if r.random() < 0.30:  # puddle: reflective water disc on wet street
            px, py = x + r.uniform(-3, 3), y + r.uniform(-3, 3); rad = r.uniform(2.5, 6)
            for k in range(8):
                a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
                m.tri((px, py, 0.09), (px + math.cos(a0) * rad, py + math.sin(a0) * rad, 0.09),
                      (px + math.cos(a1) * rad, py + math.sin(a1) * rad, 0.09),
                      uv=((0.5, 0.5), (0.5 + math.cos(a0) * 0.5, 0.5 + math.sin(a0) * 0.5),
                          (0.5 + math.cos(a1) * 0.5, 0.5 + math.sin(a1) * 0.5)),
                      col=(1.25, 1.05, 0.85), emis=0.35, tex=WATER)
    os.makedirs(os.path.join(ROOT, "leonida"), exist_ok=True)
    n = m.save(os.path.join(ROOT, "leonida", "mesh.bin"))
    # road anchors for C traffic/crowd: x y ang
    anchors = [p for p in road_pts if math.hypot(p[0] - cx, p[1] - cy) < 800]
    np.array(anchors, np.float32).tofile(os.path.join(ROOT, "leonida", "roads.bin"))
    print(f"leonida tris={n} buildings={nb} road_segs={nroad} palms={npalm} lights={nlight} anchors={len(anchors)}")

# ---------------------------------------------------------------- terrain
def fbm2(w, h, seed, octs=6, ridged=False):
    out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octs):
        gw, gh = 3 * 2 ** o, 3 * 2 ** o
        g = np.random.default_rng(seed + o * 131).random((gh, gw)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        a = np.asarray(im).astype(np.float32) / 255.0
        if ridged: a = 1 - np.abs(2 * a - 1)
        out += amp * a; tot += amp; amp *= 0.52
    return out / tot

def build_terrain():
    N, SIZE = 150, 1500.0
    xs = np.linspace(-SIZE / 2, SIZE / 2, N)
    base = fbm2(N, N, 7771, 6)
    ridge = fbm2(N, N, 31337, 6, ridged=True)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    # mountains rise to north (+y) and east, lake basin south-west, meadow centre
    north = np.clip((yy / N - 0.45) / 0.55, 0, 1) ** 1.7
    east = np.clip((xx / N - 0.62) / 0.38, 0, 1) ** 2
    lake_d = np.sqrt(((xx / N - 0.30) * 1.15) ** 2 + ((yy / N - 0.30)) ** 2)
    basin = np.clip(1 - lake_d / 0.30, 0, 1) ** 1.5
    hgt = base * 26 + ridge ** 2.2 * (north * 240 + east * 130) + north * 60 - basin * 20 - 4
    hgt = hgt.astype(np.float32)
    moist = fbm2(N, N, 5150, 5)
    m = Mesh(); r = np.random.default_rng(7771)
    def h_at(x, y):
        fx = np.clip((x + SIZE / 2) / SIZE * (N - 1), 0, N - 1.001)
        fy = np.clip((y + SIZE / 2) / SIZE * (N - 1), 0, N - 1.001)
        ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
        return float(hgt[iy, ix] * (1 - tx) * (1 - ty) + hgt[iy, ix + 1] * tx * (1 - ty) +
                     hgt[iy + 1, ix] * (1 - tx) * ty + hgt[iy + 1, ix + 1] * tx * ty)
    def vcol(i, j):
        h = hgt[j, i]; slope = abs(hgt[j, min(i + 1, N - 1)] - h) + abs(hgt[min(j + 1, N - 1), i] - h)
        if h < 0.5: return (0.55, 0.48, 0.34)                      # shore mud/sand
        if h > 95: return (0.95, 0.97, 1.02)                       # snow
        if slope > 7 or h > 58: return (0.52, 0.50, 0.52)          # rock
        g = 0.75 + 0.5 * moist[j, i]
        return (0.30 * g, 0.62 * g, 0.26 * g)                      # meadow grass
    step = SIZE / (N - 1)
    for j in range(N - 1):
        for i in range(N - 1):
            x0, y0 = xs[i], xs[j]
            p = [(x0, y0, hgt[j, i]), (x0 + step, y0, hgt[j, i + 1]),
                 (x0 + step, y0 + step, hgt[j + 1, i + 1]), (x0, y0 + step, hgt[j + 1, i])]
            cols = [vcol(i, j), vcol(i + 1, j), vcol(i + 1, j + 1), vcol(i, j + 1)]
            tex = CONCRETE if min(c[0] for c in cols) > 0.9 else (ROCK if max(c[1] for c in cols) < 0.6 else MUD)
            m.quad(*p, uv=((i * 0.55, j * 0.55), ((i + 1) * 0.55, j * 0.55),
                           ((i + 1) * 0.55, (j + 1) * 0.55), (i * 0.55, (j + 1) * 0.55)),
                   tex=tex, cols=cols)
    # lake water plane (animated in C via WATER tex) + shore foam ring ribbons
    m.quad((-SIZE / 2, -SIZE / 2, 0.0), (SIZE / 2, -SIZE / 2, 0.0),
           (SIZE / 2, SIZE / 2, 0.0), (-SIZE / 2, SIZE / 2, 0.0),
           uv=((0, 0), (13, 0), (13, 13), (0, 13)), col=(0.55, 0.78, 0.88), emis=0.16, tex=WATER)
    # stream from mountains to lake
    pts = []
    for k in range(26):
        u = k / 25
        x = 260 - 560 * u + 90 * math.sin(u * 7); y = 520 - 760 * u
        pts.append((x, y, max(h_at(x, y), 0.4) + 0.35))
    for (x0, y0, z0), (x1, y1, z1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * 3.2, dx / ln * 3.2
        m.quad((x0 - nx, y0 - ny, z0), (x0 + nx, y0 + ny, z0),
               (x1 + nx, y1 + ny, z1), (x1 - nx, y1 - ny, z1),
               uv=((0, 0), (1, 0), (1, 3), (0, 3)), col=(1.1, 1.15, 1.1), emis=0.3, tex=WATER)
    # flora: trees (trunk + canopy alpha crosses), pines on slopes, grass tufts, rocks
    ntree = npine = ngrass = nrock = 0
    for _ in range(2600):
        x, y = r.uniform(-720, 720), r.uniform(-720, 720); h = h_at(x, y)
        if h < 1.2 or h > 92: continue
        pine = h > 34
        if pine and npine > 700: continue
        if not pine and ntree > 650: continue
        th = r.uniform(7, 15) if not pine else r.uniform(10, 19)
        m.box(x, y, h - 0.3, 0.7, 0.7, th * 0.45, col=(0.42, 0.32, 0.24), tex=MUD, roof_tex=-1)
        if pine:
            for lvl in range(3):
                rad = (4.6 - lvl * 1.25) * th / 13; z = h + th * (0.34 + lvl * 0.22)
                for k in range(6):
                    a0, a1 = k * math.pi / 3, (k + 1) * math.pi / 3
                    m.tri((x, y, z + th * 0.30), (x + math.cos(a0) * rad, y + math.sin(a0) * rad, z),
                          (x + math.cos(a1) * rad, y + math.sin(a1) * rad, z),
                          col=(0.16, 0.38, 0.20), tex=-1)
            npine += 1
        else:
            rad = th * r.uniform(0.42, 0.58); zc = h + th * 0.72
            for k in range(3):
                a = k * math.pi / 3 + r.uniform(0, 0.6)
                dx, dy = math.cos(a) * rad, math.sin(a) * rad
                m.quad((x - dx, y - dy, zc - rad * 0.8), (x + dx, y + dy, zc - rad * 0.8),
                       (x + dx, y + dy, zc + rad * 0.85), (x - dx, y - dy, zc + rad * 0.85),
                       col=(0.95, 1.05, 0.95), tex=CANOPY)
            ntree += 1
    for _ in range(2400):
        x, y = r.uniform(-560, 560), r.uniform(-560, 560); h = h_at(x, y)
        if h < 0.8 or h > 40: continue
        s = r.uniform(1.6, 3.4)
        for k in range(2):
            a = k * math.pi / 2 + r.uniform(0, 0.8)
            dx, dy = math.cos(a) * s, math.sin(a) * s
            m.quad((x - dx, y - dy, h), (x + dx, y + dy, h),
                   (x + dx, y + dy, h + s * 1.15), (x - dx, y - dy, h + s * 1.15),
                   col=(1, 1, 1), tex=GRASS)
        ngrass += 1
        if ngrass > 900: break
    for _ in range(320):
        x, y = r.uniform(-700, 700), r.uniform(-700, 700); h = h_at(x, y)
        if h < 0.2: continue
        s = r.uniform(1.2, 5.5)
        m.box(x, y, h - s * 0.3, s, s * r.uniform(0.7, 1.3), s * 0.8,
              col=(0.62, 0.60, 0.60), tex=ROCK, yaw=r.uniform(0, 3))
        nrock += 1
    os.makedirs(os.path.join(ROOT, "terrain"), exist_ok=True)
    n = m.save(os.path.join(ROOT, "terrain", "mesh.bin"))
    np.save(os.path.join(ROOT, "terrain", "height.npy"), hgt)
    print(f"terrain tris={n} trees={ntree} pines={npine} grass={ngrass} rocks={nrock} "
          f"hmax={hgt.max():.0f} lake_hmin={hgt.min():.1f}")

# ---------------------------------------------------------------- ship
def build_ship():
    g = json.load(open("/home/hatch/workspace/god-molecule-pulls/ship/hero-4060b-spaceship/"
                       "spaceship_core.gltf"))
    buf = open("/home/hatch/workspace/god-molecule-pulls/ship/hero-4060b-spaceship/"
               "spaceship.bin", "rb").read()
    def accessor(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        arr = np.frombuffer(buf, dt, a["count"] * ncomp, off).reshape(a["count"], ncomp)
        return arr
    mat_col = {"RoughAluminium": (1.25, 1.30, 1.38), "RoughSteel": (0.92, 0.98, 1.08),
               "DarkPlastic": (0.16, 0.17, 0.20), "PinkLeather": (0.85, 0.45, 0.55),
               "Leather": (0.45, 0.30, 0.20), "RedLeather": (0.62, 0.16, 0.16),
               "BrightPinkLeather": (0.95, 0.35, 0.60), "Glass": (0.45, 0.75, 0.95),
               "DarkRubber": (0.10, 0.10, 0.11), "Black": (0.08, 0.08, 0.09)}
    tris = []  # pos(3,3) uv(3,2) col emis tex
    src_tris = 0
    for node in g["nodes"]:
        if "mesh" not in node: continue
        if any(s in node["name"] for s in ("Backdrop", "diffuse", "Black")): continue
        for p in g["meshes"][node["mesh"]]["primitives"]:
            pos = accessor(p["attributes"]["POSITION"]).astype(np.float64)
            uv = accessor(p["attributes"]["TEXCOORD_0"]).astype(np.float64) \
                if "TEXCOORD_0" in p["attributes"] else np.zeros((len(pos), 2))
            idx = accessor(p["indices"]).reshape(-1).astype(np.int64)
            mat = g["materials"][p["material"]]["name"] if "material" in p else "RoughSteel"
            col = mat_col.get(mat, (0.7, 0.7, 0.7))
            emis = 0.55 if mat == "Glass" else 0.0
            tex = METAL if mat in ("RoughAluminium", "RoughSteel") else -1
            src_tris += len(idx) // 3
            tris.append((pos[idx].reshape(-1, 3, 3), uv[idx].reshape(-1, 3, 2), col, emis, tex))
    # vertex-cluster decimation: snap verts to grid, drop degenerate/dup tris
    CELL = 0.016
    out = Mesh(); kept = 0
    for pos, uv, col, emis, tex in tris:
        snapped = np.round(pos / CELL) * CELL
        area2 = np.linalg.norm(np.cross(snapped[:, 1] - snapped[:, 0],
                                        snapped[:, 2] - snapped[:, 0]), axis=1)
        keep = area2 > 1e-7
        # dedup identical snapped tris within primitive
        key = np.round(snapped / CELL).astype(np.int64)
        key2 = np.sort(key.reshape(len(key), 9), axis=1)
        _, first = np.unique(key2, axis=0, return_index=True)
        sel = np.zeros(len(pos), bool); sel[first] = True
        keep &= sel
        for t in np.where(keep)[0]:
            # glTF y-up -> world z-up, scale x2.4, centre
            pts = []
            for v in snapped[t]:
                pts.append((v[0] * 2.4, -v[2] * 2.4, (v[1] - 0.70) * 2.4))
            uvs = tuple((float(uv[t][i][0] * 3), float(uv[t][i][1] * 3)) for i in range(3))
            out.tri(*pts, uv=uvs, col=col, emis=emis, tex=tex)
            kept += 1
    os.makedirs(os.path.join(ROOT, "ship"), exist_ok=True)
    n = out.save(os.path.join(ROOT, "ship", "ship.bin"))
    print(f"ship src_tris={src_tris} decimated_tris={n} cell={CELL}")
    # environment: planet sphere + atmosphere shell + star points as tiny quads
    m = Mesh(); r = np.random.default_rng(42)
    C = (0.0, 680.0, -540.0); R = 430.0
    NU, NV = 72, 44
    for j in range(NV):
        for i in range(NU):
            def P(i, j):
                th = i / NU * 2 * math.pi; ph = j / NV * math.pi
                px = R * math.sin(ph) * math.cos(th)
                py = R * math.sin(ph) * math.sin(th)
                pz = R * math.cos(ph)
                tilt = 0.55
                return (C[0] + px, C[1] + py * math.cos(tilt) - pz * math.sin(tilt),
                        C[2] + py * math.sin(tilt) + pz * math.cos(tilt)), (i / NU, 1 - j / NV)
            (a, ua), (b, ub) = P(i, j), P(i + 1, j)
            (c, uc), (d, ud) = P(i + 1, j + 1), P(i, j + 1)
            m.quad(a, b, c, d, uv=(ua, ub, uc, ud), col=(1.05, 1.05, 1.05), emis=0.52, tex=PLANET)
    # atmosphere rim shell (additive tex glow, limb-weighted by vertex colour)
    for j in range(0, NV, 2):
        for i in range(0, NU, 2):
            def P(i, j):
                th = i / NU * 2 * math.pi; ph = j / NV * math.pi
                rr = R * 1.035
                return (C[0] + rr * math.sin(ph) * math.cos(th),
                        C[1] + rr * math.sin(ph) * math.sin(th),
                        C[2] + rr * math.cos(ph))
            m.quad(P(i, j), P(i + 2, j), P(i + 2, j + 2), P(i, j + 2),
                   col=(0.10, 0.22, 0.42), emis=0.16, tex=100 + GLOW)
    for _ in range(900):  # stars on far shell
        th, ph = r.uniform(0, 2 * math.pi), math.acos(r.uniform(-1, 1))
        rr = 900.0; s = r.uniform(0.7, 2.2)
        x = rr * math.sin(ph) * math.cos(th); y = rr * math.sin(ph) * math.sin(th)
        z = rr * math.cos(ph)
        b = r.uniform(0.4, 1.0)
        m.quad((x - s, y, z - s), (x + s, y, z - s), (x + s, y, z + s), (x - s, y, z + s),
               col=(b, b, b * 1.05), emis=1.0, tex=100 + GLOW)
    n2 = m.save(os.path.join(ROOT, "ship", "mesh.bin"))
    print(f"ship env tris={n2} planet R={R} centre={C}")

if __name__ == "__main__":
    build_textures(); print("textures", NTEX)
    build_leonida(); build_terrain(); build_ship()
