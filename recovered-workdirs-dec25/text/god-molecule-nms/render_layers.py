"""God Molecule LAYERS full-speech render (48.22s, every word).

Mars real 3D rig (wave5 raster3 route, mars_rig.npz) lip-synced from
rhubarb_layers.json against the mastered owner line, over eight distinct
seeded procedural worlds (no reused background):
 atoms -> neurons/sparks -> cells -> brain network (Xavier non-canon trippy
 colour) -> orbital seeded planet -> held-Leonida-layout city -> seeded
 planet surface sunrise -> ringed planet title.
Audio: mastered voice front + Nosferatu bed sidechain-ducked under voice.
Usage: render_layers.py [all|segment A B OUT|mux]
"""
import json, math, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WAVE5 = "/home/hatch/workspace/god-molecule-wave5-work"
sys.path.insert(0, WAVE5)
FPS = 24
DUR = 48.219771
NF = int(round(DUR * FPS))  # 1157
VOICE = os.path.join(WAVE5, "layers/mars_layers_mastered.wav")
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
OUTDIR = os.path.join(HERE, "render_layers")
FINAL = "/home/hatch/workspace/your_files/god-molecule-layers-full-nms-dec19.mp4"

POSE = {
 "A": {"MM": 0.8, "jaw": 0.05}, "B": {"EE": 0.45, "jaw": 0.08},
 "C": {"EE": 0.35, "AA": 0.3, "jaw": 0.25}, "D": {"AA": 0.8, "jaw": 0.5},
 "E": {"OH": 0.7, "jaw": 0.25}, "F": {"OH": 1.0, "jaw": 0.08},
 "G": {"MM": 0.35, "EE": 0.3, "jaw": 0.05},
 "H": {"EE": 0.3, "AA": 0.25, "jaw": 0.2, "tongue_up": 0.8}, "X": {"jaw": 0.0}}
KEYS = ["blink_L", "blink_R", "AA", "OH", "EE", "MM", "smile", "tongue_up"]
DREADS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]

# t, dist, azim, xfrac, look(yaw,pitch), smile, tint
BEATS = [
 (0.0,  2.70, -14, 0.40, (0.10, 0.02), 0.10, (1.02, 1.00, 0.96)),
 (5.6,  2.90,  10, 0.62, (-0.28, 0.0), 0.05, (0.94, 0.98, 1.08)),
 (13.0, 2.80,  -8, 0.38, (0.24, 0.03), 0.12, (0.96, 1.05, 1.00)),
 (17.8, 3.15,   0, 0.50, (0.0, 0.05),  0.18, (1.00, 0.98, 1.06)),
 (25.8, 3.45, -12, 0.33, (0.38, 0.0),  0.10, (0.97, 1.02, 1.05)),
 (33.6, 3.20,  12, 0.64, (-0.34, 0.02), 0.15, (1.06, 0.98, 0.90)),
 (39.6, 2.55,   0, 0.50, (0.0, 0.0),   0.38, (1.05, 1.00, 0.94)),
 (43.3, 3.60,   8, 0.63, (-0.30, 0.04), 0.30, (1.00, 1.00, 1.02)),
]
BEAT_END = DUR


def build_scenes():
    import planetgen as pg
    import scenes
    lush = pg.planet_spec(4217, "lush")
    crystal = pg.planet_spec(5150, "crystal"); crystal["ring"] = True; crystal["moons"] = 0
    violet = pg.planet_spec(7331, "frost")
    return [
        scenes.Micro("atoms", 11, ["#ffd97a", "#5fd4ff", "#ff9a5f", "#b79aff"], "#081426", "#1c2a4e"),
        scenes.Micro("neurons", 77, ["#b79aff", "#5fd4ff", "#ff7fb0", "#ffe6a0"], "#12082e", "#2a1052"),
        scenes.Micro("cells", 31, ["#5ff2c0", "#3ab0ff", "#7ae8a0", "#ff9ad9"], "#06281e", "#0e3a4a"),
        scenes.Micro("brain", 99, ["#ff7fb0", "#b79aff", "#5fd4ff", "#ffd97a"], "#1c0826", "#33104e"),
        scenes.Orbital(lush, cx=600, cy=240, r=178, network=True),
        scenes.LeonidaCity(),
        pg.Surface(violet, horizon=0.46, speed=0.045, sun_x=0.72),
        scenes.TitleScene(crystal),
    ]


def beat_index(t):
    idx = 0
    for i, b in enumerate(BEATS):
        if t >= b[0]:
            idx = i
    return idx


def beat_vals(t):
    idx = beat_index(t)
    cur = BEATS[idx]; prev = BEATS[idx - 1] if idx > 0 else cur
    u = min(1.0, max(0.0, (t - cur[0]) / 1.2)); u = u * u * (3 - 2 * u)
    def L(a, b): return a + (b - a) * u
    dist = L(prev[1], cur[1]); az = L(prev[2], cur[2]); xf = L(prev[3], cur[3])
    look = (L(prev[4][0], cur[4][0]), L(prev[4][1], cur[4][1]))
    smile = L(prev[5], cur[5])
    tint = tuple(L(prev[6][k], cur[6][k]) for k in range(3))
    age = t - cur[0]
    dist *= 1 - 0.05 * min(1, age / 6.0); az += 2.5 * min(1, age / 8.0)
    if idx == 7:  # title pull-back
        dist += 1.1 * min(1, age / 4.5)
    return idx, dist, az, xf, look, smile, tint, age


def curves():
    cues = json.load(open(os.path.join(WAVE5, "layers/rhubarb_layers.json")))["mouthCues"]
    w = wave.open(VOICE); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
    raw = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    if ch > 1:
        raw = raw.reshape(-1, ch).mean(1)
    rms = np.zeros(NF)
    for i in range(NF):
        seg = raw[int(i / FPS * sr):int((i + 1) / FPS * sr)]
        rms[i] = np.sqrt((seg ** 2).mean()) / 32768 if len(seg) else 0
    rms_s = np.convolve(rms, np.ones(5) / 5, mode="same")
    tgt = np.zeros((NF, len(KEYS) + 1)); ci = 0
    for i in range(NF):
        t = i / FPS
        while ci < len(cues) - 1 and cues[ci]["end"] <= t:
            ci += 1
        val = "X"
        for c in cues[max(0, ci - 2):ci + 3]:
            if c["start"] <= t < c["end"]:
                val = c["value"]; break
        p = POSE.get(val, POSE["X"])
        for k in KEYS:
            if k in p:
                tgt[i, KEYS.index(k)] = p[k]
        tgt[i, -1] = p.get("jaw", 0.0)
    sm = np.zeros_like(tgt); alpha = (1 / FPS) / ((1 / FPS) + 0.045)
    for i in range(NF):
        sm[i] = tgt[i] if i == 0 else sm[i - 1] + alpha * (tgt[i] - sm[i - 1])
    # blinks + saccades (seeded, same method as wave5 performance.py)
    rng = np.random.default_rng(7); blink = np.zeros(NF); bt = 1.4
    while bt < DUR - 0.5:
        for i in range(NF):
            dt = abs(i / FPS - bt)
            if dt < 0.09:
                blink[i] = max(blink[i], 1 - dt / 0.09)
        bt += rng.uniform(2.6, 4.8)
    rng = np.random.default_rng(3); sac = np.zeros((NF, 2)); cur = np.zeros(2); nxt = 0
    for i in range(NF):
        if i >= nxt:
            cur = rng.uniform(-0.06, 0.06, 2); nxt = i + int(rng.uniform(0.7, 1.6) * FPS)
        sac[i] = cur
    sac = np.array([np.convolve(sac[:, k], np.ones(3) / 3, mode="same") for k in range(2)]).T
    head = np.zeros((NF, 3)); eye = np.zeros((NF, 2)); hdr = np.zeros((NF, 20), np.float32)
    C = np.array([0.0, -0.05, 0.40])
    for i in range(NF):
        t = i / FPS
        idx, dist, az, xf, look, smile, tint, age = beat_vals(t)
        azr = math.radians(az)
        cam = C + np.array([math.sin(azr) * dist, -math.cos(azr) * dist, 0.06])
        focal = 854 * 0.5 / (18 / 50)
        ctgt = C + np.array([(0.5 - xf) * dist * 854 / focal, 0, 0.02])
        hdr[i] = [*cam, *ctgt, 50, *tint, 0.94, 0.97, 1.02, 0, 0, 0.003, 1.09, 0.5, 0.84, 0.0]
        nod = min(0.09, rms_s[i] * 0.5)
        head[i] = [0.03 * math.sin(t * 1.3) + look[1] + nod,
                   0.05 * math.sin(t * 0.7 + 1.0) + look[0],
                   0.02 * math.sin(t * 0.9 + 2.0)]
        eye[i] = [look[1] * 0.7 + sac[i, 1], look[0] * 0.75 + sac[i, 0]]
        sm[i, KEYS.index("smile")] = smile
        sm[i, KEYS.index("blink_L")] = blink[i]; sm[i, KEYS.index("blink_R")] = blink[i]
    for k in range(3):
        head[:, k] = np.convolve(head[:, k], np.ones(5) / 5, mode="same")
    dread = np.zeros((NF, 6, 2)); st = np.zeros((6, 4)); prev = head[0]; prevv = np.zeros(3)
    for i in range(NF):
        vel = (head[i] - prev) * FPS; acc = (vel - prevv) * FPS; prev, prevv = head[i], vel
        for d in range(6):
            s = st[d]
            for _ in range(8):
                dt = 1 / FPS / 8
                ax = -120 * s[0] - 9 * s[2] - 0.9 * acc[0] - 2.0
                az2 = -120 * s[1] - 9 * s[3] - 0.9 * acc[1]
                s[2] += ax * dt; s[3] += az2 * dt; s[0] += s[2] * dt; s[1] += s[3] * dt
            dread[i, d] = [np.clip(s[0], -0.4, 0.4), np.clip(s[1], -0.4, 0.4)]
    def pulse(t, a, b, c, d):
        if t < a or t > d: return 0.0
        u = (t - a) / (b - a) if t < b else (1.0 if t < c else 1 - (t - c) / (d - c))
        return u * u * (3 - 2 * u)
    dials = np.zeros((NF, 9))
    for i in range(NF):
        t = i / FPS
        brow = max(pulse(t, 0.8, 1.4, 4.6, 5.6), pulse(t, 39.4, 40.0, 42.8, 43.6))
        flare = max(pulse(t, 9.4, 10.0, 12.6, 13.4), pulse(t, 24.6, 25.2, 26.4, 27.4))
        furrow = pulse(t, 26.8, 27.6, 32.8, 34.0)
        cheek = max(pulse(t, 16.4, 17.2, 19.0, 20.0), pulse(t, 39.6, 40.4, 43.2, 44.2))
        dials[i] = [flare, flare, brow, brow, furrow, 0.8 * furrow, cheek, cheek, 0.6 * furrow]
    return dict(keys=sm, head=head, eye=eye, hdr=hdr, dread=dread, dials=dials, rms=rms_s)


def bg_frame(scenes_list, t):
    import planetgen as pg
    import scenes as sc
    idx = beat_index(t)
    start = BEATS[idx][0]
    end = BEATS[idx + 1][0] if idx + 1 < len(BEATS) else BEAT_END
    dur = end - start
    img = scenes_list[idx].frame(t - start, dur)
    if idx == 3:  # Xavier/Archangel non-canon trippy colour, brain -> world
        img = sc.hue_shift(img, 55 * math.sin((t - start) * 0.55), sat=1.22)
    # crossfade into next beat's world (background only; Mars continuous)
    if idx + 1 < len(BEATS) and end - t < 0.7:
        nxt = scenes_list[idx + 1].frame(t - end, (BEATS[idx + 2][0] if idx + 2 < len(BEATS) else BEAT_END) - end)
        if idx + 1 == 3:
            nxt = sc.hue_shift(nxt, 0, sat=1.22)
        u = pg.smooth((0.7 - (end - t)) / 0.7)
        img = img * (1 - u) + nxt * u
    # darken behind Mars for separation
    _, _, _, xf, _, _, _, _ = beat_vals(t)
    yy, xx = np.mgrid[0:480, 0:854].astype(np.float32)
    d2 = ((xx - xf * 854) / 300.0) ** 2 + ((yy - 225) / 260.0) ** 2
    img *= (1 - 0.20 * np.exp(-d2))[..., None]
    return pg.to_uint8(img)


def render_segment(a, b, out):
    import planetgen as pg
    from rig import Rig
    mars = Rig(os.path.join(WAVE5, "mars_rig.npz"))
    kev_meta = json.loads(str(np.load(os.path.join(WAVE5, "kevin_rig.npz"))["meta"]))
    nkev = len(kev_meta["bones"])
    cur = curves()
    scenes_list = build_scenes()
    raster = subprocess.Popen([os.path.join(WAVE5, "raster3"), os.path.join(WAVE5, "static")],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", "854x480", "-r", "24", "-i", "-", "-c:v", "libx264",
                           "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    kev_pose = np.array([np.eye(4)] * nkev).reshape(-1, 16).astype(np.float32)
    model = np.eye(4, dtype=np.float32)
    for i in range(a, b):
        t = i / FPS
        kv = {k: float(cur["keys"][i, j]) for j, k in enumerate(KEYS)}
        jaw = float(cur["keys"][i, -1]); head = cur["head"][i]
        rots = {"head": tuple(head), "neck": tuple(head * 0.35),
                "jaw": (jaw * 0.261799, 0, 0),
                "eye.L": (float(cur["eye"][i, 0]), float(cur["eye"][i, 1]), 0),
                "eye.R": (float(cur["eye"][i, 0]), float(cur["eye"][i, 1]), 0)}
        for d, name in enumerate(DREADS):
            rots[name] = (float(cur["dread"][i, d, 0]), float(cur["dread"][i, d, 1]), 0)
        pose = mars.pose_matrices(rots, {"jaw": (0, 0, -0.045 * jaw)})
        keyvals = np.zeros(34, np.float32)
        for j, k in enumerate(KEYS[:7]):
            keyvals[j] = kv[k]
        keyvals[7:16] = cur["dials"][i]
        keyvals[16] = kv["tongue_up"]
        allpose = np.vstack([pose.reshape(-1, 16), kev_pose]).astype(np.float32)
        bg = bg_frame(scenes_list, t)
        raster.stdin.write(cur["hdr"][i].astype(np.float32).tobytes())
        raster.stdin.write(np.ascontiguousarray(bg).tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(model.tobytes()); raster.stdin.flush()
        raw = raster.stdout.read(854 * 480 * 3)
        if len(raw) < 854 * 480 * 3:
            raise RuntimeError(f"raster died frame {i}")
        ff.stdin.write(raw)
        if (i - a) % 96 == 0:
            print(f"seg {a}-{b} frame {i}", flush=True)
    raster.stdin.close(); raster.wait()
    ff.stdin.close(); ff.wait()
    print("segment done", a, b, out, flush=True)


SUBS = [
 (0.9, 5.5, "Layers — the atomic scale,"),
 (5.6, 8.7, "billions of neurons, thoughts created"),
 (8.7, 13.0, "from billions of sparks and electrical synapses,"),
 (13.3, 17.4, "the latter molecules, cells,"),
 (17.8, 22.6, "into your brain, to your neurons, your synapses,"),
 (22.8, 25.9, "your senses, your world."),
 (25.9, 29.7, "Your systemic brain neurologically"),
 (29.7, 33.6, "combines consensus,"),
 (33.6, 37.5, "all of this stuff, into your thoughts"),
 (37.5, 39.7, "and into your world,"),
 (39.7, 43.4, "and it becomes real."),
]


def write_ass(path):
    def ts(s):
        return f"{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:05.2f}"
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 854", "PlayResY: 480", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
             "Style: Sub,DejaVu Sans,29,&H00FFFFFF,&H00000000,&H64000000,-1,1,2,1,2,40,40,24",
             "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    for a, b, txt in SUBS:
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{txt}")
    open(path, "w").write("\n".join(lines) + "\n")


def mux():
    os.makedirs(OUTDIR, exist_ok=True)
    segs = sorted(f for f in os.listdir(OUTDIR) if f.startswith("seg") and f.endswith(".mp4"))
    lst = os.path.join(OUTDIR, "concat.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(OUTDIR, s)}'\n" for s in segs))
    ass = os.path.join(OUTDIR, "layers.ass"); write_ass(ass)
    # voice front; Nosferatu bed ducked by sidechain under voice, fades
    fc = ("[1:a]aresample=48000,volume=1.0,asplit=2[voice][voicesc];"
          "[2:a]aresample=48000,atrim=0:48.22,asetpts=PTS-STARTPTS,volume=0.34,"
          "afade=t=in:st=0:d=2.5,afade=t=out:st=44.5:d=3.7[mus];"
          "[mus][voicesc]sidechaincompress=threshold=0.02:ratio=9:attack=25:release=420:makeup=1[duck];"
          "[voice][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
          "alimiter=limit=0.94[aout]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
           "-i", VOICE, "-i", MUSIC,
           "-filter_complex", f"[0:v]ass={ass}[vout];{fc}",
           "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-crf", "17",
           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-t", str(DUR), "-movflags", "+faststart", FINAL]
    subprocess.run(cmd, check=True)
    print("final", FINAL)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "segment":
        render_segment(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif mode == "mux":
        mux()
    elif mode == "stills":
        scenes_list = build_scenes()
        from PIL import Image
        os.makedirs("/tmp/gm_check/layers_bg", exist_ok=True)
        for t in [2.5, 9.0, 15.5, 21.0, 29.0, 36.0, 41.5, 46.0]:
            Image.fromarray(bg_frame(scenes_list, t)).save(f"/tmp/gm_check/layers_bg/bg_{t}.png")
            print("still", t)
    else:
        os.makedirs(OUTDIR, exist_ok=True)
        n = 4
        bounds = [round(i * NF / n) for i in range(n + 1)]
        procs = []
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        for s in range(n):
            out = os.path.join(OUTDIR, f"seg{s}.mp4")
            procs.append(subprocess.Popen(
                [sys.executable, os.path.abspath(__file__), "segment",
                 str(bounds[s]), str(bounds[s + 1]), out], env=env))
        for p in procs:
            if p.wait() != 0:
                raise SystemExit("segment failed")
        mux()


if __name__ == "__main__":
    main()
