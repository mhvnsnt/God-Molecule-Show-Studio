"""God Molecule Kevin+Mars performance wave 3 proof, Dec 21 2026.
New small finished cut reusing APPROVED STATIC line/voice/Rhubarb assets
(owner approved STATIC/HAIR Dec 20; this wave is a performance upgrade
proof on the same locked line, not a new approval claim).
Live-terrain preset, 854x480 native 24fps, Kevin static_v6_approved ONLY,
locked Kokoro am_michael, Mars floating head silent (never TTS),
title name only, exact subtitles, no em dashes. Episode 1 untouched.

Upgrades vs approved STATIC render_cuts.py:
- foot roll heel-strike/flat/toe-off with ToeBase + planted-foot
  grounding (root height from stance sole) + stride calibrated to
  measured stance-foot travel (skate gate)
- walk_arms counter-phase (arm_anatomy) replacing old same-sign swing
- look-at chain (spine/neck/head) toward Mars side / travel / camera,
  saccade micro-shifts leading gaze, blink tied to speech phrases
- idle weight shift + breathing life
- Mars geometric look tracking Kevin, stateful dread spring-lag, blink
"""
import json, math, os, subprocess, sys, time
import numpy as np
D = "/home/hatch/workspace/god-molecule-wave3-dec21"
SRC = "/home/hatch/workspace/god-molecule-static-hair-dec20"
sys.path.insert(0, "/home/hatch/workspace/god-molecule-nextcut-native24-dec20")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/controllers")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-armfinger-dec20")
sys.path.insert(0, D)
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance
from rig import Rz
from leg_anatomy import gait_leg, autocorrect_pose
from arm_anatomy import walk_arms, autocorrect_arms, finger_pose
from performance_wave3 import foot_roll, stance_weight, Spring, Saccades, blink_train, sm
from PIL import Image, ImageDraw, ImageFilter, ImageFont

assert "static_v6_approved" in STATIC, STATIC
FPS, DUR, W, H = 24, 12.0, 854, 480
NF = int(DUR * FPS)
TALK0, TALK_DUR = 2.6, 5.01
LINE = "Do you hear that? That is not silence. That is the universe clearing its throat."
CUES = json.load(open(f"{SRC}/out/static_rhubarb.json"))["mouthCues"]
POSE = {"A": {"MM": .8, "jaw": .05}, "B": {"EE": .45, "jaw": .08}, "C": {"EE": .35, "AA": .3, "jaw": .25},
        "D": {"AA": .8, "jaw": .5}, "E": {"OH": .7, "jaw": .25}, "F": {"OH": 1., "jaw": .08},
        "G": {"MM": .35, "EE": .3, "jaw": .05}, "H": {"EE": .3, "AA": .25, "jaw": .2}, "X": {"jaw": 0}}
SCALE = 0.85
X0, X1 = 0.10, 1.30
W0 = TALK0 + TALK_DUR + 0.35          # walk window start 7.96
SAC = Saccades(seed=21, dur=DUR, talk=(TALK0, TALK0 + TALK_DUR))

def state(t):
    face, x, walk, dist = -math.pi / 2, X0, 0., 0.
    if W0 <= t < W0 + 2.9:
        face = -math.pi / 2 + sm((t - W0) / .5) * math.pi / 2
        x = X0 + (X1 - X0) * sm((t - W0 - .5) / 2.0)
        walk = sm((t - W0 - .5) / .4) * (1 - sm((t - W0 - 2.1) / .4))
        dist = x - X0
    elif t >= W0 + 2.9:
        face = 0 + sm((t - W0 - 2.9) / .7) * math.pi * 0.75
        x = X1; dist = X1 - X0
    return x, face, walk, dist

def calibrate_stride():
    """Stride length (m/cycle) from measured stance ankle travel so
    planted foot speed matches root speed (minimum skate)."""
    xs, phs = [], np.arange(0.08, 0.501, 0.02)
    for ph in phs:
        p = dict(clean_pose(0, .3, .3))
        lp, _ = gait_leg("Left", ph); p.update(lp)
        fr, _, _ = foot_roll("Left", ph); p.update(fr)
        xs.append(kev.pose_matrices(p)[kev.bidx["LeftFoot"]][0, 3])
    dxdph = np.gradient(xs, phs)
    return float(np.clip(SCALE * np.mean(np.abs(dxdph)), 0.85, 1.12))

STRIDE = calibrate_stride()

def vis(t):
    lt = t - TALK0
    for q in CUES:
        if q["start"] <= lt < q["end"]:
            return POSE.get(q["value"], POSE["X"])
    return {"jaw": .02}

def gaze_target(t, walk):
    """Desired gaze yaw/pitch-up (rad, staged toward Mars side).
    Mars sits behind Kevin's shoulder in the preset staging, so gaze
    is authored to the Mars side of frame, distributed spine/neck/head
    like a real look-at chain; saccades lead it."""
    listen = sm((t - 1.1) / .7) * (1 - sm((t - TALK0 - TALK_DUR - .1) / .7))
    yaw = -0.34 * listen + 0.10 * sm((t - 11.0) / .6)     # settle to camera
    pitch = 0.20 * listen
    if walk > 0:  # look where he walks, glance back at Mars mid-walk
        glance = sm((t - (W0 + 1.45)) / .25) * (1 - sm((t - (W0 + 2.05)) / .3))
        yaw = yaw * (1 - walk) + (-0.42 * glance) * walk
        pitch = pitch * (1 - walk) + (0.16 * glance) * walk
    return yaw, pitch

def pose_at(t):
    x, face, walk, dist = state(t)
    breathe = math.sin(t * 2 * math.pi / 3.6)
    p = dict(clean_pose(0, .30, .30))
    def add(b, i, v):
        e = list(p.get(b, (0, 0, 0))); e[i] += v; p[b] = tuple(e)
    def blend(b, target, u):
        cur = p.get(b, (0, 0, 0))
        p[b] = tuple(cur[i] * (1 - u) + target[i] * u for i in range(3))
    # idle life: breathing + weight shift (pelvis roll, counter spine)
    shift = math.sin(t * 2 * math.pi / 7.3) * (1 - walk)
    add("Spine1", 0, .018 * breathe); add("Spine2", 0, .022 * breathe)
    add("LeftShoulder", 0, -.025 * breathe); add("RightShoulder", 0, -.025 * breathe)
    add("Hips", 2, .035 * shift); add("Spine1", 2, -.02 * shift)
    add("Head", 0, .012 * breathe)
    # look-at chain + saccade lead (micro-shift first, head follows)
    gy, gp = gaze_target(t, walk)
    sy, sp = SAC.offset(t)
    for bone, frac in (("Spine2", .18), ("Neck", .32), ("Head", .50)):
        add(bone, 1, frac * gy + (sy if bone == "Head" else sy * .3))
        add(bone, 0, -frac * gp - (sp if bone == "Head" else sp * .3))
    # talk gesture with real finger curl (right hand open/point beats)
    g = sm((t - TALK0) / .5) * (1 - sm((t - TALK0 - TALK_DUR + .4) / .5))
    if g > 0:
        add("RightForeArm", 1, -.22 * g * (0.6 + 0.4 * math.sin(t * 5)))
        add("RightForeArm", 2, -.25 * g); add("RightHand", 2, -.3 * g * math.sin(t * 5 + 1))
        add("LeftForeArm", 1, .12 * g * math.sin(t * 3))
        point = sm((t - 4.0) / .3) * (1 - sm((t - 5.4) / .3))
        curl = (0.15 + 0.75 * point) * g
        for b, e in finger_pose("Right", curl, spread=0.7 * (1 - point),
                                thumb=0.2 + 0.5 * point, point=point > 0.5).items():
            blend(b, e, g)
    knee_deg, ankle_deg, toe_deg = [], [], []
    ph = dist / STRIDE
    if walk > 0:
        for side, off in (("Left", 0.0), ("Right", 0.5)):
            lp, fx = gait_leg(side, ph + off); assert not fx, fx
            fr, ad, td = foot_roll(side, ph + off); lp.update(fr)
            knee_deg.append(math.degrees(lp[side + "Leg"][2]))
            ankle_deg.append(ad); toe_deg.append(td)
            for b, e in lp.items():
                blend(b, e, walk)
        # counter-phase walk arms (arm_anatomy), keep solver abduction x
        wa = walk_arms(ph, amp=1.0, t=t)
        hips_yaw = wa.pop("HipsYaw")
        for b, e in wa.items():
            if b.endswith("Arm") and not b.endswith("ForeArm"):
                e = (p[b][0], e[1], e[2])          # keep clearance abduction
            if b.endswith("ForeArm"):
                e = (p[b][0], e[1], e[2])
            if b in ("Spine1", "Spine2", "Head"):
                for i in range(3): add(b, i, e[i] * walk)
            else:
                blend(b, e, walk)
        add("Hips", 1, hips_yaw * walk)
        add("Hips", 2, .04 * math.sin(2 * math.pi * ph) * walk)
    p, fixes = autocorrect_pose(p); assert not fixes, fixes
    p, fixes = autocorrect_arms(p); assert not fixes, fixes
    return p, x, face, walk, dist, ph, knee_deg, ankle_deg, toe_deg, shift

class MarsPerf:
    """Stateful Mars: spring-lagged head tracking Kevin, dread springs
    driven by head motion + bob (not sine-only), blink."""
    def __init__(self):
        self.yaw, self.pitch = Spring(0.10, 20, 8.0), Spring(0.0, 20, 8.0)
        self.dreads = [(Spring(0, 30 + 4 * i, 5.2), Spring(0, 26 + 3 * i, 5.0))
                       for i in range(6)]
        self.prev_yaw = 0.10
    def pose(self, t, kev_x, dt):
        breathe = math.sin(t * 2 * math.pi / 4.4)
        mars_x = -1.02 + 0.55 * (kev_x - X0)
        bob = 0.34 + 0.045 * breathe
        # geometric look at Kevin head (approx world (kev_x,0,0.55))
        dx, dy, dz = kev_x - mars_x, 0.0 - 0.75, 0.55 - bob
        tgt_yaw = math.atan2(dx, 6.0) * 1.6 + 0.10   # staged eye/head yaw
        tgt_pitch = math.atan2(-dz, 6.0)
        yaw = self.yaw.step(tgt_yaw, dt)
        pitch = self.pitch.step(tgt_pitch, dt)
        yaw_vel = (yaw - self.prev_yaw) / max(dt, 1e-4); self.prev_yaw = yaw
        tilt = 0.08 * sm((t - 1.2) / .8) * (1 - sm((t - 10.2) / .8))
        head = (pitch + 0.02 * breathe, yaw, tilt)
        rots = {"head": head, "neck": tuple(h * 0.35 for h in head),
                "jaw": (0.01 + 0.008 * breathe, 0, 0),
                "eye.L": (pitch * 0.7, yaw * 0.85, 0),
                "eye.R": (pitch * 0.7, yaw * 0.85, 0)}
        for i, nm in enumerate(["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]):
            sx, sy = self.dreads[i]
            drive_x = -0.55 * yaw_vel * (0.7 + 0.12 * i) + 0.10 * math.sin(t * 1.15 + i)
            drive_y = 0.35 * yaw_vel + 0.08 * math.sin(t * 0.95 + i * 1.7)
            rots[nm] = (0.16 * sx.step(drive_x, dt), 0.14 * sy.step(drive_y, dt),
                        0.03 * math.sin(t * 0.8 + i))
        locs = {"root": (mars_x + 0.05 * math.sin(t * .5), 0.75, bob),
                "jaw": (0, 0, -0.004)}
        return mars.pose_matrices(rots, locs), mars_x

def camera(t, x):
    track = 0.38 * (x - X0)
    C = np.array([0.22 + track + 0.03 * math.sin(t * .35), 0., .72 + .015 * math.sin(t * .5)])
    return C + np.array([0.10 * math.sin(t * .3), -6.0, .16]), C, track

def project(p, cam, C):
    fw = C - cam; fw = fw / np.linalg.norm(fw)
    rt = np.cross(fw, [0, 0, 1]); rt = rt / np.linalg.norm(rt)
    up2 = np.cross(rt, fw)
    d = np.asarray(p, float) - cam; z = d @ fw
    focal = W * 0.5 / (18.0 / 50.0)
    return (W / 2 + focal * (d @ rt) / z, H / 2 - focal * (d @ up2) / z)

def sole_model_z(pm, side):
    ankle = pm[kev.bidx[side + "Foot"]][2, 3]
    toe = pm[kev.bidx[side + "ToeBase"]][2, 3]
    return min(ankle - 0.120, toe - 0.040)   # measured sole offsets, rest -0.894

def precompute():
    mars_perf = MarsPerf()
    root_spring = Spring(0.762, 160, 22)
    corr_spring = Spring(0.0, 70, 15)
    planted = {"Left": None, "Right": None}
    corr = 0.0; prev_x_eff = None
    frames, gate_series = [], {"knee": [], "ankle": [], "toe": [], "clear_mm": [],
                               "stance_foot": {"Left": [], "Right": []},
                               "sole_clear_mm": {"Left": [], "Right": []},
                               "hand_fwd": {"Left": [], "Right": []},
                               "hip_flex": {"Left": [], "Right": []},
                               "facing_dot_vel": [], "root_z": []}
    prev_x = None
    for i in range(NF):
        t = i / FPS
        kp, x, face, walk, dist, ph, kd, ad, td, shift = pose_at(t)
        gate_series["knee"] += kd; gate_series["ankle"] += ad; gate_series["toe"] += td
        v = vis(t)
        kp["Jaw"] = (v.get("jaw", .02) * .20, 0, 0)
        kpose = kev.pose_matrices(kp)
        # planted-foot grounding: root height from stance-weighted sole
        wsum, sole_w = 0.0, 0.0
        for side, off in (("Left", 0.0), ("Right", 0.5)):
            w = stance_weight(ph + off) * walk + (1 - walk) * 0.5
            sole_w += w * sole_model_z(kpose, side); wsum += w
        sole_w /= max(wsum, 1e-6)
        lowest = min(sole_model_z(kpose, "Left"), sole_model_z(kpose, "Right"))
        root_z_tgt = max(-SCALE * sole_w, -SCALE * lowest) + 0.002
        root_z = root_spring.x + 0.92 * (root_z_tgt - root_spring.x); root_spring.x = root_z
        # planted-foot locking: stance foot world x held at its strike
        # target; root correction absorbs gait-curve nonlinearity
        if walk > 0.5:
            cw, csum = 0.0, 0.0
            for side, off in (("Left", 0.0), ("Right", 0.5)):
                w = stance_weight(ph + off)
                foot_wx = x + corr + SCALE * kpose[kev.bidx[side + "Foot"]][0, 3]
                if w > 0.5 and planted[side] is None:
                    planted[side] = foot_wx
                if w < 0.15:
                    planted[side] = None
                if planted[side] is not None and w > 0:
                    cw += w * (planted[side] - (x + SCALE * kpose[kev.bidx[side + "Foot"]][0, 3]))
                    csum += w
            corr_tgt = cw / csum if csum > 0 else corr
        else:
            planted = {"Left": None, "Right": None}; corr_tgt = 0.0
        corr = corr + 0.92 * (corr_tgt - corr)
        if walk > 0.5 and prev_x_eff is not None and x + corr < prev_x_eff:
            corr = prev_x_eff - x   # root never reverses in gait
        x = x + corr; prev_x_eff = x
        gate_series["root_z"].append(root_z)
        lat_y = 0.014 * shift + 0.018 * math.sin(2 * math.pi * ph) * walk
        model = np.eye(4); model[:3, :3] = Rz(face) * SCALE
        model[:3, 3] = [x, lat_y, root_z]
        # gate measurements in world
        for side, off in (("Left", 0.0), ("Right", 0.5)):
            fj = model[:3, :3] @ kpose[kev.bidx[side + "Foot"]][:3, 3] + model[:3, 3]
            sole_world = root_z + SCALE * sole_model_z(kpose, side)
            gate_series["sole_clear_mm"][side].append(sole_world * 1000)
            if walk > 0.85 and 0.08 <= (ph + off) % 1.0 <= 0.50:
                gate_series["stance_foot"][side].append((t, fj[0]))
            hj = model[:3, :3] @ kpose[kev.bidx[side + "Hand"]][:3, 3] + model[:3, 3]
            gate_series["hand_fwd"][side].append(hj[0] - x if walk > 0.85 else None)
            gate_series["hip_flex"][side].append(
                -math.degrees(kp[side + "UpLeg"][2]) if walk > 0.85 else None)
        if prev_x is not None and walk > 0.85:
            vel = np.array([x - prev_x, 0.0]); fwd = np.array([math.cos(face), math.sin(face)])
            if np.linalg.norm(vel) > 1e-6:
                gate_series["facing_dot_vel"].append(float(fwd @ vel / np.linalg.norm(vel)))
        prev_x = x
        if i % 6 == 0:
            gate_series["clear_mm"].append(
                float(min(clearance(kp, "Left").min(), clearance(kp, "Right").min())) * 1000)
        cam, C, track = camera(t, x)
        mpose, mars_x = mars_perf.pose(t, x, 1 / FPS)
        kv = np.zeros(25, np.float32)
        mars_blink = blink_train(t, talk=(99, 100), phrase_ends=(), seed_off=1.3)
        kev_blink = blink_train(t, talk=(TALK0, TALK0 + TALK_DUR),
                                phrase_ends=(4.15, TALK0 + TALK_DUR))
        kv[0] = kv[1] = mars_blink; kv[6] = 0.15; kv[24] = .3
        for j, kk in enumerate(["blink_R", "blink_L", "AA", "OH", "EE", "MM", "FV", "smile"]):
            kv[17 + j] = kev_blink if "blink" in kk else (.3 if kk == "smile" else v.get(kk, 0))
        frames.append(dict(t=t, x=x, face=face, walk=walk, track=track, cam=cam, C=C,
                           kpose=kpose, mpose=mpose, kv=kv, model=model, mars_x=mars_x,
                           kp={k: tuple(vv) for k, vv in kp.items()}, root_z=root_z))
    return frames, gate_series

def gate_json(gs, bg_diffs):
    def corr(a, b):
        pairs = [(u, v) for u, v in zip(a, b) if u is not None and v is not None]
        A = np.array([p[0] for p in pairs]); B = np.array([p[1] for p in pairs])
        return round(float(np.corrcoef(A, B)[0, 1]), 3), len(pairs)
    skate = {}
    for side in ("Left", "Right"):
        pts = gs["stance_foot"][side]
        vels = [abs((pts[j + 1][1] - pts[j][1]) / (pts[j + 1][0] - pts[j][0]))
                for j in range(len(pts) - 1) if pts[j + 1][0] - pts[j][0] < 0.06]
        skate[side] = {"mean_abs_mps": round(float(np.mean(vels)), 3) if vels else None,
                       "max_mps": round(float(np.max(vels)), 3) if vels else None,
                       "samples": len(vels)}
    sole = {s: {"min_mm": round(min(gs["sole_clear_mm"][s]), 1),
                "max_mm": round(max(gs["sole_clear_mm"][s]), 1)} for s in ("Left", "Right")}
    return {
        "cut": "wave3-static-performance", "rig": "static_v6_approved ONLY",
        "fps": FPS, "frames": NF, "resolution": [W, H],
        "environment": "live 3D heightfield terrain rendered per frame (terrain_live), no plate/parallax",
        "line_reused_approved": LINE, "voice": "Kokoro am_michael locked (approved STATIC asset)",
        "mars": "floating head, silent, never TTS",
        "stride_calibrated_m": round(STRIDE, 3),
        "clearance_min_mm": round(min(gs["clear_mm"]), 1),
        "knee_deg": {"min": round(min(gs["knee"]), 1), "max": round(max(gs["knee"]), 1),
                     "hyperextension_frames": int(sum(1 for k in gs["knee"] if k < 0))},
        "ankle_deg": {"min": round(min(gs["ankle"]), 1), "max": round(max(gs["ankle"]), 1)},
        "toe_mtp_deg": {"min": round(min(gs["toe"]), 1), "max": round(max(gs["toe"]), 1),
                        "toe_off_peak_expected": 48},
        "stance_foot_skate": skate,
        "sole_clearance_mm": sole,
        "arm_counterphase_corr_handfwd_vs_same_side_hipflex":
            {s: corr(gs["hand_fwd"][s], gs["hip_flex"][s])[0] for s in ("Left", "Right")},
        "facing_dot_velocity_min": round(min(gs["facing_dot_vel"]), 4) if gs["facing_dot_vel"] else None,
        "root_z_range_m": [round(min(gs["root_z"]), 3), round(max(gs["root_z"]), 3)],
        "bg_consecutive_diff": {"min_mean_abs": round(min(bg_diffs), 3),
                                "held_frames": int(sum(1 for d in bg_diffs if d == 0))} if bg_diffs else None,
        "saccades": len(SAC.events),
    }

class Terrain:
    def __init__(self):
        self.p = subprocess.Popen([f"{SRC}/terrain_live",
                                   "/home/hatch/workspace/god-molecule-mountain-depth-dec20/scene.bin"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL)
    def frame(self, t, track, x):
        camx = -6.0 + track * 26.0 + 1.6 * math.sin(t * .22)
        camy = 8.0 + 0.7 * math.sin(t * .3)
        camz = -38.0 + 5.0 * sm(t / DUR) + 2.0 * (x - X0)
        yaw = 0.015 * math.sin(t * .25) - track * 0.05
        pitch = 0.02 + 0.008 * math.sin(t * .4)
        self.p.stdin.write(f"{t:.4f} {camx:.3f} {camy:.3f} {camz:.3f} {yaw:.4f} {pitch:.4f}\n".encode())
        self.p.stdin.flush()
        raw = self.p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: raise RuntimeError("terrain_live died")
        return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    def close(self):
        self.p.stdin.close(); self.p.wait()

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def contact_shadow(frame, fr):
    sh = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(sh)
    for side in ("Left", "Right"):
        fj = fr["model"][:3, :3] @ fr["kpose"][kev.bidx[side + "Foot"]][:3, 3] + fr["model"][:3, 3]
        sole = fr["root_z"] + SCALE * sole_model_z(fr["kpose"], side)
        gx, gy = project([fj[0], fj[1], 0.0], fr["cam"], fr["C"])
        hgt = max(0.0, sole)
        alpha = int(225 * max(0.22, 1.0 - hgt * 5.0))   # planted = darkest/tightest
        rx, ry = 38 + hgt * 95, 10 + hgt * 24
        dr.ellipse([gx - rx, gy - ry, gx + rx, gy + ry], fill=alpha)
    gx, gy = project([fr["x"], 0, 0.0], fr["cam"], fr["C"])
    dr.ellipse([gx - 66, gy - 14, gx + 66, gy + 14], fill=88)
    mx, my = project([fr["mars_x"], 0.75, 0.0], fr["cam"], fr["C"])
    dr.ellipse([mx - 78, my - 15, mx + 78, my + 15], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    a = np.asarray(sh, np.float32) / 255.0
    return np.clip(frame.astype(np.float32) * (1.0 - 0.62 * a[:, :, None]), 0, 255).astype(np.uint8)

def title_overlay(frame, t):
    if t >= 1.6: return frame
    a = sm(t / .35) * (1 - sm((t - 1.05) / .5))
    im = Image.fromarray(frame); dr = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, 54); txt = "God Molecule"
    bb = dr.textbbox((0, 0), txt, font=f)
    dr.text(((W - (bb[2] - bb[0])) / 2, 386), txt, font=f,
            fill=(255, 255, 255, int(255 * a)), stroke_width=2,
            stroke_fill=(0, 0, 0, int(200 * a)))
    return np.asarray(im)

def grain_overlay(frame, t, i):
    burst = max(sm((t - .9) / .15) * (1 - sm((t - 2.4) / .3)),
                sm((t - 7.9) / .15) * (1 - sm((t - 8.6) / .3))) * 0.16
    if burst <= 0.01: return frame
    rng = np.random.default_rng(7 + i)
    noise = np.repeat(np.repeat(rng.integers(0, 255, (H // 2, W // 2, 1)).astype(np.float32), 2, 0), 2, 1)
    return np.clip(frame.astype(np.float32) * (1 - burst) + noise * burst, 0, 255).astype(np.uint8)

WANT = {17: "title", 43: "listen-lookat", 82: "talk", 125: "talk-point",
        211: "walk-footroll", 228: "walk-glance", 254: "turn", 278: "settle"}

def render_segment(seg):
    data = np.load(f"{D}/out/precompute.npz", allow_pickle=True)
    frames, gs = list(data["frames"]), data["gate"].item()
    terrain = Terrain()
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
                              env={**os.environ, "OMP_NUM_THREADS": "1"},
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                           f"{D}/out/wave3-seg{seg[0]}.mp4"], stdin=subprocess.PIPE)
    bg_diffs, prev_bg, stills = [], None, {}
    for i in range(seg[0], seg[1]):
        fr = frames[i]; t = fr["t"]
        bgf = terrain.frame(t, fr["track"], fr["x"])
        if prev_bg is not None:
            bg_diffs.append(float(np.abs(bgf.astype(np.int16) - prev_bg).mean()))
        prev_bg = bgf.astype(np.int16)
        hdr = np.array([*fr["cam"], *fr["C"], 50, .95, 1.02, 1.05, .9, 1, 1.05, 0, .002, .004, 1.1, .55, .92, 2.], np.float32)
        allpose = np.vstack([fr["mpose"].reshape(-1, 16), fr["kpose"].reshape(-1, 16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bgf.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(fr["kv"].tobytes())
        raster.stdin.write(fr["model"].astype(np.float32).tobytes()); raster.stdin.flush()
        raw = raster.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: raise RuntimeError("raster died")
        frame = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        frame = contact_shadow(frame, fr)
        frame = grain_overlay(frame, t, i)
        frame = title_overlay(frame, t)
        if i in WANT: stills[i] = frame.copy()
        ff.stdin.write(frame.tobytes())
    raster.stdin.close(); raster.wait(); terrain.close()
    ff.stdin.close(); ff.wait()
    np.savez(f"{D}/out/seg{seg[0]}-meta.npz", bg_diffs=np.array(bg_diffs),
             stills=np.array(stills, dtype=object))
    print("SEG DONE", seg, flush=True)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "precompute":
        t0 = time.time(); frames, gs = precompute()
        np.savez(f"{D}/out/precompute.npz", frames=np.array(frames, dtype=object),
                 gate=np.array(gs, dtype=object))
        print("STRIDE", round(STRIDE, 3), "precompute secs", round(time.time() - t0, 1))
        print(json.dumps(gate_json(gs, []), indent=1))
    elif mode == "segment":
        render_segment((int(sys.argv[2]), int(sys.argv[3])))
    elif mode == "gate":
        data = np.load(f"{D}/out/precompute.npz", allow_pickle=True)
        gs = data["gate"].item(); diffs = []
        for s in (0, 72, 144, 216):
            diffs += list(np.load(f"{D}/out/seg{s}-meta.npz", allow_pickle=True)["bg_diffs"])
        gate = gate_json(gs, diffs)
        json.dump(gate, open(f"{D}/out/wave3-gate.json", "w"), indent=1)
        print(json.dumps(gate, indent=1))
