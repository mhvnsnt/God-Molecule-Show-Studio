import sys, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23")
import render_v6 as R
from PIL import Image, ImageDraw
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23/proof"
CAM = [0.55, -0.004, 0.785]; CTR = [0.05, -0.004, 0.77]
def shot(name, objs, cam=CAM, ctr=CTR, size=(900, 620), fov=26):
    img, _ = R.render_z(objs, cam, ctr, size, fov); img.save(f"{W}/{name}")
    print(name, flush=True); return img
panels = []
panels.append(("1 V6 eyes solver-filled 30.5mm wide wet cornea rest zoom",
               shot("v6_01_rest_zoom.png", R.face_objects(R.head_pose(seal=0.4)))))
panels.append(("2 V6 blink whole-eye",
               shot("v6_02_blink_zoom.png", R.face_objects(R.head_pose(blink=1, seal=0.4), blink=1))))
panels.append(("3 V6 talk mouth kept",
               shot("v6_03_talk.png", R.face_objects(
                   R.head_pose(aa=0.85, jaw=0.22, squint=0.35, cheek=0.5, nostril=0.5, jawline=0.5),
                   jaw=0.22, tongue_key="tongue_up"),
                   [0.55, -0.004, 0.765], [0.05, -0.004, 0.75])))
panels.append(("4 V6 eye extreme closeup wet reflection",
               shot("v6_04_eye_close.png", R.face_objects(R.head_pose(seal=0.4)),
                    [0.34, 0.055, 0.80], [0.10, 0.02, 0.772], (900, 620), 22)))
panels.append(("5 V6 face rest",
               shot("v6_05_face.png", R.face_objects(R.head_pose(seal=0.4)),
                    [0.62, -0.004, 0.78], [0.02, -0.004, 0.75], (760, 620), 36)))
panels.append(("6 V6 side cornea profile",
               shot("v6_06_side.png", R.face_objects(R.head_pose(seal=0.4)),
                    [0.30, 0.52, 0.81], [0.03, -0.01, 0.76], (760, 620), 34)))
rows = [panels[:3], panels[3:]]
Wd = max(sum(p[1].width for p in r) for r in rows)
Ht = sum(max(p[1].height for p in r) + 30 for r in rows)
contact = Image.new("RGB", (Wd, Ht), (10, 12, 20)); dr = ImageDraw.Draw(contact); y = 0
for r in rows:
    x = 0
    for name, img in r:
        dr.text((x + 8, y + 8), name + "  NOT APPROVED", fill=(255, 230, 120))
        contact.paste(img, (x, y + 30)); x += img.width
    y += max(p[1].height for p in r) + 30
contact.save("/home/hatch/workspace/your_files/god-molecule-kevin-eyes-v6-dec23-contact.jpg", quality=90)
print("contact", contact.size)
