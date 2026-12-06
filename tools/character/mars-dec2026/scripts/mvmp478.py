#!/usr/bin/env python3
"""MVMP-478: run MediaPipe Face Landmarker on a render, save landmarks + overlay.
Own code; uses the official face_landmarker.task (SHA-verified) + mediapipe pip package.
Usage: mvmp478.py <image.png> <model.task> <out_dir>
Writes: <out_dir>/landmarks.json, <out_dir>/overlay.png, <out_dir>/report.json
Landmark groups follow MediaPipe FaceMesh canonical indices:
  left eye outline: 33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246
  right eye outline: 263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466
  left iris: 468-472 (centre 468), right iris: 473-477 (centre 473)
  brows: left 70,63,105,66,107,55,46,53,52,65 ; right 300,293,334,296,336,285,295,282,283,276
  lips outer: 61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185
"""
import json
import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

GROUPS = {
    "left_eye": [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
    "right_eye": [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466],
    "left_iris": [468, 469, 470, 471, 472],
    "right_iris": [473, 474, 475, 476, 477],
    "left_brow": [70, 63, 105, 66, 107, 55, 46, 53, 52, 65],
    "right_brow": [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
    "lips_outer": [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185],
    "nose_tip": [1, 2, 98, 327],
}

COLORS = {
    "left_eye": (0, 255, 0), "right_eye": (0, 255, 0),
    "left_iris": (255, 0, 0), "right_iris": (255, 0, 0),
    "left_brow": (0, 165, 255), "right_brow": (0, 165, 255),
    "lips_outer": (255, 0, 255), "nose_tip": (255, 255, 0),
}


def main():
    img_path, model_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    img = cv2.imread(str(img_path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise SystemExit(f"MVMP478: FAIL — cannot read {img_path}")
    # Composite transparent renders onto mid-grey: FaceMesh is trained on
    # photographs; a face cut out against transparent/black loses context.
    if len(img.shape) == 3 and img.shape[2] == 4:
        a = img[:, :, 3:4].astype(np.float32) / 255.0
        img = (img[:, :, :3].astype(np.float32) * a + 128 * (1 - a)).astype(np.uint8)
    h, w = img.shape[:2]
    BaseOptions = mp.tasks.BaseOptions
    FaceLandmarker = mp.tasks.vision.FaceLandmarker
    FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode
    options = FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(model_path)),
        running_mode=VisionRunningMode.IMAGE,
        num_faces=1,
        output_face_blendshapes=True,
    )
    with FaceLandmarker.create_from_options(options) as lm:
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        res = lm.detect(mp_img)
    report = {"image": str(img_path), "width": w, "height": h,
              "faces_detected": len(res.face_landmarks)}
    if not res.face_landmarks:
        report["status"] = "NO_FACE_DETECTED"
        (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        raise SystemExit("MVMP478: NO_FACE_DETECTED")
    pts = np.array([[p.x, p.y, p.z] for p in res.face_landmarks[0]], dtype=float)
    report["landmark_count"] = int(len(pts))
    report["status"] = "OK" if len(pts) == 478 else "PARTIAL"
    (out_dir / "landmarks.json").write_text(
        json.dumps({"count": int(len(pts)), "width": w, "height": h,
                    "landmarks": pts.tolist()}, indent=2) + "\n")
    # Eye metrics in pixels (image space): lid aperture + iris centres.
    px = pts[:, 0] * w
    py = pts[:, 1] * h

    def dist(a, b):
        return float(np.hypot(px[a] - px[b], py[a] - py[b]))

    report["eye_metrics_px"] = {
        "left_aperture": dist(159, 145),   # upper lid centre to lower lid centre
        "right_aperture": dist(386, 374),
        "left_eye_width": dist(33, 133),
        "right_eye_width": dist(362, 263),
        "left_iris_centre": [float(px[468]), float(py[468])],
        "right_iris_centre": [float(px[473]), float(py[473])],
        "brow_to_lid_left": dist(70, 159),
        "brow_to_lid_right": dist(300, 386),
        "mouth_width": dist(61, 291),
        "mouth_height": dist(0, 17),
    }
    if res.face_blendshapes:
        report["blendshapes"] = {b.category_name: round(float(b.score), 4)
                                  for b in res.face_blendshapes[0]
                                  if b.score > 0.02}
    # Overlay: draw each group as a polyline + iris centres as dots.
    ov = img.copy()
    for name, idxs in GROUPS.items():
        col = COLORS[name]
        pts2 = [(int(px[i]), int(py[i])) for i in idxs]
        if name in ("left_iris", "right_iris", "nose_tip"):
            for x, y in pts2:
                cv2.circle(ov, (x, y), 3, col, -1)
        else:
            cv2.polylines(ov, [np.array(pts2, dtype=np.int32)], True, col, 1)
    cv2.imwrite(str(out_dir / "overlay.png"), ov)
    (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print("MVMP478: DONE")


if __name__ == "__main__":
    main()
