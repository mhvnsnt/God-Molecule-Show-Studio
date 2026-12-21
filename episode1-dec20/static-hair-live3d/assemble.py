import subprocess, os
D = "/home/hatch/workspace/god-molecule-static-hair-dec20"
Y = "/home/hatch/workspace/your_files"
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
CUTS = {
    "static": dict(talk0=2.6, dur=5.01, card="STATIC",
                   sub="Do you hear that? That is not silence.\\NThat is the universe clearing its throat."),
    "hair": dict(talk0=2.2, dur=3.84, card="HAIR",
                 sub="Your hair is thinking again.\\NI can hear it deciding things."),
}
def ts(s):
    return f"0:00:{s:05.2f}"
for name, c in CUTS.items():
    for kind in ("cards", "clean"):
        events = [f"Dialogue: 0,{ts(c['talk0']+.1)},{ts(c['talk0']+c['dur'])},Sub,{c['sub']}"]
        if kind == "cards":
            events.append(f"Dialogue: 0,{ts(1.7)},{ts(4.6)},Card,{c['card']}\\Nseed 7771, lush surface, live terrain")
        ass = f"""{D}/out/{name}-{kind}.ass"""
        open(ass, "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 854
PlayResY: 480

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26
Style: Card,DejaVu Sans,24,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,7,36,40,330

[Events]
Format: Layer, Start, End, Style, Text
""" + "\n".join(events) + "\n")
        out = f"{Y}/god-molecule-{name}-live3d-{kind}-dec20.mp4"
        delay = int(c["talk0"] * 1000)
        noise = ""
        if name == "static":
            noise = ("[3:a]atrim=0:1.5,adelay=900|900,volume=0.20[n1];"
                     "[4:a]atrim=0:0.7,adelay=7900|7900,volume=0.16[n2];")
            mix = "[voice][music][n1][n2]amix=inputs=4:duration=first:dropout_transition=0,alimiter=limit=0.95[a]"
            inputs = ["-f", "lavfi", "-i", "anoisesrc=color=white:amplitude=0.5:sample_rate=48000",
                      "-f", "lavfi", "-i", "anoisesrc=color=white:amplitude=0.5:sample_rate=48000"]
        else:
            mix = "[voice][music]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[a]"
            inputs = []
        fc = (f"[0:v]ass={ass}[v];"
              f"[1:a]aresample=48000,adelay={delay}|{delay},apad,atrim=0:12,volume=1.0[voice];"
              f"[2:a]atrim=0:12,aresample=48000,volume=0.10,afade=t=in:st=0:d=1,afade=t=out:st=10.5:d=1.5[music];"
              + noise + mix)
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", f"{D}/out/{name}-raw.mp4",
               "-i", f"{D}/out/{name}_kevin.wav", "-i", MUSIC] + inputs + [
               "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "24",
               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", "12", out]
        subprocess.run(cmd, check=True)
        print("WROTE", out, os.path.getsize(out))
# side-by-side terrain fix proof: BEFORE nextcut plate parallax | AFTER static live terrain
out = f"{Y}/god-molecule-live3d-terrain-sidebyside-dec20.mp4"
fc = ("[0:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
      "text='BEFORE plate parallax':x=10:y=8:fontsize=19:fontcolor=white:borderw=2[v0];"
      "[1:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
      "text='AFTER live 3D terrain':x=10:y=8:fontsize=19:fontcolor=white:borderw=2[v1];"
      "[v0][v1]vstack=inputs=2[v]")
subprocess.run(["ffmpeg", "-y", "-v", "error",
                "-i", f"{Y}/god-molecule-kevin-mars-nextcut-native24-dec20.mp4",
                "-i", f"{Y}/god-molecule-static-live3d-clean-dec20.mp4",
                "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "24",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", "12", out], check=True)
print("WROTE", out, os.path.getsize(out))
# combined contact
from PIL import Image
a = Image.open(f"{D}/out/static-contact.jpg"); b = Image.open(f"{D}/out/hair-contact.jpg")
sheet = Image.new("RGB", (854 * 2, max(a.height, b.height)), (10, 10, 14))
sheet.paste(a, (0, 0)); sheet.paste(b, (854, 0))
sheet.save(f"{Y}/god-molecule-static-hair-live3d-contact-dec20.jpg", quality=90)
print("WROTE contact")
