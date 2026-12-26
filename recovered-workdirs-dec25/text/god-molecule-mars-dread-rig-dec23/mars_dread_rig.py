"""Mars dread clump rig: measured segmentation + spring-bone simulation.

Source: static_v6_approved Mars (mars_rig.npz extract of MARS_rig_v2).
Measured facts driving the design (see REPORT.md):
- p0 head+dreads is ONE connected component (161,528 verts); hair paint
  (6 dread groups, exactly 0.4 weight each, head 0.6) is 62,945 verts in
  ONE fused component (62,741 + 204 island). No separable strands exist
  in topology, and vertex colour does not segment hair (hair/skin median
  colour nearly identical cobalt). True per-strand rigging is therefore
  impossible on this source without remodelling; this is a clump rig.
- 18 azimuth clumps x 3-bone chains (root/mid/tip), weights by azimuth
  blend x along-chain t (scalp-anchored -> free tip), head weight decays
  with t. Non-hair verts keep source weights EXACTLY (face/talk/blink
  cannot regress).
- Simulation: verlet spring-bones (AnimDynamics style): pinned root,
  distance constraints, gravity, inertia via world-space integration,
  shape spring to head-transformed rest, damping, ellipsoid head
  collision in head space. Floating head: no shoulder/floor collision.
"""
import numpy as np, json, math

HEAD_CENTER = np.array([-0.02, 0.03])          # azimuth axis (x,y), measured
ELL_C = np.array([-0.02, 0.0, 0.42])           # head collision ellipsoid
ELL_R = np.array([0.335, 0.355, 0.40])
N_CLUMP = 18
AZ_MIN, AZ_MAX = -135.0, 135.0                 # degrees, 0=back(+Y), +-180=front

def segment(pos, w):
    """Return hair mask, clump id per hair vert, azimuth, t along chain."""
    hair = w[:, 6:].sum(1) > 0.01
    az = np.degrees(np.arctan2(pos[:, 0]-HEAD_CENTER[0], pos[:, 1]-HEAD_CENTER[1]))
    centers = np.linspace(AZ_MIN+7.5, AZ_MAX-7.5, N_CLUMP)  # 15-degree bins
    return hair, az, centers

def clump_curves(pos, hair, az, centers):
    """Bone rest positions per clump: centroid of verts in z-bands."""
    curves = []
    for c in centers:
        m = hair & (np.abs(((az-c+180) % 360)-180) < 7.5)
        pts = []
        for zlo, zhi in [(0.66, 0.90), (0.50, 0.66), (0.34, 0.50)]:
            mm = m & (pos[:, 2] >= zlo) & (pos[:, 2] < zhi)
            pts.append(pos[mm].mean(0) if mm.sum() > 20 else None)
        # fill missing band by extrapolation toward head centre axis
        for i in range(3):
            if pts[i] is None:
                ref = next(p for p in pts if p is not None)
                pts[i] = ref + np.array([0, 0, (0.72, 0.58, 0.42)[i]-ref[2]])
        curves.append(np.array(pts))  # root, mid, tip anchors
    return np.array(curves), centers

def build_weights(pos, w_src, hair, az, centers, curves):
    """New weight matrix: bones = [root,neck,head,jaw,eyeL,eyeR] + 18*3 clump.
    Non-hair rows copied from source (head/jaw only there). Hair rows rebuilt."""
    nb = 6 + N_CLUMP*3
    W = np.zeros((len(pos), nb), np.float64)
    W[:, :6] = w_src[:, :6]
    # t: 0 at scalp top (z=0.74) -> 1 at dread tips (z=0.36), eased
    t = np.clip((0.74-pos[:, 2])/(0.74-0.36), 0, 1)
    t = t*t*(3-2*t)
    # also free verts far from ellipsoid surface (hanging mass) a little more
    rel = (pos-ELL_C)/ELL_R
    surf = np.linalg.norm(rel, axis=1)
    t = np.clip(t + 0.25*np.clip(surf-1.05, 0, 0.5), 0, 1)
    head_w = 0.05 + 0.90*(1-t)**1.5
    chain_centers = np.array([0.12, 0.52, 0.92]); sigma = 0.30
    cw = np.exp(-0.5*((t[:, None]-chain_centers[None, :])/sigma)**2)
    cw /= cw.sum(1, keepdims=True)
    # azimuth blend over two nearest clump centres (15 deg spacing)
    d = np.abs(((az[:, None]-centers[None, :]+180) % 360)-180)
    order = np.argsort(d, axis=1)
    for k in range(2):
        ci = order[:, k]; dd = d[np.arange(len(pos)), ci]
        blend = np.clip(1-dd/15.0, 0, 1); blend = blend*blend*(3-2*blend)
        if k == 1: blend = 1.0-blend_prev
        else: blend_prev = blend.copy()
        amp = (1-head_w)*blend
        for s in range(3):
            np.add.at(W, (np.arange(len(pos)), 6+ci*3+s), amp*cw[:, s])
    W[hair, 2] = head_w[hair]; W[hair, 3] = 0.0
    W[~hair] = 0; W[~hair, :6] = w_src[~hair, :6]
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return W, t

def bone_names():
    names = ["root", "neck", "head", "jaw", "eye.L", "eye.R"]
    for i in range(N_CLUMP):
        for s in ("root", "mid", "tip"):
            names.append(f"dread{i:02d}_{s}")
    return names

# ---------- spring-bone simulation ----------
def rot(axis, ang):
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(ang)*K + (1-math.cos(ang))*(K@K)

class DreadSim:
    """Verlet chains in world space; root pinned to head transform.
    Rest shape spring + gravity + ellipsoid collision (head space)."""
    def __init__(self, curves, gravity=2.6, damping=0.94,
                 stiff=(0.35, 0.18, 0.09)):
        self.rest = curves.copy()                    # (C,3,3) root/mid/tip anchors
        # particle chain: root anchor + mid + tip + end (extrapolated)
        end = curves[:, 2] + (curves[:, 2]-curves[:, 1])*0.8
        self.rest_p = np.concatenate([curves, end[:, None]], 1)  # (C,4,3)
        self.p = self.rest_p.copy(); self.pp = self.rest_p.copy()
        self.seg = np.linalg.norm(np.diff(self.rest_p, axis=1), axis=2)  # (C,3)
        self.g, self.damp, self.stiff = gravity, damping, np.array(stiff)

    def step(self, R, T, dt):
        """R,T: head rotation/translation (world = R@x + T), head-space rest."""
        rest_w = self.rest_p @ R.T + T
        vel = (self.p-self.pp)*self.damp
        self.pp = self.p.copy()
        self.p = self.p + vel
        self.p[:, 1:, 2] -= self.g*dt*dt
        # shape spring toward rest (per particle stiffness, tip loosest)
        k = np.array([1.0, *self.stiff])[None, :, None]
        self.p += (rest_w-self.p)*k*min(1.0, dt*60/2.2)
        self.p[:, 0] = rest_w[:, 0]
        for _ in range(6):  # distance constraints + collision
            for s in range(3):
                a, b = self.p[:, s], self.p[:, s+1]
                d = b-a; L = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
                diff = (L-self.seg[:, s])/L
                if s == 0:
                    self.p[:, s+1] = b - d*diff[:, None]
                else:
                    self.p[:, s] = a + d*(0.5*diff)[:, None]
                    self.p[:, s+1] = b - d*(0.5*diff)[:, None]
            self.p[:, 0] = rest_w[:, 0]
            # ellipsoid collision in head space
            local = (self.p-T) @ R
            rel = (local-ELL_C)/ELL_R
            n = np.linalg.norm(rel, axis=2)
            inside = n < 1.02
            if inside.any():
                scale = np.where(inside, 1.02/np.maximum(n, 1e-9), 1.0)
                local = ELL_C + (local-ELL_C)*scale[:, :, None]
                local[:, 0] = self.rest_p[:, 0]
                self.p = local @ R.T + T
        return self.p

def chain_rotations(sim, R, T):
    """Per clump, per segment: rotation (head space) taking rest segment
    direction to simulated segment direction (swing only, no twist)."""
    local = (sim.p-T) @ R                       # particles in head space
    out = []
    for c in range(N_CLUMP):
        rots = []
        for s in range(3):
            a = sim.rest_p[c, s+1]-sim.rest_p[c, s]; a /= np.linalg.norm(a)
            b = local[c, s+1]-local[c, s]; b /= max(np.linalg.norm(b), 1e-9)
            v = np.cross(a, b); s_ = np.linalg.norm(v); c_ = float(np.dot(a, b))
            if s_ < 1e-8:
                rots.append(np.eye(3))
            else:
                K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
                rots.append(np.eye(3)+K+K@K*((1-c_)/(s_*s_)))
        out.append(rots)
    return out, local
