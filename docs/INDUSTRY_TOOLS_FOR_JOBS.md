# Industry tools for jobs, defect labels, Dec 31 2026, Muse Fringe

Owner law: industry standard way, industry standard top-level tools, pulled in
and labeled per job. No handmade broken tools, no hand-tooled substitutes.
Scripts may orchestrate these tools and measure results; scripts do not replace
the tool that does the cleanup/deform job.

## Tools pulled in and verified on this machine Dec 31 2026
- Blender 5.3.1, ~/workspace/tools/blender-5.3.1-linux-x64/blender
  Mesh cleanup, merge by distance, dissolve degenerate, recalculate normals,
  3D Print Toolbox manifold checks, weight paint smooth/blur/normalize,
  corrective shape keys, shrinkwrap/collision constraints, render proof.
- PyMeshLab (MeshLab filters, Python), ~/workspace/tools/mesh-cleanup-venv
  Remove duplicate vertices/faces, remove degenerate faces, quadric edge
  collapse decimation, Taubin smoothing, hole closing, normal recompute.
  Note Dec 31: some GPU/IO plugins need libOpenGL on this VM; core filters load.
- trimesh 5.2.6, same venv. Measurement gates: watertight/manifold checks,
  stretch, penetration sampling, bounds, export. Measurement, not sculpting.
- manifold3d, same venv. Manifold booleans/repair where a true boolean is needed.
- ffmpeg (system). Voice chains, loudnorm, video proof encodes.
- GNM donor anatomy (teeth/eyes/interior) for floating heads, owner ordered.
- Kokoro locked Kevin voice; owner recordings Mars/waiter/Galactus, never TTS.

## Defect labels, plain, recall by name
- DUP-SEAM: duplicate vertices on UV/mesh seams, skin splits or folds at seam.
  Tool: Blender merge by distance / PyMeshLab remove duplicate vertices.
- SLIVER-TRI: skinny degenerate triangles, crumple like paper when bending.
  Tool: PyMeshLab remove degenerate faces / Blender dissolve degenerate.
- FLIPPED-NORMAL: faces pointing inward, dark patches, wrong shading.
  Tool: Blender recalculate normals outside / MeshLab normal recompute.
- NON-MANIFOLD: edge shared by 3+ faces or loose geometry, deform tears.
  Tool: Blender 3D Print Toolbox check, manifold3d where boolean needed.
- UNEVEN-DENSITY: dense clumps next to sparse skin, bend concentrates in sparse area.
  Tool: MeshLab quadric edge collapse decimation, local relax in Blender.
- HARD-WEIGHTS: skin weight falloff too sharp, corner folds instead of stretching smooth.
  Tool: Blender weight smooth/blur, normalize all, limit total.
- CORNER-FOLD: mouth corner folds into a void in talk poses.
  Tool: fix DUP-SEAM/SLIVER-TRI/HARD-WEIGHTS first, then Blender corrective
  shape key only for the named remaining fold. Never rebuild the mouth.
- LIP-TEETH-CLIP: lips pass through GNM teeth in talk poses.
  Tool: Blender collision/shrinkwrap constraint on existing lips, teeth untouched.
- TRI-STRETCH: triangles stretch far past rest in talk poses, measured p95.
  Tool: trimesh measurement gate, fix weights/density, remeasure.
- REST-DRIFT: cleaned model no longer matches approved rest look/source skin.
  Tool: trimesh distance gate vs existing model and source, same-angle renders.

## Peanut mouth cleanup job, Dec 31 2026
Existing cleanest model (collision-jaw Dec22, eye fill, interior preserved).
GNM teeth/eyes/interior/jaw/blink stay, owner ordered additions; source was a
statue with no teeth. Clean skin defects in place only: DUP-SEAM, SLIVER-TRI,
FLIPPED-NORMAL, NON-MANIFOLD, UNEVEN-DENSITY, HARD-WEIGHTS, CORNER-FOLD,
LIP-TEETH-CLIP, TRI-STRETCH, REST-DRIFT gates. No mouth rebuild, no retopo
from scratch, no hand-tooled replacement.
