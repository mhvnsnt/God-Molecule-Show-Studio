#!/usr/bin/env python3
"""Render upgrade lane C chunks in order, 854x480 native 24fps.
01 Leonida traversal / 02 terrain-weather-fauna-flora / 03 ship angles /
04 full oh god my back scene (Mars real 3D rig, owner mastered voice whole,
exact transcript subtitles, Leonida traversal behind, rain easing to dawn).
"""
import json, math, os, subprocess, sys, threading
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
Y = "/home/hatch/workspace/your_files"
FPS = 24
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"

def ass_file(path, subs, title=False):
    def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 854", "PlayResY: 480", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
         "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26",
         "Style: Title,DejaVu Sans,44,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,5,40,40,26",
         "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    if title:
        L.append(f"Dialogue: 0,{ts(0.2)},{ts(2.2)},Title,God Molecule")
    for a, b, txt in subs:
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{txt}")
    open(path, "w").write("\n".join(L) + "\n")

def env_chunk(name, mode, meshdir, dur, music_off, amb_filter, title=False):
    ass = os.path.join(ROOT, name + ".ass"); ass_file(ass, [], title=title)
    out = os.path.join(Y, name + ".mp4")
    world = subprocess.Popen([os.path.join(ROOT, "world"), str(mode), meshdir,
                              os.path.join(ROOT, "tex"), str(dur), str(FPS)],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # audio: approved Nosferatu bed + synthesized ambience (rain/wind/space)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "854x480",
                           "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-an", out],
                          stdin=subprocess.PIPE)
    C = np.array([0., -0.05, 0.40])
    def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
    for fi in range(NF):
        i = int(round(T0 * FPS)) + fi
        t = i / FPS
        bg = world.stdout.read(854 * 480 * 3)
        if len(bg) < 854 * 480 * 3: break
        pain = float(np.clip(rms[i] * 4.5, 0, 1))          # groan/voice energy
        god = smooth((t - 26.5) / 2.0) * (1 - smooth((t - 31) / 3.0))  # "I am God" lift
        prog = t / dur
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
        if t < 13.6:  # groans: jaw from voice energy, wince
            jaw = max(jaw, pain * 0.55)
            kv["AA"] = max(kv["AA"], pain * 0.5)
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
        if len(frame) < 854 * 480 * 3: raise RuntimeError(f"raster died frame {i}")
        ff.stdin.write(frame)
        if fi % 120 == 0: print("back seg", T0, "frame", fi, "/", NF, flush=True)
    ff.stdin.close(); ff.wait(); world.wait(); raster.stdin.close(); raster.wait()
    print(name, world.stderr.read().decode().strip(), flush=True)
    print("WROTE", out, flush=True)

if __name__ == "__main__":
    sel = sys.argv[1:] or ["1", "2", "3", "4"]
    jobs = []
    if "1" in sel:
        jobs.append(threading.Thread(target=env_chunk, args=(
            "god-molecule-upgradeC-chunk01-leonida-traversal", 0,
            os.path.join(ROOT, "leonida"), 12, 0,
            "[2:a]lowpass=f=1100,volume=0.16[rain];[3:a]lowpass=f=240,volume=0.20[rumble];"
            "[rain][rumble]amix=inputs=2:normalize=0", True)))
    if "2" in sel:
        jobs.append(threading.Thread(target=env_chunk, args=(
            "god-molecule-upgradeC-chunk02-terrain-weather-fauna-flora", 1,
            os.path.join(ROOT, "terrain"), 12, 24,
            "[2:a]bandpass=f=600:width_type=o:w=1.2,volume=0.13,afade=t=out:st=6:d=6[rain];"
            "[3:a]lowpass=f=500,volume=0.14[wind];[rain][wind]amix=inputs=2:normalize=0")))
    if "3" in sel:
        jobs.append(threading.Thread(target=env_chunk, args=(
            "god-molecule-upgradeC-chunk03-ship-angles", 2,
            os.path.join(ROOT, "ship"), 12, 48,
            "[2:a]lowpass=f=420,volume=0.12[space];[3:a]lowpass=f=120,volume=0.22[hum];"
            "[space][hum]amix=inputs=2:normalize=0")))
    for j in jobs: j.start()
    for j in jobs: j.join()
    if "4" in sel:
        parts = []
        threads = []
        bounds = [(0.0, 16.4), (16.4, 32.8), (32.8, 49.2)]
        for k, (a, b) in enumerate(bounds):
            p = os.path.join(ROOT, f"back-part{k}.mp4"); parts.append(p)
            th = threading.Thread(target=back_segment, args=(a, b, p))
            threads.append(th); th.start()
        for th in threads: th.join()
        lst = os.path.join(ROOT, "back-list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        name = "god-molecule-upgradeC-chunk04-oh-god-my-back-full"
        ass = os.path.join(ROOT, name + ".ass"); ass_file(ass, BACK_SUBS)
        dur = 49.2
        filt = (f"[0:v]ass={ass}[vout];"
                f"[1:a]aresample=48000,apad,atrim=0:{dur},asplit=2[voice][vsc];"
                f"[2:a]atrim=0:{dur},volume=0.30,afade=t=in:d=2,afade=t=out:st={dur-2}:d=2[bed];"
                f"[3:a]lowpass=f=900,volume=0.10,afade=t=out:st=30:d=14[rain];"
                f"[bed][rain]amix=inputs=2:normalize=0[bg];"
                f"[bg][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=700[duck];"
                f"[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.89[aout]")
        out = os.path.join(Y, name + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error",
                        "-f", "concat", "-safe", "0", "-i", lst,
                        "-i", "/home/hatch/workspace/god-molecule-ep1/lines/mastered/mars_back_scene_godvoice2.wav",
                        "-ss", "40", "-i", MUSIC,
                        "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.5:duration={dur}:seed=3",
                        "-filter_complex", filt, "-map", "[vout]", "-map", "[aout]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", "-t", str(dur), out], check=True)
        print("WROTE", out, flush=True)
