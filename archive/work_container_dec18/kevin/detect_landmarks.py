"""Kevin step 2: MediaPipe Face Mesh (468+10 iris landmarks, bundled model) on each
orthographic view; the view with a detection and the most frontal yaw wins."""
import mediapipe as mp, cv2, json, numpy as np, sys
D = "/home/user/work/kevin/face/"
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=1, min_detection_confidence=0.3)
res = {}
for v in ("px", "nx", "py", "ny"):
    img = cv2.imread(D + f"view_{v}.png"); r = fm.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: print(v, "no face"); continue
    L = np.array([[p.x * img.shape[1], p.y * img.shape[0], p.z * img.shape[1]] for p in r.multi_face_landmarks[0].landmark])
    sym = abs(np.linalg.norm(L[33, :2] - L[1, :2]) - np.linalg.norm(L[263, :2] - L[1, :2]))   # eye-to-nose symmetry
    res[v] = dict(lm=L.tolist(), asym_px=float(sym)); print(v, "landmarks", len(L), "asym", round(sym, 1))
best = min(res, key=lambda k: res[k]["asym_px"]); print("BEST", best)
img = cv2.imread(D + f"view_{best}.png"); L = np.array(res[best]["lm"])
for i, p in enumerate(L): cv2.circle(img, (int(p[0]), int(p[1])), 1, (0, 255, 0), -1)
for i in (33, 133, 159, 145, 263, 362, 386, 374, 61, 291, 13, 14, 0, 17, 468, 473):
    cv2.circle(img, (int(L[i][0]), int(L[i][1])), 4, (0, 0, 255), -1)
cv2.imwrite(D + "landmarks_overlay.png", img)
json.dump(dict(view=best, lm=res[best]["lm"]), open(D + "landmarks_2d.json", "w"))
