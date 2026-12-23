# God Molecule seeded planets — exactly 18,500,000,001 (Dec 23, 2026)

Owner correction, stated plain and used everywhere in this pack:
**18.5 billion and one planets = 18,500,000,001 total.** Not any
larger number. The system addresses exactly that many and rejects
anything past it.

- Index: `0 .. 18,500,000,000` inclusive (18,500,000,001 planets)
- Human number: `1 .. 18,500,000,001` (index + 1)
- Index 18,500,000,001 does not exist; the generator raises an error.

## How the seed math works, plain

Think of every planet having a house number. The number is all you
keep. When you want the planet, you feed its number into a fixed
scrambling machine (a hash). The machine always scrambles the same
number the same way, so planet number 6 is Jorath-98 today, tomorrow,
on any computer, forever — and planet 18,500,000,001 is Ylaaeath-23,
the last one. Nothing about the other 18.5 billion planets is stored
anywhere; they are made on the spot when visited and thrown away
when left, then remade identically if you come back. That is the
whole trick, and it is the same family of trick big space games use.

Different scrambles of the same number decide different things, in
separate streams so they do not interfere: one stream picks the
biome, one the name, one the climate, one the physics (gravity from
radius and density, pressure, wind, atmosphere mix that sums to
exactly 1.0, Gerstner waves, fog), one the colors, one the life
(flora, fauna, background inhabitants, resources, items).

Addresses are plain division, exact, no gaps: 10 planets per star
system, 1,000 systems per region, 1,000 regions per galaxy. That
gives 1,850,000,001 systems, 1,850,001 regions, 1,851 galaxies; the
last system holds only the final planet — that is the "+1". Address
code example: `G1850-R000-S000-P0` is the last planet of all.

## The six existing planets

Luph-73, Simidr-19, Thokaor-23, Ylaeio-2, Lukaph-62 (ringed) and
Ekmi-9 (ringed) are pinned at indices 0-5 with legacy seeds
20261-20266 and their registry physics and palettes kept exactly.
Generated planets start at index 6. Rigs and Episode 1 untouched.

## Colors: exactly two versions

Every planet, pinned or generated, has exactly two color versions:
regular, the default at startup, and noncanonical cartoony on key C.
There is no third version.

## Registry and finding planets

- By index or address code: instant, regenerated on demand (O(1)).
- By name: searched in the discovery index only. A name cannot be
  run backwards into an index — stated plainly, not hidden. Only
  discovered and pinned planets are written to
  `discovery_index.jsonl` (18 entries so far: the pinned six plus
  the 12 proof planets).
- Record format: `planet_record.schema.json`; examples in
  `sample_records.json` (pinned six, first generated, last planet,
  12 proof planets), each with a discovery card.

## Streaming / LOD

Orbital: palette + continent-seed sphere preview. Approach:
heightfield, water and fog from the physics fields. Surface near:
scanned PBR props, full flora/fauna, precipitation. Mid: tree LOD
34/170/340, bugs culled under 70 m, motes under 80 m. Far: grazers
culled under 130 m, birds under 220 m. Storage per planet: its
index only.

## Proof

- 10,000 planets generated spread across the whole range (every
  1,850,000th index, galaxies 0-1849), twice. Both runs hash to the
  same SHA-256 (see `proof/batch_proof.json`): deterministic, proven.
- All 20 biomes appear; ringed and inhabited counts, gravity and
  temperature ranges in the proof JSON.
- Edge cases: index 0 = Luph-73, 5 = Ekmi-9, 6 = Jorath-98 (first
  generated), 18,500,000,000 = Ylaaeath-23 (last), and
  18,500,000,001 is rejected.
- 12 diverse new planets rendered orbital + surface in the existing
  Godot world (approved So Real quality base, PBR props, flora/fauna,
  Gerstner water; orbital sphere is a palette/continent-seed preview
  shader, labelled as preview, surface is the real scene).
- Python registry tool and GDScript generator share the same hash
  streams, so name, biome and address agree between them.

## Honest limits

18,500,000,001 is the count of addressable, reproducible planets —
not 18.5 billion stored or rendered worlds. At any moment only the
visited planet exists as geometry; the rest is arithmetic. Names can
repeat across the full range (the index/address is the identity,
not the name). Surface geometry reuses the existing world scene and
prop/flora/fauna systems dressed per planet; per-planet unique
terrain meshes and species models are future work, not claimed here.
No GTA/NMS files held, used or claimed.

## Files

- `planet_seed.py` — generator + registry + CLI
  (`count`, `show <index>`, `preset <index>`, `batch`, `verify`)
- `planet_seed.gd` — same generator for Godot, preset-shaped output
- `orbital.gd` — orbital preview scene script
- `planet_record.schema.json`, `sample_records.json`,
  `discovery_index.jsonl`, `batch_10000.jsonl.gz`,
  `proof/batch_proof.json`, contact sheet + reel in proof/

## Ranked next

1. Owner verdict on the 12 proof planets; pick favorites to pin.
2. In-game travel: address-code entry + warp between systems,
   discovery card popup on arrival, index written on discovery.
3. Per-planet terrain heightfield from continent seed, so surfaces
   differ in shape, not only dress; side-by-side gate vs current.
4. Species variation per biome (scale/color/appendage dials on the
   existing fauna), inhabitants placed per planet duty.
5. GPU Forward+ pass for volumetric fog and FFT ocean when a GPU
   route is available; llvmpipe CPU rendering until then.
