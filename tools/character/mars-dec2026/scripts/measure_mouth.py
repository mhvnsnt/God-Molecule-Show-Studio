"""Measure the mouth — the real contour, not a bounding-box guess (own code).

Implements the method documented in TRIPPEDD measure_mouth.py (pinned
commit ac5f1d85; read as plain text — that repo script is NOT executed
here, per the execution-risk notice on the pinned checkout): raycast the
MediaPipe lip + jaw contours onto the real surface, take the eye contours
from semantic-eyelid authority (never first-hit raycasts for eyelids),
derive a mouth frame from the inner-lip (aperture) curve.

Differences from the documented script, all noted: (1) the lip/jaw
raycast uses the hole-tolerant fallback from measure_face_ortho.py — the
decimated mesh has small holes a plain ray passes through (proven at the
nose tip); (2) no hard requirement for a "detected" flag in
landmarks.json (the staged file carries one anyway).

Run inside Blender from ~/workspace/god-molecule/stream2/derived:
  blender -b --factory-startup --python ../measure_mouth.py
Reads renders/_rig_measure/{landmarks,ortho_camera,semantic_eyelids}.json
and assets/source_models/MARS_LOD2.glb. Writes
renders/_rig_measure/mouth_anatomy.json.
"""
from __future__ import annotations

import json
import math
import os
import sys

import bpy
import mathutils
from mathutils.kdtree import KDTree

ROOT = os.getcwd()
WORK = os.path.join(ROOT, "renders", "_rig_measure")

MP = {
    "lip_outer_upper": [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291],
    "lip_outer_lower": [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291],
    "lip_inner_upper": [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308],
    "lip_inner_lower": [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308],
    "eye_L_upper": [33, 246, 161, 160, 159, 158, 157, 173, 133],
    "eye_L_lower": [33, 7, 163, 144, 145, 153, 154, 155, 133],
    "eye_R_upper": [263, 466, 388, 387, 386, 385, 384, 398, 362],
    "eye_R_lower": [263, 249, 390, 373, 374, 380, 381, 382, 362],
    "jawline": [172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397],
}


def main():
    lms = json.load(open(os.path.join(WORK, "landmarks.json"), encoding="utf-8"))
    cam = json.load(open(os.path.join(WORK, "ortho_camera.json"), encoding="utf-8"))
    sem_path = os.path.join(WORK, "semantic_eyelids.json")
    if not os.path.exists(sem_path):
        raise SystemExit("semantic_eyelids.json missing — run semantic_eyelids.py first; eye contours are never allowed to fall back to first-hit raycasts")
    semantic_eyes = json.load(open(sem_path, encoding="utf-8"))
    osc = cam["orthoScale"]
    centre = mathutils.Vector(cam["bounds"]["centre"])
    mn = mathutils.Vector(cam["bounds"]["min"])
    by_index = {p["i"]: p for p in lms["points"]}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "source_models", "MARS_LOD2.glb"))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    deps = bpy.context.evaluated_depsgraph_get()

    # Hole-tolerant raycast: a plain ray through a decimation hole hits the
    # back of the skull; fall back to the most forward vertex in a tight
    # (x, z) column around the ray.
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]

    def pixel_to_world(px, py):
        u = (px / lms["width"]) - 0.5
        v = 0.5 - (py / lms["height"])
        x = centre.x + u * osc
        z = centre.z + v * osc
        origin = mathutils.Vector((x, mn.y - 1.0, z))
        hit, loc, nor, *_ = bpy.context.scene.ray_cast(deps, origin, mathutils.Vector((0, 1, 0)))
        if hit and loc.y <= centre.y:
            return loc.copy()
        for tol in (0.008, 0.015, 0.03, 0.06):
            col = [q for q in verts if abs(q.x - x) < tol and abs(q.z - z) < tol]
            if col:
                return min(col, key=lambda q: q.y).copy()
        return loc.copy() if hit else None

    contours, missed = {}, []
    for name, idxs in MP.items():
        if name.startswith("eye_"):
            if name not in semantic_eyes["contours"]:
                raise SystemExit("semantic eyelid contour missing: " + name)
            contours[name] = semantic_eyes["contours"][name]
            print("%-18s semantic 3-D authority: %2d points" % (name, len(contours[name])))
            continue
        pts = []
        for i in idxs:
            p = by_index.get(i)
            w = pixel_to_world(p["x"], p["y"]) if p else None
            if w is None:
                missed.append("%s[%d]" % (name, i))
            else:
                pts.append([round(c, 6) for c in w])
        contours[name] = pts
        print("%-18s %2d/%2d points hit the surface" % (name, len(pts), len(idxs)))
    if missed:
        print("MISSED (ray found no surface): " + ", ".join(missed))

    def V(a):
        return mathutils.Vector(a)

    inner_up = [V(p) for p in contours["lip_inner_upper"]]
    inner_lo = [V(p) for p in contours["lip_inner_lower"]]
    if len(inner_up) < 5 or len(inner_lo) < 5:
        raise SystemExit("the inner lip contour did not land on the mesh — cannot build a mouth on a guess")

    corner_L, corner_R = inner_up[0], inner_up[-1]
    aperture = inner_up + inner_lo
    origin = sum(aperture, V((0, 0, 0))) / len(aperture)

    X = (corner_R - corner_L).normalized()
    up_ref = (V(contours["lip_outer_upper"][5]) - V(contours["lip_outer_lower"][5])).normalized()
    Y = X.cross(up_ref).normalized()
    if Y.y < 0:
        Y = -Y
    Z = X.cross(Y).normalized()
    M = mathutils.Matrix(((X.x, Y.x, Z.x, origin.x),
                          (X.y, Y.y, Z.y, origin.y),
                          (X.z, Y.z, Z.z, origin.z),
                          (0, 0, 0, 1)))
    Minv = M.inverted()

    def local(p):
        return Minv @ V(p)

    lx = [local(p).x for p in aperture]
    lz = [local(p).z for p in aperture]
    ly = [local(p).y for p in aperture]
    width = max(lx) - min(lx)
    height = max(lz) - min(lz)
    depth_spread = max(ly) - min(ly)
    outer_local_y = [local(p).y for p in contours["lip_outer_upper"] + contours["lip_outer_lower"]]
    lip_front_y = min(outer_local_y)
    lip_back_y = max(ly)

    print("\nMOUTH FRAME (measured)")
    print("  origin      %s" % [round(c, 4) for c in origin])
    print("  X mouth-R   %s" % [round(c, 4) for c in X])
    print("  Y into head %s" % [round(c, 4) for c in Y])
    print("  Z mouth-up  %s" % [round(c, 4) for c in Z])
    print("  aperture    width %.4f · height %.4f · depth spread %.4f" % (width, height, depth_spread))
    print("  lip surface most-forward local y %.4f · deepest aperture point %.4f" % (lip_front_y, lip_back_y))
    print("  roll off world-horizontal: %.2f degrees" % math.degrees(math.asin(max(-1, min(1, X.z)))))

    out = os.path.join(WORK, "mouth_anatomy.json")
    json.dump({
        "lod": "LOD2",
        "method": "MediaPipe 478-point mouth contours raycast onto the real surface (hole-tolerant); eyelid contours come from semantic canonical-3D authority; frame derived from the measured inner-lip (aperture) curve, not from world axes or the bounding box (own implementation of the documented TRIPPEDD method; repo script not executed)",
        "contours": contours,
        "missed": missed,
        "frame": {"origin": [round(c, 6) for c in origin],
                  "x": [round(c, 6) for c in X], "y": [round(c, 6) for c in Y], "z": [round(c, 6) for c in Z],
                  "matrix": [[round(c, 6) for c in row] for row in M]},
        "aperture": {"width": round(width, 6), "height": round(height, 6),
                     "depthSpread": round(depth_spread, 6),
                     "cornerLeft": [round(c, 6) for c in corner_L],
                     "cornerRight": [round(c, 6) for c in corner_R],
                     "lipFrontLocalY": round(lip_front_y, 6),
                     "deepestLocalY": round(lip_back_y, 6)},
    }, open(out, "w"), indent=2)
    print("\nMEASURE_MOUTH: DONE ->", out)


if __name__ == "__main__":
    main()
