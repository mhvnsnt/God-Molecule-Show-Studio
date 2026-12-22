# God Molecule Lane 1 — Mars/Kevin defects to 100% (2026-12-21)

Sources: HANDOFF.md, docs/DEVLOG_2026-12-19.md, tools/character/mars-dec2026/rebuild_dec18/GATES.md (18 gates).
Rules: in-engine rendering only (Blender 5.3.1 Eevee/Godot, free GPU), NO slow CPU renders,
real 3D rig performance gate (no 2D cutouts), branch→PR→merge, no push from this lane (parent merges).
Kevin voice LOCKED Kokoro am_michael 0.95 — untouched. Mars voice = owner recordings.

## Honest starting board
Mars mouth ~90 / teeth-tongue 85 / blink 90 / lip-sync 75 / dreads 30 (DEVLOG: dreads ~10 static).
Kevin face 85 / talking 70 / body-shirt 40-50, Shoulder Gate A FAILS (p99 stretch >3x or >1% flipped).
Defects named Dec19: jagged pink mouth corners, tongue spike, lid slivers, eye shards (Tripo texture).

## Per-defect plan

### 1. Mars mouth corners (jagged pink) — gates 10,13,14
Cause: lip-rim corner normals disagree with faces (gate14) + mouth-lining material bleeding at corners.
Fix: `blender_fix_mouth_corners.py` — recalc split normals on lip rim loop, smooth corner
vertex colors/material blend over 3 rings from each corner, weld slit endpoints (gate10 gap=0).
Proof: in-engine stills rest/AA/OH/EE + gate14 check in `gate_check.py`.

### 2. Tongue spike — gates 1,11
Cause: tongue tip verts outside head / spike from GNM tongue shape key overshoot.
Fix: `blender_fix_tongue.py` — clamp tongue verts inside measured oral cavity (mouth_anatomy.json,
never hand offsets gate2), Laplacian-smooth tip ring, cap shape-key delta magnitude at p99.
Proof: gate1/11 ray-parity 0 outside + 40mm push self-test.

### 3. Lid slivers — gates 4,5,9
Cause: grazing rays reach eye at blink 1.0 (sliver), lid skin texture.
Fix: `blender_fix_lids.py` — extend lid margin loop 1 ring toward eye centreline, weight lid
shape key so margin seals before skin folds, verify lid-skin material (no eye-white paint).
Proof: gate9 grazing ≤2.5%, exposed ≤3%; blink monotonic white fraction.

### 4. Kevin shirt pinch / Shoulder Gate A FAIL — gate 15
Cause: shoulder weights too sharp; arms-down 1.0 rad stretches shirt edges p99>3x, faces flip.
Fix: `blender_reskin_kevin_shirt.py` — geodesic weight smoothing in shoulder region
(clavicle/upperarm/chest blend over N rings), volume-preserve corrective shape key at arms-down,
re-normalize weights, no vertex moves at rest (gate6).
Proof: gate15 arms-down p99 ≤3x, flipped ≤1% — measured by `gate_check.py` on exported mesh.

### 5. Dreads physics 30→ — per-strand sim
Fix: `dread_spring_sim.py` — per-strand verlet chain (root pinned to scalp bone, segment
constraints, gravity+head-motion inertia, collision sphere vs head/shoulders), exports bone
rotations per frame for Blender/Godot. Replaces single spring-damper. Pure numpy, runs anywhere,
render in-engine. Proof: talk clip with head turn, no interpenetration, tip lag visible.

### 6. Kevin eye shards — gate 3,8
Cause: Tripo scan texture shards across eye region.
Fix: `fix_kevin_eye_texture.py` — mask eye UV islands from landmarks (MediaPipe 478, gate8),
inpaint shard texels from surrounding skin/eye-white canon, keep canon white eye geometry.
Proof: gate3 100% gaze rays hit canon white; close-up still in-engine.

## Order
1. Export current rigs (evaluated mesh+weights npz) in Blender.
2. Run gate_check.py baseline (record FAIL numbers, don't hide).
3. Apply fixes 1-4,6 in Blender scripts; 5 standalone.
4. Re-export, gate_check.py must pass 1,3,4,5,9,10,11,13,14,15.
5. In-engine proof stills+clip (Eevee/Godot on free GPU; Cycles CPU forbidden by top law).
6. Parent: branch→PR→merge, update HANDOFF board with measured %.
