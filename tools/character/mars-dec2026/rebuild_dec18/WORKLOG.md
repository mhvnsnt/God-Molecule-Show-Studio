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

## Dec 18 round 1 — mouth and blink placed and checked automatically (no hand moves)

Coordinator relay (Dec 18): weekly limit reset; resume from where it stopped; same brief and rules.

### Rebuild proof
- `stepB_remesh` → 161,032 verts / 161,034 faces, volume 0.2569: identical to Dec 6.
- D2–D4 bake → basecolor bit-identical to Dec 6 (mean abs diff 0.0).
- `build_a_cuts.py` → log identical to the Dec 6 `build_a_log.json` (except run time).

### New steps (all in `scripts/`, run in this order with `bl.py`)
| Step | Script | What it does | Gate (fails closed) | Result |
|---|---|---|---|---|
| 2b | `build_b_auto.py` | Teeth, gums, tongue, mouth lining from the GNM donors, **solved** from the measured inner-lip frame: arch on the oral centreline, upper incisal edge on the lip-meet line, recess stepped back 1 mm at a time until the gate passes, scale shrinks 2 % only if 25 mm of recess cannot pass. Eyes: canon solid white glowing ellipsoids sized from each measured aperture. | **Inside gate**: every teeth/gum/tongue vertex inside the head (9-direction ray parity). Self-test: pushing the teeth 40 mm out must be caught (36 verts flagged). **Coverage gate**: 100 % of rays through the eye opening hit the eye. | PASS: GNM scale 2.85, recess 0 mm, eyes 100 % coverage |
| 3 | `build_c_rig.py` | Dec 6 rig (12 bones, jaw_open 15° + 45 mm slide, visemes AA/OH/EE/MM/smile). Only change: the eye-look check tracks the eye's front point (canon eyes have no iris). | jaw verify | chin drop 75 mm at jaw 100 % |
| 4 | `build_d_blink_closure.py` | Blink **built** from the measured aperture: lid margin (rim + inner wall) closes onto the straight line between the measured eye corners, upper lid laps over the lower, every moved vertex kept in front of the eyeball, skin follows with a smooth falloff. Replaces the hand amounts (24 mm / 8 mm), the hand eye moves (+4/+2 mm) and the hand lid rolls (8 mm). | **Blink gate**: 2,250 rays per eye from 6 camera angles (level, 20° below/above, 25° each side, 35° below). Closed: 0 rays see eye white; white must fall every frame. | PASS both eyes. White by frame L: 47 % → 34 % → 22 % → 9 % → 0 %; R: 47 % → 35 % → 22 % → 8 % → 0 %. Upper lid travels 18.5 / 16.3 mm, lower 10.3 / 8.3 mm |
| 5 | `build_e_lidskin.py` | **Root cause of "closed blink still shows white"**: the scan painted the eye whites onto the eyelid skin. With the eyeballs hidden, the closed lids still showed a white almond. Repaints the white texels around each aperture from the surrounding lid skin (OpenCV inpaint, 2,112 texels). Also found: the Dec 6 file **packs** the texture, so a texture saved to disk was silently ignored; the script unpacks, repaints, re-packs. | render check, eyeballs hidden: closed lids show skin | PASS (see `renders/05_eyes_closed.png`) |

`build_d_blink_auto.py` is the first attempt (scale the Dec 6 lid amounts): it could not seal the corners even at 2.3× travel, which is why the lids are now built from the aperture instead. Kept as the record.

Output: `MARS_proper_v2_auto.blend` (rest pose, all keys 0). Texture: `textures/proper_basecolor_2048_lidfix.png` (also packed in the .blend).

### Renders (`renders/`, Cycles 640×480, AgX, black void, eyes emission 5.0)
01 front, 02 three-quarter, 03/04/05 eyes open / half / closed, 06 mouth rest, 07 AA open, 08 OH, 09 EE, 10 front talking.

### Known gaps after round 1
- One lower front tooth stands up as a spike in the AA open shot; GNM lower incisor row needs the same inside/visibility check from the front camera.
- Closed lids bulge forward (12 mm clearance in front of the ball was the smallest that sealed every angle). Next: shrink the eye's depth so the lid can sit flatter.
- Lip sync from audio, the starfield world and the first scene are next.
