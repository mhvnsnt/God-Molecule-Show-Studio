# God Molecule lane C2 Dec 20, Western Heart arena exact

Read first: god-molecule-ep1/CONTEXT_AUDIT_DEC20.md, lane B REPORT.md.
Beats/clips/yaws exact from lane B (gapC chunk02 beats), Mars leaves ship
beat first 3s kept, Nosferatu t01 bed offset 96s kept, title name only.
No Mars body, no creative liberties. Lane B fixes kept: Cape newest default
rig full mesh 134,506 tris, Pantera full 16,683 tris, arms-down clips,
facing Pantera, authored shoulder corrective labelled.

## Deliverables (your_files)
- god-molecule-upgradeC2-western-heart-dec20.mp4, side-by-side BEFORE lane B
  | AFTER lane C2, 12.0s, 1280x360 (2x 640x360), 24fps, H.264+AAC, faststart.
  sha256 fec7433beb2b0021da83f8d48793e1bbbb1a3da6ba7eeeae846579661922205c
- god-molecule-upgradeC2-sheet-dec20.jpg, matched beats 1.0/5.2/9.6/11.5s.
  sha256 1667b18be6a3ba253a4da21ca8a1ced19af2c7bde4d22d02f90d0d87fe2ec854
- Clean after chunk: god-molecule-upgradeC2-dec20/western-heart-clean.mp4
  640x360 for episode use. sha256 21a6bf09b040067648ad86061f096a83bfc9ef2050df9195b612f1d2bdc2f835

## Fixes vs lane B
- UNIQUE rigged crowd (was 99 Pantera LOD copies): 99 skinned 3D instances
  in scene depth from 6 distinct held rigs, 16-17 instances each, 8 pose
  variants per source, varied tint/scale (0.66-0.79)/yaw/lean/bob, upper
  body LOD of each rig's own skinned mesh, not billboards:
  - Pantera classic_V6_warpfix.glb, 1,725 LOD tris, clips neutral/t3_block/
    intro_b/intro_a
  - Adri 3d-show-ep1/models/Adri-served.glb, 2,995 tris, AUTHORED_idle_60/
    AdriIdle
  - Pond 3d-show-casting/pond-bikini/work/pond-bikini.glb, 1,800 tris,
    authored arm joint rotations (labelled, rig has no clips)
  - Tobi 3d-show-casting/tobi-fix/tobi-hero.glb, 2,226 tris, authored arm
    rotations (labelled)
  - Kiriko 3d-show-casting/ryusan-megami-fix/kiriko-tattooed.glb, 3,951
    tris, KirikoIdle (hair-card shells >30k verts skipped in LOD)
  - Daree 3d-show-casting/daree-fix/work/Daree-fixed.glb, 7,270 tris,
    authored arm rotations (labelled)
  All normalised to 1.68 m bind height. Eye-checked stills: varied
  silhouettes, hair, outfits, skin tones across tiers.
- Arena toward 2K26 (geometry/lighting, honest state below): canvas fine
  weave with radial spot pool + centre logo ring/bar, apron skirt with gold
  stripe segments, turnbuckle pads in rope colours at all posts/levels,
  steel steps, barricade with posts/rails, individual seat backs in crowd
  tiers, animated LED ribbon board, truss diagonals, sign backing so truss
  lights no longer cross the WESTERN HEART text. Spring ropes kept all
  4 sides x 3 levels, thicker, sag + impulse at 9.2s hit, max deflection
  0.103 m. Ring clamp 0 events, min spacing 1.47 m.
- Cape cloth XPBD: penetration gate 0.000 m AND stretch gate improved
  0.749 (lane B) to 0.189 max structural stretch ratio over 288 frames
  (target <0.35 met). Method: no cloth reset on clip change (lane B reset
  caused spikes), anchor rate limit 0.10 m/frame, 6 substeps x 28
  iterations, shear/bend stiffness lowered, velocity clamp. Same body
  capsules, self-collision, ground.
- Shoulder girdle travel measured over all 288 frames: deltoid helper
  (nodes 112/134) max 0.083 m vs no corrective; clavicle nodes (113/135)
  max 0.0026 m (origin near spine, rotation carries the helper). Authored
  corrective, labelled, not source. Cape facing dot min 0.53, Pantera
  0.47 in fight beats; wave/win face crowd by canon.

## Honest held-material state, not claimed
- Arena is upgraded authored 3D geometry in the gapC/lane B scene, NOT
  WWE 2K26 arena assets. No held Western Heart / 2K26 arena GLB was found
  wired in workspace for this lane; crowd/ring/physics are toward 2K26
  structure (tiers, seats, LED, pads, spring ropes), not 2K26 files.
- Crowd rigs are held So Real / Pantera character rigs as crowd LOD, not
  2K26 crowd models. Pond/Tobi/Daree poses are authored joint rotations,
  labelled, because those held GLBs carry no animation clips.
- CPU raster 640x360 per side. Repo main landing is parent PR route, not
  claimed landed here. Script, states.npz, gate.json, frames, logs in
  workspace/god-molecule-upgradeC2-dec20 (landable pack).

## Assembly verification Dec 20 (finish pass)
- Frames were 277/288 on resume; only missing 93-95, 190-191, 282-287
  rendered (script skips existing), then assemble.py run as written.
- Side-by-side + clean: 12.000s, 288 frames, 24fps, H.264+AAC, full
  decode OK, moov before mdat (faststart true).
- Eye-checked sheet 1.0/5.2/9.6/11.5s: AFTER crowd varied silhouettes/
  colours vs lane B dark copies, LED ribbon, coloured turnbuckle pads,
  WESTERN HEART sign clear, same Cape/Pantera beats, title name only.
  Honest defect: crowd small at 640x360/side, arena still authored
  low-poly CPU raster, NOT WWE 2K26 assets.
