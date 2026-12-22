"""Gate: Kevin skeletal walk/talk/blink + Mars keys in Godot (Dec 21).
Measured: GLB skin/morph structure, morph peak preservation vs approved
static, anatomical gait ranges (leg_anatomy + wave3 foot roll), FK sole
clearance + arm self-collision clearance on static_v6_approved, Godot
telemetry (facing, sole, blink, visemes, dread, Mars silent), proof media.
"""
import json, math, os, struct, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
checks = []
def chk(name, ok, detail=""):
    checks.append((name, bool(ok), str(detail)))

def glb_json(path):
    d = open(path, "rb").read()
    ln = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20+ln])

for name, bones, morphs in [("kevin", 53, ["blink_R", "blink_L", "AA", "OH", "EE", "MM", "FV", "smile"]),
                            ("mars", 12, ["blink_L", "blink_R", "AA", "OH", "EE", "MM", "smile"])]:
    g = glb_json(os.path.join(ROOT, f"project/assets/{name}_skel.glb"))
    chk(f"{name} skin joints", len(g["skins"][0]["joints"]) == bones, len(g["skins"][0]["joints"]))
    chk(f"{name} IBM present", "inverseBindMatrices" in g["skins"][0])
    attrs = g["meshes"][0]["primitives"][0]["attributes"]
    chk(f"{name} JOINTS/WEIGHTS", "JOINTS_0" in attrs and "WEIGHTS_0" in attrs)
    names = g["meshes"][0]["extras"]["targetNames"]
    chk(f"{name} morphs", all(m in names for m in morphs), names)
    chk(f"{name} morph targets", len(g["meshes"][0]["primitives"][0]["targets"]) == len(names))

rep = json.load(open(os.path.join(ROOT, "skeletal_build_report.json")))
for char in ("kevin", "mars"):
    for m, v in rep[char]["morphs"].items():
        chk(f"{char} morph {m} peak preserved", v["dec_max_mm"] >= 0.99 * v["src_max_mm"],
            f"{v['dec_max_mm']}/{v['src_max_mm']}mm")
    chk(f"{char} weight sums", rep[char]["weight_sum_min"] > 0.99, rep[char]["weight_sum_min"])
chk("kevin src verts approved", rep["kevin"]["src_verts"] == 389329)
chk("mars src verts approved", rep["mars"]["src_verts"] == 185099)

# anatomical gait + FK clearance on approved rig
for d in ("god-molecule-nextcut-native24-dec20",
          "god-molecule-kevin-approved-rig-dec20/controllers",
          "god-molecule-wave3-dec21", "god-molecule-armfinger-dec20"):
    sys.path.insert(0, f"/home/hatch/workspace/{d}")
from clean_turn import clean_pose, kev, clearance
from leg_anatomy import gait_leg, KNEE_KEYS
from performance_wave3 import foot_roll
import numpy as np
knee = [v for _, v in KNEE_KEYS]
chk("knee range 5..62", min(knee) == 5.0 and max(knee) == 62.0, knee)
soles, clears, ankles, toes = [], [], [], []
for ph in np.arange(0, 1, 0.02):
    p = dict(clean_pose(0, .3, .3))
    for side, off in (("Left", 0), ("Right", .5)):
        lp, fx = gait_leg(side, ph + off)
        assert not fx, fx
        fr, ad, td = foot_roll(side, ph + off)
        lp.update(fr); p.update(lp)
        ankles.append(ad); toes.append(td)
    pm = kev.pose_matrices(p)
    bob = 0.035 * abs(math.sin(2 * math.pi * ph))
    for side in ("Left", "Right"):
        ankle = pm[kev.bidx[side + "Foot"]][2, 3]
        toe = pm[kev.bidx[side + "ToeBase"]][2, 3]
        soles.append(min(ankle - 0.120, toe - 0.040) + 0.894 + bob)
    clears.append(min(clearance(p, "Left").min(), clearance(p, "Right").min()))
chk("FK sole clearance >=0", min(soles) >= 0, f"min {min(soles)*1000:.1f}mm swing max {max(soles)*1000:.0f}mm")
chk("FK arm clearance >=0", min(clears) >= 0, f"min {min(clears)*1000:.1f}mm")
chk("ankle roll range", min(ankles) >= -24.5 and max(ankles) <= 13.5, f"{min(ankles):.1f}..{max(ankles):.1f}")
chk("toe-off MTP peak 48", abs(max(toes) - 48.0) < 0.6, max(toes))

main = open(os.path.join(ROOT, "project/main.gd")).read()
chk("no em dash show text", "\u2014" not in main)
chk("Mars silent visemes zero", 'Mars silent: visemes held at zero' in main)
chk("double head feature", "MarsBackgroundHeadFeature" in main)
chk("kevin approved only", "kevin_skel.glb" in main and "static_v6_approved" in main)

tele_path = os.path.join(ROOT, "project/telemetry.json")
if os.path.exists(tele_path):
    t = json.load(open(tele_path))
    chk("telemetry frames >=144", t["frames"] >= 144, t["frames"])
    chk("telemetry knee 5..62", 4.0 <= t["knee_min"] and t["knee_max"] <= 63.0,
        f"{t['knee_min']}..{t['knee_max']}")
    chk("zero hyperextension", t["hyperext_frames"] == 0)
    chk("facing dot velocity", t["facing_dot_min"] > 0.98, t["facing_dot_min"])
    chk("sole no penetration", t["sole_min_m"] >= -0.01, t["sole_min_m"])
    chk("kev blink exercised", t["kev_blink_max"] > 0.8, t["kev_blink_max"])
    chk("mars blink exercised", t["mars_blink_max"] > 0.8, t["mars_blink_max"])
    chk("visemes exercised", all(t["viseme_max"].get(k, 0) > 0.3 for k in ("AA", "OH", "EE", "MM")),
        t["viseme_max"])
    chk("mars viseme silent", t["mars_viseme_max"] == 0.0)
    chk("dread springs move", t["dread_max_rad"] > 0.01, t["dread_max_rad"])
    chk("arm counter-phase corr", t["arm_counterphase_corr_left"] < -0.5,
        t["arm_counterphase_corr_left"])
    chk("fft honest false", t["fft_executed"] is False)
    chk("gta/nms zero", t["gta_nms_files"] == 0)
else:
    chk("telemetry present", False, "missing")

for f in ("god-molecule-godot-kevin-mars-dec21.mp4",
          "god-molecule-godot-kevin-mars-contact-dec21.jpg"):
    p = os.path.join("/home/hatch/workspace/your_files", f)
    chk(f"proof {f}", os.path.exists(p) and os.path.getsize(p) > 10000,
        os.path.getsize(p) if os.path.exists(p) else "missing")

fails = [c for c in checks if not c[1]]
print(f"GATE {len(checks)-len(fails)}/{len(checks)} pass")
for n, ok, d in checks:
    print(("PASS " if ok else "FAIL ") + n + (f" [{d}]" if d else ""))
json.dump({"pass": len(checks) - len(fails), "total": len(checks),
           "fails": [f[0] for f in fails],
           "fk_sole_min_mm": round(float(min(soles)) * 1000, 1),
           "fk_arm_clearance_min_mm": round(float(min(clears)) * 1000, 1)},
          open(os.path.join(ROOT, "gate_metrics.json"), "w"), indent=1)
