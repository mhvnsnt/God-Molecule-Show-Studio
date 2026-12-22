# God Molecule — Nested World Dressing Plan + Prototype (Lane 2)

Base: `world/god_molecule_nested/` — 1,113,883-splat PLY, 5 levels L0–L4, GATE W1 nesting PASS, dive video landed.
Today's adds it builds on: world v4 physics, Godot physics pack (6 planet presets, 76/76), Godot world pack.
Rule: in-engine rendering first (Godot web export / WebGL Spark viewer), free GPU only, $0, no slow-CPU final renders. No GitHub push from this lane — files land in workspace for one batched snapshot later.

## Per-level dressing (config: dressing.json)
| Level | Lighting / god rays | Water | Weather | Vegetation | Particles | Physics-breaking | Modelled set swap |
|---|---|---|---|---|---|---|---|
| L0 Mars in canon starfield | key #5BBCF9 rays 0.35 | — | starfield_drift | — | star_dust x4000 | zero_g: — | modelled: Mars head hero + starfield shell |
| L1 Inside Mars head / Kevin district | key #FFD9A0 rays 0.8 | thought_lake | dawn_mist_rain | neuron_vines_island_grass | spores_fireflies x2500 | earth_like: thought_tower_crystals, island_bridges | modelled: 9 islands, thought towers, Kevin house (lit window/porch) |
| L2 Inside Kevin head / small planet | key #B9FAFC rays 0.5 | planet_ocean | night_clouds | bubble_moss | thought_bubble_threads x700 | low_g_moon: thought_bubbles | modelled: planet+atmosphere, 7 thought bubbles on threads |
| L3 Concept lattice | key #FFFFFF rays 1.0 | — | ribbon_current | — | concept_motes x1200 | concept_no_gravity: lattice_ribbons | modelled: 3 nested icosahedra + ribbons |
| L4 God Molecule N,N-DMT | key #B9FAFC rays 0.65 | — | electron_haze | — | electrons x900 | molecular_vibration: h_bonds_visual_only | modelled: indole ring, ethyl chain, N(CH3)2, H, bonds, electron haze |

## Implementation order
1. Viewer browser test first (existing viewer/index.html over http, Spark): verify L3/L4 shimmer; if shimmer, split L3+L4 to own PLY/origin (README-noted fix). Prototype viewer/ here mirrors stops + dressing toggles.
2. Godot project (godot/): WorldEnvironment per level (tonemap, glow, fog, volumetric god-ray cone), DirectionalLight3D key + OmniLight porch, GPUParticles3D per level, water shader plane (L1 lake, L2 ocean), MultiMesh vegetation (L1/L2), RigidBody3D breakables with fracture-on-impact threshold using planet presets.
3. Modelled sets replace procedural placeholders level by level; re-run GATE W1 nesting + new dressing gate (gates/gate_dressing.py) after each swap; splat count budget stays ~1.1M.
4. Proof every wave: in-engine stills per camera stop + dive video; contact sheet in renders/.

## Gates
- W1 nesting (existing): PASS in repo.
- D1 dressing completeness: every level has lighting+weather+particles+physics+set; water/veg where level supports it.
- D2 scale sanity: radii strictly decreasing L0>L1>L2>L3>L4; particle budget <= 10k total for web.
- D3 viewer: stops for all 5 levels + toggles present in viewer/index.html.
Run: `python3 gates/gate_dressing.py` -> gates/gate_dressing_result.json
