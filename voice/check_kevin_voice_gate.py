#!/usr/bin/env python3
"""Kevin voice regression gate. Owner approved Kokoro am_michael 0.95 on
2026-12-19 04:43 CST: "That's works don't regress his voice or voice weights."
Fails if registry voice/speed or stored-once weights hashes change."""
import hashlib, json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
reg = json.loads((root/"voice/voices.json").read_text())
kevin = reg["characters"]["kevin"]
errors = []
if kevin.get("voice") != "am_michael": errors.append(f"kevin voice {kevin.get('voice')} != am_michael")
if kevin.get("speed") != 0.95: errors.append(f"kevin speed {kevin.get('speed')} != 0.95")
if kevin.get("status") != "APPROVED default": errors.append("kevin status not APPROVED default")
for key, hkey in [("model","model_sha256"),("voices","voices_sha256")]:
    f = root/reg["weights"][key]
    if not f.exists(): errors.append(f"missing {f}"); continue
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    if h != reg["weights"][hkey]: errors.append(f"{key} sha256 {h} != {reg['weights'][hkey]}")
if errors:
    print("KEVIN VOICE GATE FAIL:"); [print(" -",e) for e in errors]; sys.exit(1)
print("KEVIN VOICE GATE PASS: am_michael speed 0.95, weights hashes match stored-once Kokoro")
