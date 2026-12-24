#!/usr/bin/env python3
# Muse Fringe: labelled marine proof video + contact sheet (plain names).
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path.home() / "workspace/god-molecule-marine-dec23"
FR = ROOT / "proof/movie"
YF = pathlib.Path.home() / "workspace/your_files"
YF.mkdir(exist_ok=True)
labels = [
 (0, 24, "VIOLET OCEAN Thokaor-23 surface: Gerstner water, foam, whale/dolphin breach"),
 (24, 52, "UNDERWATER schools: clownfish, yellow tang, koi, goldfish (boids, head-first)"),
 (52, 80, "Sharks + rays + turtle: great white, hammerhead, manta, eagle ray"),
 (80, 104, "Reef floor: coral, anemone, crabs, shrimp, octopus, caustics, god rays"),
 (104, 128, "Whales + dolphins + orca + jellyfish: fluke undulation, bell pulse"),
 (128, 152, "LUSH Luph-73 surface roster (regular colours default)"),
 (152, 176, "FROST Ekmi-9 underwater: beluga, narwhal, penguin swim, orca"),
 (176, 999, "Wide: ONE Mars floating head + Kevin, island + reef - NOT APPROVED"),
]
frames = sorted(FR.glob("frame_*.png"))
print("frames", len(frames))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
lab = ROOT / "proof/labeled"; lab.mkdir(exist_ok=True)
for i, f in enumerate(frames):
    im = Image.open(f).convert("RGB"); d = ImageDraw.Draw(im)
    txt = next(t for a, b, t in labels if a <= i < b)
    d.rectangle([0, im.height - 32, im.width, im.height], fill=(6, 14, 22))
    d.text((8, im.height - 26), txt[:92], font=font, fill=(220, 245, 255))
    im.save(lab / f.name)
out = YF / "god-molecule-marine-dec23.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", "8", "-i", str(lab / "frame_%03d.png"),
 "-vf", "scale=960:540:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p",
 "-crf", "20", "-movflags", "+faststart", str(out)], check=True, capture_output=True)
print("video", out, out.stat().st_size)
# contact sheet from stills + gate line
gate = json.loads((ROOT / "proof/marine_gate.json").read_text())
stills = [
 ("violet_surface", "VIOLET OCEAN surface - Gerstner/foam/fresnel"),
 ("violet_under_schools", "UNDERWATER fish schools (boids)"),
 ("violet_under_heroes", "Sharks/rays/whales heroes"),
 ("violet_reef_floor", "Reef floor coral/crabs/caustics/god rays"),
 ("lush_surface", "LUSH Luph-73 roster"),
 ("frost_under", "FROST Ekmi-9 underwater roster"),
]
cw, ch = 640, 360
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
sheet = Image.new("RGB", (cw * 2, (ch + 28) * 3 + 66), (8, 16, 24))
d = ImageDraw.Draw(sheet)
d.text((10, 8), "God Molecule MARINE LIFE Dec 23 - 50 real species, HQ, GTA6-level water target (lawful CC0)",
       font=small, fill=(220, 245, 255))
d.text((10, 32), f"Gate facing.velocity worst min dot {gate['worst_min_dot']:.6f} x {gate['species_count']} mover species, 900 frames | NOT APPROVED - Muse Fringe",
       font=small, fill=(170, 255, 200))
for i, (name, title) in enumerate(stills):
    x = (i % 2) * cw; y = 66 + (i // 2) * (ch + 28)
    im = Image.open(ROOT / f"proof/stills/still_{name}.png").convert("RGB").resize((cw, ch))
    sheet.paste(im, (x, y + 28))
    d.text((x + 8, y + 5), title, font=small, fill=(255, 240, 200))
sheet.save(YF / "god-molecule-marine-dec23-contact.jpg", quality=90)
print("contact saved")
# probe contact (side views, red=+Z)
probe_dir = ROOT / "proof/probe"
species = sorted(p.name[6:-9] for p in probe_dir.glob("probe_*_side.png"))
cols = 5; tw, th = 256, 192
rows = (len(species) + cols - 1) // cols
psheet = Image.new("RGB", (cols * tw, rows * (th + 20) + 30), (10, 14, 20))
pd = ImageDraw.Draw(psheet)
pf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
pd.text((8, 6), "Marine native facing probe: RED=+Z BLUE=-Z (head at RED = +Z forward) - Muse Fringe", font=pf, fill=(255, 240, 200))
for i, sp in enumerate(species):
    x = (i % cols) * tw; y = 30 + (i // cols) * (th + 20)
    im = Image.open(probe_dir / f"probe_{sp}_side.png").convert("RGB").resize((tw, th))
    psheet.paste(im, (x, y + 20))
    pd.text((x + 4, y + 3), sp, font=pf, fill=(220, 245, 255))
psheet.save(ROOT / "proof/probe_contact.jpg", quality=88)
print("probe contact", len(species))
