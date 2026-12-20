# God Molecule upgrade lane A2, mountains/birds/terrain (Dec 20)

Steer: `god-molecule-ep1/CONTEXT_AUDIT_DEC20.md` + owner correction Dec 20
01:05 CST (double Mars head = FEATURE dimensional thought projection, keep
exactly, upgrade around, never remove). No random changes, no creative
liberties. This chunk (gapB3d chunk04, Kevin interaction) has no double head
in the before or the after; nothing was removed or added there.

## Finished, playable

- Side-by-side proof:
  `your_files/god-molecule-upgradeA2-mountains-birds-terrain-dec20.mp4`
  1280x360 (BEFORE plate | AFTER live 3D world), 12fps native, 182 frames,
  15.17s, H264+AAC, 1.60MB, faststart (moov@36 before mdat@8302),
  full decode OK. sha256
  `7a37868d745793ba8aa00319b1e95ac1bc52fac0d2427a1ea08ebd8387d3491a`
- Contact sheet (t=0.5/5/9/14.5 from the finished side-by-side):
  `your_files/god-molecule-upgradeA2-mountains-birds-terrain-dec20-sheet.jpg`
  sha256 `b7cf7979f913b9ae1ebd8910778373231371a1ba5a03ffc165a212dec82022c3`
- After-only clean chunk for episode assembly:
  `god-molecule-upgradeA2-dec20/out/upgradeA2-after.mp4`
  854x480, 12fps, 182 frames, 15.20s, H264+AAC, 2.82MB, faststart,
  full decode OK. sha256
  `1e45ec5ce19d2da2600656a005b7395dfb98f54197cc78eb054a53860e5c7451`

## What was done (finished from existing state, render not restarted)

- Godot world render was already DONE: 182 frames 854x480 12fps
  `frames/world*.png` + `frames/world.wav` (Movie Maker log
  `godot_render.log`). Not re-rendered.
- Character composite was found stopped at 142/182 frames
  (`out/upgradeA2-video-only.mp4`). Salvaged those exact frames and rendered
  only the missing tail frames 142-181
  (`python3 composite_characters.py 142 upgradeA2-video-tail142.mp4`;
  script gained a start-frame argument, defaults unchanged; lip-sync curve,
  poses, camera, grade, rain seed are all frame-index deterministic, so the
  tail is the exact continuation). Seam frames 140-144 eye-checked
  continuous (`out/check/seam-140-144.jpg`).
- Exact performance: same Mars/Kevin rigs, poses, Rhubarb lip-sync curves,
  camera path, grade as `render_gapB3d.py` chunk04, rasterized into the live
  Godot world frames instead of the 2D planetgen plate. Mars floating head,
  no body, unchanged. Kevin entry at 1.2s, talk 3.2-11.3s, unchanged.
- The fix vs prior composite layer: mountains, birds, terrain are live
  in-world 3D (Godot `godot/main.gd` + `gen_world_data.py` seed 7771):
  one continuous heightfield, ground rising into smooth snow-capped
  mountains (no straight base, no faceted ridge plates), trees/tufts/rocks/
  crystals scattered on the terrain, flapping birds with bodies flying
  through the world, rain volume, camera parallax at real depths. Before
  side was a flat plate: straight horizon, silhouette mountain strip,
  chevron birds, pink spike field.
- Exact subtitles: existing
  `gapB/god-molecule-gapB3d-chunk04-kevin-interaction.ass` burned unchanged
  on both sides (God Molecule 0.1-1.4; Hey. Hi. I'm Kevin. I live in here
  now. 3.2-7.0; It's honestly not bad. The rent is zero and the view is
  mostly thoughts. 7.0-11.3). Eye-checked on the sheet.
- Exact audio: stream copy from prior chunk04 final
  `your_files/god-molecule-gapB3d-chunk04-kevin-interaction.mp4`, no
  re-encode, no new chain. Kevin locked Kokoro am_michael at 3.2s with the
  original limiter chain already applied; Mars God Voice chains never touch
  Kevin (registry law) and Mars does not speak in this chunk, so no God
  chain was re-applied or needed. Gate: silence 0-3.26s, voice 3.26-11.22s,
  silence to end; mean -26.3 dB, max -3.8 dB, no clipping.
- Build reproducible: `build_final.sh` in this folder.

## Gate

- Decode: side-by-side and after-only both full-decode rc0, no errors.
- Duration/frames: 182 frames both, 15.17s side-by-side / 15.20s after,
  matching the 15.2s chunk. (First side-by-side build had 183 frames from
  `-t` rounding; rebuilt with `-frames:v 182` and re-gated.)
- Audio: AAC present both, timing/levels above, stream-copied exact.
- Eye-check: world tile, partial composite tile, before tile, final sheet,
  seam tile all viewed. Mars/Kevin identical placement and scale both
  sides; subtitles readable and identical; after world shows mountains,
  trees, birds, rain with parallax.

## Honest defects (not fixed in this lane, owner verdict pending)

- World is stylized low-poly, not GTA VI/No Man's Sky textured quality:
  flat green grass with no texture detail, lollipop trees, smooth bare
  mountains, pink crystals still read as spikes, no sun glow/clouds/water.
- Birds have bodies and flap, but read large and plane-like, and the flock
  clumps and crosses in a tight band instead of spreading naturally.
- Characters are rasterized over the world frames (exact original route),
  not inside the Godot scene graph: world birds/rain always pass behind
  Mars/Kevin; only the added foreground rain streaks cross in front.
- Still 12fps with the original lip-sync sampling; native-24 phoneme work
  is lane A, not applied here. Kevin shirt/arm weighting is the exact
  original, lane A static-laneA fix not applied here.
- Kevin's feet sit at/below the bottom edge in later frames; that is the
  exact original framing, identical on the before side, left unchanged.
- No music/SFX bed added; audio is the exact prior chunk audio only.

## Next ranked

1. Owner verdict on world style (stylized low-poly vs textured push) and
   bird scale/flock spread before any re-render.
2. If approved, swap this after chunk into coherent-v2 assembly in place of
   the plate chunk04 (same duration/subtitles/audio, drop-in).
3. Apply lane A native-24 phoneme cues + shirt weights to this chunk only
   on owner word, since that changes the exact performance.
