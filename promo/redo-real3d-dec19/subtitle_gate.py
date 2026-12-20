#!/usr/bin/env python3
"""Subtitle gate (owner Dec 19 19:53 CST): no opaque black strip/box behind
subtitles. Clean text with outline/shadow only. Fails if any ASS style uses
BorderStyle 3 (opaque box) or an opaque BackColour, or if show text contains
an em dash (owner Dec 19 19:16 CST, dot dot dot... for pauses).
Usage: subtitle_gate.py [promo.ass]"""
import pathlib, re, sys
p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).with_name("promo.ass"))
text = p.read_text()
fails = []
for line in text.splitlines():
    if line.startswith("Style:"):
        f = [x.strip() for x in line[6:].split(",")]
        # Format: Name,Fontname,Fontsize,Primary,Outline,Back,Bold,BorderStyle,OutlineW,Shadow,...
        name, back, border = f[0], f[5], f[7]
        if border != "1":
            fails.append(f"style {name}: BorderStyle {border} (must be 1 outline/shadow, never 3 opaque box)")
        m = re.match(r"&H([0-9A-Fa-f]{2})", back)
        if m and int(m.group(1), 16) < 0x40:
            fails.append(f"style {name}: BackColour {back} too opaque (alpha byte must be >= 40)")
if "—" in text:
    fails.append("em dash in show text (use dot dot dot...)")
print("SUBTITLE GATE", "FAIL" if fails else "PASS", p)
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
