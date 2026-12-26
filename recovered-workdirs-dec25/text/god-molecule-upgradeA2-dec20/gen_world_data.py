"""Generate lush world mesh data (numpy) for Godot upgradeA2.
One continuous heightfield: rolling ground -> foothills -> smooth mountains,
vertex colors grass/dry/rock/snow. Flora scatter transforms included.
Seed 7771 matches original lush planet_spec seed."""
import numpy as np, struct, os
rng = np.random.default_rng(7771)

def value_noise(x, z, scale, seed):
    # smooth value noise via hashed lattice, vectorized
    xs, zs = x * scale, z * scale
    xi, zi = np.floor(xs).astype(np.int64), np.floor(zs).astype(np.int64)
    xf, zf = xs - xi, zs - zi
    u = xf * xf * (3 - 2 * xf); v = zf * zf * (3 - 2 * zf)
    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 974634211) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0
    return (h(xi, zi) * (1-u) * (1-v) + h(xi+1, zi) * u * (1-v) +
            h(xi, zi+1) * (1-u) * v + h(xi+1, zi+1) * u * v)

def fbm(x, z, scale, seed, octaves=4):
    out = np.zeros_like(x, dtype=np.float64); amp = 1.0; tot = 0.0
    for o in range(octaves):
        out += amp * value_noise(x, z, scale * (2 ** o), seed + o * 131)
        tot += amp; amp *= 0.5
    return out / tot

def ground_h(x, z):
    d = np.clip((-z - 18.0) / 95.0, 0, 1)
    roll = fbm(x, z, 0.016, 7771) * 1.15 + fbm(x, z, 0.07, 4242, 3) * 0.35
    hills = d ** 1.6 * 9.0 * (0.55 + 0.45 * fbm(x + 90, z, 0.008, 7771))
    side = np.clip((np.abs(x) - 14.0) / 55.0, 0, 1)
    ridge_n = 0.5 + 0.5 * fbm(x - 60, z, 0.006, 999, 4)
    peaks = d ** 2.4 * (24.0 + 44.0 * ridge_n) * (0.45 + 0.55 * side)
    detail = d ** 2.0 * fbm(x, z, 0.045, 31337, 4) * 7.0
    valley = np.interp(np.abs(x), [0, 34], [0.52, 1.0])
    return -0.4 + roll * (1 - d * 0.6) + (hills + peaks + detail) * valley + d * d * 4.0

NX, NZ = 170, 128
xs = np.linspace(-170, 170, NX + 1); zs = np.linspace(34, -190, NZ + 1)
X, Z = np.meshgrid(xs, zs)
H = ground_h(X, Z)
dx, dz = xs[1] - xs[0], zs[1] - zs[0]
gx = np.gradient(H, dx, axis=1); gz = np.gradient(H, dz, axis=0)
N = np.stack([-gx, np.ones_like(H), -gz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
slope = 1.0 - N[..., 1]
n = 0.5 + 0.5 * fbm(X + 31, Z, 0.09, 555, 4)
grass = np.array([0.09, 0.33, 0.08]) * (1 - n[..., None]) + np.array([0.27, 0.52, 0.14]) * n[..., None]
dry_mix = np.clip((n - 0.62) * 1.6, 0, 0.55)[..., None]
grass = grass * (1 - dry_mix) + np.array([0.52, 0.55, 0.26]) * dry_mix
rock = np.array([0.36, 0.38, 0.40]) * (1 - n[..., None]) + np.array([0.52, 0.50, 0.47]) * n[..., None]
rock_mix = np.maximum(np.clip(slope * 1.5 - 0.25, 0, 1), np.clip((H - 13) / 14, 0, 0.85))[..., None]
col = grass * (1 - rock_mix) + rock * rock_mix
snow_mix = (np.clip((H - 36) / 11, 0, 1) * np.clip(1.15 - slope * 2.2, 0, 1))[..., None]
col = col * (1 - snow_mix) + np.array([0.93, 0.96, 1.0]) * snow_mix
haze = (np.clip((-Z - 40) / 110, 0, 1) * 0.35)[..., None]
col = col * (1 - haze) + np.array([0.62, 0.72, 0.80]) * haze
verts = np.stack([X, H, Z], -1).reshape(-1, 3).astype(np.float32)
norms = N.reshape(-1, 3).astype(np.float32)
cols = np.concatenate([col.reshape(-1, 3), np.ones((verts.shape[0], 1))], 1).astype(np.float32)
idx = []
for j in range(NZ):
    for i in range(NX):
        a = j * (NX + 1) + i; b = a + NX + 1
        idx += [a, b, a + 1, a + 1, b, b + 1]
idx = np.array(idx, np.int32)

def h_at(x, z):
    return float(ground_h(np.array([x], float), np.array([z], float))[0])

def scatter(count, xr, zr, sr, avoid_center=False, max_h=99):
    out = []
    tries = 0
    while len(out) < count and tries < count * 8:
        tries += 1
        x = rng.uniform(*xr); z = rng.uniform(*zr)
        if avoid_center and abs(x) < 13 and z > -38:
            x += 17 * (1 if x >= 0 else -1)
        h = h_at(x, z)
        if h > max_h: continue
        s = rng.uniform(*sr)
        out.append([x, h, z, s, rng.uniform(0, 6.283)])
    return np.array(out, np.float32)

trees = scatter(115, (-85, 85), (-95, 10), (0.5, 1.25), True, 12)
trees[:, 3] *= (1 + np.clip(-trees[:, 2] / 90, 0, 1))
tufts = scatter(850, (-46, 46), (-55, 24), (0.4, 1.05))
rocks = scatter(170, (-70, 70), (-80, 22), (0.5, 2.4))
crys = scatter(60, (-42, 42), (-48, 18), (0.6, 1.6), True)

out_path = os.path.expanduser("~/workspace/god-molecule-upgradeA2-dec20/godot/world_data.bin")
with open(out_path, "wb") as f:
    for arr in [verts, norms, cols]:
        f.write(struct.pack("<i", arr.size)); f.write(arr.tobytes())
    f.write(struct.pack("<i", idx.size)); f.write(idx.tobytes())
    for arr in [trees, tufts, rocks, crys]:
        f.write(struct.pack("<i", arr.size)); f.write(arr.tobytes())
print("verts", verts.shape, "h range", H.min(), H.max(),
      "trees", len(trees), "tufts", len(tufts), "rocks", len(rocks), "crys", len(crys),
      "bytes", os.path.getsize(out_path))
