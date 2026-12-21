"""Kevin arm/hand anatomical controller (owner Dec 20 20:16 CST: natural
human arm sway/swing in walk, bend/fold fingers, close hands).

Measured bone-axis signs (static_v6_approved rig, relaxed base pose,
front=+x, up=+z, lateral=y; hand displacement per +0.4 rad):
- Shoulder flexion (hand forward): LeftArm local-Z POSITIVE
  (d=[+0.096,+0.049,0]), RightArm local-Z NEGATIVE (d=[-0.108,+0.007,0]
  for +0.4, so -0.4 moves hand forward). Mirrored rig: same euler sign
  on both arms = opposite world swing. Old walk code used +.16*sin on
  BOTH arms with phase a quarter-cycle off the legs, no elbow follow,
  no shoulder-girdle counter-rotation: stiff, unnatural sway (owner).
- Elbow flexion (forearm forward/up): LeftForeArm Z positive,
  RightForeArm Z negative (same mirror).
- Finger curl (tip toward palm): RightHand<finger><j> Z positive
  (tip d x=-0.042 per +0.5x3), LeftHand<finger><j> Z negative
  (tip d x=+0.031 per +0.5x3). Old talk gesture used -0.12 on Right
  fingers = extension, not curl. Finger local-Y is dead (0.0 tip move),
  local-X is splay/twist, not curl.
- Arm abduction away from torso: local-X positive lifts hand
  (d z=+0.11 both sides); clean_turn solver already owns clearance.

Natural walk arm swing (clinical gait): shoulder flexion/extension
~-15..+30 deg, opposite phase to same-side leg (left arm forward when
right leg forward), elbow flexion ~10 deg at back-swing rising to
~35 deg at forward-swing, shoulder girdle yaws opposite pelvis
(counter-rotation, ~6 deg), clavicle roll, wrist lag, fingers held in
relaxed curl with phase-lagged sway, slight lateral sway toward stance.
ROM clamps auto-correct any incoming pose like leg_anatomy.
"""
import math
D = math.radians
# euler sign multipliers: anatomical flexion -> local-Z euler
FLEX_SIGN = {"Left": 1.0, "Right": -1.0}
LIMITS = {  # anatomical degrees
    "shoulder_flexion": (-45.0, 120.0),
    "elbow_flexion": (0.0, 145.0),      # never hyperextend
    "wrist_flexion": (-70.0, 80.0),
    "finger_mcp": (-10.0, 90.0),
    "finger_pip": (0.0, 110.0),
    "finger_dip": (0.0, 70.0),
    "thumb_cmc": (-10.0, 60.0),
}
FINGERS = ("Index", "Middle", "Ring", "Pinky")

def _clamp(v, lo, hi): return min(hi, max(lo, v))

def finger_pose(side, curl, spread=0.0, thumb=None, point=False):
    """curl 0=open flat, 1=full fist. Per-joint anatomical distribution
    MCP 75 / PIP 105 / DIP 60 deg at curl=1, staggered per finger
    (pinky curls most, index least) like a real closing hand.
    thumb: opposition 0..1 (default follows curl). point: index extended."""
    s = FLEX_SIGN[side]
    pose = {}
    stagger = {"Index": 0.88, "Middle": 0.96, "Ring": 1.02, "Pinky": 1.10}
    for fi, f in enumerate(FINGERS):
        c = 0.04 if (point and f == "Index") else curl * stagger[f]
        mcp = _clamp(75 * c, *LIMITS["finger_mcp"])
        pip = _clamp(105 * c, *LIMITS["finger_pip"])
        dip = _clamp(60 * c, *LIMITS["finger_dip"])
        splay = spread * (fi - 1.5) * 0.06 * (1 - curl)
        pose[f"{side}Hand{f}1"] = (splay, 0.0, s * D(mcp))
        pose[f"{side}Hand{f}2"] = (0.0, 0.0, s * D(pip))
        pose[f"{side}Hand{f}3"] = (0.0, 0.0, s * D(dip))
    th = curl if thumb is None else thumb
    # thumb opposition: CMC rotates across palm (local-X) + curl (local-Z)
    pose[f"{side}HandThumb1"] = (-s * D(38 * th), 0.0, s * D(30 * th))
    pose[f"{side}HandThumb2"] = (0.0, 0.0, s * D(42 * th))
    pose[f"{side}HandThumb3"] = (0.0, 0.0, s * D(35 * th))
    return pose

HAND_POSES = {  # name -> (curl, spread, thumb, point)
    "open": (0.02, 1.0, 0.05, False),
    "relaxed": (0.32, 0.25, 0.30, False),
    "half": (0.55, 0.1, 0.55, False),
    "fist": (1.0, 0.0, 0.9, False),
    "point": (0.92, 0.0, 0.7, True),
    "grip": (0.78, 0.0, 0.85, False),
}

def hand_pose(side, name):
    curl, spread, thumb, point = HAND_POSES[name]
    return finger_pose(side, curl, spread, thumb, point)

def blend_hand(side, a, b, u):
    pa, pb = hand_pose(side, a), hand_pose(side, b)
    return {k: tuple(pa[k][i] * (1 - u) + pb[k][i] * u for i in range(3))
            for k in pa}

def walk_arms(phase, amp=1.0, t=0.0):
    """Both arms + girdle/spine counter-rotation at gait phase.
    phase 0 = left heel strike (leg_anatomy convention): right arm
    forward, left arm back; opposite at phase 0.5."""
    pose = {}
    for side, off in (("Left", 0.5), ("Right", 0.0)):
        # swing: +1 fully forward. Right fwd at ph0, Left fwd at ph.5
        sw = math.cos(2 * math.pi * (phase + (0.0 if side == "Right" else 0.5)))
        s = FLEX_SIGN[side]
        shoulder = (7.5 + 22.5 * sw) * amp          # -15..+30 deg
        elbow = (22.0 + 13.0 * sw) * amp            # 9..35, folds fwd
        wrist = (-6.0 - 8.0 * math.cos(2 * math.pi * (phase - 0.08 + (0.0 if side == "Right" else 0.5)))) * amp
        pose[side + "Arm"] = (0.0, 0.0, s * D(shoulder))
        pose[side + "ForeArm"] = (0.0, 0.0, s * D(elbow))
        pose[side + "Hand"] = (0.0, 0.0, s * D(wrist))
        # clavicle/girdle: protract forward-swing side, roll with sway
        pose[side + "Shoulder"] = (D(-2.5 * sw) * amp, D(5.0 * sw) * amp, 0.0)
        # fingers: relaxed curl, lagged sway, micro variation
        curl = 0.34 + 0.07 * math.cos(2 * math.pi * (phase - 0.12 + (0.0 if side == "Right" else 0.5))) * amp
        pose.update(finger_pose(side, curl, spread=0.2, thumb=0.32))
    # counter-rotation: thorax yaws opposite pelvis (pelvis roll in legs;
    # pelvis yaw ~ +6deg sin, thorax ~ -7deg sin, head stabilises +3)
    s = math.sin(2 * math.pi * phase)
    pose["Spine2"] = (0.0, D(-7.0) * s * amp, 0.0)
    pose["Spine1"] = (0.0, D(-3.5) * s * amp, 0.0)
    pose["HipsYaw"] = D(6.0) * s * amp   # caller adds to Hips euler[1]
    pose["Head"] = (0.0, D(3.0) * s * amp, D(1.5) * s * amp)
    return pose

def autocorrect_arms(pose):
    """Clamp arm/finger bones of any pose to anatomical ROM; report fixes.
    Catches mirrored-sign errors only via range, sign is caller contract."""
    pose = {k: tuple(v) for k, v in pose.items()}
    fixes = []
    for side in ("Left", "Right"):
        s = FLEX_SIGN[side]
        for bone, key in ((side + "Arm", "shoulder_flexion"),
                          (side + "ForeArm", "elbow_flexion"),
                          (side + "Hand", "wrist_flexion")):
            if bone not in pose: continue
            e = list(pose[bone]); deg = s * math.degrees(e[2])
            lo, hi = LIMITS[key]
            if not lo-0.01 <= deg <= hi+0.01:
                fixes.append(f"{bone} {key} {deg:.1f} -> {_clamp(deg,lo,hi):.1f} deg")
                e[2] = s * D(_clamp(deg, lo, hi)); pose[bone] = tuple(e)
        for f in FINGERS + ("Thumb",):
            for j, key in ((1, "finger_mcp"), (2, "finger_pip"), (3, "finger_dip")):
                b = f"{side}Hand{f}{j}"
                if b not in pose: continue
                e = list(pose[b]); deg = s * math.degrees(e[2])
                lo, hi = LIMITS[key]
                if not lo-0.01 <= deg <= hi+0.01:
                    fixes.append(f"{b} {key} {deg:.1f} -> {_clamp(deg,lo,hi):.1f} deg")
                    e[2] = s * D(_clamp(deg, lo, hi)); pose[b] = tuple(e)
    return pose, fixes
