#!/usr/bin/env python3
"""Contact sheet + reel from orbital/surface Godot captures.
Exactly 18,500,000,001 planets; 12 diverse new ones shown."""
import json, pathlib, subprocess
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
picks = json.loads((ROOT / "proof/batch_proof.json").read_text())["render_picks"]

def labeled(cell_w=427):
    rows = []
    for p in picks:
        orb = Image.open(ROOT / f"proof/orbital/orbital_{p['name']}.png").convert("RGB")
        sur = Image.open(ROOT / f"proof/shots/after_{p['name']}.png").convert("RGB")
        rows.append((p, orb, sur))
    cell_h = int(cell_w * 480 / 854)
    sheet = Image.new("RGB", (cell_w * 3, (cell_h + 24) * 8), (10, 10, 14))
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 6), "God Molecule seeded planets - exactly 18,500,000,001 total - "
            "12 new planets, orbital (left) + surface (right), regular colors default",
            fill=(245, 245, 250))
    for i, (p, orb, sur) in enumerate(rows):
        col, row = (i % 3) * cell_w, (i // 3) * 2
        y = 24 + row * (cell_h + 24)
        label = f"{p['name']} {p['biome']} {p['address_code']} planet {p['index']+1:,}"
        dr.text((col + 8, y + 5), label + "  ORBITAL", fill=(240, 240, 245))
        sheet.paste(orb.resize((cell_w, cell_h)), (col, y + 24))
        y2 = y + cell_h + 24
        dr.text((col + 8, y2 + 5), label + "  SURFACE", fill=(240, 240, 245))
        sheet.paste(sur.resize((cell_w, cell_h)), (col, y2 + 24))
    out = ROOT / "proof/contact.jpg"
    sheet.save(out, quality=88)
    print(out, sheet.size)

def reel():
    frames = ROOT / "proof/reel_frames"
    frames.mkdir(exist_ok=True)
    seq = []
    for p in picks:
        seq.append(ROOT / f"proof/orbital/orbital_{p['name']}.png")
        seq.append(ROOT / f"proof/shots/after_{p['name']}.png")
    seq.append(ROOT / "proof/shots/after_noncanonical_Jorath-98.png")
    seq.append(ROOT / "proof/orbital/orbital_Ylaaeath-23.png")
    for i, src in enumerate(seq):
        im = Image.open(src).convert("RGB").resize((854, 480))
        im.save(frames / f"f{i:03d}.png")
    out = ROOT / "proof/reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-framerate", "1/2", "-i",
                    str(frames / "f%03d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-r", "24", str(out)],
                   check=True, capture_output=True)
    print(out)

if __name__ == "__main__":
    labeled()
    reel()
