"""Measure eye sockets on the LOD2 mesh from MediaPipe eye landmarks (own code).

Inputs: textured LOD2 .blend (with proof front camera), front render PNG,
mvmp478 landmarks.json for that render.
Method: ray-cast the eye-outline landmarks onto the mesh to get the 3D lid
ring; fit a plane through the ring; collect mesh verts inside the ring's
projected extent; report socket depth (deepest vert behind the lid plane)
and nearest-vertex clearance to the lid plane, per eye.
This reproduces the check behind the brief's spec (14.24 mm centre depth,
0.49 mm nearest vertex to lid) so the numbers can be confirmed or corrected.

Run: blender -b <textured.blend> --python measure_eye_sockets.py -- \
  --render <front.png> --landmarks <landmarks.json> --output <eye_sockets.json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

LEFT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
RIGHT_EYE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--landmarks", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mesh", default="MARS_LOD2")
    return ap.parse_args(argv)


def pixel_ray(scene, cam, px, py, width, height):
    lens = cam.data.lens
    sensor_w = cam.data.sensor_width
    sensor_h = cam.data.sensor_height
    aspect = width / height
    if cam.data.sensor_fit == "HORIZONTAL":
        fov_x = 2 * math.atan(sensor_w / (2 * lens))
        fov_y = 2 * math.atan(math.tan(fov_x / 2) / aspect)
    else:
        fov_y = 2 * math.atan(sensor_h / (2 * lens))
        fov_x = 2 * math.atan(math.tan(fov_y / 2) * aspect)
    ndc_x = (px / width - 0.5) * 2
    ndc_y = (0.5 - py / height) * 2
    cam_pt = Vector((math.tan(fov_x / 2) * ndc_x,
                     math.tan(fov_y / 2) * ndc_y, -1.0))
    world_pt = cam.matrix_world @ cam_pt
    origin = cam.matrix_world.translation.copy()
    return origin, (world_pt - origin).normalized()


def fit_plane(points):
    pts = np.asarray(points, dtype=float)
    c = pts.mean(axis=0)
    _, _, vt = np.linalg.svd(pts - c)
    n = vt[-1]
    return c, n / np.linalg.norm(n)


def point_in_ring_2d(pt, ring):
    # Winding / ray-casting point-in-polygon in the ring's fitted plane coords.
    x, y = pt
    inside = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1
            if x < xin:
                inside = not inside
    return inside


def measure_eye(scene, deps, cam, mesh, pts2d, idxs, width, height, label):
    ring3 = []
    for i in idxs:
        p = pts2d[i]
        origin, direction = pixel_ray(scene, cam, p[0] * width, p[1] * height, width, height)
        hit, loc, *_ = scene.ray_cast(deps, origin, direction)
        if not hit:
            raise RuntimeError(f"MEASURE_EYE {label}: ray missed mesh for landmark {i}")
        ring3.append(Vector(loc))
    centre, normal = fit_plane([tuple(v) for v in ring3])
    # Outward normal must face the camera.
    to_cam = (cam.matrix_world.translation - Vector(centre)).normalized()
    if float(np.dot(normal, to_cam)) < 0:
        normal = -normal
    # Local 2D basis on the plane for the point-in-polygon test.
    u = np.cross(normal, [0, 0, 1.0])
    if np.linalg.norm(u) < 1e-6:
        u = np.cross(normal, [0, 1.0, 0])
    u = u / np.linalg.norm(u)
    v = np.cross(normal, u)
    ring2 = []
    for p in ring3:
        d = np.asarray(p) - centre
        ring2.append((float(np.dot(d, u)), float(np.dot(d, v))))
    # Eye-region verts: within the ring's bounding disc and behind the plane.
    verts = np.asarray([mesh.matrix_world @ vv.co for vv in mesh.data.vertices])
    rel = verts - centre
    dist_plane = rel @ normal  # >0 in front of lid plane (toward camera), <0 behind
    radial = np.linalg.norm(rel - np.outer(dist_plane, normal), axis=1)
    ring_r = max(np.hypot(a, b) for a, b in ring2)
    cand = (radial <= ring_r * 1.05) & (dist_plane < 0.005)
    # Keep only verts whose plane projection falls inside the ring polygon.
    proj = np.stack([rel @ u, rel @ v], axis=1)
    inside = np.array([point_in_ring_2d(tuple(p), ring2) for p in proj[cand]])
    sel = np.where(cand)[0][inside]
    depths = -dist_plane[sel]  # positive = behind the lid plane
    return {
        "eye": label,
        "ring_centre": [round(float(x), 6) for x in centre],
        "ring_normal": [round(float(x), 6) for x in normal],
        "ring_radius_m": round(float(ring_r), 6),
        "verts_in_socket": int(len(sel)),
        "centre_depth_m": round(float(depths.max()), 6) if len(depths) else None,
        "centre_depth_mm": round(float(depths.max()) * 1000, 3) if len(depths) else None,
        "nearest_vertex_to_lid_mm": round(float(depths.min()) * 1000, 3) if len(depths) else None,
        "mean_depth_mm": round(float(depths.mean()) * 1000, 3) if len(depths) else None,
    }


def main():
    a = parse_args()
    lm = json.loads(Path(a.landmarks).read_text())
    pts = lm["landmarks"]
    img = bpy.data.images.load(a.render)
    width, height = img.size
    scene = bpy.context.scene
    cam = scene.camera
    mesh = bpy.data.objects.get(a.mesh)
    if cam is None or mesh is None:
        raise RuntimeError("MEASURE_EYE: FAIL — camera or mesh missing")
    deps = bpy.context.evaluated_depsgraph_get()
    out = {
        "schema": "god-molecule.mars-eye-sockets.v1",
        "mesh": a.mesh,
        "render": a.render,
        "eyes": [
            measure_eye(scene, deps, cam, mesh, pts, LEFT_EYE, width, height, "left"),
            measure_eye(scene, deps, cam, mesh, pts, RIGHT_EYE, width, height, "right"),
        ],
    }
    Path(a.output).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    print("MEASURE_EYE: DONE")


if __name__ == "__main__":
    main()
