"""Assemble wave3 clean + side-by-side vs approved STATIC + contact."""
import subprocess, os, json
import numpy as np
from PIL import Image, ImageDraw
D = "/home/hatch/workspace/god-molecule-wave3-dec21"
SRC = "/home/hatch/workspace/god-molecule-static-hair-dec20"
Y = "/home/hatch/workspace/your_files"
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
os.makedirs(Y, exist_ok=True)
# concat segments
open(f"{D}/out/segs.txt", "w").write(
    "".join(f"file '{D}/out/wave3-seg{s}.mp4'\n" for s in (0, 72, 144, 216)))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", f"{D}/out/segs.txt", "-c", "copy", f"{D}/out/wave3-raw.mp4"], check=True)
# exact subtitles, approved STATIC line, no strip, no em dashes
ass = f"{D}/out/wave3-clean.ass"
open(ass, "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 854
PlayResY: 480

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26

[Events]
Format: Layer, Start, End, Style, Text
Dialogue: 0,0:00:02.70,0:00:07.61,Sub,Do you hear that? That is not silence.\\NThat is the universe clearing its throat.
""")
clean = f"{Y}/god-molecule-kevin-mars-wave3-clean-dec21.mp4"
fc = (f"[0:v]ass={ass}[v];"
      "[1:a]aresample=48000,adelay=2600|2600,apad,atrim=0:12,volume=1.0[voice];"
      "[2:a]atrim=0:12,aresample=48000,volume=0.10,afade=t=in:st=0:d=1,afade=t=out:st=10.5:d=1.5[music];"
      "[3:a]atrim=0:1.5,adelay=900|900,volume=0.20[n1];"
      "[4:a]atrim=0:0.7,adelay=7900|7900,volume=0.16[n2];"
      "[voice][music][n1][n2]amix=inputs=4:duration=first:dropout_transition=0,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{D}/out/wave3-raw.mp4",
                "-i", f"{SRC}/out/static_kevin.wav", "-i", MUSIC,
                "-f", "lavfi", "-i", "anoisesrc=color=white:amplitude=0.5:sample_rate=48000",
                "-f", "lavfi", "-i", "anoisesrc=color=white:amplitude=0.5:sample_rate=48000",
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-r", "24", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                "-t", "12", clean], check=True)
print("WROTE", clean, os.path.getsize(clean))
# side-by-side vs approved STATIC clean
sbs = f"{Y}/god-molecule-kevin-mars-wave3-sidebyside-dec21.mp4"
fc2 = ("[0:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
       "text='BEFORE approved STATIC':x=10:y=8:fontsize=19:fontcolor=white:borderw=2[v0];"
       "[1:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
       "text='AFTER wave3 foot-roll arms look-at':x=10:y=8:fontsize=19:fontcolor=white:borderw=2[v1];"
       "[v0][v1]vstack=inputs=2[v]")
subprocess.run(["ffmpeg", "-y", "-v", "error",
                "-i", f"{Y}/god-molecule-static-live3d-clean-dec20.mp4",
                "-i", clean, "-filter_complex", fc2, "-map", "[v]", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-r", "24", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                "-t", "12", sbs], check=True)
print("WROTE", sbs, os.path.getsize(sbs))
# contact sheet from segment stills
stills = {}
for s in (0, 72, 144, 216):
    stills.update(np.load(f"{D}/out/seg{s}-meta.npz", allow_pickle=True)["stills"].item())
labels = {17: "title", 43: "listen look-at Mars", 82: "talk", 125: "talk point",
          211: "walk foot-roll arms", 228: "walk glance Mars", 254: "turn", 278: "settle camera"}
keys = sorted(stills)
sheet = Image.new("RGB", (854, 268 * ((len(keys) + 1) // 2)), (10, 10, 14))
dr = ImageDraw.Draw(sheet)
for n, i in enumerate(keys):
    im = Image.fromarray(stills[i]).resize((427, 240))
    x0, y0 = (n % 2) * 427, (n // 2) * 268
    sheet.paste(im, (x0, y0))
    dr.text((x0 + 8, y0 + 246), f"WAVE3 {labels.get(i, i)} f{i}", fill=(255, 255, 255))
contact = f"{Y}/god-molecule-kevin-mars-wave3-contact-dec21.jpg"
sheet.save(contact, quality=90)
print("WROTE", contact, os.path.getsize(contact))
for f in (clean, sbs):
    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration", "-of", "csv=p=0", f]).decode().strip()
    print(f, "duration", dur)
