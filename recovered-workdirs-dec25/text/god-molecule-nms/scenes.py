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
            spr = pg.ship_sprite(230, bank=math.sin(t * 0.6) * 7)
            im.alpha_composite(spr, (int(sx - 115), int(sy - 57)))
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
            spec["pal"]["sky_top"] = hexcol("#2a2a5e")
            spec["pal"]["sky_hor"] = hexcol("#f2a868")
        self.sky = pg.sky_plate(spec, 1280, 720, seed_off=613, nebula=0.12,
                                sun_xy=(0.80, 0.40))
        rng = np.random.default_rng(613)
        self.tint = rng.uniform(0.72, 1.12, (len(self.bx), 3)).astype(np.float32)
        warm = np.array([1.05, 0.92, 0.80], np.float32)
        self.tint *= warm
        # window lit fraction per building
        self.lit = rng.uniform(0.15, 0.85, len(self.bx)).astype(np.float32)

    def frame(self, t, dur):
        u = t / max(dur, 0.01)
        img = pg.pan_zoom(self.sky, u, pan=(0.02, 0.004), zoom=0.02)
        im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        # camera: flies north-east over downtown, descending slightly
        camx = self.centre[0] - 260 + 520 * u
        camy = self.centre[1] - 620 + 240 * u
        camz = 128 - 34 * u
        horizon = H * 0.50
        focal = 620.0
        dx = self.bx - camx; dy = self.by - camy
        # view: forward = +y, right = +x (slight yaw)
        yaw = 0.35
        fwd = dy * math.cos(yaw) + dx * math.sin(yaw)
        right = dx * math.cos(yaw) - dy * math.sin(yaw)
        sel = np.where((fwd > 55) & (fwd < 2100) & (np.abs(right) < fwd * 1.2))[0]
        if len(sel) > 2400:
            sel = sel[np.argsort(fwd[sel])[:2400]]
        order = sel[np.argsort(-fwd[sel])]
        # ground plane: textured city floor with street grid + water sheen
        gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
        ground = np.zeros((H, W, 3), np.float32)
        rows = np.arange(int(horizon), H)
        depth = camz * focal / np.maximum(rows - horizon + 4, 1)
        lat = (gx[int(horizon):] / W - 0.5) * 2
        wx = camx + lat * depth[:, None] * 0.9 + depth[:, None] * math.sin(yaw)
        wy = camy + depth[:, None] * math.cos(yaw) - lat * depth[:, None] * 0.3
        block = ((np.floor(wx / 90) + np.floor(wy / 90)) % 2)
        street = ((np.abs(np.mod(wx, 90)) < 5) | (np.abs(np.mod(wy, 90)) < 5)).astype(np.float32)
        base = np.array([0.23, 0.23, 0.26], np.float32) * (0.92 + 0.14 * block[..., None])
        base = base * (1 - street[..., None] * 0.55)
        fog = np.clip(1 - depth / 2400.0, 0, 1)[:, None]
        base = base * (0.35 + 0.65 * fog[..., None]) + np.array([0.95, 0.66, 0.45]) * (1 - fog[..., None]) * 0.55
        img2 = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
        img2[int(horizon):] = np.clip(base, 0, 1)
        im = Image.fromarray(pg.to_uint8(img2)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        drawn = 0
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
            tint = self.tint[i] * (0.30 + 0.70 * fogf) + np.array([0.95, 0.66, 0.45]) * (1 - fogf) * 0.5
            front = tuple(int(min(255, v * 255)) for v in tint * np.array([0.52, 0.50, 0.55])) + (255,)
            side = tuple(int(min(255, v * 255)) for v in tint * np.array([0.34, 0.33, 0.38])) + (255,)
            roof = tuple(int(min(255, v * 255)) for v in tint * np.array([0.68, 0.62, 0.58])) + (255,)
            x0, x1 = sx - wpx / 2, sx + wpx / 2
            # side face, front face, roof
            d.polygon([(x1, sy_top), (x1 + dpx, sy_top - dpx * 0.5),
                       (x1 + dpx, sy_base - dpx * 0.5), (x1, sy_base)], fill=side)
            d.polygon([(x0, sy_top), (x1, sy_top), (x1, sy_base), (x0, sy_base)], fill=front)
            d.polygon([(x0, sy_top), (x0 + dpx, sy_top - dpx * 0.5),
                       (x1 + dpx, sy_top - dpx * 0.5), (x1, sy_top)], fill=roof)
            # lit windows on larger buildings
            if wpx > 14 and sy_base - sy_top > 26:
                cols = max(2, int(wpx / 9)); rows_w = max(3, int((sy_base - sy_top) / 11))
                lit = self.lit[i]
                for cx_ in range(cols):
                    for ry_ in range(rows_w):
                        hsh = math.sin(i * 12.9898 + cx_ * 78.233 + ry_ * 37.719) * 43758.5453
                        if (hsh - math.floor(hsh)) < lit:
                            wxp = x0 + (cx_ + 0.5) * wpx / cols
                            wyp = sy_top + (ry_ + 0.5) * (sy_base - sy_top) / rows_w
                            d.rectangle([wxp - 1.6, wyp - 2.2, wxp + 1.6, wyp + 2.2],
                                        fill=(255, 214, 150, 235))
            drawn += 1
        return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
