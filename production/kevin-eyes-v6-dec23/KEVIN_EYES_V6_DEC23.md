# Kevin eyes v6 — solver-filled eye cavity (Dec 23, 2026) — Muse Fringe

**Candidate v6 NOT APPROVED — pending owner verdict.** Approved
`static_v6_approved`, mouth/teeth/sock/tongue, Kokoro voice, Episode 1
posted cut untouched (mouth arrays byte-identical to v5, hash-gated).

## Owner verdict on v5
Eyes aren't wide enough. Why isn't the auto computing filling the eye
cavity the right way and size without eyeballing/guessing the math?

## What was actually breaking (measured)
V5 never solved against the cavity. It scaled a sphere by the owner-said
+10% to R11mm = 22mm wide. The actual aperture cut in the head mesh
measures **34.4 x 12.7mm (L) / 33.4 x 13.1mm (R)** from its boundary
verts. A 22mm sphere covers only **74-76%** of the aperture almond, so
corners fell to dark socket. Fissure/globe width ratio 1.56 vs human
~1.25. Kevin's head is large (bizygomatic 182mm), so R11 was undersized
for the head. V5 rim loop also clamped deep at canthi (16.7mm half-width
> R11, sqrt of negative).

## V6 measured solver (no eyeballed numbers)
`build_v6.py` measures aperture boundary verts from the head mesh, then
joint grid-searches ellipsoid radii + apex recess, **same radii both
eyes** (paired symmetry), center = painted fissure exact. Objective:
aperture coverage + rim points just outside surface + skin poke-through
outside aperture + anatomy priors (fissure/globe 1.25, near-sphere).

Solved: **radii rx14.0 / ry15.25 / rz12.75mm, globe 30.5mm wide**,
apex recess 0.8mm. Coverage **L 96.0% / R 97.3%** (v5 74.5/76.2%),
skin poke L 0 / R 0.34%, objective 0.754 vs v5 sphere 3.111.
Iris 15.25mm (0.50 x globe width), pupil 5.80mm, cornea Rc10.14mm,
iris circular in front projection, color measured painted dark-core,
wet layered cornea/tearline kept. Lid rim/tearline/socket/cap/drape/
blink recomputed on solved ellipsoid; rim loop from measured aperture
extents; socket warm shadow, fresnel reduced (blue corner gap fix).

## Honest defects
Software proof renderer (faceted skin, no SSS), cornea reflection
sky-gradient not HDRI, small inner-canthus shadow remains, blink lid
cap is a sweep shell not true lid skin, iris larger read is solver/
anatomy-ratio driven — owner eye decides. R skin poke 0.34% of sampled
annulus verts (sub-mm, under lid drape).

## Files
build_v6.py (solver inside), render_v6.py, proof_v6.py, video_v6.py,
gates_v6.py, report_v6.json, gates_v6.json, kevin_v6_additions.npz,
proof/. Rebuild: python3 build_v6.py && python3 gates_v6.py && python3 proof_v6.py

Signed: Muse Fringe
