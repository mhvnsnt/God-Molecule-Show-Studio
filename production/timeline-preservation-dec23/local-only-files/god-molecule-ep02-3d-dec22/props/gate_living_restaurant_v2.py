"""Gate for anim-v2 living-restaurant loop: alpha bbox margins, edge pixels,
corners; writes a magenta composite contact sheet for eye-check."""
import os
from PIL import Image

BASE = os.path.expanduser("~/workspace/god-molecule-ep02-3d-dec22/props")
LOOP = os.path.join(BASE, "anim-v2", "living-restaurant-loop")

rows = []
all_ok = True
for i in range(1, 25):
    path = os.path.join(LOOP, f"frame_{i:04d}.png")
    im = Image.open(path)
    assert im.size == (854, 480), (path, im.size)
    assert im.mode == "RGBA", (path, im.mode)
    alpha = im.getchannel("A")
    bbox = alpha.getbbox()  # (left, upper, right, lower), right/lower exclusive
    px = alpha.load()
    w, h = im.size
    edge_opaque = (
        sum(1 for x in range(w) if px[x, 0] > 0)
        + sum(1 for x in range(w) if px[x, h - 1] > 0)
        + sum(1 for y in range(h) if px[0, y] > 0)
        + sum(1 for y in range(h) if px[w - 1, y] > 0)
    )
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    margins = (bbox[0], bbox[1], w - bbox[2], h - bbox[3])  # L,T,R,B
    ok = min(margins) >= 20 and edge_opaque == 0 and all(c == 0 for c in corners)
    all_ok = all_ok and ok
    rows.append((i, bbox, margins, edge_opaque, corners, ok))
    print(f"frame_{i:04d} bbox={bbox} margins L{margins[0]} T{margins[1]} "
          f"R{margins[2]} B{margins[3]} edge_alpha_px={edge_opaque} "
          f"corners={corners} {'PASS' if ok else 'FAIL'}")

mins = [min(r[2][k] for r in rows) for k in range(4)]
print(f"MIN_MARGINS L{mins[0]} T{mins[1]} R{mins[2]} B{mins[3]}")
print("BBOX_RANGE x", min(r[1][0] for r in rows), "..", max(r[1][2] for r in rows),
      "y", min(r[1][1] for r in rows), "..", max(r[1][3] for r in rows))
print("GATE", "PASS" if all_ok else "FAIL")

# magenta composites for eye-check: first, middle, last + full contact sheet
def on_magenta(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")

for i in (1, 12, 24):
    out = os.path.join(BASE, "anim-v2", f"living-restaurant-magenta-{i:04d}.png")
    on_magenta(os.path.join(LOOP, f"frame_{i:04d}.png")).save(out)
    print("MAGENTA", out)

thumb_w, thumb_h = 427, 240
sheet = Image.new("RGB", (thumb_w * 4, thumb_h * 6), (255, 0, 255))
for i in range(1, 25):
    t = on_magenta(os.path.join(LOOP, f"frame_{i:04d}.png")).resize((thumb_w, thumb_h))
    sheet.paste(t, (((i - 1) % 4) * thumb_w, ((i - 1) // 4) * thumb_h))
sheet_path = os.path.join(BASE, "anim-v2", "living-restaurant-contact-magenta.png")
sheet.save(sheet_path)
print("CONTACT", sheet_path)
