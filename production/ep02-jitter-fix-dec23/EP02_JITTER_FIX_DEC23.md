# God Molecule Ep2 opening jitter: diagnosis and fix

Muse Fringe, Dec 23 2026. Candidate pending owner verdict. Purely
technical same-edit fix: same segments, timing, subtitles, audio.
Mars silent subtitle cards untouched, Kevin voice untouched, title
God Molecule only, no subtitle strip, no em dashes, Ep1 untouched.

## What you saw

First seconds diagonal-smeared, rolling, glitchy. You were right, and
it was not only the opening: the same defect hit 7 segments total.

## Root cause, plain

The world-v4 plate is 1280x720. The builder assumed every "wide"
segment plate was already 854x480 and never scaled it. It read
854x480x3 bytes per frame from a 1280x720 raw stream, so each read
consumed 0.444 of a real frame and the phase cycled every 9 reads.
Result: the picture itself was scrambled strips, sliding diagonally.
The container was innocent: perfect CFR 24, every frame duration
0.041667s, no duplicates, no drops, faststart present, audio start
0.000, video start 0.000 in chunk1 (0.0107 in the concat full, same
as v2). Chunk1 v2 and full v2 measured identical opening motion.

Second layer: the opening slow-mo (speed 0.53) was made by duplicating
frames, 29 of 63 frames exact duplicates alternating with MAD ~15
jumps. Hold, jump, hold, jump. That strobe is gone too.

## Measurements (mean abs frame diff, 213x120 gray)

- Opening 0-2.625s: MAD mean 38.31, median 39.18 before.
  After: mean 9.62, median 9.10, duplicates 0. The remaining motion
  is the plate itself: a fast flyover plus its own internal cuts
  (planet to flyover at about 0.3s, segment restart at 0.92s, cut to
  Mars at 2.625s). Cadence is even now, no hold-jump pattern.
- Opening 0-10s MAD mean 11.40 before, 3.93 after. From 2.625s on,
  normal motion is about 1.0, unchanged.
- Slow-mo cadence test on the plate: fps-duplicate median MAD 0.32
  with 29 duplicates; motion interpolation median 8.98, 0 duplicates,
  internal plate cut preserved as one clean frame.
- Later affected ranges, MAD mean before to after: chunk2 40-44s
  35.74 to 15.49; chunk3 36.6-41.0s 34.73 to 15.14; chunk5 0-4.6s
  37.56 to 14.30; chunk5 65-72s 32.78 to 12.52; chunk6 40-50s 4.36
  to 2.10. Those plates are fast flyovers at native speed, so motion
  stays lively; the diagonal scramble is gone, eye-checked.
- Audio bit-exact in every chunk (sha256 of copied AAC stream
  identical before and after). Frame counts and durations identical:
  1728 frames x5 chunks, 1200 chunk6, full 9840 frames, 410.0s.
- Untouched picture re-encoded at crf17 (original crf19) to offset
  generation loss: PSNR 44.96 dB average on chunk1 10-20s vs v2.
- No subtitle falls inside any repaired range, so no subtitle was
  re-burned or moved. Subtitles elsewhere are the v2 burn, unchanged.

## Affected segments repaired

Chunk1 seg0-1 (0-2.625s, the opening), chunk2 seg9 (40-44s, full
112-116s), chunk3 seg7 (36.6-41.0s, full 180.6-185.0s), chunk5 seg0
(0-4.6s, full 288-292.6s), chunk5 seg11 (65-72s, full 353-360s),
chunk6 seg6 (40-50s, full 400-410s). Chunk4 had no affected segment
and is byte-identical to v2 inside the new full.

## Fix

1. Decode chain now scales wide plates to 854x480 lanczos, and a hard
   frame-size assert fails the build instead of silently scrambling.
   Patched in rerender_3d_v2.py, landed in the pack.
2. Slow-mo segments motion-interpolate (minterpolate mci/aobmc)
   instead of fps-duplicating.
3. Repaired segments recomposed with the original v2 overlay/prop
   code (house, waiter, farm, concept, bell, ombre Mars unchanged)
   and spliced frame-exact into the v2 chunks. Audio copied.
4. Full rebuilt by concat copy, faststart, same as v2 method.

## Files

- god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4 (142,475,077
  bytes, sha256 c6e8fba8586c20f1ce524a2003eacd98ea04f63b0863f80de8c2ecaf95a60f34)
- god-molecule-ep02-chunk{1,2,3,5,6}-3d-v3-jitterfix-dec23.mp4
  (hashes in pack MANIFEST.json)
- god-molecule-ep02-jitter-fix-dec23-proof-opening.mp4 (labeled
  BEFORE v2 over AFTER, 0-6s, same audio)
- god-molecule-ep02-jitter-fix-dec23-sidebyside.jpg
- Pack in repo: production/ep02-jitter-fix-dec23/ (scripts, patched
  builder, measurements, proof stills, proof clip, manifest). Full
  and chunk binaries stay in your_files; at 25-142MB each they are
  not sane repo blobs, hashes are in the manifest.

## Honest defects and notes

- The opening plate still contains its own internal cut and the
  segment restart at 0.92s replays the planet-to-flyover beat with
  the bell added. That is the existing edit, kept. If it still reads
  jumpy to you, the next step is editorial: start the plate after
  its internal cut or drop the restart. Your call, not done here.
- One cyan square particle near the top edge around full 356s is in
  the held world-v4 plate itself (square point sprite), not created
  by this fix. Left as held material.
- Untouched regions went through one crf17 re-encode (PSNR 44.96 dB
  sampled). Visually lossless at this size, but not bit-identical.
- Full video start_time 0.0107s from concat copy, same as v2 full.
  Audio sync unchanged because audio is bit-exact and durations match.

## Ranked next

1. Owner verdict on proof opening and full v3. If approved, v3
   supersedes v2 as the Ep2 candidate; v2 stays on disk, not deleted.
2. If opening still feels jumpy: editorial plate start fix above,
   10 minute rebuild of chunk1 only.
3. Mars recording lines M2, then final mix; nothing in this fix
   touches that path.
4. Apply the same frame-size assert to the other builders that read
   rawvideo (build_ep02.py, build_chunks.py) before their next run.

Signed Muse Fringe.
