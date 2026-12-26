# God Molecule upgrade lane B Dec 20, Western Heart

Read first: god-molecule-ep1/CONTEXT_AUDIT_DEC20.md. Exact upgrades only,
beats/arena/clips kept from gapC chunk02, facing yaws from lane C measured
sweep. No random changes, no Mars body, title card name only, no subtitle.

## Deliverables (your_files)
- god-molecule-upgradeB-sidebyside-dec20.mp4, 12.0s, 1280x720, 24fps,
  H.264+AAC, faststart, decode checked. Left before gapC chunk02 sped 1.5x
  to match beats, right after. sha256 14578e40b427a642b6df10af2061ba8f1ccb7d30716c0436277818b77833a2f8
- god-molecule-upgradeB-western-heart-dec20.mp4, clean after chunk for
  episode use, 12.0s, 640x360, 24fps. sha256 02a557bf9cabaeffd5e56a93b0d19ef0473ed1f298d521867c89e515c9bbf741
- god-molecule-upgradeB-sheet-dec20.jpg, before/after matched beats + crops.
  sha256 8ea882a86d27a4eb071365e25b7c965d9bcb6ca2c791154f4e689b2dad7c2655
Music both: held Nosferatu t01 bed, same as gapC chunk02, offset 96s.

## Exact fixes
- Cape newest default rig only: cape-jones-spawn-walkmasc-capecloth-frontfix.glb
  sha256 1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd,
  FULL mesh 91,063 verts / 134,506 tris, no decimation (gapC and lane C used
  vertex-cluster decimation). Pantera classic_V6_warpfix.glb
  sha256 4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a,
  full 16,683 tris.
- Facing Pantera: Cape yaw 212 to 242, Pantera yaw 308 to 335 in fight beats,
  wave/win front to crowd. Gate facing dot toward opponent, fight beats:
  Cape min 0.53, Pantera min 0.47.
- Arms down default: idle_default_masc and walk_default_masc replace gapC
  idle_r6_clothsim, campy walk_r7, stance_hunchforward_armsfolded_r7 and
  stance_jojo_leanback_armsfolded_r7. Kept exact: stance_jojo_point_r7,
  wave_r7. Pantera kept exact: intro_a, t3_dash_fwd, t3_light, t3_block,
  t3_medium, t3_sidestep_a, t3_heavy, win_a, neutral.
- Shoulders/torso: authored corrective, labelled, not source. Clavicle
  (nodes 113/135) follows 18 percent and deltoid helper (112/134) 12 percent
  of arm local rotation delta from rest, helper corrective scale, Spine2 lean
  from arm elevation asymmetry with neck counter. Measured helper travel
  max 0.0825 m vs no corrective, stills pass, same choreo.
- Cape cloth collision: XPBD 11x8, same solver and body capsules as
  cape-source-cloth-dec19, self collision and ground, simulated sequentially
  over all 288 frames. Gate max penetration 0.000 m beyond capsule radius.
  Max constraint stretch ratio 0.749, named defect below.
- Western Heart rigged crowd, not billboards: 99 skinned 3D instances in
  scene depth (back tiers facing ring, side tiers in profile facing ring
  centre), poses from held Pantera GLB clips neutral, t3_block, intro_b,
  intro_a, tinted variants, bobbing. Crowd mesh is a vertex-cluster LOD of
  that rigged mesh, 2,005 tris per instance, upper body. Fighters full mesh.
- Ring physics: spring ropes all 4 sides x 3 levels as segmented 3D geometry
  with sag, impulse on the t3_heavy hit at 9.2s, max deflection 0.103 m.
  Fighters clamped inside ropes, 0 clamp events, min spacing 1.47 m.
- Mars leaves them to fight: ship departure first 3s, exact gapC beat,
  held ship render ship3d-yaw225.png from hero ship glTF.
- Native 24fps. Eye checked montage at 1.0/3.0/5.2/9.6/10.5/11.5s: Cape
  arms down, facing Pantera, clean white suit, cape behind torso, Pantera
  profile facing Cape, crowd in background depth, ropes in front.

## Honest limits, not claimed
- Arena is gapC 3D geometry (checker canvas, posts, tiers, truss), not
  WWE 2K26 arena assets. No held Western Heart arena GLB wired here.
- Crowd is held rigged Pantera LOD instances, not unique crowd models and
  not 2K26 crowd. No held unique crowd GLB found in this lane.
- Cloth stretch ratio max 0.749 on the shortest constraints, cape reads
  stiff sheet-like in some frames. Penetration gate is clean, drape is not
  yet at source clothsim quality.
- CPU raster at 640x360, arena sign partly crossed by truss lights.
- Repo main landing is parent PR route, not claimed landed here.
  Script, states, gate, frames in workspace/god-molecule-upgradeB-dec20.
