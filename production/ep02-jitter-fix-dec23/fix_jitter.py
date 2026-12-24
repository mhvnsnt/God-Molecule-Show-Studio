#!/usr/bin/env python3
"""Ep2 jitter fix, Muse Fringe Dec 23 2026.

Root cause: world-v4 plate is 1280x720. Every segment using it with
framing "wide" had crop=None, so ffmpeg emitted 1280x720 rawvideo while
the builder read 854x480x3 bytes per frame. Each read consumed 0.444 of
a source frame, phase cycling every 9 reads: diagonal-smeared rolling
garbage at MAD ~39/frame (normal motion ~1). Container cadence was
perfect CFR 24 the whole time; the picture itself was scrambled.

Fix at source: scale=854:480 in the decode chain for wide/w4 segments
(plus a hard frame-size assert so this can never silently recur), then
splice the rebuilt segments frame-exact into the v2 chunks. Same edit,
timing, subtitles (none fall inside affected ranges), audio copied
bit-exact, overlays/props recomposed by the original v2 code.
"""
import importlib.util, os, subprocess, sys, json, hashlib
import numpy as np
from PIL import Image

HOME = os.path.expanduser("~")
Y = f"{HOME}/workspace/your_files"
WORK = f"{HOME}/workspace/god-molecule-ep02-jitter-dec23"
W, H, FPS = 854, 480, 24

def load(n, p):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

rr = load("rr", f"{HOME}/workspace/god-molecule-ep02-3d-dec22/rerender_3d_v2.py")
bc, cut = rr.bc, rr.cut

def seg_list(chunk):
    return list(cut.SEGS) if chunk == 1 else list(bc.CHUNKS[chunk])

def affected(chunk):
    """(seg_idx, start_frame, nf, seg) for w4+wide segments."""
    out, t = [], 0
    for si, seg in enumerate(seg_list(chunk)):
        src, start, dur, framing, flags = seg
        nf = int(round(dur * FPS))
        if src == "w4" and framing == "wide":
            out.append((si, t, nf, seg))
        t += nf
    return out, t

def decode_segment(seg, nf, minterpolate=True):
    # Slow-mo (speed!=1) via fps=24 duplicates 29/63 opening frames and
    # jumps MAD ~15 on the rest: hold-jump strobe. Motion interpolation
    # spreads the same motion evenly (dup 29->0, median MAD 0.32->8.98,
    # internal plate cut preserved as one clean frame).
    src, start, dur, framing, flags = seg
    chain = []
    if flags.get("speed", 1) != 1:
        chain.append(f"setpts={1/flags['speed']}*PTS")
    chain.append("scale=854:480:flags=lanczos")   # THE FIX
    if minterpolate and flags.get("speed", 1) != 1:
        chain.append("minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    else:
        chain.append("fps=24")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1",
        "-ss", str(start), "-i", bc.SRC[src], "-vf", ",".join(chain),
        "-frames:v", str(nf), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE)
    frames = []
    for _ in range(nf):
        raw = dec.stdout.read(W * H * 3)
        assert len(raw) == W * H * 3, f"FRAME SIZE FAIL {len(raw)} != {W*H*3}"
        frames.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy())
    dec.stdout.close(); dec.wait()
    return frames

def compose_segment(chunk, si, start_frame, nf, seg):
    src, start, dur, framing, flags = seg
    plates = decode_segment(seg, nf)
    out = []
    for i, frame in enumerate(plates):
        if flags.get("grade"):
            frame = bc.desert(frame)
        if chunk == 1:
            keep = {k: v for k, v in flags.items() if k not in ("bell", "thought")}
            frame = cut.overlays(frame, keep, i / FPS, dur, start_frame + i, framing)
            im = Image.fromarray(frame).convert("RGBA")
            if flags.get("thought") and framing in ("wide", "nextwide"):
                rr.ombre_mars(im, rr.LOOPS["mars-head"], i)
            if flags.get("bell"):
                rr.paste_grounded(im, rr.LOOPS["service-bell"], i, 120, 742, 428, 0.0)
            frame = np.asarray(im.convert("RGB"))
        else:
            frame = rr.compose(frame, flags, i / FPS, dur, framing, i)
        out.append(frame)
    return out

def fix_chunk(chunk):
    aff, seg_frames = affected(chunk)
    src_mp4 = f"{Y}/god-molecule-ep02-chunk{chunk}-3d-v2-dec22.mp4"
    # chunk1 segment rounding sums to 1729; the delivered file is 1728
    # (final -t 72 trim in the v2 builder). Match the delivered file.
    total_frames = int(subprocess.check_output(["ffprobe", "-v", "error",
        "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
        "-of", "csv=p=0", src_mp4], text=True).strip())
    assert total_frames <= seg_frames, (total_frames, seg_frames)
    out_mp4 = f"{Y}/god-molecule-ep02-chunk{chunk}-3d-v3-jitterfix-dec23.mp4"
    print(f"chunk{chunk} affected={[(a[0],a[1],a[2]) for a in aff]} total={total_frames}", flush=True)
    replacements = {}
    for si, sf, nf, seg in aff:
        for j, fr in enumerate(compose_segment(chunk, si, sf, nf, seg)):
            replacements[sf + j] = fr
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src_mp4,
        "-map", "0:v", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
        "-i", src_mp4, "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-r", "24", "-c:a", "copy", "-movflags", "+faststart",
        "-t", str(total_frames / FPS), out_mp4], stdin=subprocess.PIPE)
    for n in range(total_frames):
        raw = dec.stdout.read(W * H * 3)
        assert len(raw) == W * H * 3, f"chunk{chunk} short read frame {n}"
        enc.stdin.write(replacements[n].tobytes() if n in replacements else raw)
    dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
    assert enc.returncode == 0
    print("WROTE", out_mp4, os.path.getsize(out_mp4), flush=True)
    return out_mp4

if __name__ == "__main__":
    chunks = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 5, 6]
    for c in range(1, 7):
        aff, tot = affected(c)
        print(f"chunk{c}: frames={tot} affected segs={[(a[0], round(a[1]/24,2), round(a[2]/24,2)) for a in aff]}")
    outs = [fix_chunk(c) for c in chunks]
    print(json.dumps(outs))
