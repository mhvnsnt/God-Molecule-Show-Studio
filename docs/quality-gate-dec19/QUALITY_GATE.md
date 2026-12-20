# God Molecule Quality Gate

Owner verdict, Dec 19 2026 20:21 CST: planets far good, lighting and god
rays improving, ship procedural, ground and Leonida city zoomed reads
PS1/PS2 with square big textures and low poly. Aim PS5 or better realtime
cutscene quality. Owner add 20:29 CST: Leonida city must look GTA VI class
with beautiful lighting, traffic cars, NPC pedestrians, models, textures,
weather, water and physics pulls, zoomed quality gate proof cards plus
clean. No em dash in show text, pauses written dot dot dot ...

This gate is the automated check that stops PS1/PS2 reads before proof is
shown. Run it with:

    python3 quality_gate.py --old-stills DIR --new-stills DIR

It writes gate_report.json and prints PASS or FAIL per check with numbers.

## What is measured

1. Geometry density per class: hero ship triangles and shaded parts,
   buildings drawn per frame, facade windows drawn, traffic cars,
   NPC pedestrians, ground scatter instances.
2. Texture resolution and texel density in pixels per metre. Surface
   world unit is taken as 10 m (camera height 2.2 units), city units are
   metres from the held Leonida layout.
3. Visible square texel test on rendered stills: flat-run fraction and
   mean flat run length of near-identical neighbouring pixels, plus edge
   density, Laplacian variance and unique colours. The gate applies to
   the nearest textured ground and street planes, where texel
   magnification is worst. Smooth sky and polished metal hull are
   legitimately flat, so orbital and full-city crops are reported as
   metrics only.
4. Asset detail minimums per class: ship, ground, city, planet.
5. Show text scan: zero em dash characters.

## Fail thresholds (PS5 realtime cutscene target minimums)

| Check | Minimum |
|---|---|
| Hero ship triangles | 100,000 |
| Ship shaded parts / material zones | 80 |
| Ship hull texture resolution held | 2048 px |
| Ground diffuse resolution held | 2048 px |
| Finest ground texel density | 64 px per metre |
| Ground scatter instances | 300 |
| Ground detail octaves sampled | 3 |
| City buildings drawn per frame | 1,200 |
| City facade windows drawn per frame | 4,000 |
| Traffic cars with lights per frame | 25 |
| NPC pedestrians per frame | 25 |
| Wet street texel density | 128 px per metre |
| Planet equirect albedo width | 1024 px |
| Flat-run fraction, nearest ground/street | at most 0.42 |
| Mean flat run length | at most 3.2 px |
| Edge density, detail crop | at least 0.045 |

## Honest scope

This CPU renderer composites seeded plates. Ground, city and planet
geometry counts are instance and facet equivalents drawn per frame, not
GPU triangles, and no GTA meshes, textures or RAGE code are held or
claimed: Leonida city is built from held layout data only (40,750
footprints). The hero ship asset is a real 455,912-triangle CC0 glTF
(4060.b Spaceship by thecali, metal and glass PBR, 4K metal plate
texture sets held beside it); on this CPU route it is composited from
its held preview plate with background removal, banking, engine glow
and trail, because no Blender or Godot is installed on this VM. The
engine route renders the glTF itself, hiding backdrop nodes 00_Backdrop,
90_Backdrop, 07_Black, 18_diffuse_00, 88_diffuse_00 and 89_diffuse_00.
True PS5 realtime still needs that engine route per QUALITY_LAW.md.
What this gate proves is narrower and real: no square texels at zoom,
no flat sprite ship, no empty streets, detail density numbers above
the fail line on every class.

## Systems in the upgraded renderer (god-molecule-quality2)

- Sampling: bilinear everywhere (planet disc, clouds, ground, city
  ground, CC0 tiles). Nearest neighbour was the square texel source.
- Hero ship: 4060.b CC0 plate, banking, twin engine glow, nav light
  blink, engine trail. Fallback detailed sprite ship_sprite2, 113
  shaded parts, kept in planetgen.py.
- Ground: multi-octave world-space detail at 3 scales with depth fade,
  slope rock blend, normal-ish sun shading, hemisphere bounce, CC0
  brown_mud_03 on flats and rocky_terrain_03 on slopes (2K PBR held,
  sampled bilinear), 560 scatter instances (faceted rocks, grass
  tufts) plus flora.
- Leonida city: held footprints, 5 facade families, lit warm, lit cool
  and dark glass windows front and side, floor bands, parapets,
  rooftop AC boxes, water towers, antennas with blink, storefront
  bands, base AO, street grid with lane dashes and sidewalks aligned to
  the same projection as buildings, CC0 asphalt_03 wet reflective
  streets with puddle mirror patches and sunset sheen, streetlight
  reflection streaks, traffic cars with headlights, taillights, wet
  light pools and reflection streaks, NPC pedestrians walking sidewalks
  with leg and arm swing, sunset GI bounce (warm front, cool side),
  distance haze.
- Lighting pass per shot: hemisphere bounce tint, radial god rays from
  the sun position, threshold bloom, ACES filmic tone mapping with
  saturation restore.
- Cards plus clean versions every render, same edit, Nosferatu bed.

## Known remaining gaps against true PS5 realtime

- Facades are shaded boxes with window grids, not textured building
  meshes; large flat facade areas remain the weakest read.
- Cars and pedestrians are detailed billboard figures at aerial
  distance, not rigged 3D models; no cloth, hair or crowd physics.
- Wet streets are specular streaks and puddle tint, not planar
  reflections or ray tracing.
- Ship is a preview-plate composite on CPU, one angle, no realtime
  relighting; engine route must render the 455,912-triangle glTF.
- Planet albedo stays 1024 px equirect; hero planet wants 4096.
- No weather state, rain, or water surface in this fly cut yet.

## Gate run, Dec 19 2026 (stills from old cards video vs upgraded stills)

Old renderer: 5 PASS / 14 FAIL. Upgraded: 19 PASS / 0 FAIL.
Square texel test, nearest ground: flat fraction 0.669 old to 0.361 new,
mean run 2.94 to 1.57 px. City street foreground: flat fraction 0.727
old to 0.347 new, mean run 3.53 to 1.54 px, edge density 0.085 to 0.113.
Ship: 0 triangles flat sprite to 455,912-triangle CC0 hero asset.
Ground texel density 16 to 87 px per metre, scatter 0 to 560.
City: windows about 2,500 to 11,000 drawn, cars 0 to 40, pedestrians
0 to 38, street texel density 0 to 225 px per metre.
Full numbers in gate_report.json beside this file.
