#!/usr/bin/env python3
"""Side-by-side before/after proof + in-order reel + contact sheet.
Before = existing gapB3d chunks (12fps plates). After = upgradeC chunks.
Back segment in side-by-side aligns the old 16.4s excerpt window
(mastered 13.4-29.8) against the same window of the full new scene;
the full 49.2s scene plays whole in chunk04 and the reel.
"""
import os, subprocess
Y = "/home/hatch/workspace/your_files"
ROOT = os.path.dirname(os.path.abspath(__file__))

SEGMENTS = [  # label, before file, before ss, after file, after ss, dur
    ("1 LEONIDA", "god-molecule-gapB3d-chunk01-lines09-11.mp4", 0,
     "god-molecule-upgradeC-chunk01-leonida-traversal.mp4", 0, 12),
    ("2 TERRAIN WEATHER FAUNA FLORA", "god-molecule-gapB3d-chunk04-kevin-interaction.mp4", 0,
     "god-molecule-upgradeC-chunk02-terrain-weather-fauna-flora.mp4", 0, 12),
    ("3 SHIP ANGLES", "god-molecule-gapB3d-chunk02-lines12-14.mp4", 0,
     "god-molecule-upgradeC-chunk03-ship-angles.mp4", 0, 12),
    ("4 OH GOD MY BACK (full scene in chunk04)", "god-molecule-gapB3d-chunk05-oh-god-my-back.mp4", 0,
     "god-molecule-upgradeC-chunk04-oh-god-my-back-full.mp4", 13.4, 16.4),
]

def run(cmd):
    print(" ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True)

def side_by_side():
    parts = []
    for i, (label, bf, bss, af, ass_, dur) in enumerate(SEGMENTS):
        part = os.path.join(ROOT, f"sbs-part{i}.mp4")
        vf = (f"[0:v]scale=640:360,fps=24,drawtext=text='BEFORE gapB3d':x=12:y=10:"
              f"fontsize=22:fontcolor=white:borderw=2[l];"
              f"[1:v]scale=640:360,fps=24,drawtext=text='AFTER upgradeC':x=12:y=10:"
              f"fontsize=22:fontcolor=white:borderw=2[r];"
              f"[l][r]hstack,drawtext=text='{label}':x=(w-text_w)/2:y=h-34:"
              f"fontsize=24:fontcolor=yellow:borderw=2[v]")
        run(["ffmpeg", "-y", "-v", "error",
             "-ss", str(bss), "-t", str(dur), "-i", os.path.join(Y, bf),
             "-ss", str(ass_), "-t", str(dur), "-i", os.path.join(Y, af),
             "-filter_complex", vf + ";[1:a]aresample=48000[a]",
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "20", "-c:a", "aac", "-b:a", "140k", "-t", str(dur), part])
        parts.append(part)
    lst = os.path.join(ROOT, "sbs-list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(Y, "god-molecule-upgradeC-side-by-side-dec20.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "140k", "-movflags", "+faststart", out])
    print("WROTE", out)

def reel():
    names = ["god-molecule-upgradeC-chunk01-leonida-traversal.mp4",
             "god-molecule-upgradeC-chunk02-terrain-weather-fauna-flora.mp4",
             "god-molecule-upgradeC-chunk03-ship-angles.mp4",
             "god-molecule-upgradeC-chunk04-oh-god-my-back-full.mp4"]
    lst = os.path.join(ROOT, "reel-list.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(Y, n)}'\n" for n in names))
    out = os.path.join(Y, "god-molecule-upgradeC-chunks-in-order-dec20.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    print("WROTE", out)

def sheet():
    # 4 rows (segments) x 2 cols (before/after), labelled
    rows = []
    times = [(6, 6), (7, 7), (7, 7), (8, 21.4)]
    for i, (label, bf, bss, af, ass_, dur) in enumerate(SEGMENTS):
        bt, at = times[i]
        row = os.path.join(ROOT, "frames", f"sheet-row{i}.jpg")
        vf = (f"[0:v]scale=640:360,drawtext=text='BEFORE':x=12:y=10:fontsize=26:"
              f"fontcolor=white:borderw=2[l];"
              f"[1:v]scale=640:360,drawtext=text='AFTER':x=12:y=10:fontsize=26:"
              f"fontcolor=white:borderw=2[r];[l][r]hstack,"
              f"drawtext=text='{label}':x=16:y=h-40:fontsize=28:fontcolor=yellow:borderw=2")
        run(["ffmpeg", "-y", "-v", "error",
             "-ss", str(bt), "-i", os.path.join(Y, bf),
             "-ss", str(at), "-i", os.path.join(Y, af),
             "-filter_complex", vf, "-frames:v", "1", row])
        rows.append(row)
    out = os.path.join(Y, "god-molecule-upgradeC-sheet-dec20.jpg")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for r in rows: cmd += ["-i", r]
    cmd += ["-filter_complex", "[0][1][2][3]vstack=inputs=4", "-frames:v", "1", out]
    run(cmd)
    print("WROTE", out)

if __name__ == "__main__":
    side_by_side(); reel(); sheet()
