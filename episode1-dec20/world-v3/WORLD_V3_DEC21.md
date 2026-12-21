# God Molecule world v3, Dec 21 2026 (owner verdict pending)

Built on owner thumbs-up v2. Proof 1280x720 24fps: clean 13.125s, cards
13.208s, side-by-side v2 vs v3 (both moving) 10.500s, contact sheet.
Title name only, discovery cards, no em dashes in show text.
Episode 1 posted cut untouched. Mars floating head / double-head canon
unchanged (no Mars material in this world proof). 6 seeded planets
(20261-20266) plus held splat dive (1,113,883 splats, 5 levels) kept.

## Named v2 defects fixed in own renderer
- 20263 surface colourfulness fail: violet_ocean palette enriched
  (deep/shallow/veg/sky), CC0 detail multiply made luminance-preserving
  (detail hue no longer desaturates palette), albedo saturation restore,
  stronger veg blend, post vibrance lifting low-chroma pixels, fog
  density lowered and fog colour enriched. Result below.
- Water regular striping at distance: directional sine-wave sum removed.
  Normals now from a domain-warped value-noise height field (gradient by
  finite difference), high-frequency octaves faded out with distance,
  foam from warped noise threshold, vertex displacement phase warped.
  Reflection approximation improved: reflected sky gradient plus atmo
  tint, mirrored terrain tint at two distances, broad sun disc plus
  halo, horizon fog melt. Still an approximation, not a true planar
  render or FFT ocean.
- Sky ring banding (ember/frost): ring arc stripes softened, warped and
  smoothstepped; orbital ring bands softened and angle-jittered; sky
  gradient smoothstepped with fbm breakup; final-frame hash dither
  (1.6/255) against quantization banding.
- Flora flat close: sprite speckle texture, radial volume shading, dark
  outline edge in generation; cylindrical wrap shading, sun-side
  gradient, base AO, alpha-gradient rim light, per-instance tint and
  crisper alpha edge in renderer.
- Fauna visibility: 170 per planet (was 140), first 60 seeded into the
  camera corridor, scale up (gen 1.0-1.9, render x1.35), accent body
  colour, bright dorsal stripe, accent head, thicker legs near camera,
  larger birds.
- Perf (no look change intended): bloom/god rays at 320x180 with
  bilinear upsample, orbital sky skipped under planet disc, water
  overdraw reject, large flora sprites in 2x2 blocks.

## Exact material state
NOT held / NOT used: 0 GTA VI meshes/textures/RAGE, 0 No Man's Sky
GAMEDATA/MBIN/tables, no pirated/leaked or commercial assets, nothing
claimed as GTA/NMS material. CC0 Poly Haven 2K maps re-pulled from the
v2 manifest URLs, all 24 MD5-verified against the manifest, plus own
code and held splat only. Parallel Godot realtime port and Xbox/Steam
inventory lanes not duplicated; no external clones built or run.

## Gate (v3 vs v2 frames, same timestamps, colourfulness/saturation)
13/13 pass (v2 was 12/13 vs v1). Every scene up in colourfulness.
20263 surface: colourfulness 0.1510 to 0.2594, saturation 0.2835 to
0.4616 (v1 plate was 0.1674 / 0.302, so the v2 fail is cleared past
both v2 and v1). 20263 orbital 0.1357 to 0.2277. 20266 surface 0.1181
to 0.1755, saturation 0.2204 to 0.2970. Smallest gain: 20261 surface
0.2325 to 0.2368 (saturation 0.3770 to 0.3701, within gate). Splat
0.2035 to 0.2083. Full table in gate_metrics.json. Note before values
differ slightly from the v2 report because they are re-extracted from
the encoded v2 clean file at the same timestamps.

## Honest defects (eye-checked contact and card frame)
- Flora sprites still read cartoon/flat close up, improved shading or
  not; foreground fauna bodies are boxy prisms and can dominate the
  frame edge on lush/ember/frost.
- 20263 is now strongly violet/teal; water reflection leans pink-violet.
  Coherent for violet ocean, but owner may call it too much.
- Ember/frost sky ring now reads as soft wavy bands; hard striping is
  gone, banding is reduced not eliminated. Cloud streaks remain.
- Water reflection is still an approximation; no true planar reflection
  or FFT ocean in this CPU renderer. Not real-time playable; Godot port
  is the parallel lane.
- Splat outer level still diffuse cloud, not solid; gsplat training owed.

## Deliverables (sha256)
- god-molecule-world-v3-clean-dec21.mp4 13.125s
  de4adcc7b06315997eeab7f3cab6750a3b7638c93e31331ccbef87c131e814b1
- god-molecule-world-v3-cards-dec21.mp4 13.208s
  01e404cde7cb36ad3aec9242b56c0dbb4a56a24164ca70d1bbe04e5aa3f24205
- god-molecule-world-v3-sidebyside-dec21.mp4 10.500s
  4a78b7ffc1c9091fb78048269b7f020c0abb753d02539f51297e8ecd961fe18f
- god-molecule-world-v3-contact-dec21.jpg
  23d248f1f16c1a0938b33e2c0a73a16b9658328823f81e3c491b436af74d4bd0

## Ranked next
1. Owner verdict on v3, especially 20263 colour strength and fauna size.
2. Godot real-time port (parallel lane) with FFT ocean equivalent.
3. Fauna body geometry upgrade (rounded body, neck, ears) in own code.
4. Own-copy NMS GAMEDATA / GTA readable archive routes when supplied.
5. gsplat solid nested splat training on own plates.
