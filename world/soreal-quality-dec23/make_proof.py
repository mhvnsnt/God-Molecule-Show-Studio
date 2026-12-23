#!/usr/bin/env python3
"""Contact sheet + side-by-side from proof stills (eye-check artifacts)."""
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.abspath(__file__))
PLANETS = ["Luph-73", "Simidr-19", "Thokaor-23", "Ylaeio-2", "Lukaph-62", "Ekmi-9"]
TW, TH = 640, 360

def tile(path, label):
    im = Image.open(path).convert("RGB").resize((TW, TH))
    d = ImageDraw.Draw(im)
    d.rectangle([0, TH - 26, TW, TH], fill=(0, 0, 0))
    d.text((8, TH - 20), label, fill=(255, 255, 120))
    return im

# contact: after, 2 cols x 3 rows
contact = Image.new("RGB", (TW * 2, TH * 3))
for i, name in enumerate(PLANETS):
    contact.paste(tile(os.path.join(ROOT, "proof", f"after_{name}.png"),
                       f"AFTER {name} DEFAULT regular HDRI+props+grade"),
                  ((i % 2) * TW, (i // 2) * TH))
contact.save(os.path.join(ROOT, "contact.jpg"), quality=88)

# side-by-side: before (top 3 rows) vs after (bottom 3 rows), same camera/mode
sbs = Image.new("RGB", (TW * 2, TH * 6 + 30))
d = ImageDraw.Draw(sbs)
d.rectangle([0, 0, TW * 2, 30], fill=(20, 20, 20))
d.text((8, 8), "BEFORE (top): flat sky, no scanned props, ungraded, DEFAULT regular  |  AFTER (bottom): HDRI sky + 263 scanned props + grime + grade, DEFAULT regular",
       fill=(255, 255, 255))
for i, name in enumerate(PLANETS):
    sbs.paste(tile(os.path.join(ROOT, "proof", f"before_{name}.png"), f"BEFORE {name}"),
              ((i % 2) * TW, 30 + (i // 2) * TH))
    sbs.paste(tile(os.path.join(ROOT, "proof", f"after_{name}.png"), f"AFTER {name}"),
              ((i % 2) * TW, 30 + TH * 3 + (i // 2) * TH))
sbs.save(os.path.join(ROOT, "sidebyside.jpg"), quality=88)
print("contact.jpg sidebyside.jpg done")
