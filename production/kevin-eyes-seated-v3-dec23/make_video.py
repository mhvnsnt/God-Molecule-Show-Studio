import render_v3 as r, numpy as np, os, math, subprocess
r.head_faces = r.head_faces[::4]
os.makedirs("proof/frames", exist_ok=True)
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
N = 64
for i in range(int(os.environ.get("START","0")), N):
    t = i / 8
    if t < 1.5:
        blink = max(0, 1 - abs(t - 0.75) / 0.28)
        hp = r.head_pose(blink=blink, seal=0.4)
        img = r.render(r.face_objects(hp, blink=blink), [0.62, -0.004, 0.775], [0.02, -0.004, 0.745], (640, 512), 36)
    elif t < 3.5:
        a = 0.5 + 0.5 * math.sin((t - 1.5) * 6)
        hp = r.head_pose(aa=a * 0.85, jaw=0.04 + 0.18 * a, squint=0.35, cheek=0.5, nostril=0.5, jawline=0.5)
        img = r.render(r.face_objects(hp, jaw=0.04 + 0.18 * a, tongue_key="tongue_up"),
                       [0.62, -0.004, 0.755], [0.02, -0.004, 0.725], (640, 512), 36)
    elif t < 4.5:
        u = sm((t - 3.5) / 0.4)
        hp = r.head_pose(brow=u, smile=0.7 * u, cheek=0.7 * u, seal=0.2)
        img = r.render(r.face_objects(hp), [0.55, 0.18, 0.78], [0.02, -0.004, 0.74], (640, 512), 36)
    elif t < 5.5:
        u = sm((t - 4.5) / 0.4)
        hp = r.head_pose(furrow=u, squint=0.6 * u, wrinkle=0.7 * u, seal=0.6,
                         blink=max(0, 1 - abs(t - 5.15) / 0.2))
        img = r.render(r.face_objects(hp, blink=max(0, 1 - abs(t - 5.15) / 0.2)),
                       [0.48, 0.10, 0.79], [0.06, 0.0, 0.755], (640, 512), 32)
    elif t < 6.5:
        objs = [r.part_data(j, 0.30, "tongue_up") for j in range(2, 7)]
        for nm in ["soft_palate", "uvula", "pharynx"]:
            if f"{nm}_verts" in r.org.files:
                objs.append((r.org[f"{nm}_verts"].astype(float), r.org[f"{nm}_faces"], r.org[f"{nm}_cols"].astype(float)))
        img = r.render(objs, [0.46, 0.30, 0.74], [0.06, 0, 0.69], (640, 512), 34)
    else:
        ph = (t - 6.5) * 5.2
        bp = r.body_pose(ph=ph, breathe=math.sin(t * 1.7), gesture=0.3)
        blink = max(0, 1 - abs(t - 7.3) / 0.22)
        objs = [(bp, r.body_faces[::16], r.bvc)] + \
               [(v, f[::3] if len(f) > 20000 else f, c) + ((True,) if len(o) > 3 else ())
                for o in r.face_objects(r.head_pose(blink=blink, seal=0.4), blink=blink)[:8]
                for v, f, c in [o[:3]]]
        img = r.render(objs, [3.4, 0.9, 0.15], [0, 0, 0.02], (640, 512), 42)
    img.save(f"proof/frames/f{i:03d}.png"); print(i, flush=True)
subprocess.run(["ffmpeg", "-y", "-framerate", "8", "-i", "proof/frames/f%03d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                "proof/kevin_eyes_seated_v3_proof.mp4"], check=True)
print("VIDEO DONE")
