# Mars mouth + eye apertures — v2 proof note (Dec 6, 2026, America/Chicago)

**Scene 001 proof clip: still FAIL.** The old clip was only a v1 jaw bone rotating
8°/6° with fused lips stretching — no real mouth. That is not mouth movement and
must never be presented as a pass. V2 below is a real aperture cut, but the mouth
is NOT finished, and the black crack lines are NOT fixed. Do not redo Scene 001
until Marquis looks at these renders and decides the mouth is good enough.

## What the black lines actually were (evidence, not guess)

- Decimation holes / boundary edges, NOT texture. Proof: a solid-blue render
  with no textures (`derived/proofs_diag/diag_B_solidblue_front.png`) still
  shows the black lines in exactly the same places. The full-res Tripo source
  rendered from the same front camera (`derived/proofs/source_front_ab.png`)
  has NO cracks — smooth blue stone.
- LOD2 v1 topology (Blender bmesh, measured Dec 6): 57,779 verts / 99,995
  faces, **12,504 boundary edges, 138.32 m total length, 12,562 non-manifold**.
  The Tripo source was already not watertight (417,564 boundary edges, 13.4%),
  and trimesh `simplify_quadric_decimation` / fast-simplification amplified
  that — it drops UVs/material, does not preserve boundaries, weld, or fill
  holes. Marquis was right: shrinking a mesh correctly should NOT make tears.
  HOW it was shrunk made them. No hole-repair pass was done before rendering.
- Occlusion proof that the old mouth was fake:
  `derived/oral_proofs/diag_occlusion/diag_all.png` is visually identical to
  `diag_repaired_only.png` (teeth/gums/tongue/sock hidden) — the GNM teeth
  were completely hidden behind the fused lips in the old render. The white
  strips in the old `mars_oral_jaw_open_100.png` were NOT the GNM teeth; they
  were the stretched fused lip / cavity faces. `diag_teeth_sock.png` shows the
  sock as a big white closed pocket covering the upper teeth. `diag_sock_only.png`
  shows the sock alone as a flattened ellipsoid with a black slit.
- Two more bugs found by looking, not by numbers:
  - Oral materials rendered all the same light grey: the bridge script only set
    `diffuse_color`, which does NOT colour Cycles renders. The Principled BSDF
    Base Color stayed 0.8 grey for teeth, gums, tongue, and cavity alike.
  - Jaw-open was exaggerated: lower teeth dropped up to 102 mm in world space
    (GNM canonical surprise, scaled 1.3x + 1.8x lower translation). A real
    "Oh" is ~38 mm chin drop (v1 rig, jaw 20°).

## What was fixed in v2 (file: derived/MARS_LOD2_mouth_v2.blend)

- Real mouth aperture cut by hand, from measured anatomy: ellipse centred on
  the measured mouth frame (centre [-0.036, -0.432, 0.237], width 0.212 m,
  height 0.018 m closed, roll 4.37°). Faces deleted, not boolean — boolean on
  a torn non-manifold mesh was not trusted. 254 faces deleted for the mouth.
  The GNM donor teeth + gums + tongue are now actually visible through it.
- Real eye apertures cut the same way: ellipses on the measured eye centres
  (L [-0.157, -0.255, 0.427], fissure 0.1109 m; R [0.102, -0.253, 0.448],
  fissure 0.1071 m; opening ~0.025 m). 96 + 90 faces deleted. Glowing-white
  eyeball spheres (radius 0.045 m, emission 2.0, per DRAFT
  `derived/config/MARS_appearance.json`) placed at the eye centres, recessed
  14.24 mm behind the lid plane.
- Materials fixed: Principled BSDF Base Color now set for real — teeth
  off-white (0.82, 0.76, 0.60), gums dark red, tongue pink-red, cavity
  near-black red.
- Sock hidden from render (it is a closed pocket that occludes the teeth).
  It stays in the file for provenance. Cavity interior faces on the repaired
  surface remain.
- Jaw-open scaled 0.37x for teeth/gums/tongue, so jaw_open=1.0 now drops the
  lower teeth ~38 mm in world space, matching the v1 rig chin drop — not 102 mm.
- GNM donor NOT re-derived and NOT lost: `derived/gnm_oral_donor/oral_donor.npz`
  (SHA256 463814789c0dd54afe730d0119f99d39ad85a1247296aa04432ec829b15c0552,
  4,219 oral verts: teeth 1,868, gums 1,404, tongue 933, sock 406) was reused
  as-is. Everything is saved in `~/workspace/god-molecule/stream2/`, never
  only in /tmp, ready to go into the repo as a PR with Marquis's approval.
  Nothing was pushed, merged, or PR'd.

## What I saw with my own eyes (picture wins over numbers)

- Front, jaw 100% (`mars_mouth_v2_jaw100_front.png`): eyes are now real
  glowing white eyes, not painted slits — big improvement. Mouth IS open, with
  teeth, red gums/tongue visible. But the opening is still a slit, not a wide
  open mouth, and the black crack lines are still all over the forehead,
  cheeks, and dreads.
- Close-up, jaw 100% (`mouth_v2_check/mars_mouth_v2_jaw100_closeup2.png`):
  the lip edge is jagged — big decimated triangles that look like blue fangs
  pointing up from the lower lip. Upper teeth are white pointed tips. Red
  gums/tongue are visible in the centre, but the tongue does not clearly read
  as a tongue, and the mouth interior is very dark. Jaw 50% vs 100% close-ups
  look almost the same — the lower lip barely drops at the mouth centre, so
  the opening hardly grows with jaw.
- 3/4 view, jaw 100% (`mouth_v2_check/mars_mouth_v2_jaw100_threequarter3.png`):
  the best overall shot — head reads well from 3/4, eyes glow, mouth is open
  with teeth visible. Cracks still visible.

## Crack-repair attempts — all FAIL visually, do NOT use as final

- Blender Decimate COLLAPSE re-derivation (v2): 165,361 boundary edges,
  1,294 m long — face shattered into thousands of tiny black triangles.
  FAIL, much worse. `derived/MARS_LOD2_v2.blend`, `derived/proofs_v2/`
- Hole-fill on v1 (v3): boundary 12,504 → 5,445, but filled faces are large
  flat shiny triangles with wrong normals/UVs; centre crack and cheek crack
  still there; right eye partly covered. FAIL visually. `derived/MARS_LOD2_v3_holefilled.blend`
- Voxel remesh (v4): boundary 0, non-manifold 0 — numbers perfect — but the
  render is black with only thin blue speckles (normals / material issue on a
  mesh with no UVs). FAIL visually. `derived/MARS_LOD2_v4_voxel.blend`,
  SHA256 cf9ac7244991e214985d7cafb667aeae579d35f026bf713474d35c3db2f8cef3,
  render `derived/proofs_v4/lod2_v4_solidblue_front.png`
  SHA256 48a5608afdc06e23860fa4a3ad0f5a50130185c39d6dde01a2fdbf607c0b9e3d

## What is still NOT done / needs Marquis to decide

- Black cracks: NOT fixed. LOD2 v1 is not a final render asset. The proper
  fix is a clean re-derivation / retopology of the full-res source (preserve
  UVs/topology, weld, fill holes, boundary edges near zero, A/B against the
  full-res source from the same camera) — a separate job, not a cosmetic patch.
  Until then, final renders should use the full-res source, or Marquis accepts
  the cracks in proofs.
- Mouth: NOT finished. Needs lip-edge smoothing/thickness (the jagged blue
  fang edge), a mouth interior light, tongue raised/forward so it reads, and
  a jaw rig that actually opens the lower lip at the mouth centre (right now
  jaw 50% vs 100% barely differ). Blink is NOT done — eyes are open only;
  no eyelid shape key / blink test yet. GNM eye donor (scleras/irises/pupils)
  not fitted yet — the glowing spheres are stand-ins per the DRAFT appearance spec.
- Scene 001: still FAIL. Redo only after the mouth is finished and Marquis
  approves these renders.
- Still blocked / needs Marquis only: merge PRs #34 → #35 → #37 and #20;
  bible blessing; Kevin design; voice casting; `MARS_appearance.json` approval.

## Final proof renders (960×720, Cycles 32sp, Blender 5.2.4 LTS)

- `derived/MARS_LOD2_mouth_v2.blend`
  SHA256 1f5a3af19753e7d0e8ec23fed4cdd842d31187d005d879f7247b748d253c0815
- `derived/oral_proofs/mouth_v2/mars_mouth_v2_jaw000_front.png`
  SHA256 7a17d2f68f0055f92e09e3619616c131b4b26a51f1a6108f9d16993e50fff21f
- `derived/oral_proofs/mouth_v2/mars_mouth_v2_jaw050_front.png`
  SHA256 37b05402c55e55bbb9f01dd949258759ceae818a43c20b5623aa87f9994747a6
- `derived/oral_proofs/mouth_v2/mars_mouth_v2_jaw100_front.png`
  SHA256 ad1155863247323d389df8b788f64f5fcea7655bc082fd6a03ab72f26210a2fe
- `derived/oral_proofs/mouth_v2_check/mars_mouth_v2_jaw100_closeup2.png`
  SHA256 78c49bda5268ba8b445e1d1fcb85976f1ba5664dff601cf06e1c4984d625f742
- `derived/oral_proofs/mouth_v2_check/mars_mouth_v2_jaw100_threequarter3.png`
  SHA256 d722522d921b72b427b1c1e7871b293b9a82f907c02a5ea1ebd527d0588943ee
- Scripts: `fix_mouth_eyes_v2.py`, `render_mouth_v2.py`,
  `render_mouth_v2_closeup2.py`, `diagnose_occlusion.py`,
  `inspect_oral_world.py`, `voxel_remesh_test.py` — all in
  `~/workspace/god-molecule/stream2/`, local only, nothing pushed.
