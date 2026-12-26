# God Molecule — NMS-class procedural worlds wave (Dec 19, 2026)

Deliverables (in `~/workspace/your_files/`):
- `god-molecule-layers-full-nms-dec19.mp4` — FULL 48.2s owner layers speech,
  every word, Mars real 3D rig lip-sync (Rhubarb cues), eight distinct
  seeded procedural worlds (no reused background), Nosferatu bed ducked
  under voice, burned captions.
- `god-molecule-procedural-planets-fly-dec19.mp4` — 42s procedural planet
  fly/zoom: orbital planet + ship, surface exploration, held-layout
  Leonida city, ringed crystal planet (Xavier non-canon colour), violet
  ocean surface, nested molecular zoom + title. Discovery HUD cards,
  Nosferatu score.

## Layers beats (background per phrase, none reused)
0.0 atoms/molecules · 5.6 neurons/sparks/synapses · 13.0 cells ·
17.8 brain network (Xavier trippy colour, non-canon) · 25.8 orbital
seeded lush planet + consensus network · 33.6 held-Leonida-layout city
at sunset · 39.6 seeded frost planet surface sunrise ("becomes real") ·
43.3 ringed crystal planet title pull-back.

## Files
- `planetgen.py` — seeded procedural planet/world generator.
- `scenes.py` — micro/orbital/horizon/title/city scenes, hue pass, HUD.
- `render_layers.py` — full-speech render (4 parallel segments + mux).
- `render_fly.py` — planet fly/zoom render (4 parallel segments + mux).
- `REGISTRY.md` — systems, held-material exact state, lawful modding
  routes (NMS MBINCompiler/AMUMSS/HGPAKTool, GTA machinima), Eastern
  Mind parallels, free/open registry, seeds.

## Reproduce
```
python3 render_layers.py all   # segments + mux -> your_files
python3 render_fly.py all
python3 render_layers.py stills  # background contact stills
python3 render_fly.py stills
```

## State
Local only. NOT pushed to GitHub (approval pending). Mars rig/static/
cues read from `~/workspace/god-molecule-wave5-work/`; held Leonida
layout read from `~/workspace/so-real-leonida/work/`.
