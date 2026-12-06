"""Ortho measurement: MediaPipe pixels -> 3D anatomy (own code, Blender 5.2).

Follows the measure_face.py method (TRIPPEDD, pinned commit): render an
ORTHOGRAPHIC front view, run MediaPipe on it, raycast each landmark pixel
back onto the real surface. Orthographic matters: a pixel IS a world column,
so the back-projection is exact.
Stage 1 (render) is already done by render_lod2_proofs.py (ortho PNG +
ortho_camera.json). Stage 2 (MediaPipe) is done by mvmp478.py. This is
stage 3: raycast -> 3D, writing face_anatomy.json (named anchor points) and
mouth-frame.json (the measured mouth frame the oral bridge needs).

Run: blender -b <textured.blend> --python measure_face_ortho.py -- \
  --landmarks <landmarks.json> --ortho-camera <ortho_camera.json> \
  --work <out dir> --mesh MARS_LOD2
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
import mathutils

GROUPS = {
    "chin": [152], "jaw_left": [172], "jaw_right": [397],
    "mouth_left": [61], "mouth_right": [291],
    "upper_lip": [13], "lower_lip": [14],
    "nose_tip": [1], "nose_bridge": [168],
    "eye_left_outer": [33], "eye_left_inner": [133],
    "eye_left_top": [159], "eye_left_bottom": [145],
    "eye_right_outer": [263], "eye_right_inner": [362],
    "eye_right_top": [386], "eye_right_bottom": [374],
    "brow_left": [105], "brow_right": [334],
    "forehead": [10], "cheek_left": [50], "cheek_right": [280],
    "ear_left": [234], "ear_right": [454],
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--landmarks", required=True)
    ap.add_argument("--ortho-camera", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--mesh", default="MARS_LOD2")
    return ap.parse_args(argv)


def main():
    a = parse_args()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    lm = json.loads(Path(a.landmarks).read_text())
    cam_info = json.loads(Path(a.ortho_camera).read_text())
    osc = float(cam_info["orthoScale"])
    bounds = cam_info["bounds"]
    centre = mathutils.Vector(bounds["centre"])
    mn = mathutils.Vector(bounds["min"])
    width = height = int(lm.get("width", 1024)), int(lm.get("height", 1024))
    width = int(lm["width"])
    height = int(lm["height"])
    mesh = bpy.data.objects.get(a.mesh)
    if mesh is None:
        raise RuntimeError(f"MEASURE_FACE: FAIL — mesh {a.mesh} not in blend")
    deps = bpy.context.evaluated_depsgraph_get()
    # KD-tree fallback: the decimated mesh has small holes (the black crack
    # lines in the renders). A ray through a hole hits the back of the skull,
    # so any hit behind the head centre falls back to the nearest front
    # surface vertex near the same (x, z) column.
    from mathutils.kdtree import KDTree
    verts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    kd = KDTree(len(verts))
    for i, p in enumerate(verts):
        kd.insert(tuple(p), i)
    kd.balance()

    def pixel_to_world(px, py):
        u = (px / width) - 0.5
        v = 0.5 - (py / height)
        x = centre.x + u * osc
        z = centre.z + v * osc
        origin = mathutils.Vector((x, mn.y - 1.0, z))
        hit, loc, nor, *_ = bpy.context.scene.ray_cast(deps, origin, mathutils.Vector((0, 1, 0)))
        if hit and loc.y <= centre.y:
            return (True, loc.copy())
        # Hole fallback: the most forward vertex inside a TIGHT (x, z) column
        # around the ray (widened only if empty). The previous loose version
        # searched a 3-D ball around an interior point and wandered 22 cm off.
        best = None
        for tol in (0.008, 0.015, 0.03, 0.06):
            col = [q for q in verts if abs(q.x - x) < tol and abs(q.z - z) < tol]
            if col:
                best = min(col, key=lambda q: q.y)
                break
        if best is not None:
            return (True, best.copy())
        return (hit, loc.copy() if hit else None)

    by_index = {i: (p[0] * width, p[1] * height) for i, p in enumerate(lm["landmarks"])}
    measured, missed = {}, []
    for name, idxs in GROUPS.items():
        hits = []
        for i in idxs:
            if i not in by_index:
                continue
            hit, loc = pixel_to_world(*by_index[i])
            if hit:
                hits.append(loc)
        if hits:
            avg = sum(hits, mathutils.Vector()) / len(hits)
            measured[name] = [round(c, 5) for c in avg]
        else:
            missed.append(name)
    face_anatomy = {
        "lod": "LOD2",
        "method": "orthographic render -> MediaPipe Face Landmarker -> raycast onto the real surface",
        "faceDirection": [0, -1, 0],
        "bounds": cam_info["bounds"],
        "landmarks": measured,
        "missed": missed,
        "landmarkCount": lm["count"],
    }
    (work / "face_anatomy.json").write_text(json.dumps(face_anatomy, indent=2) + "\n")

    # Mouth frame for the oral bridge: corners + centre from the measured
    # landmarks, lip plane from the centre depth, outward normal = face dir.
    ml = measured.get("mouth_left")
    mr = measured.get("mouth_right")
    ul = measured.get("upper_lip")
    ll = measured.get("lower_lip")
    if not (ml and mr and ul and ll):
        raise RuntimeError("MEASURE_FACE: FAIL — mouth landmarks missing from face_anatomy")
    centre_m = [(ul[0] + ll[0]) / 2, (ul[1] + ll[1]) / 2, (ul[2] + ll[2]) / 2]
    import math as _math
    mouth_frame = {
        "schema": "god-molecule.mars-mouth-frame.v1",
        "source": "ortho render + MediaPipe 478 + raycast onto MARS_LOD2",
        "center": [round(c, 6) for c in centre_m],
        "left_corner": ml,
        "right_corner": mr,
        "top_mid": ul,
        "bottom_mid": ll,
        "mouth_width": round(_math.dist(ml, mr), 6),
        "mouth_height": round(_math.dist(ul, ll), 6),
        "plane_y": round(centre_m[1], 6),
        "outward_normal": [0.0, -1.0, 0.0],
    }
    (work / "mouth-frame.json").write_text(json.dumps(mouth_frame, indent=2) + "\n")
    print(f"MEASURED {len(measured)} anatomical points ({lm['count']} landmarks)")
    for k in ["chin", "mouth_left", "mouth_right", "upper_lip", "lower_lip",
              "eye_left_outer", "eye_right_outer", "nose_tip", "ear_left", "ear_right"]:
        if k in measured:
            print(f"  {k:16s} {[round(c, 3) for c in measured[k]]}")
    if missed:
        print("  NOT HIT BY RAYCAST (reported, not invented): " + ", ".join(missed))
    print(json.dumps(mouth_frame, indent=2))
    print("MEASURE_FACE: DONE")


if __name__ == "__main__":
    main()
