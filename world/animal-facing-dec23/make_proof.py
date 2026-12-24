#!/usr/bin/env python3
# Muse Fringe: labelled proof video + side-by-side contact.
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path.home() / "workspace/god-molecule-animal-facing-dec23"
FR = ROOT / "proof/movie"
YF = pathlib.Path.home() / "workspace/your_files"
YF.mkdir(exist_ok=True)
labels = [
 (0, 24, "BEFORE: walking BACKWARD dot=-1, old flat 6k/512"),
 (24, 48, "AFTER: head-first dot=+1, HQ 15k/1024, current KEPT"),
 (48, 72, "ADDED: cheetah + mountain lion (fox/horse/mantis kept)"),
 (72, 92, "ADDED: python + tarantula + scorpion head-first"),
 (92, 112, "wallaroo hop + penguin waddle + herd, planet 2"),
 (112, 132, "birds + owl added, bugs face velocity"),
 (132, 152, "wide: Mars floating head + double-head feature kept"),
 (152, 999, "planet 4 wide - NOT APPROVED, owner verdict pending"),
]
frames = sorted(FR.glob("frame_*.png"))
print("frames", len(frames))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
lab = ROOT / "proof/labeled"; lab.mkdir(exist_ok=True)
for i, f in enumerate(frames):
    im = Image.open(f).convert("RGB"); d = ImageDraw.Draw(im)
    txt = next(t for a, b, t in labels if a <= i < b)
    d.rectangle([0, im.height - 34, im.width, im.height], fill=(8, 8, 14))
    d.text((10, im.height - 28), txt[:86], font=font, fill=(255, 240, 200))
    im.save(lab / f.name)
out = YF / "god-molecule-animal-facing-dec23.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", "8", "-i", str(lab / "frame_%03d.png"),
 "-vf", "scale=960:540:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p",
 "-crf", "20", "-movflags", "+faststart", str(out)], check=True, capture_output=True)
print("video", out, out.stat().st_size)

# Side-by-side contact from same-position stills (only facing+quality toggled)
gate_f = json.loads((ROOT / "proof/gate/facing_gate_fixed.json").read_text())
gate_l = json.loads((ROOT / "proof/gate/facing_gate_legacy.json").read_text())
pairs = [("herd", "HERD hippo/elephant/fox/cheetah"),
         ("predators", "CHEETAH+LION added, mantis/fox kept"),
         ("crawlers", "PYTHON/TARANTULA/SCORPION added")]
cw, ch = 640, 360
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
sheet = Image.new("RGB", (cw * 2, (ch + 30) * 3 + 64), (10, 10, 14))
d = ImageDraw.Draw(sheet)
d.text((10, 8), "BEFORE backward dot=-1 6k/512 flat  |  AFTER head-first dot=+1 HQ 15k/1024, current KEPT + new added",
       font=small, fill=(255, 240, 200))
d.text((10, 32), f"Gate 900 frames x 36 species: legacy worst min dot {gate_l['worst_min_dot']:.3f} -> fixed worst min dot {gate_f['worst_min_dot']:.6f}   NOT APPROVED - Muse Fringe",
       font=small, fill=(190, 255, 190))
for i, (name, title) in enumerate(pairs):
    y = 64 + i * (ch + 30)
    for j, side in enumerate(["before", "after"]):
        im = Image.open(ROOT / f"proof/stills/still_{name}_{side}.png").convert("RGB").resize((cw, ch))
        sheet.paste(im, (j * cw, y + 30))
        lab_txt = ("BEFORE " if side == "before" else "AFTER  ") + title
        d.text((j * cw + 8, y + 6), lab_txt, font=small,
               fill=(255, 190, 190) if side == "before" else (190, 255, 190))
sheet.save(YF / "god-molecule-animal-facing-dec23-contact.jpg", quality=90)
print("contact", YF / "god-molecule-animal-facing-dec23-contact.jpg")
# probe evidence copy
probe = Image.open(ROOT / "proof/probe_side_contact.jpg")
probe.save(YF / "god-molecule-animal-facing-dec23-probe.jpg", quality=90)
print("probe copied")
