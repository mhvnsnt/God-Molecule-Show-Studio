# God Molecule systems layer preset (reusable Ep2, Dec 20)
Exact-scope rule (owner Dec 20 00:42-00:44): add ONLY the asked systems
into existing scenes. No background swaps, grade, upscale, or creative
liberties. Bible/storyboard/script/verbatim orders are source truth.
Mars floating head is canon feature, no body.

## Route
Godot 4.7.2 transparent movie capture (854x480, fixed fps = scene fps)
renders ONLY birds+rain+terrain+mountains as alpha PNG sequence;
ffmpeg overlay onto untouched existing chunk, audio stream copy.
Project: godot/ (main.gd, main.tscn, project.godot)
Run: xvfb-run Godot --path godot --resolution 854x480 --fixed-fps 12
  --write-movie /abs/out/f.png -- --variant=violet|lush --frames=N
Composite: ffmpeg -i existing.mp4 -framerate 12 -i f%08d.png
  -filter_complex overlay -map 0:a -c:a copy (audio bit-exact)

## Systems (native Godot, no third-party code run)
- Birds: 16-bird flock, V formation, wing flap, crosses sky per chunk.
- Rain: 650 instanced slanted streaks, wind drift, deterministic wrap.
- Mountains: two faceted slope ridges left/right of subject, snow caps,
  valley gap keeps Mars/Kevin clear, parallax drift.
- Terrain: foreground corner mounds + rocks + grass tufts, centre kept
  clear so burned subtitles stay exact and readable.
- Palettes matched to existing scene (violet seed 7331, lush seed 7771).
Licenses verified on held clones: TCA Weather MIT (quarantined, NOT run),
godot-boids MIT (algorithm reference only), unrealheightmap MIT (not used).
No GTA/NMS assets held or claimed.
