#!/usr/bin/env python3
"""Rhubarb lip-sync cue generation for Kevin Ep2 lines (feasibility +
skeleton). Generates mouth cues per Kokoro wav; applying them needs a
Kevin re-render (Blender/Godot, static_v6_approved), because the Dec 21
picture is baked approved-performance plates whose mouth cannot be
re-posed in the PIL composite. See README.md.

Verified Dec 22: held Rhubarb 1.14.0 binary runs on K2-06
(24kHz Kokoro wav converted to 16kHz mono, dialog file supplied):
3.86s line -> cues in 27.8s wall. 21 lines + chant (~62s audio)
is roughly 7 min sequential, trivially parallel per line.
"""
import json, os, subprocess, sys
HOME = os.path.expanduser("~")
RHUBARB = f"{HOME}/workspace/god-molecule-wave4c/work/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
VOICE_DIRS = [f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/voice",
              f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/work/voice"]
LINE_JSON = [f"{VOICE_DIRS[0]}/kevin_lines.json",
             f"{VOICE_DIRS[1]}/kevin_lines_rest.json"]
# Rhubarb A-H/X -> Kevin static_v6_approved shape keys (registry:
# AA, OH, EE, MM, FV + jaw among 25 dials). C/E/H have no exact key;
# nearest-key + jaw amplitude is the honest approximation.
CUE_MAP = {  # cue: (shape_key, jaw_open_0_1)
    "X": (None, 0.0),   # rest
    "A": ("MM", 0.0),   # closed, P/B/M
    "B": ("EE", 0.25),  # slight open, teeth together-ish
    "C": ("EE", 0.5),   # open EH (approx)
    "D": ("AA", 1.0),   # wide open
    "E": ("OH", 0.7),   # rounded
    "F": ("OH", 0.45),  # puckered UW (approx, tighter)
    "G": ("FV", 0.15),  # upper teeth on lower lip
    "H": ("EE", 0.4),   # L tongue (approx; no tongue dial named)
}

def lines():
    out = {}
    for p in LINE_JSON:
        out.update(json.load(open(p)))
    return out

def cue_line(name, text, out_dir):
    wav = next(os.path.join(d, name + ".wav") for d in VOICE_DIRS
               if os.path.exists(os.path.join(d, name + ".wav")))
    os.makedirs(out_dir, exist_ok=True)
    wav16 = os.path.join(out_dir, name + "-16k.wav")
    dialog = os.path.join(out_dir, name + ".txt")
    cue_json = os.path.join(out_dir, name + "_rhubarb.json")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav,
                    "-ar", "16000", "-ac", "1", wav16], check=True)
    # Dialog text improves PocketSphinx accuracy; strip ellipses.
    open(dialog, "w").write(text.replace("...", " "))
    subprocess.run([RHUBARB, "-f", "json", "--dialogFile", dialog,
                    "-o", cue_json, wav16], check=True)
    cues = json.load(open(cue_json))["mouthCues"]
    mapped = [{"start": c["start"], "end": c["end"], "cue": c["value"],
               "shape_key": CUE_MAP[c["value"]][0],
               "jaw": CUE_MAP[c["value"]][1]} for c in cues]
    json.dump(mapped, open(os.path.join(out_dir, name + "_visemes.json"), "w"), indent=1)
    return mapped

if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(__file__), "rhubarb")
    names = sys.argv[1:] or sorted(lines())
    all_lines = lines()
    for n in names:
        m = cue_line(n, all_lines[n]["text"], out_dir)
        print(n, f"{all_lines[n]['dur']}s", len(m), "cues")
    print("Apply in Kevin re-render only; do not paste mouths onto plates.")
