# Kevin (God Molecule)

"Just a guy. Inside Mars' head." Marq's own Tripo 3D model (Tripo studio model 86d12371).

Source: `mhvnsnt/western-heart`, `roster/baek/attires/attire1/` (commit 559d8fe, Oct 19 2026, and later rig passes).

- `source/kevin_tripo_A1.glb`: Kevin on a 52-bone game skeleton (Hips..Head, full fingers, toes), meshopt compressed, ~0.98M verts.
- `source/kevin_tripo_A1_rigged.glb`: 73-bone rig with twist and pelvis bones plus a CMU boxing clip, ~1.6M verts.
- `renders/`: first look renders (Cycles, Dec 18).

Decode before Blender import: `npx @gltf-transform/cli copy in.glb out.glb` (Blender's pip module lacks the meshopt decoder).

Next: face landmark detection for eyes/mouth, auto-placed blink and talk shapes (same gates as Mars), natural idle/talk body motion on the full skeleton.
