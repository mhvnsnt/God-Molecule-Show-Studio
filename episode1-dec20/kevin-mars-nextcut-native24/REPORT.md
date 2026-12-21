# Kevin + Mars next-cut native 24fps proof, Dec 20 (owner verdict pending, NOT approved)

Episode 1 is posted and stays unchanged; this upgrade proof is for next
cuts / next episode. Kevin on static_v6_approved ONLY (owner "perfect",
only rig, Dec 20 19:20 CST; old v2/v4/v5 deleted, never used). Fixes the
three named defects of the previous native24 proof (kevin-mars-native24).

## Deliverable (workspace/your_files/)
- god-molecule-kevin-mars-nextcut-native24-dec20.mp4
  14.0s, 854x480, 24/1 fps, 336 frames read back, 3.1MB, faststart.
  sha256 659cbba012f78353a6a690320433725ef98bf8fb95be021621badad0b337398a
- god-molecule-kevin-mars-nextcut-sidebyside-dec20.mp4
  BEFORE previous native24 (held plate, no shadow) over AFTER next-cut,
  labelled, 14.0s 640x720 24fps 336 frames, 2.1MB, faststart.
  sha256 b2bed5dc5118b93f8c1b7d009483d6d3e0cf960dc03c336f439c8438787f1fac
- god-molecule-kevin-mars-nextcut-contact-dec20.jpg (9 labelled beats)
  sha256 d18bab357be9097753f030eb1dca4e13fd79bfea5c6a7f9e857bf67b5bd78692
- god-molecule-kevin-mars-nextcut-closeups-dec20.jpg
  (Kevin face/hands, Mars face, legs side inset, feet/contact)
  sha256 34469e65e5cc9658e144cb6c15e3ea4277712134b6214ea804ce7c4bfd19c26c

## What was fixed vs previous native24
1. Environment updates every frame, real traversal/parallax: the same
   lush surface plate (same color/atmosphere, no flattening) is
   temporally interpolated between its 4fps source frames and warped by
   a depth-layer parallax driven by camera traversal (mountains far
   background shift least, never cover Mars; foreground ground/plants
   shift most). Camera tracks Kevin's walk, Mars floats along.
   Measured: bg consecutive-frame mean abs diff min 1.309, 0 held frames.
2. Contact shadow + grounded feet: soft shadows under each Kevin foot
   (alpha/radius by measured foot height), body blob, Mars float shadow;
   model height set from measured sole offset. Sole clearance measured
   every frame: min -0.3mm, stance p5 -0.1mm, swing max 204mm.
3. Anatomical legs: leg_anatomy clinical gait (knee flexion only,
   ROM-clamped, autocorrect asserted clean every pose), phase tied to
   distance travelled, side legs/hip inset proof during the walk.
   Knee measured 5.0..61.8 deg, 0 hyperextension frames.

## Performance (14s)
Kevin: 0-1.2s breathing idle, 1.2-5.85s talk (Rhubarb visemes, jaw,
blink, gestures) on locked Kokoro am_michael first sentence, exact
subtitle, 5.85-6.35s turn, 6.35-8.75s walk +x facing velocity with
legs inset, 8.75-9.45s turn, 9.45-11.85s walk back facing velocity,
11.85-12.5s turn front, 12.5-14s settle breathing. Whole body incl.
legs/feet in frame throughout.
Mars: floating head only (no body ever), breathing float, blink, look
tracking Kevin, dread sway, silent (never TTS). No title/developer text.
Audio mean -28.8dB, max -4.8dB (line only, rest silent by design).

## Gate (gate.json)
336 frames individually posed/rendered at 24fps; delivered MP4 decoded
336 frames, 336 unique, 0 consecutive duplicates (framemd5).
Facing dot velocity = 1.0 at all 6 sampled walk frames both directions.
Arm-to-torso clearance sampled every 0.25s: min +16.1mm, 0 penetration.
Eye-checked contact sheet + closeups (Kevin face/hands, legs side,
feet/contact, Mars face): models clean, no arm crush, no shoulder
spikes, shorts hem clean, Mars dreads intact, Mars framed all beats.

## Honest remaining defects
- Environment is a depth-layer parallax traversal of the before plate,
  not a live 3D terrain render; plate plants remain stylized spikes.
- Authored gait, not source mocap; some foot skate possible; pose-space
  self-collision gate, not a full deformed-mesh solver.
- Contact shadow is soft/subtle; inset has no shadow of its own.
- Mars silent in this proof (owner recorded voice only, never TTS).
- No GTA VI / No Man's Sky material claimed (none held/readable).

## Landing state
STAGED, not yet on origin/main: GitHub egress was policy-denied in the
building session (read_only_preparation), so no push was attempted
beyond the denied clone and no alternate route was retried. Land this
pack plus episode1-dec20/kevin-mars-native24 (previous proof pack) to
mhvnsnt/God-Molecule-Show-Studio main in one push, verify read-back,
then sweep staged copies.

## Ranked next steps
1. Owner verdict on this proof; if approved, swap into upgraded Ep1
   chunk / next cut with Mars owner-voice line.
2. Small finished cuts STATIC + HAIR on this preset (finish-first).
3. Ep2 CUSTOMER candidate scene at native 24 on v6 + this env/shadow.
4. Live 3D terrain env at native cadence replacing plate parallax.
