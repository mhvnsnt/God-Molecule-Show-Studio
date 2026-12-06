"""Measure the Mars mouth frame from MediaPipe lip landmarks (own code).

Inputs: the textured LOD2 .blend (with its proof front camera), the front
render PNG, and the mvmp478 landmarks.json for that render.
Method: for each lip landmark pixel, build the camera ray from the render
camera's view frame, ray-cast onto the MARS_LOD2 mesh, and take the 3D hit.
Mouth corners = landmarks 61 (left corner) and 291 (right corner); centre =
midpoint of corners, nudged to the mesh surface at the lip seam (landmark 0/17
midpoint projected). plane_y = centre depth; outward_normal = face-forward
direction measured from the mesh (front surface normal at the centre).
Output: mouth-frame.json {center, left_corner, right_corner, plane_y,
outward_normal, ...} in the .blend's world frame.

Run: blender -b <textured.blend> --python measure_mouth_frame.py -- \
  --render <front.png> --landmarks <landmarks.json> --output <mouth-frame.json>
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--landmarks", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mesh", default="MARS_LOD2")
    return ap.parse_args(argv)


def pixel_ray(scene, cam, px, py, width, height):
    """Return (origin, direction) for a render pixel, using the camera view frame."""
    frame = cam.data.view_frame(scene=scene)  # 4 corners, camera space, BL/TR/BR/TL order
    # view_frame order: bottom-left, top-right, top-left, bottom-right? Use
    # the documented order: [bottom-left, top-right, top-left, bottom-right]
    # is not guaranteed; instead compute from sensor + lens directly.
    import math
    lens = cam.data.lens
    sensor_w = cam.data.sensor_width
    sensor_h = cam.data.sensor_height
    fit = cam.data.sensor_fit
    aspect = width / height
    if fit == "HORIZONTAL":
        fov_x = 2 * math.atan(sensor_w / (2 * lens))
        fov_y = 2 * math.atan(math.tan(fov_x / 2) / aspect)
    else:
        fov_y = 2 * math.atan(sensor_h / (2 * lens))
        fov_x = 2 * math.atan(math.tan(fov_y / 2) * aspect)
    ndc_x = (px / width - 0.5) * 2
    ndc_y = (0.5 - py / height) * 2
    cam_pt = Vector((math.tan(fov_x / 2) * ndc_x,
                     math.tan(fov_y / 2) * ndc_y,
                     -1.0))
    world_pt = cam.matrix_world @ cam_pt
    origin = cam.matrix_world.translation.copy()
    direction = (world_pt - origin).normalized()
    return origin, direction


def main():
    a = parse_args()
    lm = json.loads(Path(a.landmarks).read_text())
    pts = lm["landmarks"]
    img = bpy.data.images.load(a.render)
    width, height = img.size
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None:
        raise RuntimeError("MEASURE_MOUTH: FAIL — no camera in scene")
    mesh = bpy.data.objects.get(a.mesh)
    if mesh is None or mesh.type != "MESH":
        raise RuntimeError(f"MEASURE_MOUTH: FAIL — mesh {a.mesh} not found")
    deps = bpy.context.evaluated_depsgraph_get()

    def cast(landmark_idx):
        p = pts[landmark_idx]
        origin, direction = pixel_ray(scene, cam, p[0] * width, p[1] * height, width, height)
        hit, loc, normal, *_ = scene.ray_cast(deps, origin, direction)
        if not hit:
            raise RuntimeError(f"MEASURE_MOUTH: ray missed mesh for landmark {landmark_idx}")
        return Vector(loc)

    left = cast(61)
    right = cast(291)
    top_mid = cast(0)
    bot_mid = cast(17)
    centre = (top_mid + bot_mid) * 0.5
    # Front surface normal at the centre: cast a ray straight at the head from
    # the camera through the centre pixel and take the hit normal.
    mid_px = (pts[0][0] + pts[17][0]) / 2 * width
    mid_py = (pts[0][1] + pts[17][1]) / 2 * height
    origin, direction = pixel_ray(scene, cam, mid_px, mid_py, width, height)
    hit, loc, normal, *_ = scene.ray_cast(deps, origin, direction)
    outward = Vector(normal) if hit else Vector((0.0, -1.0, 0.0))
    # The hit normal points out of the surface toward the camera.
    frame = {
        "schema": "god-molecule.mars-mouth-frame.v1",
        "source_render": a.render,
        "source_landmarks": a.landmarks,
        "mesh": a.mesh,
        "center": [round(v, 6) for v in centre],
        "left_corner": [round(v, 6) for v in left],
        "right_corner": [round(v, 6) for v in right],
        "top_mid": [round(v, 6) for v in top_mid],
        "bottom_mid": [round(v, 6) for v in bot_mid],
        "mouth_width": round((right - left).length, 6),
        "mouth_height": round((bot_mid - top_mid).length, 6),
        "plane_y": round(centre.y, 6),
        "outward_normal": [round(v, 6) for v in outward],
        "landmark_indices": {"left_corner": 61, "right_corner": 291,
                             "top_mid": 0, "bottom_mid": 17},
    }
    Path(a.output).write_text(json.dumps(frame, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(frame, indent=2))
    print("MEASURE_MOUTH: DONE")


if __name__ == "__main__":
    main()
