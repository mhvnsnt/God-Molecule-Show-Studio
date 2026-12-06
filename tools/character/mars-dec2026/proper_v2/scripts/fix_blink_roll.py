"""Fix the blink shape keys in MARS_proper_v2_eyes_fixed.blend.

Measured defect (blink_gap.py raycast, front rays over the eye opening):
at blink=1.0, 47% of rays over the image-left eye and 21% over the
image-right eye still hit the eyeball — the blink does not close the eyes.
Cause: build_c_rig.py gave the upper lid a +4mm BACKWARD roll
(ey_gaze * 0.004) as it descends 24mm. The eyeball's front pole sits ~2mm
in FRONT of the lid plane, so the descending lid slides BEHIND the ball
instead of over the front of it, and the ball stays visible through the
opening. The lower lid was fine (its margin already sits in front of the
ball, and it rises 8mm).

Fix: flip the upper lid's roll from +4mm back to -4mm FORWARD
(-ey_gaze * 0.004), so the lid descends while rolling FORWARD over the
front of the ball, hugging it (like a real lid rolling over the cornea).
Travel amounts are unchanged (upper down 24mm, lower up 8mm), the eyeball
is not touched, the mouth is not touched. Only the Y component of the
upper-lid offsets in blink_L / blink_R changes, by -0.008 * falloff.
"""
import bpy
import numpy as np

F = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_eyes_fixed.blend"
ALOG = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"
import json
alog = json.load(open(ALOG))

bpy.ops.wm.open_mainfile(filepath=F)
head = bpy.data.objects["MARS_LOD2_proper"]
sk = head.data.shape_keys
basis = sk.key_blocks["Basis"]
n = len(head.data.vertices)
base = np.empty(n * 3, dtype=float)
basis.data.foreach_get("co", base)
base = base.reshape(n, 3)

for side, key in (("negX", "eye_negX"), ("posX", "eye_posX")):
    kb = sk.key_blocks[f"blink_{'L' if side == 'negX' else 'R'}"]
    ef = alog[key]
    ez_up = np.array(ef["ez_up"], dtype=float)
    ey_gaze = np.array(ef["ey_gaze"], dtype=float)
    cur = np.empty(n * 3, dtype=float)
    kb.data.foreach_get("co", cur)
    cur = cur.reshape(n, 3)
    off = cur - base
    # upper-lid verts: offset has a negative component along ez_up (down 24mm max)
    along = off @ ez_up
    upper = along < -0.001
    fall = np.zeros(n)
    fall[upper] = -along[upper] / 0.024
    # flip the back-roll (+ey_gaze*0.004*fall) to a forward roll (-ey_gaze*0.004*fall):
    # subtract 2 * ey_gaze * 0.004 * fall
    new = cur.copy()
    new[upper] -= (ey_gaze * 0.008)[None, :] * fall[upper][:, None]
    kb.data.foreach_set("co", new.reshape(-1))
    moved = (np.abs(new - cur).max(axis=1) > 0.0005).sum()
    print(f"{kb.name}: flipped roll on {int(moved)} upper-lid verts, "
          f"max Y change {float(np.abs(new - cur)[:, 1].max()) * 1000:.1f}mm, "
          f"max total change {float(np.abs(new - cur).max(axis=1).max()) * 1000:.1f}mm")

bpy.ops.wm.save_mainfile()
print("SAVED", F)
