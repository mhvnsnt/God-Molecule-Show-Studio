# Mars rebuild — blink + mouth cavity auto-placement (Dec 15–18, 2026)

## Owner's words (verbatim, God Molecule channel, Dec 14, 2026)
> Alright, what we need to do is start getting the world and the model built. We were getting the mouth cavity and the blinking working, and the ways to like accurately place that so I don't have to keep measuring and moving it.

> Like we need to get all the models blinking and talking and the mouth cavities and stuff corrected, so, and then the world around them built and stuff, so we can get the scenes done and the different scenes built in different settings and environments and interactions and effects and stuff.

> It's time  (Dec 15, 2026)

## What was found (searched before saying anything is missing)
- **All 34 Git LFS binaries of the Dec 6 push are NOT on GitHub's LFS server** (`git lfs fetch --all` → 404 "Object does not exist on the server" for every one: MARS_proper_v2*.blend/.glb, MARS_LOD2_mouth_v3c.blend, oral_donor.npz, the proof .mp4s). The pointers were committed, the objects were never uploaded. The PNG renders, JSON measurements, METHOD docs and every build script ARE in git.
- Searched: this repo (all branches + LFS), `God-molecule-production-stage` (no Mars binaries), `TRIPPEDD-Production-studios-` branches. Found the real binaries on `TRIPPEDD-Production-studios-` branch `rocket/god-molecule-control-plane` (plain git, not LFS):
  - `assets/source_models/MARS_source.glb` — 61,846,048 bytes, sha256 `e317d06a…d0fff1` = **exactly the Tripo source the Dec 6 rebuild started from** (matches `MARS_LOD2.manifest.json`).
  - `assets/rigs/MARS_FACE.blend` — Sept rig, 27,865-vert head, 9 bones, ~90 FACS/viseme keys, GNM teeth/tongue. Probe render (`sept_MARS_FACE_probe_sheet.png`): blink tears the lid into shards on one eye and does nothing visible on the other; jaw open makes spikes. **Not usable as the show rig.**
  - `assets/donor/gnm_oral/*.npz` + `assets/donor/gnm_eyes/*.npz` — Google GNM (Apache-2.0) teeth, gums, tongue (+32 tongue expressions), mouth sock, eyeballs, lashes, already in Mars world space.
- Google GNM `gnm_head.npz` itself is served only from huggingface.co, which this build machine cannot reach; the rocket-branch donors replace it.

## Plan (Finish First Law)
Rebuild the Dec 6 head from the identical source with the Dec 6 scripts (they are deterministic: voxel remesh 0.0055 → bake → cuts → oral fit → rig), then replace hand measuring with automatic placement gates:
1. Mouth cavity: solve placement of teeth/gums/tongue/sock from the measured inner-lip loop (oral centerline, recess behind the lip plane, vertical centring), fail-closed protrusion gate.
2. Blink: render-measured gate — white eye pixels inside the measured almond at blink 1.0 must be ~0, lid line travel measured per frame; lid travel solved automatically until the gate passes.
3. Talking: viseme set driven from audio.
4. Starfield world + first scene, rendered clip.

## Tooling on this machine
Blender 5.2.4 LTS as the `bpy` Python module (pip, same version as Dec 6). `bl.py` runs a Blender CLI script under the module.
