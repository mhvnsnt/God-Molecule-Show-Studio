# Kevin + Mars native 24fps proof, Dec 20 (owner verdict pending, NOT approved)

Owner-authorized Dec 20 17:07 CST wave: Kevin clean turn approved, full
animation industry standard, Mars matching performance, native 24fps
re-render proof side by side vs the 12fps Kevin proof (PR #72). Plan held:
improve/defects first, approved chunks into upgraded Ep1, then Ep2/clips.

## Deliverable (workspace/your_files/)
- god-molecule-kevin-mars-native24-dec20.mp4
  12.0s, 854x480, 24/1 fps, 288 frames read back, 2.5MB, faststart.
  sha256 5bc8a1c28d93eb65a1cd90f3f64d926d72720d5bb9056ecd556cb0fb143e0d39
- god-molecule-kevin-mars-native24-sidebyside-dec20.mp4
  BEFORE 12fps Kevin proof (first 12s) over AFTER native 24fps, labelled,
  12.0s 640x720 24fps 288 frames, 1.8MB, faststart.
  sha256 15d66f2ce136ea08fd9ad92c2e59c593a2142a4befc7cf42ab4b4428edc790c7
- god-molecule-kevin-mars-native24-contact-dec20.jpg (8 labelled beats)
  sha256 c795955ab8a618f4491ffae757e49627eb9d50d5f6806c4268cc15122acc1149

## Native 24 proof (not duplication/interpolation)
288 frames individually posed and rendered through raster_omp at 24fps
(render_native24.py in this pack). Duplicate-frame check on the delivered
MP4: 288 frames decoded, 288 unique, 0 consecutive duplicates.
Before proof for reference: 192 frames at 12fps over 16s.

## Performance
Kevin (static_v4 approved only, clean-turn pose): 0-1.2s breathing idle
(chest/spine/shoulder/head micro), 1.2-5.85s talk with Rhubarb visemes,
jaw, blink, right-hand/finger gestures on the locked Kokoro am_michael
line first sentence (wav 0-4.63s silence-checked, placed at 1.2s),
5.85-6.35s turn, 6.2-8.6s walk facing velocity, 8.6-9.3s turn back,
9.15-11.35s walk back facing velocity, 11.35-12s turn front and settle.
Whole body in frame, legs/feet present, stride phase tied to distance
travelled, arm counter-swing, hips bob/sway, knees bend in swing.
Mars (floating head canon, no body, silent this proof, no TTS): breathing
float bob/sway, blink, head and eye look tracking Kevin across the walk,
dread sway per lock group, slight smile. Same lush surface environment
and grade family as the 12fps proof, mountains far background, Mars
foreground left, no flattening vs before (color/atmosphere/depth held).
Exact subtitle, clean text, no strip, no em dash. Audio mean -28.1dB,
max -4.8dB (line only, rest silent by design).

## Gate (gate.json)
Facing dot velocity = 1.0 at all 6 sampled walk frames both directions.
Arm-to-torso clearance sampled every 0.5s: min +16.1mm, 0 penetration.
Eye-checked start/middle/end, contact sheet, closeups Kevin face/hands,
Kevin feet/stride, Mars face: models clean every checked frame, no arm
crush, no shoulder spikes, legs present, Mars dreads intact.

## Honest remaining defects
- Authored walk cycle, not source mocap; pose-space self-collision gate,
  not a full deformed-mesh solver.
- Background environment plate updates at its held cadence (characters
  are native 24 every frame; birds/plate motion steps behind them).
- No contact shadow: planted foot reads slightly above the plate ground.
- Mars silent in this proof (owner recorded voice only, never TTS; his
  line goes in the Ep1 chunk swap, not faked here).
- CPU raster look held from before scene; no GTA VI / No Man's Sky
  material claimed (0 readable GTA archives, OpenVI PR #74).

## Ranked next steps
1. Owner verdict on this proof; if approved, swap this chunk into the
   upgraded Ep1 cut with Mars owner-voice line and God Voice chain.
2. Environment plate at native cadence (live env render per frame) and
   contact shadow under Kevin feet.
3. Full Kevin line (second sentence) + Mars reply scene at native 24.
4. Ep2/clips from the same preset once Ep1 chunk is approved.
