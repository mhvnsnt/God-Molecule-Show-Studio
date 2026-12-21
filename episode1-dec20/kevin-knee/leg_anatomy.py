"""Kevin anatomical leg controller (owner Dec 20 19:05 CST: knees bending
wrong direction, goat legs, weird triangle curve at pants).

Measured bone-axis signs (kevin_rig.npz, rest FK reproduced exactly,
front = +x, up = +z, lateral = y):
- Hip flexion (thigh forward)  = UpLeg local-Z NEGATIVE
  (z=+0.5 puts knee at x=-0.192 backward; z=-0.5 knee x=+0.192 forward)
- Knee flexion (heel to butt)  = Leg local-Z POSITIVE
  (z=+0.5 puts ankle x=-0.206 behind knee; z=-0.5 ankle x=+0.206 in
  front of knee = hyperextension, the goat-leg defect. Old walk code
  used Leg z = -0.7*... i.e. up to -40 deg hyperextension every step.)
- Ankle dorsiflexion (toes up) = Foot local-X POSITIVE
  (x=+0.4 toe rises z -0.854 -> -0.801; old code used Foot z, which is
  a lateral twist, not sagittal ankle motion.)

Auto-correcting limits (industry rig practice: hinge knee, ROM clamps
applied to ANY incoming pose before render, corrections reported):
- Knee: hinge only (local x/y forced 0), flexion 0..135 deg,
  hyperextension hard-clamped at 0.
- Hip: flexion 0..115 deg forward, extension 0..30 deg back,
  abduction/adduction +-25 deg, rotation +-30 deg.
- Ankle: dorsiflexion 0..25 deg, plantarflexion 0..50 deg."""
import math

LIMITS = {  # anatomical degrees, positive = named direction
    "hip_flexion": (-30.0, 115.0),      # negative = extension
    "hip_abduction": (-25.0, 25.0),
    "hip_rotation": (-30.0, 30.0),
    "knee_flexion": (0.0, 135.0),        # 0 = straight, never negative
    "ankle_dorsiflexion": (-50.0, 25.0), # negative = plantarflexion
}
D = math.radians

def clamp(v, lo, hi):
    return min(hi, max(lo, v))

def leg_pose(side, hip_flex_deg, knee_flex_deg, ankle_dorsi_deg,
             hip_abd_deg=0.0, hip_rot_deg=0.0):
    """Anatomical angles -> bone eulers, ROM-clamped. Returns (dict, fixes)."""
    fixes = []
    def c(name, v):
        lo, hi = LIMITS[name]
        cv = clamp(v, lo, hi)
        if cv != v:
            fixes.append(f"{side} {name} {v:.1f} -> {cv:.1f} deg")
        return cv
    hf = c("hip_flexion", hip_flex_deg)
    kf = c("knee_flexion", knee_flex_deg)
    ad = c("ankle_dorsiflexion", ankle_dorsi_deg)
    ha = c("hip_abduction", hip_abd_deg)
    hr = c("hip_rotation", hip_rot_deg)
    sgn = 1.0 if side == "Left" else -1.0
    return {
        side + "UpLeg": (D(hr), D(sgn * ha), -D(hf)),
        side + "Leg": (0.0, 0.0, D(kf)),          # hinge, flexion only
        side + "Foot": (D(ad), 0.0, 0.0),
    }, fixes

def autocorrect_pose(pose):
    """Clamp leg bones of any existing pose dict to anatomical ROM.
    Catches legacy sign errors: negative knee z (hyperextension) -> 0."""
    pose = {k: tuple(v) for k, v in pose.items()}
    fixes = []
    for side in ("Left", "Right"):
        up = list(pose.get(side + "UpLeg", (0, 0, 0)))
        hip_flex = -math.degrees(up[2])
        lo, hi = LIMITS["hip_flexion"]
        if not lo <= hip_flex <= hi:
            fixes.append(f"{side} hip_flexion {hip_flex:.1f} -> {clamp(hip_flex,lo,hi):.1f} deg")
            up[2] = -D(clamp(hip_flex, lo, hi))
        pose[side + "UpLeg"] = tuple(up)
        leg = list(pose.get(side + "Leg", (0, 0, 0)))
        knee_flex = math.degrees(leg[2])
        lo, hi = LIMITS["knee_flexion"]
        if leg[0] != 0 or leg[1] != 0:
            fixes.append(f"{side} knee hinge x/y {leg[0]:.3f}/{leg[1]:.3f} -> 0")
        if not lo <= knee_flex <= hi:
            fixes.append(f"{side} knee_flexion {knee_flex:.1f} -> {clamp(knee_flex,lo,hi):.1f} deg"
                         + (" (hyperextension removed)" if knee_flex < 0 else ""))
        pose[side + "Leg"] = (0.0, 0.0, D(clamp(knee_flex, lo, hi)))
        foot = list(pose.get(side + "Foot", (0, 0, 0)))
        if foot[2] != 0:
            fixes.append(f"{side} ankle z-twist {math.degrees(foot[2]):.1f} deg -> 0 (sagittal is local X)")
            foot[2] = 0.0
        ad = math.degrees(foot[0]); lo, hi = LIMITS["ankle_dorsiflexion"]
        if not lo <= ad <= hi:
            fixes.append(f"{side} ankle_dorsiflexion {ad:.1f} -> {clamp(ad,lo,hi):.1f} deg")
            foot[0] = D(clamp(ad, lo, hi))
        pose[side + "Foot"] = tuple(foot)
    return pose, fixes

def _interp(keys, ph):
    """Smooth periodic keyframe interpolation, keys = [(phase, value)]."""
    ph %= 1.0
    ks = sorted(keys)
    for i in range(len(ks)):
        p0, v0 = ks[i]
        p1, v1 = ks[(i + 1) % len(ks)]
        span = (p1 - p0) % 1.0 or 1.0
        u = ((ph - p0) % 1.0) / span
        if u <= 1.0 and (i == len(ks) - 1 or ph < ks[i + 1][0] or ph >= ks[-1][0]):
            s = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * s
    return ks[0][1]

# Gait keyframes, phase 0 = heel strike, stance 0-0.60, swing 0.60-1.0.
# Clinical gait ranges: hip +30 flex strike to -15 extension toe-off,
# knee ~5 strike, 20 loading, near straight midstance, 60 swing peak,
# ankle slight plantarflexion after strike, dorsiflexion midstance,
# plantarflexion push-off, neutral swing clearance.
HIP_KEYS = [(0.0, 28.0), (0.25, 8.0), (0.5, -12.0), (0.62, -15.0),
            (0.8, 12.0), (0.92, 26.0), (1.0, 28.0)]
KNEE_KEYS = [(0.0, 5.0), (0.12, 20.0), (0.3, 6.0), (0.5, 14.0),
             (0.62, 42.0), (0.78, 62.0), (0.9, 28.0), (1.0, 5.0)]
ANKLE_KEYS = [(0.0, 2.0), (0.1, -8.0), (0.4, 12.0), (0.58, -18.0),
              (0.68, -6.0), (0.8, 4.0), (1.0, 2.0)]

def gait_leg(side, phase):
    """One leg of the anatomical walk cycle at gait phase (0..1)."""
    return leg_pose(side, _interp(HIP_KEYS, phase),
                    _interp(KNEE_KEYS, phase), _interp(ANKLE_KEYS, phase))

def walk_pose(t, cycles_per_sec=1.55):
    """Both legs, opposite phase, plus pelvis roll/yaw. Returns (pose, fixes)."""
    ph = (t * cycles_per_sec) % 1.0
    pose, fixes = {}, []
    for side, off in (("Left", 0.0), ("Right", 0.5)):
        lp, fx = gait_leg(side, ph + off)
        pose.update(lp); fixes += fx
    s = math.sin(2 * math.pi * ph)
    pose["Hips"] = (0.0, D(4.0) * s, 0.0)       # pelvis roll toward stance
    return pose, fixes
