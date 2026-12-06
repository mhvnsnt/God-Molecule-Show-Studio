"""Stage inputs for TRIPPEDD measure_eyelids_semantic.py (own code).

Converts my mvmp478 landmarks.json (normalized coords) into the
measure_face.py stage-2 format the eyelid script expects
({"points": [{"i","x","y","z"}] with x/y in PIXELS}), and writes an
alias-augmented face_anatomy.json: the TRIPPEDD script names the eye
corners by the subject's side (33 = eye_right_outer), while my
measure_face_ortho.py named them by the viewer's side — same physical
points, so both names are provided.
"""
import json
from pathlib import Path

S2 = Path("/home/hatch/workspace/god-molecule/stream2")
WORK = S2 / "derived" / "renders" / "_rig_measure"
WORK.mkdir(parents=True, exist_ok=True)

lm = json.loads((S2 / "derived" / "mvmp478" / "landmarks.json").read_text())
w, h = int(lm["width"]), int(lm["height"])
points = [
    {"i": i, "x": round(p[0] * w, 3), "y": round(p[1] * h, 3), "z": round(p[2], 6)}
    for i, p in enumerate(lm["landmarks"])
]
(WORK / "landmarks.json").write_text(json.dumps(
    {"width": w, "height": h, "points": points}, indent=2) + "\n")

face = json.loads((S2 / "derived" / "rig_measure" / "face_anatomy.json").read_text())
lm_pts = face["landmarks"]
# Alias the eye corners to the TRIPPEDD naming (subject side).
aliases = {
    "eye_right_outer": lm_pts["eye_left_outer"],
    "eye_left_outer": lm_pts["eye_right_outer"],
    "eye_right_inner": lm_pts["eye_left_inner"],
    "eye_left_inner": lm_pts["eye_right_inner"],
}
face["landmarks"] = {**lm_pts, **aliases}
(WORK / "face_anatomy.json").write_text(json.dumps(face, indent=2) + "\n")

cam = json.loads((S2 / "derived" / "proofs" / "ortho_camera.json").read_text())
(WORK / "ortho_camera.json").write_text(json.dumps(cam, indent=2) + "\n")

import shutil
shutil.copy(S2 / "references" / "mediapipe_face_semantics.json",
            S2 / "derived" / "config" / "mediapipe_face_semantics.json")
print("STAGED", len(points), "landmark points;",
      len(face["landmarks"]), "anatomy points (with eye-corner aliases)")
print("work dir:", WORK)
