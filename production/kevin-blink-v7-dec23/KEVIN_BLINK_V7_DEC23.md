# Kevin blink v7 — smooth industry lid (Dec 23, 2026) — Muse Fringe

**Candidate v7 NOT APPROVED — pending owner verdict.** Approved
`static_v6_approved`, eyes v6 solver globe, mouth/teeth/sock/tongue,
Kokoro voice, Episode 1 posted cut untouched (keep arrays hash-gated).

## Owner verdict on v6
Blink glitchy and deformed on mesh surface/topology, low quality, fix
and smooth top industry standard way.

## What was actually breaking (measured)
1. Lid cap 25x9 = 225 verts, flat single tone, flat-shaded, **popped in
   only when blink>0.02** (absent at rest), rotating 0.72-1.02t while
   skin delta rotated -1.08 rad and rim -1.08t upper-only behind a hard
   z threshold = kink at canthi. Three unsynced systems.
2. Skin blink delta: gaussian falloff clipped x1.7 (weight plateau +
   crease), raw on sparse head verts, no graph smoothing, max travel
   **18.3mm**. Measured v6: edge strain p95 **2.51** (251%), neighbor
   delta discontinuity p95 **7.0mm** = faceted tearing around eyes.
3. Tearline deleted at blink>=0.6 (pop). Head skin flat-shaded in proof
   (face-mean color), every triangle read as deformation.
4. No lower-lid rise, no lid fold, no margin continuity.

## V7 industry method
- **Parametric eyelid sheet 97x41 = 3,977 verts/lid** (~18x cap),
  always present (rest = real upper lid, no pop), margin travels
  almond to closed seam on solved ellipsoid offset surface, fold
  crease band + bulge, per-vertex skin color sampled from nearest
  measured head skin, smooth normals. Lower lid sheet rises 1.5mm.
  Margin travel ~10.0mm, closed seam meets lower lid.
- **Skin delta rebuilt**: smootherstep C2 weights, canthi + brow
  anchors zero, globe-center rotation, ellipsoid-offset projection
  (no globe penetration), **Laplacian graph smoothing of delta field
  over head mesh topology** (industry weight smoothing), re-projection.
  Skin follow only ~4.0mm; lid sheet does the closing.
- Rim deform smooth angle-weighted (no threshold kink), tearline alpha
  fades continuously, blink timing eased smootherstep, head
  smooth-shaded proof (vertex normals + interpolated color).

## Measured gates (report_v7.json / gates_v7.json)
- Edge strain p95: L 2.51 -> **0.18**, R 2.02 -> **0.20**
- Neighbor delta discontinuity p95: L 7.0 -> **0.58mm**, R 9.0 -> **0.80mm**
- Max skin travel: 18.3 -> **4.0mm** (L), 16.1 -> **4.5mm** (R)
- Lid verts/lid: 225 -> **3,977**; objects pop in/out: **0**
- Mouth/eyes/cornea arrays byte-identical v6 (sha16 in report)

## Canon record (owner Dec 23 21:51 CST)
**Double Mars head is occasional only, NOT every scene/world. Default
is ONE Mars.** Second large background head stays a feature when used
(dimensional thought projection, circular faded gradient ombre,
distant), but scenes/worlds default single Mars unless the moment
calls for it. Recorded here + AGENT_COMMS; parent to mirror in memory.

## Honest defects
Software proof renderer (no SSS/HDRI), lid sheet is parametric surface
not true skin topology with lashes, fold crease is shading + offset
band, aperture edge still jagged extreme closeup, skin strain p95
0.18 on sparse source mesh (retopo is real cure), video CPU frames.

Files: build_v7.py, render_v7.py, proof_v7.py, gates_v7.py,
report_v7.json, gates_v7.json, kevin_v7_additions.npz, proof/.
Rebuild: python3 build_v7.py && python3 proof_v7.py && python3 gates_v7.py

Signed: Muse Fringe
