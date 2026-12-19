#!/usr/bin/env python3
"""Speak a line with the repo-wired Kokoro weights. No re-download: weights
resolve from voice/kokoro/ in this repo. pip install kokoro-onnx soundfile
Usage: speak.py <kevin|mars|voice_id> <speed> <out.wav> <text...>"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(os.path.join(ROOT, "voice/voices.json")))
who, speed, out, text = sys.argv[1], float(sys.argv[2]), sys.argv[3], " ".join(sys.argv[4:])
voice = reg["characters"].get(who, {}).get("voice", who)
from kokoro_onnx import Kokoro
import soundfile as sf
k = Kokoro(os.path.join(ROOT, reg["weights"]["model"]),
           os.path.join(ROOT, reg["weights"]["voices"]))
s, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
sf.write(out, s, sr); print(out, len(s)/sr, "s", voice)
