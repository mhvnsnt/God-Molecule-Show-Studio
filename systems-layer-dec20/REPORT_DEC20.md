# Lane A systems in existing scenes, Dec 20 (owner exact scope)
Owner correction applied: STOP random background/grade/upscale/swaps.
Exact asked only: birds, rain, terrain, mountains IN existing world
scenes, everything else exact, side-by-side before/after same framing.
Native-24 re-render from the first brief was NOT done (superseded by
owner correction; fps/resolution/framing kept exact instead).

## Source truth checked
Systems registry upgrade-dec20/SYSTEMS_PULL_REGISTRY.md (birds boids,
rain, terrain/mountains), quality wave report, God Molecule topic/bible
summary (Mars floating head canon, exact subtitles, God vocal chain in
existing audio, no GTA meshes held). Scenes chosen are the existing
surface worlds: gapA3d chunk02 violet ocean (line 03 weather systems)
and gapB3d chunk04 surface lush Kevin interaction.

## Method
Godot 4.7.2 movie capture, transparent alpha layer with only the four
systems (native code; TCA MIT clone quarantined not run, boids MIT
reference, unrealheightmap MIT verified not used), composited over the
untouched existing frames. Audio stream copy, hash-identical.
206 frames violet / 182 frames lush at original 12fps 854x480.

## Outputs (your_files + out/)
- god-molecule-gapA3d-chunk02-systems-dec20.mp4 17.167s 8.8MB
  sha256 2f59c8ca07c100460871f8b88395f1161107bd278c9844e2abea6a3420b8bbb7
- god-molecule-gapB3d-chunk04-systems-dec20.mp4 15.200s 6.0MB
  sha256 9fc80d4b578fd47919e017ff8b59e100245a8e88385ec8cfd8c03776b2acb9e9
- sidebyside-gapA3d-chunk02-dec20.mp4 / sidebyside-gapB3d-chunk04-dec20.mp4
  same framing synced BEFORE/AFTER proof.
Gate: durations exact vs originals, audio MD5 identical both chunks,
full decode OK all four files, faststart, eye-checked mid frames:
Mars/Kevin/subtitles untouched and clear, flock+rain+ridges+terrain
visible. First test failed eye-check (ridge covered Mars, terrain over
subtitles, Kevin head covered) and was fixed before final renders.

## Honest defects
Mountains low-poly faceted with straight slope base line; birds read as
dark silhouettes, shard-like at flap extremes; terrain limited to
foreground corners to protect subtitles; layer is composited over the
existing scene, not a live in-world re-render; 12fps cadence remains
because owner ordered everything else exact. No GTA/NMS assets pulled.
Preset saved preset/SYSTEMS_LAYER_PRESET_EP2.md for Episode 2 reuse.
