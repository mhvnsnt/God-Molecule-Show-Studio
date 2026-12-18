# God Molecule nested world (Gaussian splat, v1)

Marq, Dec 18 2026 16:53 UTC (verbatim): "Alright, go ahead and get all that 100% done. And then we can start doing the Gaussian splat world, the different scenes and settings. Create a couple settings, get Kevin all rigged, get Kevin able to be inside of Mars's head like he lives there, and then get worlds inside of his head, get all these multi-level, multi-dimensional of worlds inside of thoughts, inside of worlds, inside of concepts, you know, to a molecular level, and make that into a 3D thing. But we get all this stuff to 100% and then get all of it wired up into the repo, render it and show it to me."

## What it is

One 3D Gaussian splat scene (`data/god_molecule_world.ply`, standard 3DGS PLY, 1,113,883 splats) with five worlds, each inside the one before it:

| Level | World | Lives inside | Size of its world |
|---|---|---|---|
| L0 | Mars's head floating in the canon starfield (#5BBCF9 #F7A5F8 #B9FAFC #6173F4) | space | head about 0.6 m |
| L1 | Inside Mars's head: dome sky, 9 floating islands with thought towers, neuron filaments, Kevin standing outside his house (lit window, porch light) | Mars's skull | radius 0.27 |
| L2 | Inside Kevin's head: night sky shell, a small planet with atmosphere, 7 thought bubbles on threads | Kevin's head | radius 0.0009 |
| L3 | Inside one thought bubble: a concept lattice (three nested icosahedra and ribbons) | thought bubble 0 | radius 0.000086 |
| L4 | Inside the concept: the God Molecule, N,N-DMT (indole ring, ethyl chain, N(CH3)2, hydrogens, bonds, electron haze) | the concept | atom spacing about 7 microns of world scale |

Settings for scenes come from these levels: Mars in space, Mars's face, Kevin's district, Kevin's home, Kevin close, inside Kevin's head, the concept, the molecule. Each one is a camera stop in `scripts/render_world.py` and a button in `viewer/index.html`.

## How it is made (process)

1. `scripts/sample_mesh_splats.py` turns the real character models into splats. It samples the evaluated mesh surface by area, takes colour from the base-colour texture (follows the node graph, converts sRGB to linear), falls back to emission for glowing materials (Mars's white eyes), and orients each splat as a flat disc on the surface normal.
   - Mars: `MARS_proper_v2.glb` (the Dec 18 auto-placed mouth build), 300k splats.
   - Kevin: `assets/characters/kevin/face_rig/kevin_face_c.blend` (rigged, arms lowered on his skeleton), 200k splats.
2. `scripts/build_world.py` places everything. Nothing is hand measured:
   - The space inside Mars's head is measured automatically as the largest sphere that fits inside his skin (centre (0, 0.15, 0.425), radius 0.294). Mars splats inside it are culled, and L1 is built at 0.92 of that radius.
   - Kevin's feet, his head centre and the L2 world are placed from his own skeleton's head bone after scaling.
   - L3 sits in a measured thought bubble of L2; L4 is scaled to half of L3.
3. `scripts/render_world.py` renders stills and the dive (`stills` or `dive` mode). The dive moves the camera on a log-distance path between stops, so each level gets the same screen time even though the sizes differ by 100,000 times.
4. `gates/gate_nesting.py` (GATE W1) checks every level sits inside its parent and every splat is small next to its container. Current result: PASS (`gates/gate_nesting_result.json`).

Rebuild: `python scripts/sample_mesh_splats.py <glb|blend> <out.npz> <N>` for each character, then `python scripts/build_world.py`, then `python gates/gate_nesting.py data/god_molecule_world.npz data/god_molecule_world.json`, then `python scripts/render_world.py ... stills|dive` (Blender 5.2 bpy).

## Viewer

`viewer/index.html` loads the PLY in a browser with three.js and Spark (open-source splat renderer) and has one button per setting. Serve the folder over http (for example `npx serve world/god_molecule_nested`) and open `/viewer/`.

## Honest status

- Solid: the PLY, the nesting gate, the stills and the dive video in `renders/`.
- Needs verification on your machine: the web viewer. It was written but not opened in a browser here. The deepest level is tiny in world units, so if the molecule shimmers in Spark, the fix is to split L3 and L4 into their own file with their own origin.
- Preview renders are Cycles with splats drawn as soft emissive points, not a true Gaussian rasterizer. They show layout, colour and scale; the viewer shows the real splat look.
- v1 world dressing (islands, towers, house, lattice) is procedural placeholder art built to the levels. Swapping in modelled sets per level is the next pass.
