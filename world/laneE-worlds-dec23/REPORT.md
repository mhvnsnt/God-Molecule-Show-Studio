# God Molecule Lane E: worlds upgrade, organized saves, other universes (Dec 23, 2026)

Owner direction: So Real quality APPROVED, keep upgrading lighting,
atmosphere, environment, worlds, Gaussian splat and seeded worlds;
world saves organized with labeled inhabitants, fauna, flora, items;
other worlds, episodes, scripts, universes: empty, liminal,
nightmare, angelic, oasis, desires, mad. Added same lane: water
physics, waves, sea foam; bugs and animals; occlusion, LOD, distance
rendering; lawful extracted and decoded asset routes; NPC and alien
background side characters in waiter, sandwich, house style; main
characters owner-made, none invented here.

## What was built, on the approved base, never below it

Base = approved Dec 23 So Real quality Godot world (HDRI CC0 sky, PBR
ground with grime, 263 scanned CC0 props, 544-tree LOD forest, grade,
gate 73/73). Before shots in this pack are that approved base exactly
(upgrade layer off, same camera). After shots add, per planet from
the physics registry:

- Atmosphere: exponential fog with sun scatter, sky horizon haze and
  sun halo, 8 soft god-ray shafts slanted with the sun, 16 drifting
  radial-falloff mist layers grounded over shore and low forest.
  Compatibility renderer has no volumetric fog, so shafts plus mist
  plus exponential fog carry the volume, labelled honestly.
- Water: Gerstner registry waves with amplitude scaled by per-planet
  gravity, fresnel sky reflection, animated shore foam band, sea
  foam whitecaps scaled by registry whitecap_fraction (wind and
  gravity driven), sun sparkle. FFT ocean NOT executed, no Vulkan
  ICD on this VM, labelled in telemetry. 0 GTA and NMS files held,
  used or claimed.
- Flora density: +180 scanned CC0 props (fern 70, grass 90, rock
  20), total 443, ground-clamped, slope and height rejected, Kevin
  clearing kept. Wet shore sheen and mineral glints on the ground.
- Fauna and bugs, all behaving and grounded or flight-pathed: 18
  birds orbiting at registry flap rate, facing equals velocity; 12
  grazers wandering and grazing at registry stride rate; 24
  dragonflies darting over shore; 30 butterflies; 20 beetles
  crawling grounded; 90 pollen and firefly motes; 36 falling leaves
  and per-planet precipitation (rain, dust, crystal dust, ash, snow)
  from registry precip_type.
- Background side inhabitants, background only, duty printed, in the
  living-house, vulture-waiter, desert-sandwich style language:
  Rain Carrier (I CARRY RAIN), Lantern Keeper (I KEEP THE DARK
  SMALL, real point light), Door Tender (I OPEN FOR WHO KNOCKS),
  Bell Cousin (I RING WHEN READY). Grounded, bob and sway idle.
  Main characters are owner-made. House and waiter official rigs
  untouched, not redesigned, not upgraded.
- Occlusion, LOD, distance rendering, measured: project occlusion
  culling on with 3 box occluders in hill and forest ring; distance
  culling beetles under 55 m, bugs under 70 m, motes under 80 m,
  NPCs under 120 m, grazers under 130 m, birds under 220 m; tree
  LOD 34, 170, 340 kept. Measured draw calls and primitives at
  25 m, 60 m, 120 m in proof/shots/lod_telemetry.json. No pop-in
  claim is made; culling thresholds are hard cuts in this proof and
  fade or hysteresis is ranked next.
- Gaussian splat nested dive: held 1,113,883 splats, 5 levels,
  log-scale dive Mars head, inside head, Kevin house, inside Kevin
  head, concept lattice, God Molecule. Solidity pass: opacity floor,
  larger discs, two-pass fill, unsharp clarity. Honest label: CPU
  preview renderer, not a true Gaussian rasterizer; the PLY in
  Spark is the real splat look.
- Seven draft universes rendered seeded in the real scene (empty,
  liminal, nightmare, angelic, oasis, desires, mad; seeds 202701 to
  202707) with world bible entries, episode treatments, Mars
  recording lists (owner voice, never TTS) and Kevin lines (Kokoro
  locked) in the script pack. Draft, not canon until owner approves.

## Organized world saves

registry/WORLD_SAVES_REGISTRY_DEC23.json and .md, regenerable with
registry/build_registry.py: all six seeded planets with seed,
palette versions (default regular startup, noncanonical cartoony key
C, exactly two), full physics, labeled inhabitants, fauna, flora,
items and props, save paths and approval state; Episode 2 CUSTOMER
world with desert sandwich mirage, vulture waiter, living house,
service bell and farm Kevins where they belong, with recorded
SHA-256 hashes; the nested splat world by level with splat counts;
the seven draft universes with settings. Held versus lawful route
versus gap is stated plainly: Poly Haven CC0 used; NMS own-copy
tools built and pipeline wired, waiting readable GAMEDATA; GTA VI
OpenVI route documented, waiting readable RPF9 archives and a fresh
owner yes after the execution-risk notice; 0 GTA VI meshes or
textures held, never claimed pulled, nothing pirated or leaked.

## Gate and defects

No-flatten gate numbers are in proof/gate_metrics.json: saturation,
detail, brightness, sky and ground detail and colorfulness after
versus approved base, same camera, all six planets, plus counts,
LOD, FFT honesty and palette checks. Defects named plainly: Mars
head renders blue and small at proof camera (inherited decimated
vertex-colour state, unchanged); Kevin small and static posed in
Godot; god-ray shafts read as visible wedges in stills; grazers
read pale and simple at distance; Door Tender eye is hard to read
from the proof camera; water horizon line still hard on some
planets; LOD culling is hard-cut, no fade yet; splat preview is
pointy up close and Mars blue carries into it; no realtime fps
claimed, llvmpipe CPU rendering.

## Ranked next

1. Owner verdict on Lane E after shots and the seven draft
   universes; pick which room gets built first.
2. GPU Forward+ pass: real volumetric fog, FFT ocean executed,
   measured fps, LOD fade hysteresis so culling never pops.
3. Mars and Kevin colour fix plus skeletal walk and talk in Godot,
   measured against approved rigs, never below them.
4. Splat true rasterizer route (Spark or gsplat) with per-level
   origin split for the deep levels, solidity gate re-run.
5. Readable own-copy NMS GAMEDATA or GTA VI RPF9 input when the
   owner supplies it, then extracted material replaces temporary
   pieces piece by piece, side-by-side, never claimed before held.
