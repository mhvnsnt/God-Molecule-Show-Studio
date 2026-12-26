"""Seeded procedural planet / world generator (No Man's Sky-class direction).

Honest scope: this is a deterministic, seeded, CPU plate renderer built for
God Molecule backgrounds and fly-through proof. It generates, from a seed:
terrain heightfields (fBm + ridged + domain warp), biome colour maps driven
by height/moisture/temperature, water with specular glint, cloud layers,
atmosphere rim scattering, rings, surface ground texture (dirt/rock/flora
ground cover), flora/fauna billboards, skies, nebulae and Gaussian-splat
style particle layers. It is NOT a real-time 3D engine and NOT trained 3D
Gaussian Splatting; the registry (REGISTRY.md) records the free/open
real-time systems this seeds into (Godot etc.) and their honest status.

No GTA / No Man's Sky assets or code are used. Everything here is generated.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 854, 480
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTC = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"


def font(size, bold=True, condensed=False):
    p = FONTC if condensed else (FONTB if bold else FONT)
    return ImageFont.truetype(p, size)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def hexcol(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0


# ---------------------------------------------------------------- noise
def _upsample(grid, w, h, periodic_x=False):
    """Bilinear upsample of a coarse random grid to w x h (float32)."""
    gh, gw = grid.shape
    xs = np.linspace(0, gw - 1, w, endpoint=False) if periodic_x else np.linspace(0, gw - 1, w)
    ys = np.linspace(0, gh - 1, h)
    x0 = np.floor(xs).astype(int); y0 = np.floor(ys).astype(int)
    fx = (xs - x0)[None, :]; fy = (ys - y0)[:, None]
    x1 = (x0 + 1) % gw if periodic_x else np.minimum(x0 + 1, gw - 1)
    y1 = np.minimum(y0 + 1, gh - 1)
    g = grid.astype(np.float32)
    top = g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx
    bot = g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx
    return (top * (1 - fy) + bot * fy).astype(np.float32)


def fbm(w, h, seed, octaves=6, base=4, periodic_x=False, ridged=False):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gw = base * (2 ** o) + 1; gh = max(2, int(gw * h / w)) + 1
        grid = rng.random((gh, gw), dtype=np.float32)
        n = _upsample(grid, w, h, periodic_x)
        if ridged:
            n = 1.0 - np.abs(2 * n - 1)
            n = n * n
        out += amp * n; tot += amp; amp *= 0.52
    out /= tot
    lo, hi = np.percentile(out, 1), np.percentile(out, 99)
    return np.clip((out - lo) / max(hi - lo, 1e-6), 0, 1)


def warp(field, seed, strength=0.06, periodic_x=False):
    h, w = field.shape
    dx = (fbm(w, h, seed + 101, 4, 3, periodic_x) - 0.5) * 2 * strength * w
    dy = (fbm(w, h, seed + 202, 4, 3, periodic_x) - 0.5) * 2 * strength * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx = xx + dx; sy = np.clip(yy + dy, 0, h - 1)
    if periodic_x:
        sx = np.mod(sx, w)
    else:
        sx = np.clip(sx, 0, w - 1)
    x0 = np.floor(sx).astype(int); y0 = np.floor(sy).astype(int)
    x1 = (x0 + 1) % w if periodic_x else np.minimum(x0 + 1, w - 1)
    y1 = np.minimum(y0 + 1, h - 1)
    fx = sx - x0; fy = sy - y0
    top = field[y0, x0] * (1 - fx) + field[y0, x1] * fx
    bot = field[y1, x0] * (1 - fx) + field[y1, x1] * fx
    return top * (1 - fy) + bot * fy


# ---------------------------------------------------------------- planets
# Curated biome palettes; seed picks within a family + all parameters.
FAMILIES = {
    "lush": dict(deep="#0b3d5c", shallow="#1b7f8e", beach="#d9c08a", low="#3f7d3a",
                 mid="#6a9a44", high="#8a7a52", rock="#6b6259", snow="#eef4f2",
                 veg="#2e6b34", atmo="#7fd4ff", sky_top="#1a3a6b", sky_hor="#bfe3e0",
                 flora="#ff7fb0", fauna="#22303a"),
    "savanna": dict(deep="#14425e", shallow="#2b8a8a", beach="#e3c184", low="#b08a44",
                    mid="#c49a4e", high="#9a6b3c", rock="#7a4f30", snow="#f2e6cc",
                    veg="#7d8a3a", atmo="#ffd9a0", sky_top="#3a4a7a", sky_hor="#f6cf96",
                    flora="#d95f43", fauna="#3a2a1c"),
    "violet_ocean": dict(deep="#1c1e5e", shallow="#3a5fb0", beach="#cbb8d9", low="#4a6b8a",
                         mid="#5e7fa0", high="#7a6b9a", rock="#554a6b", snow="#e8e4f4",
                         veg="#3a8a7a", atmo="#b79aff", sky_top="#241a4e", sky_hor="#d9b8e8",
                         flora="#5ff2d0", fauna="#1c1830"),
    "crystal": dict(deep="#0e2a4a", shallow="#1f6f9a", beach="#b8d4d9", low="#3a7a6b",
                    mid="#4a9a8a", high="#6bb0a0", rock="#4a5e6b", snow="#f4fbff",
                    veg="#2b8a6b", atmo="#9affd9", sky_top="#123a5e", sky_hor="#c8f0e0",
                    flora="#7fe8ff", fauna="#16303a"),
    "ember": dict(deep="#3a1410", shallow="#8a3a1c", beach="#d9a06b", low="#8a5a34",
                  mid="#a06b3c", high="#6b4030", rock="#4a2e26", snow="#e8d9c8",
                  veg="#5e6b2e", atmo="#ffab6b", sky_top="#2e1a2e", sky_hor="#f0a868",
                  flora="#ffb03a", fauna="#2a1810"),
    "frost": dict(deep="#123a5e", shallow="#3a7ab0", beach="#d9e4ea", low="#7a9a9a",
                  mid="#9ab8b0", high="#b8ccd4", rock="#6b7d8a", snow="#ffffff",
                  veg="#3a6b5e", atmo="#c8e8ff", sky_top="#1c2e5e", sky_hor="#d4ecf6",
                  flora="#ff9ad9", fauna="#22303e"),
}
SYL = ["ka", "ze", "tho", "mi", "ra", "lu", "ve", "on", "is", "ar", "ny", "xe",
       "ul", "or", "ae", "si", "tu", "va", "ek", "io", "um", "ph", "dr", "yl"]


def planet_spec(seed, family=None):
    rng = np.random.default_rng(seed)
    fam = family or list(FAMILIES)[int(rng.integers(0, len(FAMILIES)))]
    pal = {k: hexcol(v) for k, v in FAMILIES[fam].items()}
    name = "".join(SYL[int(i)] for i in rng.integers(0, len(SYL), size=int(rng.integers(2, 4))))
    name = name.capitalize() + "-" + str(int(rng.integers(2, 99)))
    return dict(seed=int(seed), family=fam, name=name, pal=pal,
                sea=float(rng.uniform(0.38, 0.58)), cloud=float(rng.uniform(0.25, 0.6)),
                temp=float(rng.uniform(-0.2, 0.35)), ring=bool(rng.random() < 0.35),
                flora_kind=["tree", "mushroom", "crystal", "coral"][int(rng.integers(0, 4))],
                moons=int(rng.integers(0, 3)), sun_az=float(rng.uniform(-0.7, 0.7)))


def _ramp(stops, x):
    """stops: list of (pos, rgb array). x: field -> rgb field."""
    out = np.zeros(x.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        m = (x >= p0) & (x <= p1)
        u = np.clip((x - p0) / max(p1 - p0, 1e-6), 0, 1)[..., None]
        out = np.where(m[..., None], c0 * (1 - u) + c1 * u, out)
    out = np.where((x < stops[0][0])[..., None], stops[0][1], out)
    out = np.where((x > stops[-1][0])[..., None], stops[-1][1], out)
    return out


def planet_texture(spec, tw=1024, th=512):
    """Equirectangular albedo + height + water mask. Periodic in longitude."""
    s = spec["seed"]; pal = spec["pal"]; sea = spec["sea"]
    cont = fbm(tw, th, s * 7 + 1, 7, 3, periodic_x=True)
    cont = warp(cont, s * 7 + 2, 0.05, periodic_x=True)
    ridge = fbm(tw, th, s * 7 + 3, 6, 5, periodic_x=True, ridged=True)
    height = np.clip(0.78 * cont + 0.38 * ridge - 0.08, 0, 1)
    moist = fbm(tw, th, s * 7 + 4, 5, 4, periodic_x=True)
    lat = np.abs(np.linspace(-1, 1, th))[:, None] * np.ones((1, tw), np.float32)
    temp = np.clip(1.05 - lat * 1.25 + spec["temp"] + (moist - 0.5) * 0.25, 0, 1)
    e = np.clip((height - sea) / max(1 - sea, 1e-6), 0, 1)  # land elevation
    alb = _ramp([(0.0, pal["deep"]), (0.55, pal["deep"]), (0.86, pal["shallow"]),
                 (1.0, pal["beach"])], np.clip(height / sea, 0, 1))
    land = _ramp([(0.0, pal["beach"]), (0.06, pal["low"]), (0.35, pal["mid"]),
                  (0.62, pal["high"]), (0.82, pal["rock"]), (1.0, pal["snow"])], e)
    veg = ((moist > 0.45) & (e > 0.03) & (e < 0.55) & (temp > 0.35)).astype(np.float32)
    veg = veg * np.clip((moist - 0.4) * 2.2, 0, 1)
    land = land * (1 - veg[..., None] * 0.55) + pal["veg"] * (veg[..., None] * 0.55)
    alb = np.where((height >= sea)[..., None], land, alb)
    ice = np.clip((lat - 0.78 + (moist - 0.5) * 0.1) * 6, 0, 1) * np.clip(temp * -2 + 1.4, 0, 1)
    alb = alb * (1 - ice[..., None] * 0.85) + pal["snow"] * (ice[..., None] * 0.85)
    grain = fbm(tw, th, s * 7 + 5, 4, 64, periodic_x=True)
    alb *= (0.88 + 0.24 * grain[..., None])
    water = (height < sea).astype(np.float32)
    return np.clip(alb, 0, 1).astype(np.float32), height, water


def cloud_texture(spec, tw=1024, th=512):
    c = fbm(tw, th, spec["seed"] * 13 + 9, 6, 4, periodic_x=True)
    c = warp(c, spec["seed"] * 13 + 10, 0.08, periodic_x=True)
    a = np.clip((c - (1 - spec["cloud"])) * 3.2, 0, 1)
    lat = np.abs(np.linspace(-1, 1, th))[:, None]
    a *= np.clip(1.15 - lat * 0.5, 0.3, 1)
    return a.astype(np.float32)


class Disc:
    """Rotating planet disc renderer with cached sphere geometry."""

    def __init__(self, spec, cx, cy, r):
        self.spec = spec; self.cx, self.cy, self.r = cx, cy, r
        self.alb, self.height, self.water = planet_texture(spec)
        self.cloud = cloud_texture(spec)
        x0, x1 = int(cx - r * 1.35), int(cx + r * 1.35)
        y0, y1 = int(cy - r * 1.35), int(cy + r * 1.35)
        self.box = (x0, y0, x1, y1)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        nx = (xx - cx) / r; ny = (cy - yy) / r
        d2 = nx * nx + ny * ny
        self.d2 = d2
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        self.n = np.stack([nx, ny, nz], -1)
        self.lat = np.arcsin(np.clip(ny, -1, 1))
        self.lon = np.arctan2(nx, np.maximum(nz, 1e-4))
        self.inside = d2 <= 1.0

    def render(self, base, rot=0.0, sun=(-0.55, 0.35, 0.76), ring=True):
        """Composite disc (+ring+atmo) over base float rgb image in place."""
        x0, y0, x1, y1 = self.box
        Hh, Ww = base.shape[:2]
        sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(Ww, x1), min(Hh, y1)
        if sx1 <= sx0 or sy1 <= sy0:
            return base
        sl = (slice(sy0 - y0, sy1 - y0), slice(sx0 - x0, sx1 - x0))
        n = self.n[sl]; inside = self.inside[sl]; d2 = self.d2[sl]
        th, tw = self.alb.shape[:2]
        u = ((self.lon[sl] + rot) / (2 * math.pi) + 0.5) % 1.0
        v = np.clip(0.5 - self.lat[sl] / math.pi, 0, 1)
        tx = (u * (tw - 1)).astype(int); ty = (v * (th - 1)).astype(int)
        alb = self.alb[ty, tx]; wat = self.water[ty, tx]; hgt = self.height[ty, tx]
        # bump normal from height gradient (cheap: perturb by local slope proxy)
        sunv = np.array(sun, float); sunv /= np.linalg.norm(sunv)
        dif = np.clip(n @ sunv, 0, 1)
        term = smooth_arr((dif - 0.02) / 0.25)
        shade = 0.06 + 0.94 * dif ** 0.85
        col = alb * shade[..., None]
        # water specular glint (Blinn)
        hv = sunv + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
        spec_glint = np.clip(n @ hv, 0, 1) ** 90 * wat * term
        col += spec_glint[..., None] * np.array([0.9, 0.95, 1.0]) * 0.85
        # clouds drift faster than surface
        cu = ((self.lon[sl] + rot * 1.18 + 0.02) / (2 * math.pi) + 0.5) % 1.0
        ca = self.cloud[ty, (cu * (tw - 1)).astype(int)] * (0.25 + 0.75 * dif)
        col = col * (1 - ca[..., None] * 0.8) + (0.95 * shade)[..., None] * ca[..., None] * 0.8
        # atmosphere: fresnel rim inside + halo outside
        fres = (1 - np.clip(n[..., 2], 0, 1)) ** 2.6
        atmo = self.spec["pal"]["atmo"]
        col += atmo * (fres * (0.25 + 0.75 * term))[..., None] * 0.75
        dst = base[sy0:sy1, sx0:sx1]
        dst[inside] = col[inside]
        halo = np.clip(1.35 - np.sqrt(d2), 0, 1) ** 2 * (~inside) * 0.5
        dst[:] = dst * (1 - halo[..., None]) + atmo * halo[..., None]
        if ring and self.spec["ring"]:
            self._ring(base, sunv, front=False)
            dst[inside] = col[inside]  # planet occludes back ring
            self._ring(base, sunv, front=True)
        base[sy0:sy1, sx0:sx1] = dst
        return base

    def _ring(self, base, sunv, front):
        cx, cy, r = self.cx, self.cy, self.r
        tilt = 0.32
        x0, x1 = int(cx - r * 2.1), int(cx + r * 2.1)
        y0, y1 = int(cy - r * 0.85), int(cy + r * 0.85)
        Hh, Ww = base.shape[:2]
        sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(Ww, x1), min(Hh, y1)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        yy, xx = np.mgrid[sy0:sy1, sx0:sx1].astype(np.float32)
        ex = (xx - cx) / r; ey = (yy - cy) / (r * tilt)
        rad = np.sqrt(ex * ex + ey * ey)
        bands = 0.5 + 0.5 * np.sin(rad * 46 + 1.7 * np.sin(rad * 13))
        alpha = np.clip((rad - 1.25) * 6, 0, 1) * np.clip((1.95 - rad) * 5, 0, 1)
        alpha *= 0.18 + 0.5 * bands
        is_front = (yy - cy) > 0
        alpha = np.where(is_front == front, alpha, 0)
        colr = self.spec["pal"]["beach"] * 0.9 + self.spec["pal"]["atmo"] * 0.35
        dst = base[sy0:sy1, sx0:sx1]
        dst[:] = dst * (1 - alpha[..., None]) + colr * alpha[..., None]


def smooth_arr(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- skies / splats
def splat_layer(w, h, seed, palette, n=260, rmin=6, rmax=90, alpha=0.16):
    """Gaussian-splat style soft particle layer (additive RGB float)."""
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (w // 2, h // 2), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rng.uniform(0, w // 2), rng.uniform(0, h // 2)
        r = float(rng.uniform(rmin, rmax)) / 2
        c = palette[int(rng.integers(0, len(palette)))]
        a = alpha * float(rng.uniform(0.35, 1.0))
        col = tuple(int(min(255, v * a * 255)) for v in c)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    img = img.filter(ImageFilter.GaussianBlur(9)).resize((w, h), Image.BILINEAR)
    return np.asarray(img).astype(np.float32) / 255.0


def sky_plate(spec, w=1280, h=720, seed_off=0, stars=True, nebula=0.5, sun_xy=(0.78, 0.30)):
    pal = spec["pal"] if spec else dict(sky_top=hexcol("#0a1030"), sky_hor=hexcol("#3a4a7a"),
                                        atmo=hexcol("#7fd4ff"))
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    img = pal["sky_top"][None, None, :] * (1 - yy[..., None]) + pal["sky_hor"][None, None, :] * yy[..., None]
    img = np.repeat(img, w, axis=1).astype(np.float32)
    if nebula > 0:
        img += splat_layer(w, h, (spec["seed"] if spec else 5) * 31 + seed_off,
                           [pal["atmo"], pal["sky_hor"], np.array([0.55, 0.3, 0.75])],
                           n=int(200 * nebula), rmax=150, alpha=0.13)
    if stars:
        rng = np.random.default_rng((spec["seed"] if spec else 5) * 17 + seed_off)
        n = 900
        xs = rng.integers(0, w, n); ys = (rng.random(n) ** 1.4 * h).astype(int)
        b = rng.uniform(0.25, 1.0, n) * (1 - ys / h * 0.55)
        img[ys, xs] += b[:, None] * np.array([0.9, 0.95, 1.0])
        big = rng.integers(0, n, 60)
        img[np.clip(ys[big] + 1, 0, h - 1), xs[big]] += b[big][:, None] * 0.4
    # sun glow
    yy2, xx2 = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx2 - sun_xy[0] * w) / (w * 0.42); dy = (yy2 - sun_xy[1] * h) / (h * 0.42)
    glow = np.exp(-(dx * dx + dy * dy) * 5.5)
    img += glow[..., None] * np.array([1.0, 0.9, 0.72]) * 0.42
    core = np.exp(-(dx * dx + dy * dy) * 260)
    img += core[..., None] * np.array([1.0, 0.97, 0.9]) * 0.9
    return np.clip(img, 0, 1)


def pan_zoom(plate, u, pan=(0.03, 0.015), zoom=0.06, out=(W, H)):
    """Crop a moving window from a larger plate -> out size float array."""
    ph, pw = plate.shape[:2]
    z = 1.0 - zoom * u
    cw, ch = int(pw * 0.72 * z), int(ph * 0.72 * z)
    cx = pw / 2 + pan[0] * pw * (u - 0.5) * 2
    cy = ph / 2 + pan[1] * ph * (u - 0.5) * 2
    x0 = int(np.clip(cx - cw / 2, 0, pw - cw)); y0 = int(np.clip(cy - ch / 2, 0, ph - ch))
    crop = plate[y0:y0 + ch, x0:x0 + cw]
    im = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8))
    im = im.resize(out, Image.BILINEAR)
    return np.asarray(im).astype(np.float32) / 255.0


# ---------------------------------------------------------------- surface
def ground_texture(spec, tw=1024, th=1024):
    """Tileable-ish ground albedo: dirt / grass / rock / wet patches + grain."""
    s = spec["seed"]; pal = spec["pal"]
    hgt = fbm(tw, th, s * 19 + 1, 6, 4, periodic_x=True)
    moist = fbm(tw, th, s * 19 + 2, 5, 5, periodic_x=True)
    detail = fbm(tw, th, s * 19 + 3, 4, 48, periodic_x=True)
    alb = _ramp([(0.0, pal["beach"] * 0.85), (0.3, pal["low"]), (0.55, pal["mid"]),
                 (0.78, pal["high"]), (1.0, pal["rock"])], hgt)
    veg = np.clip((moist - 0.42) * 2.4, 0, 1)
    alb = alb * (1 - veg[..., None] * 0.6) + pal["veg"] * (veg[..., None] * 0.6)
    wet = np.clip((0.34 - hgt) * 5, 0, 1)
    alb = alb * (1 - wet[..., None] * 0.5) + pal["shallow"] * (wet[..., None] * 0.5)
    alb *= (0.82 + 0.36 * detail[..., None])
    return np.clip(alb, 0, 1).astype(np.float32), hgt, wet


class Surface:
    """Perspective ground flyover (mode-7 style sampling of seeded texture)
    with height shading, water shimmer, flora billboards and fauna."""

    def __init__(self, spec, horizon=0.46, speed=0.055, sun_x=0.78):
        self.spec = spec; self.horizon = horizon; self.speed = speed; self.sun_x = sun_x
        self.ground, self.gh, self.wet = ground_texture(spec)
        self.sky = sky_plate(spec, 1280, 720, seed_off=77, nebula=0.25,
                             sun_xy=(sun_x, horizon * 0.62))
        rng = np.random.default_rng(spec["seed"] * 23 + 4)
        self.flora = []
        kinds = [spec["flora_kind"], "tree", spec["flora_kind"], "crystal"]
        for i in range(170):
            self.flora.append(dict(x=float(rng.uniform(-2.7, 2.7)),
                                   z=float(rng.uniform(0, 60)),
                                   s=float(rng.uniform(0.7, 1.7)),
                                   kind=kinds[int(rng.integers(0, len(kinds)))]))
        self.sprites = {k: flora_sprite(k, spec) for k in set(kinds)}
        self.birds = [dict(x=float(rng.uniform(-1, 1)), y=float(rng.uniform(0.12, 0.34)),
                           ph=float(rng.uniform(0, 6.28)), sp=float(rng.uniform(0.02, 0.05)))
                      for _ in range(7)]
        # distant mountain silhouette
        mh = fbm(1280, 8, spec["seed"] * 29 + 1, 5, 6, periodic_x=True)[0]
        self.mount = 0.35 + mh * 0.65
        mh2 = fbm(1280, 8, spec["seed"] * 29 + 7, 5, 9, periodic_x=True)[0]
        self.mount2 = 0.3 + mh2 * 0.7

    def frame(self, t, cam_x=0.0):
        pal = self.spec["pal"]
        img = pan_zoom(self.sky, (t * 0.01) % 1.0, pan=(0.012, 0.004), zoom=0.02)
        hz = int(H * self.horizon)
        rows = np.arange(hz, H)
        depth = 2.2 / np.maximum((rows - hz + 6) / H, 0.012)  # world units ahead
        # mountain band
        yy, xx = np.mgrid[0:H, 0:W]
        for mount, hgt, mix in [(self.mount2, 92, 0.55), (self.mount, 58, 0.30)]:
            mrow = (hz - mount[:W] * hgt).astype(int)
            mm = (yy >= mrow[None, :]) & (yy < hz + 4)
            base_c = pal["rock"] * (1 - mix) + pal["sky_hor"] * mix
            grad = np.clip((yy - mrow[None, :]) / 90.0, 0, 1)
            img[mm] = (base_c[None, None, :] * (0.75 + 0.45 * grad[..., None]))[mm]
        # ground sampling
        fwd = t * self.speed * 60
        lat = (np.arange(W) / W - 0.5) * 2.4
        wx = cam_x + lat[None, :] * depth[:, None] * 0.55
        wz = fwd + depth[:, None]
        th, tw = self.ground.shape[:2]
        tx = (np.mod(wx * 0.16, 1.0) * (tw - 1)).astype(int)
        ty = (np.mod(wz * 0.16, 1.0) * (th - 1)).astype(int)
        g = self.ground[ty, tx]; gh = self.gh[ty, tx]; wet = self.wet[ty, tx]
        fog = np.clip(1 - depth / 55.0, 0, 1)[:, None]
        shade = (0.55 + 0.65 * gh) * (0.35 + 0.65 * fog)
        g = g * shade[..., None]
        g = g * fog[..., None] + pal["sky_hor"] * (1 - fog[..., None]) * 0.9
        # water / wet shimmer toward sun
        shim = wet * (0.5 + 0.5 * np.sin(wz * 9 - t * 6 + wx * 3)) ** 3
        sunband = np.exp(-((np.arange(W) / W - self.sun_x) ** 2) / 0.02)[None, :]
        g += (shim * sunband * fog)[..., None] * np.array([1.0, 0.9, 0.7]) * 0.55
        img[hz:H] = np.clip(g, 0, 1)
        # flora billboards (far to near)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        items = []
        for f in self.flora:
            z = (f["z"] - fwd) % 60 + 1.2
            items.append((z, f))
        for z, f in sorted(items, key=lambda a: -a[0]):
            if z > 42:
                continue
            sx = W / 2 + (f["x"] - cam_x * 0.2) / z * W * 0.62
            sy = hz + (2.2 / z) * H * 0.92
            size = int(np.clip(240 * f["s"] / z, 3, 300))
            if sx < -size or sx > W + size or sy > H + size:
                continue
            spr = self.sprites[f["kind"]].resize((size, size), Image.BILINEAR)
            if z > 18:  # haze far flora
                a = spr.split()[3].point(lambda v: int(v * max(0.25, 1 - (z - 18) / 30)))
                spr.putalpha(a)
            im.alpha_composite(spr, (int(sx - size / 2), int(sy - size)))
        d = ImageDraw.Draw(im)
        for b in self.birds:
            bx = ((b["x"] + t * b["sp"]) % 2.2 - 1.1) * W * 0.6 + W / 2
            by = b["y"] * H + math.sin(t * 0.9 + b["ph"]) * 7
            flap = math.sin(t * 7 + b["ph"]) * 5
            col = tuple(int(v * 255) for v in self.spec["pal"]["fauna"]) + (220,)
            d.line([bx - 11, by - flap, bx, by, bx + 11, by - flap], fill=col, width=3)
        return np.asarray(im.convert("RGB")).astype(np.float32) / 255.0


def flora_sprite(kind, spec, size=256):
    pal = spec["pal"]
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    trunk = tuple(int(v * 255) for v in pal["rock"] * 0.7) + (255,)
    leaf = tuple(int(v * 255) for v in pal["veg"]) + (255,)
    leaf2 = tuple(int(v * 255) for v in np.clip(pal["veg"] * 1.35 + 0.08, 0, 1)) + (255,)
    accent = tuple(int(v * 255) for v in pal["flora"]) + (255,)
    cx = size // 2
    if kind == "tree":
        d.polygon([(cx - 9, size), (cx + 9, size), (cx + 4, size * 0.45), (cx - 4, size * 0.45)], fill=trunk)
        rng = np.random.default_rng(spec["seed"])
        for i in range(26):
            x = cx + rng.normal(0, size * 0.17); y = size * 0.34 + rng.normal(0, size * 0.15)
            r = rng.uniform(size * 0.07, size * 0.16)
            d.ellipse([x - r, y - r, x + r, y + r], fill=leaf if i % 3 else leaf2)
        for i in range(10):
            x = cx + rng.normal(0, size * 0.2); y = size * 0.34 + rng.normal(0, size * 0.17)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=accent)
    elif kind == "mushroom":
        d.polygon([(cx - 16, size), (cx + 16, size), (cx + 10, size * 0.5), (cx - 10, size * 0.5)],
                  fill=(225, 215, 200, 255))
        d.pieslice([cx - size * 0.42, size * 0.08, cx + size * 0.42, size * 0.72], 180, 360, fill=accent)
        rng = np.random.default_rng(spec["seed"] + 3)
        for i in range(14):
            x = cx + rng.normal(0, size * 0.22); y = size * 0.3 + rng.normal(0, size * 0.09)
            r = rng.uniform(4, 11)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 240, 230))
    elif kind == "crystal":
        rng = np.random.default_rng(spec["seed"] + 5)
        for i, (dx, hh, ww) in enumerate([(-0.2, 0.62, 0.13), (0.0, 0.92, 0.17), (0.2, 0.55, 0.12),
                                          (-0.36, 0.4, 0.1), (0.36, 0.42, 0.1)]):
            x = cx + dx * size; top = size * (1 - hh)
            c = accent if i == 1 else leaf2
            d.polygon([(x - ww * size / 2, size), (x, top), (x + ww * size / 2, size)], fill=c)
            d.polygon([(x, top), (x + ww * size / 2, size), (x, size)],
                      fill=tuple(int(v * 0.55) for v in c[:3]) + (255,))
    else:  # coral
        rng = np.random.default_rng(spec["seed"] + 7)
        for i in range(9):
            x = cx + rng.normal(0, size * 0.2); hh = rng.uniform(0.35, 0.8) * size
            wdt = rng.uniform(10, 24)
            d.line([x, size, x + rng.normal(0, 26), size - hh], fill=accent, width=int(wdt))
            d.ellipse([x - 12, size - hh - 12, x + 12, size - hh + 12], fill=leaf2)
    return im.filter(ImageFilter.GaussianBlur(0.7))


def ship_sprite(size=300, bank=0.0, glow=1.0):
    """Simple sleek explorer ship silhouette with engine glow (billboard)."""
    im = Image.new("RGBA", (size, size // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h = size, size // 2
    hull = (38, 46, 58, 255); hull2 = (86, 104, 124, 255); trim = (255, 140, 60, 255)
    d.polygon([(w * 0.06, h * 0.58), (w * 0.42, h * 0.34), (w * 0.86, h * 0.40),
               (w * 0.98, h * 0.52), (w * 0.84, h * 0.64), (w * 0.40, h * 0.72),
               (w * 0.10, h * 0.70)], fill=hull)
    d.polygon([(w * 0.42, h * 0.34), (w * 0.86, h * 0.40), (w * 0.80, h * 0.52),
               (w * 0.44, h * 0.50)], fill=hull2)
    d.ellipse([w * 0.60, h * 0.36, w * 0.78, h * 0.54], fill=(140, 220, 255, 255))
    d.polygon([(w * 0.30, h * 0.66), (w * 0.12, h * 0.96), (w * 0.34, h * 0.94),
               (w * 0.46, h * 0.70)], fill=hull2)
    d.polygon([(w * 0.34, h * 0.40), (w * 0.16, h * 0.10), (w * 0.40, h * 0.16),
               (w * 0.48, h * 0.38)], fill=hull)
    d.line([w * 0.44, h * 0.68, w * 0.84, h * 0.62], fill=trim, width=5)
    if glow > 0:
        for i, r in enumerate([26, 17, 9]):
            a = int(90 * glow) + i * 50
            d.ellipse([w * 0.06 - r, h * 0.64 - r * 0.55, w * 0.06 + r, h * 0.64 + r * 0.55],
                      fill=(120, 210, 255, min(255, a)))
    if bank:
        im = im.rotate(bank, resample=Image.BILINEAR, expand=False)
    return im


def to_uint8(img):
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)
