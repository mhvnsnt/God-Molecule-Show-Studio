#!/usr/bin/env python3
"""Full oh god my back scene, segmented parallel render then mux.
Mars real 3D rig, owner God Voice 2 mastered recording whole (49.2s with
reverb tail), exact transcript subtitles, Leonida traversal behind him,
rain easing into dawn. Groans kept whole as performance, jaw/wince driven
by voice energy; speech lip sync from held Rhubarb cues (cue+11.2=mastered).
"""
import json, math, os, subprocess, sys, threading
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig

ROOT = os.path.dirname(os.path.abspath(__file__))
Y = "/home/hatch/workspace/your_files"
FPS = 24; DUR = 49.2
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
VOICE = "/home/hatch/workspace/god-molecule-ep1/lines/mastered/mars_back_scene_godvoice2.wav"
BACK_SUBS = [
    (13.6, 19.7, "Oh shit, my fucking back."),
    (20.5, 27.2, "Oh God, I forgot I don't have a back."),
    (27.2, 29.4, "And I am God."),
    (29.4, 34.5, "Fuck. Why does it feel like I have a fucking back?"),
    (34.5, 39.6, "It never feels like anyone else has my back."),
    (44.7, 46.9, "God damn it, it sucks."),
]

def ass_file(path, subs):
    def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 854", "PlayResY: 480", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
         "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26",
         "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    for a, b, txt in subs:
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{txt}")
    open(path, "w").write("\n".join(L) + "\n")

# shared performance curves
FULLNF = int(DUR * FPS)
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", VOICE,
                               "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
audio = np.frombuffer(raw, np.float32)
rms = np.zeros(FULLNF)
for i in range(FULLNF):
    seg = audio[int(i / FPS * 16000):int((i + 1) / FPS * 16000)]
    rms[i] = np.sqrt((seg ** 2).mean()) if len(seg) else 0
rms = np.convolve(rms, np.ones(5) / 5, mode="same")
cues = json.load(open("/home/hatch/workspace/god-molecule-ep1/fixed/back_cues.json"))["mouthCues"]
POSE = {"A": {"MM": 0.8, "jaw": 0.05}, "B": {"EE": 0.45, "jaw": 0.08},
        "C": {"EE": 0.35, "AA": 0.3, "jaw": 0.25}, "D": {"AA": 0.8, "jaw": 0.5},
        "E": {"OH": 0.7, "jaw": 0.25}, "F": {"OH": 1.0, "jaw": 0.08},
        "G": {"MM": 0.35, "EE": 0.3, "jaw": 0.05},
        "H": {"EE": 0.3, "AA": 0.25, "jaw": 0.2, "tongue_up": 0.8}, "X": {"jaw": 0.0}}
KEYS = ["blink_L", "blink_R", "AA", "OH", "EE", "MM", "smile", "tongue_up"]
tgt = np.zeros((FULLNF, 9))
for q in cues:
    a, b = q["start"] + 11.2, q["end"] + 11.2
    p = POSE.get(q["value"], POSE["X"])
    for i in range(max(0, int(a * FPS)), min(FULLNF, int(b * FPS) + 1)):
        for k in KEYS:
            if k in p: tgt[i, KEYS.index(k)] = p[k]
        tgt[i, -1] = p.get("jaw", 0)
sm = np.zeros_like(tgt); al = (1 / FPS) / ((1 / FPS) + 0.04)
for i in range(FULLNF):
    sm[i] = tgt[i] if i == 0 else sm[i - 1] + al * (tgt[i] - sm[i - 1])

def segment(T0, T1, part):
    W = "/home/hatch/workspace/god-molecule-promo-redo/work"
    mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
    NF = int(round((T1 - T0) * FPS))
    world = subprocess.Popen([os.path.join(ROOT, "world"), "3",
                              os.path.join(ROOT, "leonida"), os.path.join(ROOT, "tex"),
                              str(T1 - T0), str(FPS), str(T0), str(DUR)],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    raster = subprocess.Popen(["/home/hatch/workspace/god-molecule-ep1/fixed/raster3fast",
                               os.path.join(W, "static")],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "854x480",
                           "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-an", part], stdin=subprocess.PIPE)
    C = np.array([0., -0.05, 0.40])
    def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
    for fi in range(NF):
        i = int(round(T0 * FPS)) + fi; t = i / FPS
        bg = world.stdout.read(854 * 480 * 3)
        if len(bg) < 854 * 480 * 3: break
        pain = float(np.clip(rms[i] * 4.5, 0, 1))
        god = smooth((t - 26.5) / 2.0) * (1 - smooth((t - 31) / 3.0))
        prog = t / DUR
        az = math.radians(-10 + 18 * prog + 2.5 * math.sin(t * 0.4))
        dist = 3.55 - 0.55 * smooth(t / 30) + 0.25 * god
        cam = C + np.array([math.sin(az) * dist, -math.cos(az) * dist,
                            0.05 + 0.16 * god - 0.05 * pain])
        focal = 854 * 0.5 / (18 / 50)
        xf = 0.52 + 0.05 * math.sin(prog * math.pi * 2)
        ctgt = C + np.array([(0.5 - xf) * dist * 854 / focal, 0, 0.02 + 0.10 * god])
        hdr = np.array([*cam, *ctgt, 50, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1.0, 0.55, 1.0, 0.0],
                       np.float32)
        kv = {k: float(sm[i, j]) for j, k in enumerate(KEYS)}
        jaw = float(sm[i, -1])
        if t < 13.6:
            jaw = max(jaw, pain * 0.55); kv["AA"] = max(kv["AA"], pain * 0.5)
        blink_ph = (t + 0.7) % 3.4
        blink = max(0.0, 1 - abs(blink_ph - 0.12) / 0.09) if blink_ph < 0.25 else 0.0
        kv["blink_L"] = kv["blink_R"] = max(blink, pain * 0.45 * (1 - god))
        kv["smile"] = 0.12 * god
        shake = pain * 0.03 * math.sin(t * 31)
        head = np.array([0.16 * pain * (1 - god) - 0.10 * god + shake,
                         0.10 * math.sin(t * 0.45) + 0.08 * pain * math.sin(t * 1.7),
                         0.10 * pain * math.sin(t * 0.9) + 0.03 * math.sin(t * 1.1)])
        rots = {"head": tuple(head), "neck": tuple(head * 0.35),
                "jaw": (jaw * 0.261799, 0, 0), "eye.L": (0, 0, 0), "eye.R": (0, 0, 0)}
        for d, nm in enumerate(["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]):
            rots[nm] = (0.06 * math.sin(t * 1.1 + d) + pain * 0.05 * math.sin(t * 7 + d),
                        0.05 * math.sin(t * 0.9 + d * 1.7), 0)
        pose = mars.pose_matrices(rots, {"jaw": (0, 0, -0.045 * jaw)})
        kpose = np.array([np.eye(4)] * len(kev.bones))
        keyvals = np.zeros(25, np.float32)
        for j, k in enumerate(KEYS): keyvals[j] = kv[k]
        allpose = np.vstack([pose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg)
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(np.eye(4, dtype=np.float32).tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(854 * 480 * 3)
        if len(frame) < 854 * 480 * 3: raise RuntimeError(f"raster died {t}")
        ff.stdin.write(frame)
        if fi % 120 == 0: print("back seg", T0, "frame", fi, "/", NF, flush=True)
    ff.stdin.close(); ff.wait(); world.wait(); raster.stdin.close(); raster.wait()
    print("seg done", T0, world.stderr.read().decode().strip(), flush=True)

if __name__ == "__main__":
    bounds = [(i * 8.2, (i + 1) * 8.2) for i in range(6)]
    parts = []
    for k, (a, b) in enumerate(bounds):
        p = os.path.join(ROOT, f"back-seg{k}.mp4"); parts.append(p)
        ok = False
        if os.path.exists(p):
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", p], capture_output=True, text=True)
            try: ok = abs(float(r.stdout.strip()) - 8.2) < 0.2
            except Exception: ok = False
        print("seg", k, a, b, "skip" if ok else "render", flush=True)
        if not ok: segment(a, b, p)
    lst = os.path.join(ROOT, "back-list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    name = "god-molecule-upgradeC-chunk04-oh-god-my-back-full"
    ass = os.path.join(ROOT, name + ".ass"); ass_file(ass, BACK_SUBS)
    filt = (f"[0:v]ass={ass}[vout];"
            f"[1:a]aresample=48000,apad,atrim=0:{DUR},asplit=2[voice][vsc];"
            f"[2:a]atrim=0:{DUR},volume=0.30,afade=t=in:d=2,afade=t=out:st={DUR-2}:d=2[bed];"
            f"[3:a]lowpass=f=900,volume=0.10,afade=t=out:st=30:d=14[rain];"
            f"[bed][rain]amix=inputs=2:normalize=0[bg];"
            f"[bg][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=700[duck];"
            f"[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.89[aout]")
    out = os.path.join(Y, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-f", "concat", "-safe", "0", "-i", lst,
                    "-i", VOICE, "-ss", "40", "-i", MUSIC,
                    "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.5:duration={DUR}:seed=3",
                    "-filter_complex", filt, "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-t", str(DUR), out], check=True)
    print("WROTE", out, flush=True)
