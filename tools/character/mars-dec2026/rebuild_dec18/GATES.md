# Mars face gates (standard as of Dec 18, 2026 — later work may not go below these)

1. **Mouth inside gate**: every teeth, gum and tongue vertex is inside the head at rest (9-direction ray parity, majority vote). 0 outside. The gate must also catch a 40 mm forward push (self-test).
2. **Mouth placement is solved, never typed**: centreline, incisal edge on the lip-meet line and recess come from `renders/_rig_measure/mouth_anatomy.json`. No hand offsets in any script.
3. **Eye coverage gate**: 100 % of gaze rays through the open aperture hit the canon white eye (no dark rim, no socket showing).
4. **Blink gate**: 2,250 rays per eye from 6 angles (level, ±20° pitch, ±25° yaw, −35° pitch). At blink 1.0, 0 rays reach the eye before skin. The white fraction never rises from one blink frame to the next (0, .25, .5, .75, 1).
5. **Lid skin gate**: with the eyeballs hidden, the closed lids show skin, not painted eye-white.
6. **Rest pose on save**: all shape keys 0, jaw_open 0.
7. **Proof**: every change ships stills (open / half / closed eyes, mouth rest / AA / OH / EE) and a clip rendered from the .blend itself.

## Added Dec 18 round 3 (apply to every face rig, Mars and Kevin)

8. **Landmarks gate (L)**: face points come from a detector (MediaPipe Face Mesh 478) back-projected onto the mesh; 0 misses, reprojection ≤ 1 px, eye and mouth widths inside human ranges.
9. **Grazing blink gate (B)**: at blink 1.0, grazing rays that reach the eye ≤ 2.5% and front-projected exposed eye area ≤ 3% of open.
10. **Slit gate (S)**: the mouth split is closed at rest (gap 0) and spans corner to corner.
11. **Oral inside gate**: teeth, gums, tongue AND the mouth lining all inside the head at rest.
12. **Open-mouth gate (O)**: jaw .55 + AA .8, rays through the opening never see through the head and some hit teeth.
13. **Rest wall gate (R)**: no lip wall face is visible at rest from front or ±34°.
14. **Lip shading gate (N)**: corner normals on the lip rim agree with their faces (walls never darken the lip).
15. **Shoulder gate (A)**: with arms posed down 1.0 rad, edge stretch p99 ≤ 3x and ≤ 1% faces flipped in the shoulder region. (Kevin currently FAILS; logged, not hidden.)
16. **Lip sync**: mouth shapes come from the voice track (Rhubarb cues), never keyed by hand.
17. **World nesting gate (W1)**: in a nested splat world, every level sits inside the level that holds it (L1 within Mars's measured inner sphere, L2 within Kevin's skull shell, L3 within its thought bubble, L4 within the concept), no outer splat intrudes into an inner world, and each level's splats are under 1/20 of their container. Script: `world/god_molecule_nested/gates/gate_nesting.py`.
18. **Measured placement**: world containers (the space inside Mars's head, Kevin's head, the bubbles) are measured from the meshes and skeleton, never typed in by hand.
