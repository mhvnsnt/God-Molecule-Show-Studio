"""Animated background scenes for God Molecule layers + planet fly-through.

Every beat gets its own seeded world; no background plate is reused between
beats. Scenes return float RGB 854x480. `trippy` applies the Xavier/
Archangel non-canon colour treatment (slow hue rotation + saturation) used
only where the owner asked for random/trippy colour in the combined
GTA-class + NMS-class world; it is labelled non-canon in the registry.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import planetgen as pg
from planetgen import W, H, smooth, hexcol

def hue_shift(img, deg, sat=1.0):
    """Cheap hue rotation in YIQ space."""
    a = math.radians(deg)
    m = np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]])
    minv = np.linalg.inv(m)
    rot = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    mat = (minv @ rot @ m).astype(np.float32)
    out = img @ mat.T
    if sat != 1.0:
        lum = out @ np.array([0.299, 0.587, 0.114], np.float32)
        out = lum[..., None] + (out - lum[..., None]) * sat
    return np.clip(out, 0, 1)


def glow_sprite(r, color, alpha=255):
    s = r * 2 + 1
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / max(r, 1)
    a = np.clip(1 - d, 0, 1) ** 1.8
    rgba = np.zeros((s, s, 4), np.uint8)
    rgba[..., :3] = (np.array(color) * 255).astype(np.uint8)
    rgba[..., 3] = (a * alpha).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def paste_glow(im, x, y, r, color, alpha=200):
    spr = glow_sprite(int(r), color, alpha)
    im.alpha_composite(spr, (int(x - r), int(y - r)))



def post_grade(img, sun_xy=(0.8, 0.3), rays=0.45, bloom=0.32, exposure=1.12):
    """Lighting pass: hemisphere bounce tint, radial god rays from the sun
    position, threshold bloom, ACES filmic tone mapping. Input/output float
    RGB 0..1 (values may exceed 1 before ACES)."""
    img = img.astype(np.float32).copy()
    # hemisphere bounce: cool sky from above, warm ground bounce from below
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    hemi = (np.array([0.98, 1.0, 1.05], np.float32) * (1 - yy)
            + np.array([1.06, 1.0, 0.94], np.float32) * yy)
    img *= hemi
    # bright pass at half res for bloom + god rays
    small = np.asarray(Image.fromarray(pg.to_uint8(np.clip(img, 0, 1)))
                       .resize((W // 2, H // 2), Image.BILINEAR)).astype(np.float32) / 255.0
    bright = np.clip(small - 0.62, 0, 1) ** 1.5 * 2.2
    if bloom > 0:
        bl = Image.fromarray(pg.to_uint8(np.clip(bright, 0, 1))).filter(
            ImageFilter.GaussianBlur(6))
        bl = bl.resize((W, H), Image.BILINEAR)
        img += (np.asarray(bl).astype(np.float32) / 255.0) * bloom
    if rays > 0:
        # radial zoom blur of bright pass toward sun: light shafts
        acc = np.zeros_like(bright)
        bimg = Image.fromarray(pg.to_uint8(np.clip(bright, 0, 1)))
        sx, sy = sun_xy[0] * (W // 2), sun_xy[1] * (H // 2)
        decay = 1.0
        for i in range(12):
            k = 0.94 ** i
            # output px -> input px sampled closer to sun each step
            a = k; c = sx * (1 - k); f = sy * (1 - k)
            warped = bimg.transform((W // 2, H // 2), Image.AFFINE, (a, 0, c, 0, a, f),
                                    resample=Image.BILINEAR)
            acc += (np.asarray(warped).astype(np.float32) / 255.0) * decay
            decay *= 0.82
        acc /= 6.0
        ray_img = Image.fromarray(pg.to_uint8(np.clip(acc, 0, 1))).resize(
            (W, H), Image.BILINEAR)
        img += (np.asarray(ray_img).astype(np.float32) / 255.0) * rays \
            * np.array([1.0, 0.88, 0.70], np.float32)
    # ACES filmic
    x = img * exposure
    img = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    img = lum[..., None] + (img - lum[..., None]) * 1.22  # saturation restore
    return np.clip(img, 0, 1)


def paste_ship(im, x, y, size, bank, t):
    """Hero ship with engine trail: fading glow puffs behind the nacelles,
    then the detailed ship_sprite2 with banking and nav lights."""
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(14, 0, -1):
        u = i / 14.0
        tx = x - size * 0.42 - i * size * 0.042
        ty = y + size * 0.02 + math.sin(t * 3.0 - i * 0.55) * size * 0.012
        r = size * (0.016 + 0.034 * u)
        a = int(72 * (1 - u) ** 1.6)
        d.ellipse([tx - r, ty - r * 0.5, tx + r, ty + r * 0.5],
                  fill=(120, 210, 255, a))
    spr = pg.hero_ship_sprite(size, bank=bank, t=t)
    im.alpha_composite(spr, (int(x - spr.size[0] / 2), int(y - spr.size[1] / 2)))
    return im


# ---------------------------------------------------------------- micro worlds
class Micro:
    """Atoms / neurons / cells / brain-network plates with moving pulses."""

    def __init__(self, kind, seed, palette, bg_top, bg_bot):
        self.kind = kind; self.seed = seed
        rng = np.random.default_rng(seed)
        self.palette = [hexcol(c) for c in palette]
        plate = pg.sky_plate(None, 1280, 720, seed_off=seed, nebula=0.9, sun_xy=(0.82, 0.22))
        # re-tint sky to beat colours
        yy = np.linspace(0, 1, 720, dtype=np.float32)[:, None, None]
        tint = hexcol(bg_top)[None, None, :] * (1 - yy) + hexcol(bg_bot)[None, None, :] * yy
        plate = np.clip(plate * 0.45 + tint * 0.75, 0, 1)
        plate += pg.splat_layer(1280, 720, seed * 3 + 1, self.palette, n=240, rmax=120, alpha=0.15)
        self.plate = np.clip(plate, 0, 1)
        im = Image.fromarray(pg.to_uint8(self.plate)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        self.nodes = []
        self.edges = []
        if kind == "atoms":
            # molecule clusters: nucleus + orbiting electrons, bonds between clusters
            centres = [(rng.uniform(0.08, 0.94) * 1280, rng.uniform(0.10, 0.90) * 720,
                        rng.uniform(42, 96)) for _ in range(15)]
            self.centres = centres
            overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(overlay, "RGBA")
            for i in range(len(centres) - 1):
                if rng.random() < 0.8:
                    d.line([centres[i][:2], centres[i + 1][:2]],
                           fill=tuple(int(v * 255) for v in self.palette[1]) + (42,), width=2)
            for (x, y, r) in centres:
                for k in range(7):
                    a = rng.uniform(0, 6.28); rr = r * rng.uniform(0.15, 0.55)
                    paste_glow(im, x + math.cos(a) * rr, y + math.sin(a) * rr,
                               rng.uniform(13, 28), self.palette[k % len(self.palette)], 225)
                paste_glow(im, x, y, r * 0.5, self.palette[0], 120)
        elif kind in ("neurons", "brain"):
            n = 40 if kind == "neurons" else 48
            pts = [(rng.uniform(0.16, 0.86) * 1280, rng.uniform(0.16, 0.84) * 720) for _ in range(n)]
            self.nodes = pts
            for i, p in enumerate(pts):
                dists = sorted(range(n), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)
                for j in dists[1:4]:
                    if rng.random() < 0.75:
                        self.edges.append((i, j))
                        # dendrite: jittered polyline
                        seg = [p]
                        for s_ in range(1, 5):
                            u = s_ / 5
                            seg.append((p[0] + (pts[j][0] - p[0]) * u + rng.normal(0, 16),
                                        p[1] + (pts[j][1] - p[1]) * u + rng.normal(0, 16)))
                        seg.append(pts[j])
                        d.line(seg, fill=tuple(int(v * 255) for v in self.palette[1]) + (80,), width=2)
            for i, (x, y) in enumerate(pts):
                paste_glow(im, x, y, rng.uniform(26, 52), self.palette[i % len(self.palette)], 190)
                paste_glow(im, x, y, 7, np.array([1, 1, 1.]), 235)
        elif kind == "cells":
            overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(overlay, "RGBA")
            for i in range(46):
                x, y = rng.uniform(0, 1280), rng.uniform(0, 720)
                r = rng.uniform(34, 105)
                c = self.palette[i % len(self.palette)]
                d.ellipse([x - r, y - r * 0.82, x + r, y + r * 0.82],
                          fill=tuple(int(v * 255) for v in c) + (24,),
                          outline=tuple(int(v * 255) for v in np.clip(c * 1.5, 0, 1)) + (105,), width=2)
                paste_glow(overlay, x + rng.normal(0, r * 0.3), y + rng.normal(0, r * 0.25),
                           r * 0.30, np.clip(c * 1.4, 0, 1), 130)  # nucleus
                for k in range(6):
                    paste_glow(overlay, x + rng.normal(0, r * 0.55), y + rng.normal(0, r * 0.45),
                               rng.uniform(5, 13), self.palette[(i + k) % len(self.palette)], 180)
        if kind in ("cells", "atoms"):
            im.alpha_composite(overlay)
            if kind == "cells":
                im = im.filter(ImageFilter.GaussianBlur(1.1))
        self.plate = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
        self.pulses = [(int(rng.integers(0, max(1, len(self.edges)))),
                        float(rng.uniform(0, 1)), float(rng.uniform(0.25, 0.7)))
                       for _ in range(46)] if self.edges else []
        self.floaters = [(float(rng.uniform(0, W)), float(rng.uniform(0, H)),
                          float(rng.uniform(2, 7)), float(rng.uniform(0, 6.28)),
                          int(rng.integers(0, len(self.palette)))) for _ in range(70)]

    def frame(self, t, dur):
        u = t / max(dur, 0.01)
        img = pg.pan_zoom(self.plate, u, pan=(0.035, 0.02), zoom=0.10)
        im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
        # map plate coords -> screen approx for pulses (plate window ~0.72)
        def map_pt(p):
            return ((p[0] / 1280 - 0.14) / 0.72 * W, (p[1] / 720 - 0.14) / 0.72 * H)
        if self.kind == "atoms":
            for ci, (x, y, r) in enumerate(self.centres):
                sx, sy = map_pt((x, y))
                for k in range(3):
                    a = t * (0.7 + 0.23 * k) + ci * 1.7 + k * 2.1
                    ex = sx + math.cos(a) * r * 1.15; ey = sy + math.sin(a) * r * 0.5
                    paste_glow(im, ex, ey, 8, self.palette[(ci + k) % len(self.palette)], 235)
        for (ei, ph, sp) in self.pulses:
            if ei >= len(self.edges):
                continue
            a, b = self.edges[ei]
            u2 = (ph + t * sp) % 1.0
            pa, pb = map_pt(self.nodes[a]), map_pt(self.nodes[b])
            x = pa[0] + (pb[0] - pa[0]) * u2; y = pa[1] + (pb[1] - pa[1]) * u2
            paste_glow(im, x, y, 9, np.array([0.75, 0.92, 1.0]), 235)
            paste_glow(im, x, y, 3.5, np.array([1, 1, 1.]), 255)
        for (x, y, r, ph, ci) in self.floaters:
            fx = (x + t * 9 * math.sin(ph)) % W
            fy = (y - t * 6 + math.sin(t * 0.7 + ph) * 8) % H
            paste_glow(im, fx, fy, r, self.palette[ci], 130)
        return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0


# ---------------------------------------------------------------- orbital / horizon
class Orbital:
    def __init__(self, spec, cx=590, cy=245, r=185, network=False, ship=False):
        self.spec = spec; self.cx, self.cy, self.r = cx, cy, r
        self.network = network; self.ship = ship
        dark = dict(spec); dark["pal"] = dict(spec["pal"])
        dark["pal"]["sky_top"] = hexcol("#05081c"); dark["pal"]["sky_hor"] = hexcol("#16264e")
        self.sky = pg.sky_plate(dark, 1280, 720, seed_off=spec["seed"] % 97, nebula=0.55,
                                sun_xy=(0.13, 0.16))
        self.disc = pg.Disc(spec, cx, cy, r)
        rng = np.random.default_rng(spec["seed"] * 41)
        self.moons = []
        for i in range(spec["moons"]):
            ms = pg.planet_spec(spec["seed"] * 100 + i * 7 + 3, family="frost")
            ms["ring"] = False
            self.moons.append((pg.Disc(ms, 0, 0, 26 + i * 14), rng.uniform(0, 6.28),
                               300 + i * 90, rng.uniform(0.05, 0.11)))
        self.net_pts = [(rng.uniform(0.05, 0.97) * W, rng.uniform(0.07, 0.9) * H)
                        for _ in range(30)] if network else []

    def frame(self, t, dur, zoom=0.0):
        u = t / max(dur, 0.01)
        img = pg.pan_zoom(self.sky, u, pan=(0.02, 0.008), zoom=0.03)
        # moons behind/in front by phase
        for disc, ph, orb, sp in self.moons:
            a = ph + t * sp
            disc.cx = self.cx + math.cos(a) * orb
            disc.cy = self.cy + math.sin(a) * orb * 0.42
            disc.box = (int(disc.cx - disc.r * 1.35), int(disc.cy - disc.r * 1.35),
                        int(disc.cx + disc.r * 1.35), int(disc.cy + disc.r * 1.35))
            # geometry was built for old centre: rebuild cheap via offset trick
            disc = _shift_disc(disc)
            disc.render(img, rot=t * 0.02, sun=(-0.6, 0.35, 0.72), ring=False)
        r = self.r * (1 + zoom * u)
        if abs(r - self.disc.r) > 2:
            self.disc = pg.Disc(self.spec, self.cx, self.cy, r)
            self.disc.alb, self.disc.height, self.disc.water = _cached_tex(self.spec)
            self.disc.cloud = pg.cloud_texture(self.spec)
        self.disc.render(img, rot=0.35 + t * 0.045, sun=(-0.6, 0.35, 0.72))
        if self.network:
            im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
            d = ImageDraw.Draw(im, "RGBA")
            pts = self.net_pts
            for i, p in enumerate(pts):
                for j in range(i + 1, len(pts)):
                    dd = math.hypot(pts[j][0] - p[0], pts[j][1] - p[1])
                    if dd < 150:
                        a = int(55 * (1 - dd / 150) * (0.6 + 0.4 * math.sin(t * 2 + i)))
                        d.line([p, pts[j]], fill=(140, 220, 255, max(0, a)), width=1)
            for i, p in enumerate(pts):
                paste_glow(im, p[0], p[1], 5 + 2 * math.sin(t * 3 + i * 1.3),
                           np.array([0.65, 0.9, 1.0]), 220)
            img = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
        if self.ship:
            im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
            sx = W * (0.16 + 0.62 * u); sy = H * 0.30 + math.sin(t * 0.8) * 14 - u * 30
            paste_ship(im, sx, sy, 330, bank=math.sin(t * 0.6) * 9, t=t)
            img = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
        return np.clip(img, 0, 1)


_TEXCACHE = {}
def _cached_tex(spec):
    k = spec["seed"]
    if k not in _TEXCACHE:
        _TEXCACHE[k] = pg.planet_texture(spec)
    return _TEXCACHE[k]


def _shift_disc(disc):
    """Rebuild disc geometry for its current centre (texture kept)."""
    alb, hgt, wat, cloud = disc.alb, disc.height, disc.water, disc.cloud
    nd = pg.Disc.__new__(pg.Disc)
    nd.spec, nd.cx, nd.cy, nd.r = disc.spec, disc.cx, disc.cy, disc.r
    nd.alb, nd.height, nd.water, nd.cloud = alb, hgt, wat, cloud
    x0, x1 = int(nd.cx - nd.r * 1.35), int(nd.cx + nd.r * 1.35)
    y0, y1 = int(nd.cy - nd.r * 1.35), int(nd.cy + nd.r * 1.35)
    nd.box = (x0, y0, x1, y1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx = (xx - nd.cx) / nd.r; ny = (nd.cy - yy) / nd.r
    nd.d2 = nx * nx + ny * ny
    nz = np.sqrt(np.clip(1 - nd.d2, 0, 1))
    nd.n = np.stack([nx, ny, nz], -1)
    nd.lat = np.arcsin(np.clip(ny, -1, 1))
    nd.lon = np.arctan2(nx, np.maximum(nz, 1e-4))
    nd.inside = nd.d2 <= 1.0
    return nd


class Horizon:
    """Planet limb sunrise: huge disc low in frame + atmosphere band."""
    def __init__(self, spec):
        self.spec = spec
        self.sky = pg.sky_plate(spec, 1280, 720, seed_off=55, nebula=0.35, sun_xy=(0.72, 0.52))
        self.disc = pg.Disc(spec, 620, 780, 560)

    def frame(self, t, dur):
        u = t / max(dur, 0.01)
        img = pg.pan_zoom(self.sky, u, pan=(0.015, -0.01), zoom=0.04)
        self.disc.cy = 800 - 90 * smooth(u)
        d = _shift_disc(self.disc)
        d.render(img, rot=0.8 + t * 0.012, sun=(0.55, 0.28, 0.79), ring=False)
        return np.clip(img, 0, 1)


class TitleScene:
    def __init__(self, spec):
        self.orb = Orbital(spec, cx=600, cy=235, r=150)
        self.spec = spec

    def frame(self, t, dur):
        img = self.orb.frame(t, dur)
        im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        a = int(255 * smooth((t - 0.7) / 1.4))
        if a > 0:
            d.text((64, 168), "GOD", font=pg.font(64), fill=(255, 240, 214, a))
            d.text((64, 238), "MOLECULE", font=pg.font(64), fill=(255, 240, 214, a))
            d.text((68, 322), "L A Y E R S", font=pg.font(30), fill=(170, 225, 255, a))
        return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0


def discovery_card(img, spec, t, sub=""):
    """NMS-style planet discovery HUD card (machinima / in-game feel)."""
    if t < 0.4:
        return img
    a = smooth((t - 0.4) / 0.7) * (1 - smooth((t - 4.6) / 0.8))
    if a <= 0:
        return img
    im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    x, y, w, h = 36, H - 118, 330, 82
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(8, 16, 26, int(165 * a)),
                        outline=(150, 220, 255, int(190 * a)), width=2)
    d.text((x + 16, y + 10), spec["name"].upper(), font=pg.font(26),
           fill=(240, 250, 255, int(255 * a)))
    info = sub or f"{spec['family'].replace('_', ' ')}  ·  seed {spec['seed']}  ·  {spec['flora_kind']} flora"
    d.text((x + 16, y + 46), info, font=pg.font(17, bold=False),
           fill=(170, 220, 240, int(235 * a)))
    return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0


# ---------------------------------------------------------------- held Leonida city
# Lane D textured upgrade: original PBR facade/storefront maps (tex/)
import os as _os
_TEXD=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),"tex")
_FAC=[Image.open(_os.path.join(_TEXD,f"facade_{c}_diff.jpg")).convert("RGB") for c in "abc"]
_STORE=Image.open(_os.path.join(_TEXD,"store_diff.jpg")).convert("RGB")
_TCACHE={}
def _fac_tex(variant,w,h,bright):
    w=max(2,int(w)); h=max(2,int(h)); key=(variant,(w+15)//16*16,(h+15)//16*16,round(bright,2))
    if key not in _TCACHE:
        # tile facade so windows stay ~3m: source tile = 24m x 30m, crop by aspect
        src=_FAC[variant%3]
        reps=max(1,int(round(h/max(w,1)*0.8)))
        bw,bh=key[1],key[2]; tile=src.resize((max(2,bw),max(2,bh//reps)),Image.LANCZOS)
        im=Image.new("RGB",(max(2,key[1]),max(2,key[2])))
        for r_ in range(reps+1): im.paste(tile,(0,r_*tile.size[1]))
        arr=np.asarray(im).astype(np.float32)*bright
        _TCACHE[key]=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
    return _TCACHE[key].crop((0,0,w,h))
class LeonidaCity:
    """GTA-class textured city flyover built from HELD extracted layout data:
    ~/workspace/so-real-leonida/work/leonida.npz (40,750 building footprints
    with heights/ground-z + terrain grid) and lines.json (coast/roads).
    Buildings are extruded boxes shaded with window-grid facade shading and
    sunset grade; ground is asphalt/concrete/water textured. This is held
    layout/catalogue data only -- no GTA meshes or textures are held or used.
    Machinima feel: low aerial camera, discovery-style HUD optional.
    """
    NPZ = "/home/hatch/workspace/so-real-leonida/work/leonida.npz"

    def __init__(self, centre=(-600.0, -900.0), sunset=True):
        d = np.load(self.NPZ)
        self.bx, self.by = d["bx"], d["by"]
        self.bw, self.bd, self.bh, self.bgz = d["bw"], d["bd"], d["bh"], d["bgz"]
        self.centre = centre
        spec = pg.planet_spec(613, "savanna")
        if sunset:
            spec["pal"]["sky_top"] = hexcol("#141a42")
            spec["pal"]["sky_hor"] = hexcol("#ff9a56")
        self.sky = pg.sky_plate(spec, 1280, 720, seed_off=613, nebula=0.12,
                                sun_xy=(0.80, 0.40))
        rng = np.random.default_rng(613)
        self.tint = rng.uniform(0.72, 1.12, (len(self.bx), 3)).astype(np.float32)
        warm = np.array([1.05, 0.92, 0.80], np.float32)
        self.tint *= warm
        # window lit fraction per building
        self.lit = rng.uniform(0.15, 0.85, len(self.bx)).astype(np.float32)
        self.style = rng.integers(0, 5, len(self.bx))       # facade family
        self.roof_kind = rng.integers(0, 4, len(self.bx))   # rooftop detail
        self.gdetail = pg.fbm(512, 512, 613 * 3 + 1, 5, 64, periodic_x=True)
        self.asphalt = pg.load_cc0("asphalt_03")   # held CC0 PBR diffuse
        self.last_cars = 0; self.last_peds = 0
        self.last_drawn = 0; self.last_windows = 0


    def frame(self, t, dur):
        u = t / max(dur, 0.01)
        img = pg.pan_zoom(self.sky, u, pan=(0.02, 0.004), zoom=0.02)
        camx = self.centre[0] - 260 + 520 * u
        camy = self.centre[1] - 620 + 240 * u
        camz = 102 - 26 * u
        horizon = H * 0.47
        focal = 700.0
        yaw = 0.35
        dx = self.bx - camx; dy = self.by - camy
        fwd = dy * math.cos(yaw) + dx * math.sin(yaw)
        right = dx * math.cos(yaw) - dy * math.sin(yaw)
        sel = np.where((fwd > 55) & (fwd < 2100) & (np.abs(right) < fwd * 1.2))[0]
        if len(sel) > 1300:
            sel = sel[np.argsort(fwd[sel])[:1300]]
        order = sel[np.argsort(-fwd[sel])]
        # ---- ground: street grid, block variation, detail grain, haze
        gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
        rows = np.arange(int(horizon), H)
        # exact inverse of building/car projection so drawn streets align
        # with traffic, pedestrians and building bases
        depth = camz * focal / np.maximum(rows - horizon + 4, 1)
        right_g = (gx[int(horizon):] - W / 2) / focal * depth[:, None]
        wx = camx + right_g * math.cos(yaw) + depth[:, None] * math.sin(yaw)
        wy = camy + depth[:, None] * math.cos(yaw) - right_g * math.sin(yaw)
        bx_id = np.floor(wx / 90); by_id = np.floor(wy / 90)
        block_hash = np.abs(np.sin(bx_id * 12.9898 + by_id * 78.233) * 43758.5453) % 1.0
        checker = ((bx_id + by_id) % 2)
        mx = np.mod(wx, 90); my = np.mod(wy, 90)
        street = ((np.abs(mx) < 6) | (np.abs(my) < 6)).astype(np.float32)
        sidewalk = (((np.abs(mx) >= 6) & (np.abs(mx) < 9)) |
                    ((np.abs(my) >= 6) & (np.abs(my) < 9))).astype(np.float32)
        lane = (((np.abs(mx) < 0.7) & (np.mod(wy, 14) < 6)) |
                ((np.abs(my) < 0.7) & (np.mod(wx, 14) < 6))).astype(np.float32)
        # block land use: concrete / parking / green / plaza by hash
        base = np.zeros(wx.shape + (3,), np.float32)
        for lo, hi, col in [(0.0, 0.45, (0.30, 0.30, 0.33)), (0.45, 0.65, (0.24, 0.24, 0.27)),
                            (0.65, 0.85, (0.15, 0.25, 0.15)), (0.85, 1.01, (0.42, 0.38, 0.34))]:
            m = (block_hash >= lo) & (block_hash < hi)
            base[m] = col
        base *= (0.92 + 0.14 * checker[..., None])
        dh, dw = self.gdetail.shape
        det = pg.sample_bilinear(self.gdetail, np.mod(wx * 0.55, 1.0) * (dw - 1),
                                 np.mod(wy * 0.55, 1.0) * (dh - 1))
        det2 = pg.sample_bilinear(self.gdetail, np.mod(wx * 3.1 + 0.4, 1.0) * (dw - 1),
                                  np.mod(wy * 3.1 + 0.2, 1.0) * (dh - 1))
        near = np.clip(1.1 - depth / 700.0, 0, 1)[:, None]
        base *= ((0.80 + 0.40 * det) * (1 - 0.18 * near + 0.36 * near * det2))[..., None]
        # wet reflective streets: CC0 asphalt diffuse, darkened wet, puddle
        # mirror patches from detail noise, sunset sheen band toward sun
        if self.asphalt is not None:
            ah, aw = self.asphalt.shape[:2]
            asp = pg.sample_bilinear(self.asphalt, np.mod(wx * 0.22, 1.0) * (aw - 1),
                                     np.mod(wy * 0.22, 1.0) * (ah - 1))
            asp2 = pg.sample_bilinear(self.asphalt, np.mod(wx * 1.4 + 0.5, 1.0) * (aw - 1),
                                      np.mod(wy * 1.4 + 0.25, 1.0) * (ah - 1))
            wet_asp = np.clip(asp * 0.62 + asp2 * 0.30, 0, 1) * np.array([0.92, 0.94, 1.05])
        else:
            wet_asp = np.full_like(base, 0.16)
        puddle = np.clip((det - 0.58) * 3.2, 0, 1) * street
        sun_band = np.exp(-((gx[int(horizon):] / W - 0.80) ** 2) / 0.05)
        wet_asp = wet_asp + puddle[..., None] * np.array([0.55, 0.42, 0.38]) \
            + (street * sun_band * near)[..., None] * np.array([0.38, 0.24, 0.13])
        base = base * (1 - street[..., None]) + wet_asp * street[..., None]
        base = base * (1 - sidewalk[..., None] * 0.5) + np.array([0.48, 0.46, 0.44]) * sidewalk[..., None] * 0.5
        base += lane[..., None] * np.array([0.55, 0.50, 0.30]) * near[..., None]
        fog = np.clip(1 - depth / 2400.0, 0, 1)[:, None]
        haze_col = np.array([0.96, 0.68, 0.47], np.float32)
        base = base * (0.30 + 0.70 * fog[..., None]) + haze_col * (1 - fog[..., None]) * 0.62
        img[int(horizon):] = np.clip(base, 0, 1)
        im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        # ---- streetlights + traffic light trails on the road grid
        def project(px, py, pz=0.0):
            ddx, ddy = px - camx, py - camy
            f = ddy * math.cos(yaw) + ddx * math.sin(yaw)
            r = ddx * math.cos(yaw) - ddy * math.sin(yaw)
            if f < 60 or f > 1600:
                return None
            return (W / 2 + r / f * focal, horizon + (camz - pz) / f * focal, f)
        gx0 = int((camx - 700) // 90) * 90; gy0 = int((camy - 100) // 90) * 90
        lights = 0
        for road_x in range(gx0, gx0 + 1500, 90):
            for step in range(0, 1500, 45):
                pr = project(road_x + 8, gy0 + step, 7)
                if pr and 0 < pr[0] < W and horizon < pr[1] < H and lights < 340:
                    r = max(1.0, 900.0 / pr[2])
                    d.ellipse([pr[0] - r, pr[1] - r, pr[0] + r, pr[1] + r],
                              fill=(255, 206, 140, 200))
                    # wet street reflection streak below lamp
                    d.line([pr[0], pr[1] + r, pr[0], pr[1] + r * 7],
                           fill=(255, 190, 120, 70), width=max(1, int(r * 0.8)))
                    lights += 1
        # ---- traffic: car bodies with headlights/taillights on road grid,
        # wet-road light pools and reflection streaks under each car
        car_cols = [(196, 52, 48), (52, 92, 168), (225, 228, 232), (38, 40, 46),
                    (240, 178, 60), (70, 160, 140), (150, 60, 150), (210, 120, 50)]
        cars = []
        for car in range(110):
            ew = car % 3 == 2                      # some east-west traffic
            road = gx0 + (car * 37 % 16) * 90
            lane_off = 3.4 if car % 2 else -3.4
            speed = (20 + (car % 5) * 7) * (1 if car % 2 else -1)
            along = ((car * 173.0 + t * speed) % 1500)
            if ew:
                px, py = gx0 + along, gy0 + (car * 53 % 16) * 90 + lane_off
            else:
                px, py = road + lane_off, gy0 + along
            pr = project(px, py, 0)
            if pr and 0 < pr[0] < W and horizon < pr[1] < H + 30 and pr[2] < 1150:
                cars.append((pr[2], pr[0], pr[1], car, ew))
        self.last_cars = len(cars)
        for f_c, sx_c, sy_c, car, ew in sorted(cars, key=lambda c: -c[0]):
            L = max(3.0, 4.6 / f_c * focal)        # car length px
            Wd = L * 0.46; Ht = L * 0.30
            col = car_cols[car % len(car_cols)]
            dark = tuple(int(v * 0.55) for v in col)
            lite = tuple(min(255, int(v * 1.25)) for v in col)
            # wet reflection streak + headlight pool on road
            d.polygon([(sx_c - Wd * 0.5, sy_c), (sx_c + Wd * 0.5, sy_c),
                       (sx_c + Wd * 0.34, sy_c + Ht * 1.15), (sx_c - Wd * 0.34, sy_c + Ht * 1.15)],
                      fill=col + (52,))
            toward = car % 2 == 0                  # half approach camera
            if toward:
                d.ellipse([sx_c - Wd * 0.85, sy_c - Ht * 0.1, sx_c + Wd * 0.85, sy_c + Ht * 0.75],
                          fill=(255, 236, 190, 64))
            # body: side + top + cabin + wheels
            d.polygon([(sx_c - Wd / 2, sy_c - Ht * 0.55), (sx_c + Wd / 2, sy_c - Ht * 0.55),
                       (sx_c + Wd / 2, sy_c), (sx_c - Wd / 2, sy_c)], fill=dark + (255,))
            d.polygon([(sx_c - Wd / 2, sy_c - Ht * 0.55), (sx_c - Wd * 0.32, sy_c - Ht),
                       (sx_c + Wd * 0.36, sy_c - Ht), (sx_c + Wd / 2, sy_c - Ht * 0.55)],
                      fill=lite + (255,))
            d.polygon([(sx_c - Wd * 0.26, sy_c - Ht * 0.98), (sx_c + Wd * 0.30, sy_c - Ht * 0.98),
                       (sx_c + Wd * 0.38, sy_c - Ht * 0.60), (sx_c - Wd * 0.34, sy_c - Ht * 0.60)],
                      fill=(30, 44, 62, 255))
            if L > 9:
                for wx_ in (-0.34, 0.34):
                    d.ellipse([sx_c + wx_ * Wd - L * 0.07, sy_c - L * 0.07,
                               sx_c + wx_ * Wd + L * 0.07, sy_c + L * 0.03],
                              fill=(16, 16, 20, 255))
            # lights: white headlights approaching, red taillights leaving
            lc = (255, 244, 214, 255) if toward else (255, 64, 52, 255)
            for lx in (-0.36, 0.36):
                r = max(0.9, L * 0.055)
                d.ellipse([sx_c + lx * Wd - r, sy_c - Ht * 0.42 - r,
                           sx_c + lx * Wd + r, sy_c - Ht * 0.42 + r], fill=lc)
                d.line([sx_c + lx * Wd, sy_c - Ht * 0.3, sx_c + lx * Wd, sy_c + Ht * 0.8],
                       fill=lc[:3] + (80,), width=max(1, int(r)))
        # ---- NPC pedestrians walking sidewalks: head, torso, swinging legs
        shirt_cols = [(232, 90, 80), (80, 160, 232), (240, 220, 120), (120, 220, 160),
                      (240, 240, 245), (180, 110, 220), (60, 64, 72), (245, 160, 90)]
        skin_cols = [(238, 196, 160), (198, 150, 110), (150, 104, 72), (110, 74, 50)]
        peds = []
        for ped in range(170):
            road = gx0 + (ped * 29 % 16) * 90
            side = 8.5 if ped % 2 else -8.5
            speed = (1.25 + (ped % 4) * 0.22) * (1 if ped % 3 else -1)
            along = ((ped * 211.0 + t * speed * 9.0) % 1500)
            pr = project(road + side, gy0 + along, 0)
            if pr and 0 < pr[0] < W and horizon < pr[1] < H + 20 and pr[2] < 900:
                peds.append((pr[2], pr[0], pr[1], ped))
        self.last_peds = len(peds)
        for f_p, sx_p, sy_p, ped in sorted(peds, key=lambda c: -c[0]):
            hp = max(2.5, 1.78 / f_p * focal)      # person height px
            phase = t * (5.2 + (ped % 4) * 0.7) + ped * 1.7
            swing = math.sin(phase) * hp * 0.16
            bob = abs(math.cos(phase)) * hp * 0.03
            shirt = shirt_cols[ped % len(shirt_cols)] + (255,)
            skin = skin_cols[ped % len(skin_cols)] + (255,)
            pants = (44, 48, 60, 255) if ped % 3 else (96, 78, 58, 255)
            d.ellipse([sx_p - hp * 0.16, sy_p - hp * 0.03, sx_p + hp * 0.16, sy_p + hp * 0.05],
                      fill=(10, 10, 16, 110))       # contact shadow
            hip_y = sy_p - hp * 0.48 - bob
            d.line([sx_p, hip_y, sx_p + swing, sy_p], fill=pants, width=max(1, int(hp * 0.09)))
            d.line([sx_p, hip_y, sx_p - swing, sy_p], fill=pants, width=max(1, int(hp * 0.09)))
            d.line([sx_p, hip_y, sx_p, sy_p - hp * 0.82 - bob], fill=shirt,
                   width=max(1, int(hp * 0.20)))
            d.line([sx_p, sy_p - hp * 0.76 - bob, sx_p - swing * 0.8, sy_p - hp * 0.48 - bob],
                   fill=shirt, width=max(1, int(hp * 0.07)))
            d.line([sx_p, sy_p - hp * 0.76 - bob, sx_p + swing * 0.8, sy_p - hp * 0.48 - bob],
                   fill=skin, width=max(1, int(hp * 0.07)))
            hr = max(0.9, hp * 0.10)
            d.ellipse([sx_p - hr, sy_p - hp - bob, sx_p + hr, sy_p - hp - bob + hr * 2.1],
                      fill=skin)
            if ped % 4 == 0:                        # cap / hair top
                d.pieslice([sx_p - hr, sy_p - hp - bob - hr * 0.4, sx_p + hr,
                            sy_p - hp - bob + hr * 1.4], 180, 360, fill=shirt)
        # ---- buildings: facades, windows lit/unlit, rooftops, GI bounce
        drawn = 0; windows = 0
        facade_tones = [(0.42, 0.40, 0.46), (0.50, 0.44, 0.37), (0.36, 0.42, 0.50),
                        (0.48, 0.38, 0.35), (0.39, 0.45, 0.42)]
        for i in order:
            if drawn > 2400:
                break
            f = fwd[i]; r = right[i]
            if f < 70:
                continue
            sx = W / 2 + r / f * focal
            if sx < -220 or sx > W + 220:
                continue
            gz = max(float(self.bgz[i]), 0.0)
            top_z = gz + float(self.bh[i])
            sy_base = horizon + (camz - gz) / f * focal
            sy_top = horizon + (camz - top_z) / f * focal
            wpx = max(2.0, float(self.bw[i]) / f * focal)
            dpx = max(1.5, float(self.bd[i]) / f * focal * 0.45)
            if sy_top > H or sy_base < horizon - 60:
                continue
            fogf = min(1.0, max(0.0, 1 - f / 2400.0))
            tone = np.array(facade_tones[int(self.style[i])], np.float32)
            tint = self.tint[i] * tone
            tint = tint * (0.28 + 0.72 * fogf) + haze_col * (1 - fogf) * 0.55
            def C(v):
                return tuple(int(min(255, max(0, c * 255))) for c in v) + (255,)
            # sunset GI: front face warm bounce stronger low, side cool shadow
            front_top = tint * np.array([1.06, 0.94, 0.82])
            front_bot = tint * np.array([1.14, 0.96, 0.76])
            side_c = tint * np.array([0.52, 0.55, 0.68])
            roof_c = tint * np.array([1.10, 1.0, 0.90])
            x0, x1 = sx - wpx / 2, sx + wpx / 2
            bh_px = sy_base - sy_top
            if wpx > 24 and bh_px > 34 and f < 800:
                # TEXTURED front: PBR facade map, tinted by same fog/tone as before
                bright = float(np.clip((0.30 + 0.70 * fogf) * 0.98, 0.18, 0.85))
                ft = _fac_tex(int(self.style[i]), wpx, bh_px, bright)
                im.paste(ft, (int(x0), int(sy_top)))
                # side face: same texture, darker cool, skewed
                if dpx > 4:
                    st = _fac_tex(int(self.style[i]) + 1, dpx, bh_px, bright * 0.52)
                    st = st.transform((max(2,int(dpx)), max(2,int(bh_px + dpx * 0.5))),
                        Image.AFFINE, (1, 0, 0, -0.5, 1, 0), Image.BILINEAR)
                    im.paste(st, (int(x1), int(sy_top - dpx * 0.5)))
                d.polygon([(x0, sy_top), (x0 + dpx, sy_top - dpx * 0.5),
                           (x1 + dpx, sy_top - dpx * 0.5), (x1, sy_top)], fill=C(roof_c * 0.50))
            else:
                d.polygon([(x1, sy_top), (x1 + dpx, sy_top - dpx * 0.5),
                           (x1 + dpx, sy_base - dpx * 0.5), (x1, sy_base)], fill=C(side_c))
                bands = 3
                for b in range(bands):
                    ya = sy_top + (sy_base - sy_top) * b / bands
                    yb = sy_top + (sy_base - sy_top) * (b + 1) / bands
                    cc = front_top * (1 - b / bands) + front_bot * (b / bands)
                    d.polygon([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], fill=C(cc))
                d.polygon([(x0, sy_top), (x0 + dpx, sy_top - dpx * 0.5),
                           (x1 + dpx, sy_top - dpx * 0.5), (x1, sy_top)], fill=C(roof_c))
            near_b = f < 850 and wpx > 13 and sy_base - sy_top > 24
            if near_b:
                # parapet + rooftop detail: AC boxes, water tower, antenna
                d.line([x0, sy_top, x1, sy_top], fill=C(roof_c * 0.72), width=2)
                rk = int(self.roof_kind[i])
                if rk == 0 and wpx > 26:
                    for k in range(2):
                        ax = x0 + wpx * (0.22 + 0.38 * k)
                        d.rectangle([ax, sy_top - dpx * 0.34 - 4, ax + wpx * 0.16,
                                     sy_top - dpx * 0.34], fill=C(roof_c * 0.62))
                elif rk == 1 and top_z > 55:
                    ax = sx
                    d.polygon([(ax - 5, sy_top - 12), (ax + 5, sy_top - 12),
                               (ax + 3, sy_top - 2), (ax - 3, sy_top - 2)],
                              fill=C(tint * 0.55))
                    d.line([ax, sy_top - 12, ax, sy_top - 22], fill=(40, 40, 48, 255), width=2)
                elif rk == 2 and top_z > 40:
                    d.line([sx, sy_top, sx, sy_top - 26], fill=(40, 40, 48, 255), width=2)
                    if (t % 1.6) < 0.15:
                        d.ellipse([sx - 2.5, sy_top - 29, sx + 2.5, sy_top - 24],
                                  fill=(255, 70, 60, 255))
                # storefront band at base
                if sy_base < H:
                    _sb=_STORE.resize((max(2,int(wpx)),7),Image.LANCZOS)
                    im.paste(_sb,(int(x0),int(sy_base-7)))
            # windows: lit warm / lit cool / dark glass, front + side
            if wpx > 11 and sy_base - sy_top > 22 and f < 950 and windows < 11000 and not (wpx > 24 and f < 800):
                cols = min(16, max(2, int(wpx / 8))); rows_w = min(26, max(3, int((sy_base - sy_top) / 10)))
                lit = self.lit[i]
                step = 2 if f > 600 else 1
                for cx_ in range(0, cols, step):
                    for ry_ in range(0, rows_w, step):
                        hsh = math.sin(i * 12.9898 + cx_ * 78.233 + ry_ * 37.719) * 43758.5453
                        frac = hsh - math.floor(hsh)
                        wxp = x0 + (cx_ + 0.5) * wpx / cols
                        wyp = sy_top + (ry_ + 0.5) * (sy_base - sy_top) / rows_w
                        ww = max(0.9, wpx / cols * 0.22); wh = max(1.1, (sy_base - sy_top) / rows_w * 0.24)
                        if frac < lit * 0.72:
                            col = (255, 214, 150, 240)          # warm lit
                        elif frac < lit:
                            col = (190, 226, 255, 240)          # cool lit
                        elif frac < lit + 0.16:
                            col = (30, 38, 54, 200)             # dark glass
                        else:
                            continue
                        d.rectangle([wxp - ww, wyp - wh, wxp + ww, wyp + wh], fill=col)
                        windows += 1
                if dpx > 10:
                    scols = max(1, int(dpx / 9))
                    for cx_ in range(scols):
                        for ry_ in range(rows_w):
                            hsh = math.sin(i * 3.7 + cx_ * 41.3 + ry_ * 17.9) * 24634.6
                            frac = hsh - math.floor(hsh)
                            if frac < lit * 0.8:
                                wxp = x1 + (cx_ + 0.5) * dpx / scols
                                wyp = sy_top - dpx * 0.5 * (cx_ + 0.5) / scols + \
                                    (ry_ + 0.5) * (sy_base - sy_top) / rows_w
                                d.rectangle([wxp - 1.3, wyp - 1.8, wxp + 1.3, wyp + 1.8],
                                            fill=(255, 206, 140, 225))
                                windows += 1
            if near_b and sy_base < H:
                d.rectangle([x0, sy_base - 3, x1 + dpx, sy_base], fill=(12, 12, 18, 90))
            drawn += 1
        self.last_drawn = drawn; self.last_windows = windows
        return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
