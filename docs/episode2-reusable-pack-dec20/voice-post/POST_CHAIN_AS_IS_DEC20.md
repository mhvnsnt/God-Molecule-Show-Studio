# God Molecule Ep1 quality wave Dec 20 (lane A, render quality)

Source: god-molecule-ep1-gap-complete-dec19.mp4, 209.541s, 854x480,
~15fps avg (chunks authored 12fps, gapB chunk01 24fps), AAC 48k stereo.
Output: your_files/god-molecule-ep1-quality-wave-dec20.mp4, 1280x720,
24fps container, faststart, audio copied untouched (God chain preserved).

## Exact method
ffmpeg chain (final, leaner after deband+CAS chain crawled at load 17):
hqdn3d denoise (1.5:1.5:4:4) -> lanczos upscale 1280x720 -> fps=24
(clean frame duplication, NO blend/ghosting) -> eq saturation 1.14 /
contrast 1.06 / brightness 0.005 -> ACES-like S-curve
(0/0 0.25/0.23 0.5/0.52 0.75/0.79 1/0.97) -> unsharp 0.5 ->
vignette PI/6 -> x264 high crf24 maxrate 1100k bufsize 2200k veryfast,
g48, +faststart (moov at byte 36, verified). Encode 13m01s under load.
Result: 209.542s, 5029 frames, 24/1 fps, 30,304,398 bytes (29M).
Bigger than 20M source because 720p24 at quality bitrate; a smaller
700k version would visibly soften subtitles/rain, not shipped.

## Interpolation / re-render verdict (measured, not guessed)
- minterpolate mci+aobmc+bidir on 10s: killed after 167s unfinished.
- minterpolate mci+obmc+bilat+epzs on 6s: killed after 154s unfinished.
  VM load average 12+ (parallel lanes: Godot, Blender, other ffmpeg).
  True optical-flow interpolation of 209.5s = hours under this load.
- Re-render: render_gapA3d.py authored FPS=12, VW/VH 854x480, bg frames
  854x480; chunk01 log 175 frames in 156s. 24fps/720p re-render doubles
  frames with no extra bg detail and covers only gapA lines 01-08.
- Blend interpolation rejected: ghosting on mouth/subtitles, owner law.
So this wave is a grade/upscale/denoise pass. Motion cadence remains the
authored 12-15fps inside a 24fps container. That defect is NOT fixed here;
fix route = re-render chunks at 24fps in-engine (below), not post blend.

## Systems incorporation (owner adds Dec 20)
Registry: god-molecule-ep1/upgrade-dec20/SYSTEMS_PULL_REGISTRY.md
- Birds/sky/rain/terrain/mountains: TCA Weather (Godot4, MIT) volumetric
  clouds, Rayleigh+Mie sky, precipitation, wetness; Regolith (MPL-2.0)
  DEM cube-sphere terrain, physical atmosphere, rain, lightning;
  unrealheightmap (MIT) real elevation heightmaps; heightmap-level-
  generator (MIT) erosion/rivers/lakes/cliffs; Godot Boids (MIT) 3D
  flocking multimesh. Verify license on clone before landing.
- Leonida: textured GTA VI quality city scenes (held layout only today;
  no GTA meshes held, never claim pulled). PBR triplanar, streaming LOD,
  crowd/traffic, wet streets from TCA rain.
- Western Heart: WWE 2K26-class crowd/ring/physics (held 2K26 files,
  source-exact), Cape on NEW default rig, old bent-arm rig struck.
- Wiring order per chunk: clone+license-verify systems into repo ->
  Godot movie-capture test scene (birds+rain+mountains+sky) -> re-render
  gap chunks wave by wave at 24fps/720p+ in world systems -> quality
  gate per chunk (no flat plates, no recycled b-roll under new lines,
  title card name only, exact subtitles, no em dash, God vocal chain)
  -> this post chain as final grade only.

## Defects remaining (honest)
1. Motion cadence 12-15fps authored; container 24, frames duplicated.
2. Upscale adds no real detail; bg/rig detail ceiling is 854x480 source.
3. Worlds in gap chunks are held quality2 renders crop-panned (per
   gapA3d REPORT.md), not live NMS/Leonida systems yet. Systems above
   are the fix route, not present in this file. No flat-plate or
   recycled-footage claim made for this wave; it is post only.
4. Kevin body/shirt, dreads, dressing quality unchanged by post.
5. Not landed to repo main by this lane (no repo path/creds in scope);
   parent to land file + this report.

## Owner adds Dec 20 (later)
- Ep1 posted YouTube S7nCM2DOVkI; keep improving, save env/settings/
  systems reusable (this chain + registry = reusable post/env baseline;
  systems clones to be landed in repo by wiring lane).
- Cape: facing Pantera, not away. Newest default rig only. Cloth
  collision, no clip, arms down, torso no squash, shoulders fixed
  (shoulder girdle travels with arms). Gate every Cape chunk on these
  before showing; old bent-arm rig struck.

## Eye-check (contact sheet 5/30/55/80/105/130/155/180/203s)
Grade richer, subtitles crisp, no ghosting, vignette mild. Visible
defects unchanged by post: Mars head-only floating (held rig limit),
city flat-shaded procedural (not Leonida textured), Western Heart
crowd is colored blocks (not 2K26 crowd/ring), Kevin small in black,
Cape 203s facing camera gun-up (facing-Pantera/new-rig/cloth gate is
next-wave work, not in this file). Rain + bird silhouettes + mountains
already present in 30s/130s frames; systems upgrade replaces them
with TCA/Regolith/boids quality.
