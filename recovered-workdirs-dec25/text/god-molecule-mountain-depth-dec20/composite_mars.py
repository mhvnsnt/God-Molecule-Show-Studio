import numpy as np, os, sys, json, subprocess, math, random
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-gapA3d"))
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-promo-redo/work"))
# reuse exact chunk02 performance from render_gapA3d by importing its pieces
import importlib.util
spec = importlib.util.spec_from_file_location(
    "rg", os.path.expanduser("~/workspace/god-molecule-gapA3d/render_gapA3d.py"))
rg = importlib.util.module_from_spec(spec)
# prevent __main__ render; module load only defines
spec.loader.exec_module(rg)
from PIL import Image

D = os.path.expanduser("~/workspace/god-molecule-mountain-depth-dec20")
FPS, VW, VH = 12, 854, 480
chunk = rg.CHUNKS[1]
wav, total, offsets, audio, sr = rg.build_audio(chunk)
nf = int(round(total * FPS))
print("chunk02 total", total, "frames", nf, flush=True)
# bg frames from godot avi
bgdir = os.path.join(D, "bgframes"); os.makedirs(bgdir, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(D, "frames/world.mp4"),
                os.path.join(bgdir, "bg%04d.png")], check=True)
bgfiles = sorted(os.listdir(bgdir))
print("bg frames", len(bgfiles), flush=True)
ass = os.path.expanduser("~/workspace/god-molecule-gapA3d/god-molecule-gapA3d-chunk02.ass")
out_mp4 = os.path.join(D, "out-after.mp4")
raster = subprocess.Popen([os.path.expanduser("~/workspace/god-molecule-ep1/fixed/raster3fast"),
                           os.path.expanduser("~/workspace/god-molecule-promo-redo/work/static")],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-", "-i", wav,
    "-filter_complex", f"[0:v]ass={ass}[v]", "-map", "[v]", "-map", "1:a",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", f"{total:.3f}", out_mp4],
    stdin=subprocess.PIPE)
# cues (same as render_gapA3d.render)
cues_all = json.load(open(os.path.expanduser(
    "~/workspace/god-molecule-ep1/fixed/lines_cues.json")))["mouthCues"]
tgt = np.zeros((nf, 9))
for (ln, fa, fb), off in zip(chunk["segs"], offsets):
    src_a = rg.CUTS[ln][0] + fa
    src_b = rg.CUTS[ln][0] + (fb if fb is not None else (rg.CUTS[ln][1] - rg.CUTS[ln][0] + 1.45))
    for q in cues_all:
        if q["end"] > src_a and q["start"] < src_b:
            a = off + max(q["start"], src_a) - src_a; b = off + min(q["end"], src_b) - src_a
            p = rg.POSE.get(q["value"], rg.POSE["X"])
            for i in range(max(0, int(a * FPS)), min(nf, int(b * FPS) + 1)):
                for k in rg.KEYS:
                    if k in p: tgt[i, rg.KEYS.index(k)] = p[k]
                tgt[i, -1] = p.get("jaw", 0)
sm = np.zeros_like(tgt); alpha = (1 / FPS) / ((1 / FPS) + 0.045)
for i in range(nf):
    sm[i] = tgt[i] if i == 0 else sm[i - 1] + alpha * (tgt[i] - sm[i - 1])
rng = np.random.default_rng(101); blink = np.zeros(nf); bt = 1.0 + rng.uniform(0, 1.2)
while bt < total - 0.4:
    for i in range(max(0, int((bt - 0.09) * FPS)), min(nf, int((bt + 0.09) * FPS) + 1)):
        blink[i] = max(blink[i], 1 - abs(i / FPS - bt) / 0.09)
    bt += rng.uniform(2.6, 4.8)
mono = audio.mean(1)
rms = np.array([np.sqrt((mono[int(i / FPS * sr):int((i + 1) / FPS * sr)] ** 2).mean())
                if i / FPS * sr < len(mono) else 0 for i in range(nf)])
rms = np.convolve(rms, np.ones(5) / 5, mode="same")
C = np.array([0., -0.05, 0.40])
idx = 1
for i in range(nf):
    t = i / FPS; u = i / max(nf - 1, 1)
    rx, ry, rz, az, dist, look = rg.travel_at(chunk, u)
    vx = (rg.travel_at(chunk, min(1, u + 1 / max(nf - 1, 1)))[0] - rx) * FPS
    azr = math.radians(az + 2.0 * math.sin(t * 0.5 + idx))
    cam = C + np.array([math.sin(azr) * dist, -math.cos(azr) * dist, 0.10 + 0.05 * math.sin(t * 0.4)])
    ctgt = C + np.array([-rx * 0.22, 0, 0.02 - rz * 0.25])
    hdr = np.array([*cam, *ctgt, 50, 1, 1, 1, 1, 1, 1, 0, 0, 0,
                    chunk["grade"][0], chunk["grade"][1], chunk["grade"][2], 0.0], np.float32)
    nod = min(0.09, rms[i] * 0.55)
    head = np.array([0.03 * math.sin(t * 1.3) + nod,
                     -azr * 0.45 + look + 0.05 * math.sin(t * 0.7 + 1 + idx),
                     0.05 * math.sin(t * 0.9 + 2) + vx * 0.06])
    kv = {k: float(sm[i, j]) for j, k in enumerate(rg.KEYS)}; jaw = float(sm[i, -1])
    kv["blink_L"] = kv["blink_R"] = float(blink[i])
    kv["smile"] = chunk["smile"] + 0.10 * math.sin(t * 0.6 + idx * 2)
    rots = {"root": (vx * 0.05, vx * 0.10, 0.04 * math.sin(t * 1.1 + idx)),
            "head": tuple(head), "neck": tuple(head * 0.35), "jaw": (jaw * 0.261799, 0, 0),
            "eye.L": (0.02 * math.sin(t * 0.8), look * 0.5 - azr * 0.2, 0),
            "eye.R": (0.02 * math.sin(t * 0.8), look * 0.5 - azr * 0.2, 0)}
    for di, name in enumerate(rg.DREADS):
        rots[name] = (0.09 * math.sin(t * 1.7 + di * 1.3 + idx) - vx * 0.05,
                      0.08 * math.sin(t * 1.3 + di), 0)
    pose = rg.mars.pose_matrices(rots, {"root": (rx, rz + 0.03 * math.sin(t * 1.6 + idx), -ry),
                                        "jaw": (0, 0, -0.045 * jaw)})
    kpose = np.array([np.eye(4)] * len(rg.kev.bones)); model = np.eye(4)
    keyvals = np.zeros(25, np.float32)
    for j, k in enumerate(rg.KEYS):
        keyvals[j] = kv[k]
    allpose = np.vstack([pose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
    bgf = bgfiles[min(i, len(bgfiles) - 1)]
    bg = np.asarray(Image.open(os.path.join(bgdir, bgf)).convert("RGB").resize((VW, VH)),
                    dtype=np.uint8)
    raster.stdin.write(hdr.tobytes()); raster.stdin.write(np.ascontiguousarray(bg).tobytes())
    raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
    raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
    raw = raster.stdout.read(VW * VH * 3)
    if len(raw) < VW * VH * 3:
        raise RuntimeError(f"raster died frame {i}")
    im = Image.frombytes("RGB", (VW, VH), raw)
    im = rg.foreground(im, chunk["fg"], t, 501, vx)
    ff.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    if i % 48 == 0:
        print("frame", i, "/", nf, flush=True)
raster.stdin.close(); raster.wait()
ff.stdin.close(); ff.wait()
print("DONE", out_mp4, ff.returncode)
