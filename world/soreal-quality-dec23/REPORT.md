# God Molecule world quality wave Dec 23 2026 — So Real systems pull (clean rebuild)

Owner: So Real quality high, pull their stuff EXCEPT models/chicks;
top industry systems help the project, upgrade world quality
everything. Lawful free/CC0/open/own-account only. 0 GTA/NMS held or
claimed. Planet colors DEFAULT regular at startup, noncanonical
cartoony opt-in key C. House/waiter official unchanged, Ep1 untouched.

Restart honesty: first Dec 23 lane errored on restart drain; its
partial work (`god-molecule-soreal-quality-dec23/`) failed an
execution-risk check in this lane, so no code/files from it were run
or copied. This is a fresh clean rebuild. Its claims were re-verified
independently and matched: HDRI md5, decimation counts, 263 props /
703,006 prop tris, 544 trees / 1,071,102 tree tris.

## One measurable world upgrade (before vs after, same camera, DEFAULT regular both)

Before = systems-off baseline (flat solid sky, flat ground tint, no
scanned props, ungraded, constant sun). After = So Real systems on:
- HDRI CC0 sky (kloofendal_48d_partly_cloudy_puresky 2k, same slug
  So Real v17) tinted per planet, reflection source sky: real clouds.
- Full-PBR ground: grass_ground + rock_face_03 Diffuse/nor_gl/Rough
  1k CC0 sibling maps, normal depth 1.6, slope blend, shore band,
  grime macro variation 0.72-1.17 (So Real v17 add_grime).
- Scanned CC0 prop density: fern_02 x90, grass_medium_01 x120,
  rock_moss_set_01 x45, dead_tree_trunk_02 x8 = 263 instances,
  bake-decimated, clustered scatter, ground-clamp + slope/height
  rejection + Kevin clearing clearance 7.42 m.
- Grade: filmic exposure 1.12, saturation 1.22, contrast 1.06,
  glow 0.35 (So Real v15 compositor method).
- Living ambience: 36 falling leaves with gust drift/flutter landing
  on terrain (6 landed in proof), passing-cloud sun dimming 0.84-1.0.
- 544-tree clustered LOD forest kept (34/170/340), not flattened.
- Kevin static_v6_approved + Mars floating head + double-head
  feature unchanged. Playable keys 1-6, C toggle, WASD/QE fly.

Measured (gate_check.py, clean sky patch + foreground ground patch):
sky detail std before->after per planet 0.117->0.235, 0.033->0.242,
0.121->0.227, 0.106->0.246, 0.179->0.200, 0.088->0.236; ground
gradient detail 0.000->0.145/0.155/0.142/0.179/0.107/0.184.
Gate 73/73 PASS (gate_metrics.json).

Proof eye-checked: contact.jpg (6 planets AFTER), sidebyside.jpg
(BEFORE top vs AFTER bottom, same camera/mode), proof video
854x480 24 frames 12fps orbit across 6 planets, noncanonical opt-in
still (pink ground/green sky, key C state only).

## Defects plain
- Mars head renders blue, profile view, small at proof camera
  (inherited decimated vertex-colour state, unchanged this wave).
- Kevin small/dark at clearing camera, static posed mesh in Godot.
- Water horizon band saturated per planet (violet/red/cyan), hard
  horizon line; Gerstner registry water, FFT NOT executed (no
  Vulkan ICD on VM), no realtime fps claimed (llvmpipe).
- Trees dark, ground texture repeats at distance, fern/grass
  bright yellow-green, rocks pale. Fog disabled: Compatibility
  depth fog mint-washed sky+ground (measured); atmosphere via
  HDRI sky + per-planet tint only this wave.
- Terrain3D packed PBR PNGs replaced: alpha-packed albedo rendered
  blue under sky ambient in a plain shader (measured); fresh
  unpacked CC0 PBR sets wired instead.
- Ground mesh winding was reversed in first build (backface-culled,
  blue water showed through); fixed and re-shot, gate re-run.

## Pack notes
pack = project source + shaders + planet registries + pull/decimate
scripts + manifests + gate/report/contact/sidebyside/proof frames +
MANIFEST.sha256. Excluded binaries (hashes in manifest, re-pull /
rebuild routes in registry): HDRI + source glTF bundles + decimated
prop GLBs + Kevin/Mars/tree GLBs + PBR jpgs (pull_assets.py +
decimate_props.py reproduce; Kevin/Mars/tree are held Dec 21
approved material). Contact/sidebyside/proof video landed as
base64 chunks (connector UTF-8 limit), decode = cat *.b64.* |
base64 -d.

Ranked next pulls: 1 GPU Forward+ FFT ocean + real fps + fog done
right; 2 Mars/Kevin colour + skeletal walk/talk in Godot;
3 water horizon/shore foam + storm volume look; 4 Sky3D-class
dynamic sky vs HDRI A/B on GPU; 5 clearcoat/glass material split
for house/vehicle scenes (So Real v15) when those scenes land.
