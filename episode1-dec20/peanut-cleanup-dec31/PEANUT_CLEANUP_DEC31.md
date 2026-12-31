# Peanut / Galactus mouth cleanup in place, Dec 31 2026, Muse Fringe

Owner order Dec 31 12:08-12:15 CST: collision-jaw Dec22 video is cleanest
but not perfectly clean, triangle deformation and bad topology talking,
Mars does not have these issues, clean up industry standard way with
top-level tools labeled per job, actually fix it, no rebuild, no
retopology from scratch, no hand-tooling a new mouth. Source statue had
NO teeth/cavity; GNM teeth/eyes/interior/brain additions stay untouched.
Clean like source = source skin surface quality/look.

Base: peanut_eye_rig.blend (collision-jaw Dec22 skin + eye-cavity fill
PR #123), pulled from repo Release workdirs-media-tar part5.
Result: peanut_cleanup_corrective.blend + peanut_cleanup_dec31.glb in
repo Release (hashes MANIFEST.sha256). NOT APPROVED, owner verdict owed.
Peanut also called Galactus in show; first line verbatim "I am Galactus",
deep Thanos-type chain peanut-galactus (PR #164), recording owed.

## Exact problem, labeled
- DUP-SEAM: skin was 211-component decimated soup, 9,084 duplicate
  position groups / 18,620 verts, boundary edges 19,470. Duplicate seam
  verts carry discontinuous deltas/weights, so mouth corners fold/tear
  in talk poses. This is the main triangle deformation owner sees.
- SLIVER-TRI: ROI sliver (aspect>4) 3.48% rest, 3.51% talk.
- FLIPPED-NORMAL / NON-MANIFOLD: 10 non-manifold edges before.
- HARD-WEIGHTS: jaw weight gradient ROI p95 0.0567/edge, max 0.279.
- TRI-STRETCH: talk morph stack p95 2.343 (lip separation edges).
- CORNER-FOLD: corner notch + red gum sock wall visible talk closeup.
- REST-DRIFT risk if rest shape moved; gate below.
Mars talks clean because one welded skin, real lip loops, smooth weights,
single deform path. Peanut skin was soup; cleanup makes it one skin.

## Tools per job (registry docs/INDUSTRY_TOOLS_FOR_JOBS.md PR #166)
PyMeshLab meshing plugin will not load on this VM (libOpenGL missing),
so Blender 5.3.1 equivalents used and named:
- DUP-SEAM: Blender delete_loose (146 edges) + merge by distance
  remove_doubles 0.01mm, removed 9,536 verts. 106,164 -> 96,628 verts,
  components 211 -> 2, boundary 19,470 -> 885, dup groups 9,084 -> 0.
- SLIVER-TRI: Blender dissolve_degenerate (12 faces) + quads_convert_to_tris
  BEAUTY. ROI sliver 3.48% -> 3.48% rest (unchanged, named below).
- FLIPPED-NORMAL: Blender normals_make_consistent outside.
  NON-MANIFOLD edges 10 -> 13 (named, mostly outside mouth).
- HARD-WEIGHTS: Blender vertex_group_smooth ALL factor 0.5 repeat 10,
  mouth ROI selection. Jaw dW/edge ROI p95 0.0567 -> 0.0538, max
  0.279 -> 0.233.
- CORNER-FOLD: Blender Corrective Smooth modifier (mouth ROI group,
  factor 0.6, 30 iter, pin boundary) baked in talk pose as corrective
  shape key coll_corner_smooth, driver sqrt(jaw_open*mouth_AA), delta
  capped 6mm. Visible change small; notch remains, named below.
- TRI-STRETCH / REST-DRIFT / gates: trimesh 5.2.6 venv measurement +
  scipy KDTree; scripts orchestrate/measure only.
- Tried and REJECTED: Blender vertices_smooth_laplacian on mouth shape
  keys created needle spikes at corners and exploded 16 loose verts;
  reverted, not in delivered model. Evidence contact_before_after.

## Gates before -> after
- DUP-SEAM groups 9,084 -> 0; boundary edges 19,470 -> 885;
  components 211 -> 2 (main head + closed side piece).
- SLIVER-TRI ROI rest 3.48% -> 3.48%, talk 3.51% -> 3.51% (no change).
- TRI-STRETCH talk p95 2.343 -> 2.343, AA 1.730, OO 1.442 (unchanged;
  driven by lip-separation edges in morph stack, not seam tearing).
- HARD-WEIGHTS jaw gradient p95 0.0567 -> 0.0538, max 0.279 -> 0.233.
- REST-DRIFT max 0.005mm outside ROI, 0.004mm ROI. Rest look identical.
- GNM teeth/gums/tongue/sock basis byte-identical, max diff 0.0mm.
  Eyes/socket fillers untouched. Blink closed in proof still/video.
- LIP-TEETH-CLIP: prior collision gate 0 verts named poses; teeth and
  lip basis unchanged here, corrective capped 6mm away from teeth.
  trimesh signed-distance gate failed to run in venv (dependency),
  not claimed as measured this lane.

## Remaining defects, plain
- CORNER-FOLD notch still visible at right mouth corner talk closeup,
  red gum sock wall at left corner. Corrective smooth did not close it.
  Evidence: proof/contact_labeled.jpg talk mouth/corner rows.
  In-place cleanup limit: sock corner extension or corner seam
  re-bridge is the named next job, not a mouth rebuild.
- SLIVER-TRI / TRI-STRETCH numbers unchanged; visual seam tearing is
  fixed by weld, density itself is still decimated Tripo density.
- OO still wider than tall, tongue large pink, rest teeth visible
  (pre-existing, unchanged).
- Interior brain/skull candidate PR #125 not in this base; eye fill is.
  Merge decision still owner call.

## Proof
proof/god-molecule-peanut-cleanup-dec31-talk.mp4 8s 384x384 24fps
normal speed, full head talk cycle then mouth closeup, no burned labels.
proof/contact_labeled.jpg before/after same poses/angles/scale.
Scripts src/ orchestrate Blender tools and gates only.
Sign: Muse Fringe. NOT APPROVED until owner verdict.
