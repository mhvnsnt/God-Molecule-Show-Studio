# God Molecule world quality v2, Dec 21 2026

Watchable proof (1280x720, 24fps, h264): clean 23.125s, discovery-cards
23.125s, side-by-side vs v1 Dec20 20.5s, contact sheet. Title card name
only (GOD MOLECULE), no subtitle strip, discovery cards use ... not em
dashes. Episode 1 posted cut untouched; next cuts / episodes material.
Mars floating head canon and double-head feature unchanged (not in this
world reel; splat dive ends on the held nested blue head level).
Lawful equivalents only: own C renderer + CC0 Poly Haven detail (same 18
files as v1, re-pulled Dec 21 from manifest URLs, all 18 md5 verified
against the API values in assets/polyhaven_cc0_manifest.json). 0 GTA VI
material, 0 No Man's Sky material held or used, nothing claimed as either.

## What changed vs v1 (src/apply_v2_patch.py records the first patch set)
- Water: 2 sine stripes replaced by 5 directional waves (analytic slope,
  softened) + 2-scale value-noise normal detail; Schlick fresnel; true
  sky reflection (reflected ray samples sky gradient, sun disc and halo,
  ring arc on ringed planets); sharper sun glint; shallow caustic
  sparkle; broken foam (shore band x animated noise threshold + crest
  foam, no sine stripes); depth-based alpha (shallow shows bed).
- Clouds: generation softened (wider threshold, power curve, wisp noise,
  blur); orbital 4-tap blur sampling, lower alpha cap, silver lining;
  surface larger scale, two-tap average, lower alpha, silver lining,
  horizon fade. Sky ring arc stripes (sin dir.y*220 blinds) replaced by
  a soft wide band with faint noise-broken striping.
- Rings: front-ring planet shadow was a hard box (d2<1.6 and nx>0) giving
  the rectangular edge on 20265/20266; now smooth in both axes. Softer
  inner/outer alpha edges, Cassini-style gap, finer noise-broken bands,
  inner-to-outer colour gradient.
- Flora: sprites volume-shaded in generation (sun gradient, base AO,
  noise detail, warm rim light, alpha erosion); renderer soft-alpha
  blending (was hard 0.45 cutout), sun-side gradient, per-instance hue
  jitter, warm translucency, far fade into haze.
- No-flatten colour: per-seed/mode saturation in post (20262 surface
  1.70, 20265 orbital 1.72, 20266 orbital 1.80 / surface 1.66, others
  1.46-1.54, was flat 1.38) plus albedo tint-patch variation in
  generation (land veg/flora mix, ocean shallow/atmo mix, tinted ice).
- Lighting/post: god rays 28 to 40 samples, warmer tint, stronger;
  bloom threshold lower; fine dither against banding. Terrain slope
  rock blend. Birds: 9 in V formation, dark body / lighter wings.
- Splat: outer level alpha x1.45 (inner x1.18), sharper covariance
  (+0.85 vs +1.35), radius clamp 24, colour lift 1.20, saturation 1.46.
  60-frame dive: 63,827,461 splat stamps drawn, 3,005,519 culled, of
  1,113,883 held splats / 5 levels.

## No-flatten gate (pack/gate_metrics.json, matched frame times)
Rule: colourfulness >= 90% of before plate and saturation >= 85%.
v1 was 9/13; v2 is 13/13. The four v1 fails now pass:
- 20262 surface colourfulness plate 0.2157, v1 0.1924, v2 0.2453;
  saturation 0.3727 / 0.3154 / 0.3891.
- 20265 orbital colourfulness 0.2238 / 0.1655 / 0.2149;
  saturation 0.4246 / 0.5323 / 0.6656.
- 20266 orbital colourfulness 0.1091 / 0.0755 / 0.1064;
  saturation 0.2605 / 0.2504 / 0.3168.
- 20266 surface colourfulness 0.1156 / 0.1225 / 0.1484;
  saturation 0.2417 / 0.1983 / 0.2572.
Colourfulness up vs v1 on 11/13 (20261 surface -0.0023, 20265 surface
-0.0033), saturation up on 12/13 (splat 0.5888 to 0.5568 while its
colourfulness rose 0.2030 to 0.2234 and luminance 0.3222 to 0.3632).
Surface edge density up vs v1 on 5/6 surfaces.

## Honest defects remaining (eye-checked contact sheet)
- Flora still stylized/flat at close range (pink mushroom caps, cones);
  shading improved, geometry is still billboards + cones.
- Water pattern still readable as regular texture on 20263/20266 at
  grazing angles; reflection is sky/sun/ring only, no terrain reflection.
- Cloud streaks remain in 20265 surface sky; a soft blob remains top of
  20262 surface. Better than v1, not gone.
- Heightfield terrain: no caves/overhangs (no voxel/SDF terrain yet).
- Splat outer level still a particle cloud, brighter/denser than v1 but
  not a solid surface; nested levels tiny at centre. Solid splat
  training (gsplat on own plates) still owed.
- CPU renderer, not real-time; Godot port still owed. Render wall time
  was dominated by parallel-lane CPU contention and VM restarts; the
  splat segment was shortened to 60 frames (2.5s) to bound it.

## Rebuild
Re-pull the 18 CC0 jpgs from assets/polyhaven_cc0_manifest.json into
assets/ (md5s in manifest), then: python3 src/gen_data.py &&
python3 src/export_raw.py && gcc -O3 -fopenmp -march=native -o
out/render src/render.c -lm, render planet seeds 20261-20266 (72 frames
each) and splat (60 frames) rawvideo 1280x720 rgb24 24fps into x264
segments, then python3 src/assemble.py. Note: assemble.py cards encode
needs its -t 23.125 cap (looped card inputs otherwise never end).
Intermediates (raw/data/textures/segments) swept off disk after proof
verification; sources, pack and manifest kept.
