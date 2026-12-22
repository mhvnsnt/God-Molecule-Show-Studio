#!/usr/bin/env python3
"""Permanent square-crop gate for God Molecule alpha plates.

Owner law (Dec 22, 2026): square crop / invisible crop window is
permanently banned. No alpha plate may have visible pixels touching
an edge or sitting inside the safety margin, because that is what a
rectangular crop window looks like when composited: content sliced
off by an invisible box instead of floating on clean alpha.

Usage:
    python3 gate_no_square_crop.py <png-or-dir> [more...]
    python3 gate_no_square_crop.py --margin 20 --alpha-threshold 10 DIR

Directories are searched recursively for *.png. Every file is
reported with its alpha bounding box and edge margins.

FAIL (exit 1) if any file:
  - has no alpha channel (opaque rectangle = square crop by definition)
  - is fully transparent (empty plate)
  - has alpha > threshold touching any edge, or
  - has a bounding-box margin < --margin px on any side.

PASS (exit 0) only if every file clears every edge.
Exit 2 on usage errors / no PNGs found.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image


def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(path.rglob("*.png")))
            files.extend(sorted(path.rglob("*.PNG")))
        elif path.is_file():
            files.append(path)
        else:
            print(f"ERROR: not found: {path}", file=sys.stderr)
    # de-dupe, keep order
    seen, out = set(), []
    for f in files:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def check(path, margin, threshold):
    """Return (ok, line). bbox is (x0, y0, x1, y1), x1/y1 exclusive."""
    try:
        with Image.open(path) as im:
            size = im.size
            if "A" not in im.getbands():
                return False, (f"FAIL {path} size={size[0]}x{size[1]} "
                               f"bbox=None reason=no-alpha-channel")
            alpha = im.getchannel("A")
    except Exception as e:  # unreadable/corrupt plate is a gate failure
        return False, f"FAIL {path} bbox=None reason=unreadable:{e}"
    mask = alpha.point(lambda a: 255 if a > threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return False, (f"FAIL {path} size={size[0]}x{size[1]} "
                       f"bbox=None reason=fully-transparent")
    x0, y0, x1, y1 = bbox
    margins = {"left": x0, "top": y0,
               "right": size[0] - x1, "bottom": size[1] - y1}
    bad = [f"{side}={v}" for side, v in margins.items() if v < margin]
    m = " ".join(f"{k}={v}" for k, v in margins.items())
    if bad:
        return False, (f"FAIL {path} size={size[0]}x{size[1]} "
                       f"bbox=({x0},{y0},{x1},{y1}) margins[{m}] "
                       f"reason=margin<{margin}px:{','.join(bad)}")
    return True, (f"PASS {path} size={size[0]}x{size[1]} "
                  f"bbox=({x0},{y0},{x1},{y1}) margins[{m}]")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Fail if alpha touches an edge / margin too small "
                    "(square-crop ban).")
    ap.add_argument("paths", nargs="+", help="PNG files and/or directories")
    ap.add_argument("--margin", type=int, default=20,
                    help="minimum clear px on every side (default 20)")
    ap.add_argument("--alpha-threshold", type=int, default=10,
                    help="alpha above this counts as visible (default 10)")
    args = ap.parse_args(argv)
    if args.margin < 0 or not 0 <= args.alpha_threshold <= 254:
        ap.error("--margin must be >=0 and --alpha-threshold in 0..254")

    files = collect(args.paths)
    if not files:
        print("ERROR: no PNG files found", file=sys.stderr)
        return 2

    passed = failed = 0
    for f in files:
        ok, line = check(f, args.margin, args.alpha_threshold)
        print(line)
        passed += ok
        failed += not ok
    print(f"SUMMARY: {passed} pass, {failed} fail, {len(files)} files, "
          f"margin>={args.margin}px, alpha>{args.alpha_threshold}")
    if failed:
        print("GATE: FAIL (square crop / edge-touching alpha present)")
        return 1
    print("GATE: PASS (clean alpha, no square crop)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
