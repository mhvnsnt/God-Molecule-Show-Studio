# Wave 4A — Mars mouth/lid/dreads + Kevin shirt (Dec 19, 2026)

Base: main d73fed2. Kevin voice locked Kokoro am_michael — gate re-run PASS
(`voice/check_kevin_voice_gate.py`), untouched by this wave.

## Mars (MARS_proper_v2_auto.blend updated in place)
- Tongue spike: rest shape-key values were all 1.0 (tongue_up/out + 8 GNM
  keys) → zeroed. Eye-check: flat tongue, no spike in AA/OH/EE.
- Mouth corners: pass 1 recessed gums/sock 18mm + rim fairing (zigzag
  0.323→0.262mm); eye-check still showed flat gum block at corners, so
  pass 2 (`fix_mars_corners_pass2.py`) added +30mm recess / 22% tuck on
  gums, +34mm/24% sock, slight teeth taper. Corners now read as dark
  cavity. Remaining honestly: lower gum wall still a flat maroon slab in
  wide AA close-up; teeth row slightly floaty. Needs sculpted gumline.
- Lid slivers: blink margin closure extended (L +4.89mm, R +4.32mm).
  Ray gate: closed eye-first fraction 0.0 both eyes (open 0.34/0.26).
  Eye-check blink frames: no white sliver. Open eyes are pure-white
  emissive slits (pre-existing eye material, no iris) — canon decision
  for owner, not changed.
- Dreads physics: 6 dread bones, spring sim in export pose; tip travel
  22–97mm in head-turn, no deep scalp penetration (ellipsoid r p1 0.672).
- Gates: mars_wave4a_log.json PASS, mars_pass2_log.json PASS,
  dread_log.json PASS.
- Proof: proof/god-molecule-wave4a-mars-mouth-lid-dreads.mp4 (8s, 192f:
  blink/AA/OH/EE/head-turn dreads, then mouth close-up), mars-contact.png.

## Kevin shirt pinch (kevin_face_c.blend updated in place)
- GATE A (arms down 1.0 rad; pass = stretch p99 ≤3×, flipped ≤1%):
  before p99 5.65×, flipped 1.18% → after heat re-skin (bone-segment
  distance weights, sigma 0.12 auto-searched) + 80 Laplacian smoothing
  passes + Corrective Smooth 1.0/30: p99 3.43×, flipped 1.67%.
  **GATE A still FAIL** — stretch improved 39%, flips got worse.
  Next route: delta-mush / volume-preserving deform on top, or
  re-topologised shirt shell; heat weights alone are not enough.
- Proof: proof/god-molecule-wave4a-kevin-shirt.mp4 (arms T→down→gesture).

## Board (honest, this wave's areas)
- Mars face ~88 (mouth corners/tongue/lids fixed+proven; gum slab remains)
- Kevin face ~85 (unchanged), Kevin body/shirt ~55 (improved, gate FAIL)
- Dreads ~45 (spring bones proven in proof render; no collision/self-hit yet)
- Voice: Kevin am_michael locked PASS; Mars = owner recordings (wave 4C)
