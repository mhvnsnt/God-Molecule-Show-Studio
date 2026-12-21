# God Molecule Godot world v3: real CC0 trees/PBR + Kevin + Mars (Dec 21, 2026)

Owner ordered both: land staged physics pack (other lane) + this upgrade.
Episode 1 posted cut untouched. Mars floating head only, no body, second
large background head is canon feature. 0 GTA/NMS material held or used.
Lawful CC0/open only. Gate 91/91 (gate_check.py).

## What changed vs physics v2
1. Real tree meshes: Poly Haven CC0 `island_tree_02` glTF 1K pulled via
   official API, all 17 files MD5-verified (assets_src/fetch_manifest.json).
   Source 874k verts / 1.07M tris cluster-decimated (grid-cell averaging,
   build_assets.py) to LOD0 12,858 tris x20 near clearing + LOD1 3,177
   tris x100 far, MultiMesh instanced, tree_sway.gdshader registry sway
   (flora_sway_hz, wind amplitude/direction, gust), PBR diffuse per
   surface (trunk/leaves alpha-cut/branches), per-instance colour.
2. PBR ground: Poly Haven CC0 1K `grass_ground` + `rock_face_03`
   diffuse/normal_gl/rough, MD5-verified, packed for Terrain3D
   (albedo RGB+height A, normal RGB+roughness A). Pink patches killed:
   old sqrt tint (red up to 1.85) replaced with normalised hue tint and
   near-neutral macro variation. Eye-checked all 6 presets: no pink.
3. Kevin in-world: ONLY static_v6_approved (389,329 verts / 775,630 tris
   in approved static), arms-down `down` pose + mid-stride posed through
   approved skin weights, cluster-decimated 11mm to 26,031 verts /
   58,153 tris, vertex colours, scene scale x2.3 (labelled, reads vs
   11-18m trees). Walks clearing circle facing == velocity, bob, capsule
   r=0.5m vs terrain height + tree trunk cylinders with push-out.
   Telemetry collision_max_penetration_m = 0.0, min ground clearance >= 0.
   Honest limit: static posed mesh, no skeletal walk cycle in Godot yet;
   whole-body bob/lean only. Decimation softens face/hands at close zoom.
4. Mars floating in-world: real held head from same approved static
   (rig 0, 185,099 verts / 367,829 tris, decimated 14mm to 22,995 verts /
   46,817 tris), floating bob, look_at Kevin, scale x7.5. Second large
   background head x26 is the canon thought-projection feature, kept.
   Not a placeholder proxy. Honest limit: rest-pose head, no talk/blink
   shape keys driven in Godot yet.
5. Weather strength: counts raised (2600 + rate*700, cap 5600 vs old
   700-3600), rain streaks 2.9m long, snow/crystal grains r=0.19, ash/
   dust r=0.15, emission box 210m wide, gust modulation of particle
   scale, HUD strength %. Registry fall speeds unchanged and exact
   (gate-verified). Strengths: Luph rain 99%, Thokaor rain 100%,
   Lukaph ash 81%, Ekmi snow 85%, Ylaeio crystal 58%, Simidr dust 54%.

## Proof (eye-checked)
- contact.jpg: all 6 presets same clearing camera, Kevin + Mars +
  double head + CC0 trees + PBR ground in every frame.
- sidebyside.jpg vs physics v2 contact.
- proof.mp4: 2.67s, 64 frames, 1280x720, 24fps, h264 faststart, decode
  verified (Ylaeio crystal, Luph rain, Lukaph ash, Ekmi snow, 16f each;
  capped for llvmpipe). proof_frames.jpg sampled frames eye-checked.
- Playable: keys 1-6 planets, WASD/QE fly, drag look, Shift fast.

## Exact renderer state (honest)
No Vulkan ICD on VM: Compatibility/OpenGL llvmpipe. FFT ocean compute did
NOT execute; ocean is registry Gerstner components. No realtime fps
claimed: shots wall 227s, movie wall 764s for 64 frames under load.
Clearing sits on a rock-heavy slope (Terrain3D auto-shader), so rock PBR
dominates foreground; grass reads on flatter ground. Trees are real but
sparse (120) for llvmpipe; denser forest needs GPU. Kevin small in frame
at clearing camera; Mars back-of-head visible late in proof orbit.

## Rebuild / pack notes
fetch_assets.py re-pulls CC0 files from Poly Haven API with MD5 verify;
build_assets.py rebuilds Kevin/Mars/tree GLBs + packed PBR from approved
static + fetched sources. Pack excludes: Terrain3D addon binaries
(install_addons.sh), 40MB tree source .bin, CC0 source jpgs (manifest
re-pull), packed PBR pngs (rebuild), Kevin/Mars GLBs (approved-rig
binaries stay local-active per registry; hashes in MANIFEST.sha256).
Included: project source, tree LOD GLBs + diffuse textures, scripts,
gate, report, contact/side-by-side/proof frames, telemetry.

Ranked next: 1 GPU Forward+ FFT + denser forest + real fps; 2 Kevin
skeletal walk/talk/blink in Godot from approved weights/keys; 3 Mars
talk/blink shape keys + forehead symbol check at close camera; 4 flatter
clearing / grass-forward ground blend; 5 Episode 2 cut.
