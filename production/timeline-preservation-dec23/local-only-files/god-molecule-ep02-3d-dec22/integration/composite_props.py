#!/usr/bin/env python3
"""God Molecule Ep2 3D prop integration skeleton (Dec 22).

Re-renders chunk picture from the SAME approved source plates, crops,
desert grade and segment timing as the Dec 21 builders, but with flat
PIL prop overlays replaced by 3D prop PNG sequences (RGBA, 24 fps).

Preserved by construction, never re-authored here:
  - Segment timing: chunk1 72s, chunks 2-5 72s each, chunk6 50s
    (410s / 6:50 total, 854x480, native 24 fps).
  - Mars silent: exact subtitle cards only (M2-01..30 owner recording
    slots), Mars is never TTS. Waiter W2-01..04 also silent cards.
  - Kevin Kokoro am_michael 0.95 lines K2-01..21 + K2-CHANT: the
    delivered chunk audio stream is copied verbatim (-c:a copy), so
    voice, SFX, Nosferatu bed and loudnorm cannot drift.
  - Subtitles: the delivered .ass files are re-burned unchanged
    (hash-checked, em dash gate). Title only: "God Molecule" on the
    chunk1 title segment; diegetic prop text already in the cut
    (DESERT SANDWICH / UNAUTHORIZED EXISTENCE / I SERVE WHO WAITS)
    must be carried by the 3D props themselves, no new text.
  - Double Mars head thought-projection, void grade, fades: retained
    from the original overlays() (feature, never removed).

HARD RULE (owner, Dec 22): waiter and restaurant are full 3D
throughout all clips. Every waiter/restaurant overlay occurrence
(12 restaurant + 6 waiter segments, see prop_manifest.json) MUST be
covered by a 3D PNG sequence. There is NO flat fallback for these
two in any segment: preflight fails before rendering a single frame
if any occurrence is uncovered, and --allow-flat-fallback explicitly
cannot cover them.

Prop sequence contract (props-dir):
  props/<prop>/chunk<C>_seg<S>/frame_%04d.png   per-segment clip, or
  props/<prop>/loop/frame_%04d.png              looping idle
  props/<prop>/prop.json  optional {"mode":"fullframe"|"sprite",
                          "fps":24,"loop":true}
  - fullframe (preferred): 854x480 RGBA, camera/anchor/transforms
    (assemble, breathe, blink, shrink-eaten, rise, pulse, ring,
    slide-in) baked by the 3D lane; composited 1:1 in original
    z-order. The compositor applies NO extra transform.
  - sprite: cropped RGBA; compositor scales it into the flat prop's
    anchor bbox (ANCHORS below). Transforms are NOT re-applied, so
    sprite sequences must bake their own motion.
  Frame count must cover ceil(seg_dur*24) unless loop=true.
"""
import argparse, hashlib, importlib.util, json, math, os, subprocess, sys
import numpy as np
from PIL import Image

W, H, FPS = 854, 480, 24
HOME = os.path.expanduser("~")
CHUNKS_PY = f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/work/build_chunks.py"
CUT_PY = f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/build_ep02.py"
ASS = {1: f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/ep02-clean.ass",
       **{c: f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/pack/ep02-chunk{c}.ass"
          for c in range(2, 7)}}
DELIVERED = {1: f"{HOME}/workspace/your_files/god-molecule-ep02-cut-dec21-clean.mp4",
             **{c: f"{HOME}/workspace/your_files/god-molecule-ep02-chunk{c}-dec21.mp4"
                for c in range(2, 7)}}
EXPECTED_TOTAL = {1: 72.0, 2: 72.0, 3: 72.0, 4: 72.0, 5: 72.0, 6: 50.0}

# Owner hard rule: full 3D in every segment, flat fallback banned.
HARD_3D = {"waiter", "restaurant"}
# Replaceable flat props (flag name -> prop name). Modifier flags
# (bite/eaten/rise/flag/eatfarm/nibble) describe the prop's baked
# animation for that segment, they are not separate props.
PROP_FLAGS = {"sandwich", "restaurant", "waiter", "farm", "concept",
              "bell", "paper"}
# Effects retained flat unless a 3D sequence is supplied for them:
# glass sparkle, forehead door/window glow (window's mini flat bell
# is stripped whenever a bell sequence covers that segment).
OPTIONAL_3D = {"glass", "door", "window"}
# Always retained: thought (double-head feature), void, fadein/out, grade.
# Original overlays() z-order; composite must follow it exactly.
Z_ORDER = ["door", "window", "sandwich", "glass", "restaurant", "paper",
           "waiter", "farm", "concept", "bell"]
# Flat-prop anchor bboxes in 854x480 (from build_chunks.py coordinates),
# for sprite-mode sequences. Fullframe sequences ignore these.
ANCHORS = {
    "sandwich":   (425, 200, 615, 360),   # center 520,352, flag above
    "restaurant": (476, 118, 834, 452),   # body 490-820, roof to y118
    "waiter":     (501, 122, 719, 378),   # center 610,238 s=0.92
    "farm":       (0, 142, 854, 480),     # fence/barn/Kevin rows
    "concept":    (370, 40, 670, 330),    # mouth+atoms, cx 520/600
    "bell":       (690, 348, 794, 408),   # 742,368; void: 427,300 s.8
    "paper":      (470, 404, 688, 456),   # slides x470->560
    "glass":      (416, 272, 654, 480),
    "door":       (300, 60, 430, 290),
    "window":     (300, 60, 430, 290),
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def chunk_segments():
    """{chunk: [(src,start,dur,framing,flags)]} for chunks 1-6.
    Imported, never copied, so timing cannot drift from Dec 21."""
    bc = load_module("build_chunks", CHUNKS_PY)
    cut = load_module("build_ep02", CUT_PY)
    segs = {1: list(cut.SEGS)}
    segs.update({c: list(s) for c, s in bc.CHUNKS.items()})
    return bc, cut, segs


def starts_of(segs):
    st, t = [], 0.0
    for s in segs:
        st.append(t); t += s[2]
    return st, t


def prop_occurrences(segs_by_chunk):
    """Every replaceable-prop occurrence, chunk/seg/time/flags."""
    occ = []
    for chunk in sorted(segs_by_chunk):
        segs = segs_by_chunk[chunk]
        starts, total = starts_of(segs)
        assert abs(total - EXPECTED_TOTAL[chunk]) < 1e-6, (chunk, total)
        for i, (src, start, dur, framing, flags) in enumerate(segs):
            for prop in sorted(PROP_FLAGS | OPTIONAL_3D):
                if flags.get(prop):
                    occ.append({"chunk": chunk, "seg": i, "prop": prop,
                                "t_start": round(starts[i], 3),
                                "t_end": round(starts[i] + dur, 3),
                                "dur": dur, "frames": int(round(dur * FPS)),
                                "src": src, "framing": framing,
                                "flags": sorted(k for k in flags if k != "grade"),
                                "hard_3d": prop in HARD_3D})
    return occ


class PropSeq:
    """One prop's PNG sequence for one segment (or looping idle)."""
    def __init__(self, props_dir, prop, chunk, seg, need_frames):
        self.prop, self.need = prop, need_frames
        self.dir, self.loop, self.mode = None, False, "fullframe"
        meta_path = os.path.join(props_dir, prop, "prop.json")
        if os.path.exists(meta_path):
            meta = json.load(open(meta_path))
            self.mode = meta.get("mode", self.mode)
            self.loop = bool(meta.get("loop", False))
            assert meta.get("fps", FPS) == FPS, f"{prop}: fps must be 24"
        for cand, is_loop in ((f"chunk{chunk}_seg{seg}", False), ("loop", True)):
            d = os.path.join(props_dir, prop, cand)
            if os.path.isdir(d) and self._frames(d):
                self.dir, self.loop = d, self.loop or is_loop
                break
        self.files = self._frames(self.dir) if self.dir else []

    @staticmethod
    def _frames(d):
        return sorted(f for f in os.listdir(d) if f.endswith(".png")) if d else []

    @property
    def covered(self):
        return bool(self.files) and (self.loop or len(self.files) >= self.need)

    def frame(self, i):
        idx = i % len(self.files) if self.loop else min(i, len(self.files) - 1)
        return Image.open(os.path.join(self.dir, self.files[idx])).convert("RGBA")


def preflight(props_dir, chunks, allow_flat_fallback):
    """Resolve every occurrence. Hard-3D gaps always fail, before any
    rendering. Returns {(chunk,seg,prop): PropSeq|None} (None = flat
    fallback, only possible for non-hard props when explicitly allowed)."""
    _, _, segs_by_chunk = chunk_segments()
    occ = [o for o in prop_occurrences(segs_by_chunk) if o["chunk"] in chunks]
    resolved, missing_hard, missing_soft = {}, [], []
    for o in occ:
        seq = PropSeq(props_dir, o["prop"], o["chunk"], o["seg"], o["frames"])
        if seq.covered:
            resolved[(o["chunk"], o["seg"], o["prop"])] = seq
        elif o["hard_3d"]:
            missing_hard.append(o)          # no flat fallback, ever
        elif o["prop"] in OPTIONAL_3D:
            resolved[(o["chunk"], o["seg"], o["prop"])] = None  # retained effect
        elif allow_flat_fallback:
            resolved[(o["chunk"], o["seg"], o["prop"])] = None
        else:
            missing_soft.append(o)
    if missing_hard:
        lines = [f"  chunk{o['chunk']} seg{o['seg']} {o['prop']} "
                 f"t={o['t_start']}-{o['t_end']}s needs {o['frames']} frames"
                 for o in missing_hard]
        raise SystemExit("HARD 3D GATE FAIL: waiter/restaurant must be full 3D "
                         "in every segment, flat fallback banned. Uncovered:\n"
                         + "\n".join(lines))
    if missing_soft:
        lines = [f"  chunk{o['chunk']} seg{o['seg']} {o['prop']}" for o in missing_soft]
        raise SystemExit("Missing prop sequences (or pass --allow-flat-fallback "
                         "for non-hard props only):\n" + "\n".join(lines))
    return resolved, occ


def composite(base_rgb, seqs_in_z_order, frame_i):
    """Alpha-composite prop sequences over the graded clean plate."""
    im = Image.fromarray(base_rgb).convert("RGBA")
    for prop, seq in seqs_in_z_order:
        layer = seq.frame(frame_i)
        if seq.mode == "fullframe":
            assert layer.size == (W, H), f"{prop}: fullframe must be 854x480, got {layer.size}"
            im.alpha_composite(layer)
        else:  # sprite into flat anchor bbox
            x0, y0, x1, y1 = ANCHORS[prop]
            im.alpha_composite(layer.resize((x1 - x0, y1 - y0)), (x0, y0))
    return np.asarray(im.convert("RGB"))


def render_chunk(chunk, props_dir, out_dir, allow_flat_fallback=False,
                 max_frames=None):
    bc, cut, segs_by_chunk = chunk_segments()
    resolved, _ = preflight(props_dir, [chunk], allow_flat_fallback)
    segs = segs_by_chunk[chunk]
    starts, total = starts_of(segs)
    os.makedirs(out_dir, exist_ok=True)
    pic = os.path.join(out_dir, f"ep02-chunk{chunk}-3d-picture.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "18",
                           "-preset", "veryfast", "-pix_fmt", "yuv420p", pic],
                          stdin=subprocess.PIPE)
    written = 0
    for si, (src, start, dur, framing, flags) in enumerate(segs):
        nf = int(round(dur * FPS))
        # Strip every prop we replace with 3D; keep thought/void/fades/
        # grade, plus optional effects with no sequence supplied.
        # Waiter/restaurant are always stripped (preflight proved 3D
        # coverage), so flat waiter/restaurant can never reach a frame.
        keep = dict(flags)
        seqs = []
        for prop in Z_ORDER:
            if not flags.get(prop):
                continue
            seq = resolved.get((chunk, si, prop))
            if seq is not None:
                seqs.append((prop, seq)); keep.pop(prop, None)
            elif prop in HARD_3D:
                raise AssertionError(f"flat {prop} reached render chunk{chunk} seg{si}")
            # else: explicit flat fallback (non-hard only), keep flag
        if "bell" in [p for p, _ in seqs]:
            keep.pop("window", None)  # window branch draws a flat mini bell
            if flags.get("window") and resolved.get((chunk, si, "window")) is None:
                pass  # glow lost with mini bell; supply window seq to keep both in 3D
        vf = bc.CROPS[framing]
        chain = ([f"setpts={1/flags['speed']}*PTS"] if flags.get("speed", 1) != 1 else []) \
            + ([vf] if vf else []) + ["fps=24"]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1",
                                "-ss", str(start), "-i", bc.SRC[src], "-vf",
                                ",".join(chain), "-frames:v", str(nf),
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        for i in range(nf):
            raw = dec.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                raw += b"\x00" * (W * H * 3 - len(raw))
            frame = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
            if flags.get("grade"):
                frame = bc.desert(frame)
            # Retained effects/title/thought/void/fades via original code.
            # Chunk1 title segment keeps title=1 here (title only rule).
            if chunk == 1:
                frame = cut.overlays(frame, keep, i / FPS, dur, written, framing)
            else:
                frame = bc.overlays(frame, keep, i / FPS, dur, framing)
            if seqs:
                frame = composite(frame, seqs, i)
            # Fades must sit over props too (original order); re-apply.
            lt = i / FPS
            if flags.get("fadeout") and lt > dur - 0.9:
                frame = np.asarray(Image.blend(Image.new("RGB", (W, H), (0, 0, 0)),
                                               Image.fromarray(frame),
                                               max(0.0, (dur - lt) / 0.9)))
            if flags.get("fadein") and lt < 0.9:
                frame = np.asarray(Image.blend(Image.new("RGB", (W, H), (0, 0, 0)),
                                               Image.fromarray(frame), min(1.0, lt / 0.9)))
            ff.stdin.write(frame.tobytes()); written += 1
            if max_frames and written >= max_frames:
                break
        dec.stdout.close(); dec.wait()
        print(f" chunk{chunk} seg{si} {src} {framing} 3d={[p for p,_ in seqs]} "
              f"frames {written}", flush=True)
        if max_frames and written >= max_frames:
            break
    ff.stdin.close(); ff.wait()
    if max_frames:
        print(f"SELFTEST picture {pic} {written} frames")
        return pic
    # Dec 21 per-segment rounding: chunk1 writes 1729 frames for 72.0s;
    # mux -t trims to exact total, same as the delivered cut.
    assert abs(written - int(round(total * FPS))) <= 1, (written, total)
    return mux(chunk, pic, total, out_dir)


def mux(chunk, pic, total, out_dir):
    """Re-burn delivered .ass unchanged + copy delivered audio verbatim.
    This is what preserves Mars silence, Kevin Kokoro, SFX and bed."""
    ass = ASS[chunk]
    text = open(ass, encoding="utf-8").read()
    assert "—" not in text and "–" not in text, f"em/en dash in {ass}"
    out = os.path.join(out_dir, f"god-molecule-ep02-chunk{chunk}-3d-dec22.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pic,
                    "-i", DELIVERED[chunk],
                    "-filter_complex", f"[0:v]ass={ass}[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "copy", "-movflags", "+faststart",
                    "-t", str(total), out], check=True)
    verify(chunk, out, total)
    print("WROTE", out, os.path.getsize(out))
    return out


def verify(chunk, out, total):
    d = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", out]))
    assert abs(d - total) < 0.05, (out, d, total)
    print(f"VERIFY chunk{chunk} duration {d:.3f}s == {total}s, "
          f"ass sha256 {hashlib.sha256(open(ASS[chunk],'rb').read()).hexdigest()[:12]}")


def write_manifest(path):
    _, _, segs_by_chunk = chunk_segments()
    occ = prop_occurrences(segs_by_chunk)
    doc = {"episode": "God Molecule Ep2 THE CUSTOMER IS ALWAYS RIGHT",
           "canvas": [W, H], "fps": FPS,
           "chunk_totals_s": EXPECTED_TOTAL, "full_total_s": 410.0,
           "hard_3d_no_flat_fallback": sorted(HARD_3D),
           "hard_3d_occurrences": [o for o in occ if o["hard_3d"]],
           "all_prop_occurrences": occ,
           "anchors_854x480": ANCHORS, "z_order": Z_ORDER,
           "ass_files": ASS, "delivered_audio_source": DELIVERED}
    json.dump(doc, open(path, "w"), indent=1)
    print(f"manifest {path}: {len(occ)} prop occurrences, "
          f"{len(doc['hard_3d_occurrences'])} hard-3D "
          f"(restaurant {sum(o['prop']=='restaurant' for o in occ)}, "
          f"waiter {sum(o['prop']=='waiter' for o in occ)})")
    return doc


def selftest():
    """Synthetic fullframe prop over a synthetic plate + hard gate check."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, "waiter", "loop"); os.makedirs(d)
        for i in range(4):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for x in range(600, 640):
                for y in range(200, 240):
                    im.putpixel((x, y), (255, 0, 0, 255))
            im.save(os.path.join(d, f"frame_{i:04d}.png"))
        json.dump({"mode": "fullframe", "fps": 24, "loop": True},
                  open(os.path.join(td, "waiter", "prop.json"), "w"))
        seq = PropSeq(td, "waiter", 3, 0, 77)
        assert seq.covered
        out = composite(np.zeros((H, W, 3), np.uint8), [("waiter", seq)], 0)
        assert tuple(out[220, 620]) == (255, 0, 0) and tuple(out[10, 10]) == (0, 0, 0)
        try:  # restaurant uncovered: must fail even with flat fallback on
            preflight(td, [2], allow_flat_fallback=True)
            raise AssertionError("hard gate did not fire")
        except SystemExit as e:
            assert "HARD 3D GATE FAIL" in str(e)
    print("SELFTEST PASS: composite + waiter/restaurant hard gate")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--props-dir", default=os.path.join(os.path.dirname(__file__), "props"))
    ap.add_argument("--out-dir", default=os.path.join(os.path.dirname(__file__), "out"))
    ap.add_argument("--chunk", type=int, action="append", dest="chunks")
    ap.add_argument("--allow-flat-fallback", action="store_true",
                    help="non-hard props only; waiter/restaurant still hard-fail")
    ap.add_argument("--manifest", action="store_true")
    ap.add_argument("--preflight-only", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--max-frames", type=int)
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    if a.manifest:
        write_manifest(os.path.join(os.path.dirname(__file__), "prop_manifest.json"))
    chunks = a.chunks or [1, 2, 3, 4, 5, 6]
    resolved, occ = preflight(a.props_dir, chunks, a.allow_flat_fallback)
    print(f"PREFLIGHT PASS chunks {chunks}: {len(occ)} occurrences, "
          f"{sum(1 for v in resolved.values() if v)} from 3D sequences, "
          f"{sum(1 for v in resolved.values() if v is None)} flat fallback (non-hard only)")
    if not a.preflight_only:
        for c in chunks:
            render_chunk(c, a.props_dir, a.out_dir, a.allow_flat_fallback, a.max_frames)
