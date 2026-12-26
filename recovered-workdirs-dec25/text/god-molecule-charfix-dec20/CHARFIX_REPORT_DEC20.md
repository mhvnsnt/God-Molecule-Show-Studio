# God Molecule character fix wave Dec 20 (lane B)

Source truth checked: unified bible (Mars is a floating head, no body;
Kevin entrance/voice), EP1 assembly + recording list (owner Mars voice
only, Kevin locked Kokoro am_michael line01), gapB3d chunk04/05 exact
framing/grade/env (surface_lush az8 dist3.8; orbital_ember az18 dist3.0).
No grade/upscale/background swap. Double Mars head background is FEATURE
(owner Dec 20 01:05): not removed anywhere; this lane kept chunk04/05
backgrounds exactly as they were. Mars body: none built, floating head only.

## Fixes
1. Kevin shirt weights: torso shirt verts (|y|<0.20, z 0.02-0.60) Arm/
   ForeArm weight transferred to Spine1/Spine2, partial in sleeve band
   0.20-0.30, light Laplacian boundary smooth, prune/renormalize.
   Region 99,048 verts. Gate (edge stretch p99 / p99.9, shirt region):
   down 2.88/18.69 -> 2.10/8.11; relaxed 2.33/11.88 -> 1.69/5.50;
   gesture 2.64/13.86 -> 1.89/5.86; arms-up test 4.77/38.31 -> 4.01/15.06.
   Weight-gradient p99 0.607 -> 0.363. Honest residual: arms-up extreme
   pose fraction of edges stretched >2x rose 3.35% -> 7.67% (sleeve band);
   p99/p99.9 improved in every pose. Eye-check arms-up frame: torso shirt
   straighter, armpit pinch/jagged drape reduced vs before.
2. Phoneme lip-sync: Rhubarb 1.14.0 on full back scene audio with exact
   dialog text = 126 mouth cues (was word-timed letter visemes). Kevin
   uses existing fresh Rhubarb cues (47) on locked am_michael voice,
   untouched audio. Mars audio = owner recording, God Voice 2 mastered
   file untouched.
3. Full oh-god-my-back scene: 35.355s (mastered 13.4s to end, was 16.4s
   excerpt ending at "and I am God"), floating-head acting only: wince,
   droop, head shake, ache sway, root sink, dread lag, real lid blink,
   Rhubarb jaw/visemes. Exact subtitles, dot dot dot, no em dash, no
   strip, title card "God Molecule" only.
4. Kevin interaction re-rendered same framing/env/grade, fixed weights.

## Files (854x480, native 24fps, h264/aac, faststart)
- god-molecule-ep1-character-fix-wave-dec20-v2.mp4 50.58s 7,274,311B
  sha256 6f6189d9030b283ea14ae13302560ee36058e4259263274f701e9797212dc2b3
  (Kevin 15.2s + back full 35.35s)
- god-molecule-charfix-kevin-dec20.mp4 15.21s sha256 ec1f49e7...
- god-molecule-charfix-back-full-dec20.mp4 35.38s sha256 0b953d92...
- god-molecule-charfix-sidebyside-dec20.mp4 17.58s 854x240 sha256 f4b1e1d4...
  pairs in order: shirt arms down/up/down, Kevin interaction, back scene;
  BEFORE left / AFTER right, identical framing/pose/env per pair.
- contact sheet god-molecule-ep1-character-fix-wave-dec20-v2-contact.jpg
  eye-checked: Mars floating head, Kevin shirt clean, exact subtitles.

## Defects remaining (honest)
- Arms-up extreme sleeve-band stretch fraction above; owner verdict on
  shirt still needed. Self-collision arms-vs-shirt not solver-based;
  weighting fix only.
- Worlds/env unchanged from gapB3d (exact-fixes order), not upgraded here.
- Render speed: CPU raster 1-2.4s/frame under lane load; OMP raster copy
  in work dir, visually identical method.
