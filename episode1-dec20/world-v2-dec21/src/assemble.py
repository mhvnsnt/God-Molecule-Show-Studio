#!/usr/bin/env python3
"""Assemble v2 proof: clean + discovery cards + side-by-side vs v1 (Dec20)
+ contact sheet + gate metrics (before plates vs v1 vs v2). Own code.
Title name only, no subtitle strip, cards use ... not em dashes."""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "out"
YF = Path.home() / "workspace/your_files"
V1 = YF / "god-molecule-world-upgrade-clean-dec20.mp4"
BEFORE = Path.home() / "workspace/god-molecule-armfinger-dec20/world"
PLANETS = [(20261, "Luph-73", "lush"), (20262, "Simidr-19", "savanna"),
           (20263, "Thokaor-23", "violet ocean"), (20264, "Ylaeio-2", "crystal"),
           (20265, "Lukaph-62", "ember"), (20266, "Ekmi-9", "frost")]
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def run(cmd): print(" ".join(map(str, cmd))); subprocess.run(cmd, check=True)

for name in ["title", "end"]:
    im = Image.new("RGB", (1280, 720), (4, 6, 18)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    for _ in range(500):
        x, y = rng.uniform(0, 1280), rng.uniform(0, 720); b = int(rng.uniform(60, 255))
        d.point((x, y), fill=(b, b, 255))
    f = ImageFont.truetype(FB, 84); bb = d.textbbox((0, 0), "GOD MOLECULE", font=f)
    d.text(((1280 - (bb[2] - bb[0])) / 2, (720 - (bb[3] - bb[1])) / 2 - 10),
           "GOD MOLECULE", font=f, fill=(240, 246, 255))
    im.save(OUT / f"{name}.png")

cards = []
for seed, name, fam in PLANETS:
    im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([48, 548, 560, 664], 18, fill=(6, 10, 24, 205),
                        outline=(140, 200, 255, 220), width=2)
    d.text((76, 568), name, font=ImageFont.truetype(FB, 44), fill=(255, 255, 255, 255))
    d.text((76, 622), f"{fam} ... seed {seed}", font=ImageFont.truetype(F, 26),
           fill=(190, 220, 255, 255))
    p = OUT / f"card_{seed}.png"; im.save(p); cards.append(p)
im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([48, 548, 640, 664], 18, fill=(6, 10, 24, 205),
                    outline=(140, 200, 255, 220), width=2)
d.text((76, 568), "The Nested World", font=ImageFont.truetype(FB, 44), fill=(255, 255, 255, 255))
d.text((76, 622), "1,113,883 splats ... 5 levels", font=ImageFont.truetype(F, 26),
       fill=(190, 220, 255, 255))
im.save(OUT / "card_splat.png"); cards.append(OUT / "card_splat.png")

segs = [OUT / f"seg_{s}.mp4" for s, _, _ in PLANETS] + [OUT / "seg_splat.mp4"]
parts = []
run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", "1.5", "-i", str(OUT / "title.png"),
     "-r", "24", "-vf", "fade=t=in:st=0:d=0.4,fade=t=out:st=1.1:d=0.4,format=yuv420p",
     "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", str(OUT / "part_title.mp4")])
parts.append(OUT / "part_title.mp4"); parts += segs
run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", "1.0", "-i", str(OUT / "end.png"),
     "-r", "24", "-vf", "fade=t=in:st=0:d=0.3,fade=t=out:st=0.7:d=0.3,format=yuv420p",
     "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", str(OUT / "part_end.mp4")])
parts.append(OUT / "part_end.mp4")
lst = OUT / "concat.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
clean = YF / "god-molecule-world-v2-clean-dec21.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
     "-c", "copy", str(clean)])

inputs = ["-i", str(clean)]
for c in cards: inputs += ["-loop", "1", "-i", str(c)]
fc = ""; cur = "[0:v]"
starts = [1.5 + i * 3 for i in range(6)] + [1.5 + 18]
for i, st in enumerate(starts):
    fc += f"{cur}[{i+1}:v]overlay=0:0:enable='between(t,{st+0.15},{st+2.15})'[v{i}];"
    cur = f"[v{i}]"
cards_out = YF / "god-molecule-world-v2-cards-dec21.mp4"
run(["ffmpeg", "-y", "-v", "error"] + inputs +
    ["-filter_complex", fc.rstrip(";"), "-map", cur, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
     "-pix_fmt", "yuv420p", "-r", "24", "-t", "23.125", str(cards_out)])

# side-by-side vs previous v1 clean (planet segs at 1.5+3i, splat at 19.5)
sbs_parts = []
for i, (seed, name, fam) in enumerate(PLANETS):
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(1.5 + 3 * i), "-t", "3", "-i", str(V1),
         "-i", str(OUT / f"seg_{seed}.mp4"), "-filter_complex",
         "[0:v]scale=640:360[v1];[1:v]scale=640:360[v2];[v1][v2]hstack=inputs=2,"
         "drawtext=fontfile=" + FB + ":text='V1 DEC20':x=16:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
         "drawtext=fontfile=" + FB + ":text='V2 ... " + name + "':x=656:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
         "pad=1280:720:0:180:black[v]",
         "-map", "[v]", "-r", "24", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
         str(OUT / f"sbs_{seed}.mp4")])
    sbs_parts.append(OUT / f"sbs_{seed}.mp4")
run(["ffmpeg", "-y", "-v", "error", "-ss", "19.5", "-t", "2.5", "-i", str(V1),
     "-i", str(OUT / "seg_splat.mp4"), "-filter_complex",
     "[0:v]scale=640:360[v1];[1:v]scale=640:360[v2];[v1][v2]hstack=inputs=2,"
     "drawtext=fontfile=" + FB + ":text='V1 DEC20':x=16:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
     "drawtext=fontfile=" + FB + ":text='V2 ... nested splat dive':x=656:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
     "pad=1280:720:0:180:black[v]",
     "-map", "[v]", "-r", "24", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
     str(OUT / "sbs_splat.mp4")])
sbs_parts.append(OUT / "sbs_splat.mp4")
lst2 = OUT / "concat_sbs.txt"; lst2.write_text("".join(f"file '{p}'\n" for p in sbs_parts))
sbs = YF / "god-molecule-world-v2-sidebyside-dec21.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst2),
     "-c", "copy", str(sbs)])

tiles = []
for i, (seed, name, fam) in enumerate(PLANETS):
    for t, lab in [(0.7, "orbital"), (2.2, "surface")]:
        p = OUT / f"frame_{seed}_{lab}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(OUT / f"seg_{seed}.mp4"),
             "-frames:v", "1", "-q:v", "3", str(p)])
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(1.5 + 3 * i + t), "-i", str(V1),
             "-frames:v", "1", "-q:v", "3", str(OUT / f"v1frame_{seed}_{lab}.jpg")])
        im = Image.open(p).resize((640, 360)); d = ImageDraw.Draw(im)
        d.rectangle([0, 326, 640, 360], fill=(0, 0, 0))
        d.text((10, 332), f"V2 {name} seed {seed} {fam} {lab}",
               font=ImageFont.truetype(FB, 20), fill=(255, 255, 255))
        tiles.append(im)
for t, lab in [(0.4, "dive start"), (2.0, "dive close")]:
    p = OUT / f"frame_splat_{lab.replace(' ', '_')}.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(OUT / "seg_splat.mp4"),
         "-frames:v", "1", "-q:v", "3", str(p)])
    im = Image.open(p).resize((640, 360)); d = ImageDraw.Draw(im)
    d.rectangle([0, 326, 640, 360], fill=(0, 0, 0))
    d.text((10, 332), f"V2 nested splat world {lab}",
           font=ImageFont.truetype(FB, 20), fill=(255, 255, 255))
    tiles.append(im)
run(["ffmpeg", "-y", "-v", "error", "-ss", "19.9", "-i", str(V1),
     "-frames:v", "1", "-q:v", "3", str(OUT / "v1frame_splat_dive_start.jpg")])
sheet = Image.new("RGB", (1280, 360 * 7), (0, 0, 0))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * 640, (i // 2) * 360))
sheet.save(YF / "god-molecule-world-v2-contact-dec21.jpg", quality=90)

def metrics(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; rg = r - g; yb = 0.5 * (r + g) - b
    col = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    mx = a.max(-1); mn = a.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean()
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    edge = np.abs(np.diff(lum, axis=1)).mean() + np.abs(np.diff(lum, axis=0)).mean()
    return dict(colourfulness=round(float(col), 4), saturation=round(float(sat), 4),
                luminance=round(float(lum.mean()), 4), edge_density=round(float(edge), 4))

gate = {}
for seed, name, fam in PLANETS:
    for lab in ["orbital", "surface"]:
        before = BEFORE / f"planet-{seed}-{fam.replace(' ', '_')}-{lab}.jpg"
        im = Image.open(before).crop((0, 0, 854, 446)); tmp = OUT / "tmp_before.jpg"; im.save(tmp)
        gate[f"{seed}_{lab}"] = dict(before_plate=metrics(tmp),
                                     v1=metrics(OUT / f"v1frame_{seed}_{lab}.jpg"),
                                     v2=metrics(OUT / f"frame_{seed}_{lab}.jpg"))
gate["splat"] = dict(before_plate=metrics(BEFORE / "splat-world-front.jpg"),
                     v1=metrics(OUT / "v1frame_splat_dive_start.jpg"),
                     v2=metrics(OUT / "frame_splat_dive_start.jpg"))
verdict = {}
for k, v in gate.items():
    verdict[k] = bool(v["v2"]["colourfulness"] >= v["before_plate"]["colourfulness"] * 0.9 and
                      v["v2"]["saturation"] >= v["before_plate"]["saturation"] * 0.85)
json.dump(dict(gate=gate, no_flatten_pass_vs_before_plate=verdict,
               pass_count=f"{sum(verdict.values())}/{len(verdict)}"),
          open(OUT / "gate_metrics.json", "w"), indent=2)
print(json.dumps(verdict)); print("DONE", clean, cards_out, sbs)
