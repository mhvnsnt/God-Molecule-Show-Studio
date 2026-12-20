# TRIPPEDD Linked Universes — Cape Jones / Pantera / Mars Crossover Bible + Inventory
Date: Dec 19, 2026 (owner orders 20:43 CST + crossover addendum same session).
Status: cameo proof rendered (see video); fight/arena are build route, NOT claimed built.
Nothing pushed — parent lands.

## Owner orders (verbatim as relayed to this lane)
1. "momentary cameo, Mochi Chao dance in 3D (Japanese song red blue green
   purple, 2D versions exist, 3D never made), use 3D model from Cape Jones
   repo, new default walk, new rig, cape physics, talk/blink/dance.
   2D IS 2D 3D IS 3D law: real 3D cameo, 2D reference only, never pass
   2.5D as 3D."
2. "Add crossover: Western Heart world visit, Pantera fighting Cape Jones
   cameo (Cape 2nd appearance), Mars leaves them to fight; Cape Jones 3D
   show fight ep Mars cameo background leaving foreshadowing, TRIPPEDD
   linked universes. Bring Pantera gumball rig/3D/animations/outfits +
   Western Heart material inventory from repos (western-heart, cape-jones),
   arena build route using God Molecule/GTA/NMS/Tong-Nou systems, arenas
   sent back Western Heart after built. Crossover bible doc verbatim owner
   orders. Video proof if feasible."

## Canon / appearance order (locked by owner order above)
- Appearance 1 (God Molecule Ep1, momentary cameo): Cape Jones in REAL 3D
  does the Mochi Chao color dance. 2D versions are reference only.
- Appearance 2 (Western Heart world visit): Pantera fights Cape Jones.
  Mars leaves them to fight (Mars does not stay for the fight).
- Reciprocal foreshadowing (Cape Jones 3D show fight episode): Mars cameo
  in the BACKGROUND, leaving — foreshadows the Western Heart fight.
- TRIPPEDD linked universes: God Molecule / Cape Jones / Western Heart are
  linked; characters cross over keeping their own medium and canon.
  2D IS 2D, 3D IS 3D: Pantera is real 3D even inside the 2D show (the
  Gumball way, per characters/pantera/show-rig/README.md); Cape Jones in
  God Molecule is real 3D; neither is ever faked with 2.5D cutouts.
- Arenas built for the crossover are sent back to the western-heart repo
  after they are built (arena pack lands in western-heart, not only here).

## Cape Jones 3D — exact approved state (checked Dec 19)
- Repo: mhvnsnt/cape-jones main 28510c6fe57e (Dec 20 02:25 UTC commit).
- APPROVED PERFECT / NEW DEFAULT (owner Dec 19 17:22 CST, AGENT_COMMS.md +
  docs/APPROVED-DEFAULT-WALK.md, landed 69e235a9c1):
  `spawn/quality/walkmasc-capecloth-frontfix/cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  48,276,016 B, sha256 1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd.
  Copied to this folder; local copy hash verified identical to the repo
  manifest value. Default clips `walk_default_masc` / `idle_default_masc`,
  actor speed 1.12 m/s, upright unhunched, arms outward, elbows clear,
  feet flat floor-tracked, cape bone-collider cloth. Campy hunched walk =
  labelled OPTION only, never default. NEVER REGRESS to legacy/CMU/hunched.
- Lineage: Tripo model (source/cape-jones-tripo.glb, originally
  western-heart game/assets/models/cape-jones.glb, Cape Jones = Cyborg X
  there) → rigged rounds 4–8 → collider/XPBD cape Dec 19 → frontfix
  approved default. Round 8 cape fix + idlefix-collider docs in
  3d-assets/cape-jones-tripo/ (ROUND8-CAPE.md, CAPE-COLLIDER-IDLEFIX-DEC19.md).
- Rig inventory (measured from the approved GLB in this folder):
  148 nodes, 1 skin, 7 meshes (Body, Cape, Eyes, MouthCavity, TeethUpper,
  TeethLower, Tongue), 89 animations. Humanoid + clavicles + shoulder
  helpers + fingers + Jaw + 88 cape cloth bones (cape_00_0..cape_10_7).
  Morphs: Body 13 (viseme_A/E/I/O/U/MBP/FV/S, smile, cheek_raise,
  brow_raise/frown/sad), Eyes 2 (blink_L/blink_R), Cape 80 (drape
  collision + round-8 correctives/basis). Clips include walk/idle/run/
  wave/talk_gesture/react_laugh, blink, viseme + talk_morphs_r5,
  brow/expression r6, JoJo stances r7, campy options, walk/idle_default_masc.
  NO dance clip existed — the Mochi Chao dance is authored new in this lane
  (render_cameo.py keyframes on the real rig; bake into GLB as
  `mochi_chao_dance_dec19` is the next build step, see route).
- Cape physics: baked bone-collider cloth in the approved GLB (XPBD sim,
  18 colliders, free-cape penetration ~0–0.05% after sim per
  CAPE-COLLIDER-IDLEFIX-DEC19.md). Runtime cloth re-sim per new dance clip
  still owed when the dance is baked (cape must collide, not clip).

## Mochi Chao dance — reference material (2D, reference only)
- cape-jones repo: cape-jones-rig/MOCHIICHAO-COMBINE-20261031.md (spec;
  canon rule: borrow vibe/systems/one device, do NOT merge canons),
  cape-jones-rig/mochiichao-combine-build-20261031/ — 2D dance clip
  (108 frames, 24fps, 8-beat: stride → groove → kick → split stance →
  twist → hold 12 → return), contact sheet, frames dance-f000..f107.
  Copied to reference-2d/ in this folder. Approval: 0/4 items approved
  per its build report — reference, not canon base.
- Song: owner described Japanese color song (red/blue/green/purple).
  That matches the viral Dokodemo Jamboree color-mixing song
  (aka=red, ao=blue, mazetara=mix it, murasaki=purple; midori=green).
  NO audio file for it is held in cape-jones (searched tree: no
  mochi/chao audio). Proof video uses a temp synth beat only, labelled
  on screen. Final Ep1 needs the actual song route decided by owner
  (licensed/held copy or original color-song recording) — do not ship
  the temp beat as the song.
- 3D choreography authored this lane (first 3D version): aka right hand
  up, ao left hand up, mazetara both arms out mixing, murasaki both hands
  up reveal, midori green sway, twist, purple hold — on top of
  idle_default_masc with beat bounce, head/hip sway, blink morphs.
  Kick/split from the 2D phrase not yet in 3D (leg keys owed in bake).

## Pantera — gumball rig / 3D / animations / outfits (brought in)
- Concept (characters/pantera/show-rig/README.md): Pantera appears as his
  real 3D model/rig composited into the 2D world, Gumball media-mix way;
  each character keeps its own medium. APPROVED: Tripo skeleton/rig
  perfect, leave untouched (Dec 18 22:00); finger curl all joints
  "good, perfect" (Dec 18 21:57). Default look = classic (Dec 18).
- Attires (6): classic (default, purple tights/black panther mask/red
  trunks), leo_man, leopard_king, snow_leopard, crimson_rage, bronze.
  Sources in western-heart roster/pantera/attires/{classic,crimson-rage,
  cyborg,leomon,leopard-king,p2-wired,p2,snow-leopard} +
  game/assets/models/pantera-weights-v2.glb. Show-rig GLBs in cape-jones
  characters/pantera/show-rig/glb-round8/ (V6 warpfix, Dec 19):
  classic/snow_leopard/crimson_rage/bronze *_V6_warpfix.glb.
- Brought into this folder: pantera/classic_V6_warpfix.glb
  (10,065,072 B, sha256 4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a)
  + pantera/REPORT.md (round 8 warp fix, eye-checked proof).
  Measured: 18 meshes, 71 nodes, 35 animations: Idle, intro_a/b/c,
  neutral, Run, show_kg_s03/s04, t3_backdash/block/crouch/crouch_hold/
  dash_fwd/heavy/hit/hit_launch/jump_back/jump_fwd/jump_up/ko/light/
  medium/run_a/run_b/run_start/sidestep_a/sidestep_b/walk_back, TPose,
  walk/Walk, win_a/win_b, hand_fist_pose, hand_open_fist_open.
  Fight-ready: heavy/medium/light/block/hit/ko/intro/win all present.
  Warp p95 ≤1.124 classic after V6; fingers frozen, curl preserved.
- Cape Jones fight clips already in repo: anims/show/cape-jones/
  ep1_cape_{channel_flip,hit,hit_launch,ko,portal_flight,stance,
  strike_heavy,strike_light}.glb + characters/cape-jones/animation/show/
  {drink,guard_stance,idle,prefight_intro,react_anger,react_laugh,run,
  sit_idle,sit_stand,talk_gesture,walk,wave}.glb; Pantera extracted:
  anims/show/pantera/ep1_pantera_{grab,stance}.glb.
  NOTE: these are clip GLBs — retarget/bake onto approved Cape frontfix
  rig + Pantera V6 skeleton must be verified per clip (facing gate:
  fighters face each other; source-exact, no slide/orbit).

## Western Heart material inventory (mhvnsnt/western-heart)
- main 601d00f6f73f (Dec 18 23:32 UTC), ~26.9 GB repo, 262,792 paths
  (per Pantera README count). Top level: roster/ (100+ fighters incl.
  cyborg-x = Cape Jones, pantera, king-tyrant, jin-eastern-mind),
  arenas/ (drafts), stages/cape-house, game/assets/models/
  (cape-jones.glb 20,596,200 B = Tripo source; pantera.glb /
  pantera-weights-v2.glb 7,625,912 B; pantera_fixed.glb; pantera-body.glb;
  pantera_alt1.glb), anims/, moveset-library/, customization/, assets/,
  docs/, law/, CANON.md, ROSTER.md, BOARD.md, HANDOFF.md.
- roster/cyborg-x/: CANON.md, ATTIRE-SLOTS.md (Tripo = DEFAULT attire),
  attires/attire1 (Nov 6 refit, 50 joints), anatomy/.
- roster/pantera/: CANON.md, IDENTITY.md, attires/ (above), anatomy/,
  tail-rig/, showcase/, pantera_rigged.glb, logo/decal refs.
- Arena material held is thin (arenas/drafts, stages/cape-house) — the
  crossover arena is mostly a BUILD, then sent back to western-heart.

## Arena build route (God Molecule / GTA / NMS / Tong-Nou systems)
1. Base: God Molecule nested-world stage (Gaussian splat + solid mesh
   layer, GTA-style streaming/LOD/culling/prefetch) as the Western Heart
   visit arena shell — real 3D world, PS5-or-better density gate, no
   facade boxes. Held GTA material is saves/layout/catalogue only
   (0 RAGE/meshes) — build original arena geometry to that standard,
   never claim GTA meshes pulled.
2. NMS system: procedural seeded planet/biome dressing (god-molecule-nms
   planetgen) for arena surroundings/sky so the Western Heart world reads
   as a place Mars travelled to, seed-locked for continuity across eps.
3. Tong-Nou system: surreal nested/interior-space language for the
   portal/transition beat (Mars leaves through it; background-leaving
   foreshadow in Cape Jones ep uses the same portal language).
4. Fight staging: Pantera classic V6 vs Cape frontfix approved rig,
   facing gate, Tekken-style move clips (Pantera t3_* bank + Cape ep1_*
   strikes), cape XPBD re-sim on fight clips, camera = God Molecule
   almost-interactive (no on-screen controls), Mars background exit
   before first exchange.
5. Send-back: finished arena pack (GLB + textures + manifest/hashes +
   this bible) lands in western-heart arenas/ (parent lands; this lane
   does not push), and a pointer copy stays in god-molecule-ep1/cameo/.

## Build route from proof to finished cameo (ranked)
1. Bake `mochi_chao_dance_dec19` clip into the approved GLB (keyframes in
   render_cameo.py KEYS + kick/split leg keys from 2D phrase), cape XPBD
   re-sim + collider gate, blink/viseme track, gate vs default walk
   (dance is a planned scene animation — allowed exception, default
   walk/idle unchanged).
2. Song route decision (owner): held/licensed color song or original
   recording; sync dance beats to it; temp beat never ships.
3. Ep1 composite: cameo into God Molecule Ep1 timeline at owner-picked
   moment, Mars/Kevin reaction, momentary (one phrase + purple hold).
4. Western Heart fight: arena build (above), Pantera vs Cape fight
   choreography from held move banks, Mars leaves, reciprocal background
   Mars cameo in Cape Jones 3D fight ep.
5. Land arena pack back to western-heart; update approval registry
   (dance clip + arena enter NOT APPROVED until owner verdict).
