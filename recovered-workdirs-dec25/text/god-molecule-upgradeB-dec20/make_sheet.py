import os, json
from PIL import Image, ImageDraw, ImageFont
W = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser("~/workspace/your_files/god-molecule-upgradeB-sheet-dec20.jpg")
font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
gate = json.load(open(os.path.join(W, "gate.json")))
# matched beats: after t, before t (gapC 18s compressed to 12s, factor 1.5)
pairs = [(1.0,1.5),(3.0,4.5),(5.2,7.8),(9.6,14.4),(10.5,15.75),(11.5,17.25)]
PW, PH, LH = 620, 349, 34
sheet = Image.new("RGB", (PW*2+12, (PH+LH)*3+150), (16,14,28))
d = ImageDraw.Draw(sheet)
d.text((16,10), "God Molecule upgrade B: Western Heart, Cape facing Pantera", font=font(30), fill=(255,240,214))
d.text((16,52), "BEFORE gapC chunk02: decimated Cape, billboard crowd, campy/hunched clips, Cape back to Pantera",
       font=font(19), fill=(255,170,150))
d.text((16,82), "AFTER upgradeB: full mesh no decimation, arms down default, cloth collision, rigged 3D crowd, spring ropes",
       font=font(19), fill=(170,255,190))
for i,(ta,tb) in enumerate(pairs):
    x = 4+(i%2)*(PW+4); y = 118+(i//2)*(PH+LH)
    before = Image.open(os.path.join(W, f"before-{tb}.jpg")).resize((PW,PH))
    fi = int(ta*24)
    after = Image.open(os.path.join(W,"frames",f"f{fi:04d}.png")).resize((PW,PH))
    # left half before, right half after within each panel? No: full panels stacked by column pairs
    sheet.paste(before, (x,y)); sheet.paste(after, (x,y))  # placeholder overwritten below
# redo layout properly: 3 rows, before left column, after right column, first 3 pairs + crops row
sheet = Image.new("RGB", (PW*2+12, 118+(PH+LH)*3+300), (16,14,28))
d = ImageDraw.Draw(sheet)
d.text((16,10), "God Molecule upgrade B: Western Heart, Cape facing Pantera", font=font(30), fill=(255,240,214))
d.text((16,52), "BEFORE gapC chunk02: decimated Cape, billboard crowd, hunched/campy clips, Cape turned away",
       font=font(19), fill=(255,170,150))
d.text((16,82), "AFTER upgradeB: full mesh, arms down, cloth collision, rigged 3D crowd, spring ropes, shoulders driven",
       font=font(19), fill=(170,255,190))
for row,(ta,tb) in enumerate(pairs[:3]):
    y = 118+row*(PH+LH)
    before = Image.open(os.path.join(W, f"before-{tb}.jpg")).resize((PW,PH))
    after = Image.open(os.path.join(W,"frames",f"f{int(ta*24):04d}.png")).resize((PW,PH))
    sheet.paste(before,(4,y)); sheet.paste(after,(PW+8,y))
    d.text((10,y+PH+5), f"BEFORE {tb}s gapC chunk02", font=font(20), fill=(255,170,150))
    d.text((PW+14,y+PH+5), f"AFTER {ta}s upgradeB", font=font(20), fill=(170,255,190))
# crops row: Cape shoulder/hand/cape at point beat, crowd profile, wave
y = 118+3*(PH+LH)
src = Image.open(os.path.join(W,"frames",f"f{int(9.6*24):04d}.png"))  # 640x360
crops = [("Cape point, shoulder girdle, hand, cape", src.crop((40,90,420,248))),
         ("Rigged crowd in scene depth", src.crop((0,80,400,246))),
         ("Wave and win front to crowd", Image.open(os.path.join(W,"frames",f"f{int(10.5*24):04d}.png")).crop((60,70,560,277)))]
cx = 4
for label, crop in crops:
    cw = 410; ch = 170
    sheet.paste(crop.resize((cw,ch)), (cx,y))
    d.text((cx+4,y+ch+4), label, font=font(16), fill=(240,235,220))
    cx += cw+8
gy = y+205
c, s = gate["cloth"], gate["scene"]
lines = [
 f"Gate: Cape {gate['cape_tris']} tris full, Pantera {gate['pantera_tris']} tris full, crowd {s['crowd_instances']} rigged instances (LOD {gate['crowd_lod_tris']} tris each)",
 f"cloth max penetration {c['max_pen']:.3f} m, max stretch {c['max_stretch']:.3f}; facing dot Cape {s['min_facing_dot_cape']:.2f} Pantera {s['min_facing_dot_pantera']:.2f} (fight beats)",
 f"spacing min {s['min_spacing_m']:.2f} m, rope deflect max {s['max_rope_deflect_m']:.3f} m, shoulder travel max {s['shoulder_travel_m_max']:.3f} m, ring clamps {s['ring_clamp_events']}",
 "Sources exact: cape-jones-spawn-walkmasc-capecloth-frontfix.glb, classic_V6_warpfix.glb clips named in report. Authored: girdle/torso corrective, knockback, rope/cloth sim.",
]
for i, ln in enumerate(lines):
    d.text((16, gy+i*26), ln, font=font(17), fill=(220,220,235))
sheet.save(OUT, quality=90)
print(OUT, sheet.size)
