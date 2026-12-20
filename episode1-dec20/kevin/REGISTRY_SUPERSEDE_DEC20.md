# Kevin model registry — APPROVED / SUPERSEDED, Dec 20 2026

Owner verdict Dec 20 2026: Kevin trapezius/clavicle/neck-shoulder triangle
fix is GOOD. Save NEW Kevin only. Delete/supersede the broken-shoulder Kevin
version in repo/model registry; never use the old one again.

## APPROVED — the only Kevin to use from now on

- Pack: `~/workspace/god-molecule-kevin-trap-dec20/`
- Model: `static_v4/` (trap/clavicle/neck-shoulder weights fix)
  - `static_v4/skin.bin` sha256
    `478a6fe8ffd6a59502ede363d007f917f59cd7860d4b7c658b2b4797d35640f0`
  - `static_v4/cols.bin` sha256
    `0a21378b45e49934f609c6f04567bd263cc625611821a89328c9fb0c746965bb`
  - `static_v4/lv.bin` sha256
    `47c759ee2c61d2455113c814ecb4a03be6b8a86b4e04ad029f651349980e8fb8`
  - `static_v4/tri.bin` sha256
    `f9cba12071117210ddf1a32d883f5481f32c34d7c29a17a58248987f9215537d`
  - `static_v4/skin.json` sha256
    `f0e1350705d5eb3fa8c9319b2f4b3ca9eae0e2edca2ceb79e9bc1c333cdece07`
  - `static_v4/meta.txt` sha256
    `9ba3799c47ae657bf3a5a17e177057d223b2cd3af4fc8bbb6546e10503e4feab`
    (meta: `574428 3062889 1143459 367829 185099 840361`)
- Weights:
  - `kevin_body_weights_v4_trap.npy` sha256
    `74f837b27acdb9f8cdf9b647526d46a8a0c7988f719cedec0f59b50009b78846`
  - `kevin_head_weights_v4.npy` sha256
    `ff9813539c6278043953eb09aad1c425ef3043f04c853608ac8c4130127a8160`
- Proof owner approved:
  `~/workspace/your_files/god-molecule-kevin-trap-clavicle-closeup-dec20.mp4`
  sha256 `e23e2e5a01a1995fea1edecfc32f00de310c427ce69035dabedfbdfaa0f4dba0`
- Gate: `gate.json` in this pack (exact top-of-shoulder/clavicle/trapezius
  region; head-part stray Arm/Shoulder verts 384 -> 0).
- Status: **APPROVED. Build base for every Kevin scene from Dec 20 on.**

## SUPERSEDED — broken-shoulder Kevin, never use again

Immediate predecessor (the BEFORE in the approved closeup, episode scenes
still reference it until parent swaps in static_v4):

- `~/workspace/god-molecule-upgradeB2-dec20/static_v2/`
  - `static_v2/skin.bin` sha256
    `79b5e13ebf9dd0c0d1ddf8baaa46b29b79f3b9b0351da44181b5602f2560fd09`
  - `kevin_body_weights_v2.npy` sha256
    `1529d52c9f4d0c1dbe19b728985e9e74f17854487f44d8271aa42f0d844ae1df`
  - Status: **SUPERSEDED Dec 20. Delete from repo/model registry (parent
    lands deletion); do not render from it.**

Earlier broken-shoulder Kevin statics found in workspace packs (same meta
counts, older skin.bin — all superseded by static_v4, none to be used):

- `~/workspace/god-molecule-charfix-dec20/static_fixed/skin.bin` sha256
  `f16c5435a8ce242aabe3b0416a8f01cbdd9b1c873185001caae12cd9dc92afa9`
  (+ `kevin_body_weights_fixed.npy` sha256
  `9f210e96c786f0eb4fc2a64db67f1a468564cb6d2c6e1433718facc48cfcb4ee`)
- `~/workspace/god-molecule-ep1/upgrade-dec20/laneA/static-laneA/skin.bin`
  sha256 `d60e9bc535f3e8a4c135bcc0dfb2e3491b7bce0a170d30726af1fb6232741200`
- `~/workspace/god-molecule-promo-redo/work/static/skin.bin` sha256
  `085b16cbddd150153203e9f5a260cd3d870ed4f4fbf5d78d47f868c98f7b7e9b`
  (note: `god-molecule-gapA3d/render_gapA3d.py` renders from a `static`
  dir under its work path — parent must repoint episode renders to
  static_v4; Mars in that static is untouched by this verdict, only the
  Kevin weights in skin.bin are superseded)
- `~/workspace/god-molecule-wave5-work/static/skin.bin` sha256
  `205caf20d5f86b9bd01a75c63d917f0ff2effc7b0f0639163bf7e31f8cb643e5`

Registry docs checked: `god-molecule-charfix-dec20/repo/docs/APPROVAL_REGISTRY.md`
(Kevin rows there are voice lock only; no Kevin model row existed — this
file is the model registry entry), B2 pack `REPORT.md`/`MANIFEST.sha256`,
trap pack `REPORT.md`/`MANIFEST.sha256`.

## Parent landing actions (not done here, no files deleted outside this pack)

1. Land `static_v4` + weights + this file to repo main; add APPROVED row
   to `docs/APPROVAL_REGISTRY.md`.
2. Delete/supersede `static_v2` (and older statics above) in repo/model
   registry; repoint episode render scripts from old `static` dirs to
   `static_v4`.
3. Kevin voice lock (Kokoro am_michael) unchanged by this verdict.

## Safeguard checklist (owner order Dec 20: verify ALL fixed stuff before supersede)

Verified Dec 20 by direct binary comparison static_v2 (old) vs static_v4
(new) + proof render on static_v4. Nothing important lost:

| Item | Result |
|---|---|
| Geometry basis (574,428 verts) | IDENTICAL bytes v2=v4 |
| Vertex normals | IDENTICAL |
| Triangles `tri.bin`, colors `cols.bin`, levels `lv.bin`, `meta.txt` | IDENTICAL files |
| Shape keys / dials: 25 keys, 72,077 key verts, deltas | IDENTICAL (`keys`/`kidx`/`kdelta` sections byte-equal) |
| Kevin dials in `skin.json` | blink_R, blink_L, AA, OH, EE, MM, FV, smile — all present, file IDENTICAL |
| Mars dials | blink_L/R, AA, OH, EE, MM, smile, tongue_up/out, gnm_tongue_000-007 — present, unchanged |
| Rig bones | 65 total (Mars 12 + Kevin 53 incl. jaw, eye.L/R, head, neck), `rest_inv` IDENTICAL, parts table IDENTICAL |
| Rig source | `kevin_rig.npz` sha256 `005d92d1c94904ab0ebd6f962bdaef9a0d8d72919e2e1db6443b4a7b642b5efa`, `kevin_poses.json` sha256 `34e328a0c8580a72c45b3cda659d36b0342f0ddd1b6a04d576f34a06b450a275` — untouched |
| Only difference in skin.bin | weight tables (`woff`/`wbone`/`wval`): 873,597 -> 889,602 influences, the trap/clavicle fix |
| Body weights outside treatment band | 283,048 of 323,966 verts byte-identical to v2; 40,918 changed, all in neck-trap-clavicle band; weight sums 1.0 |
| Talk / lip-sync | AA/OH/EE/MM/FV keys + jaw bone exercised in safeguard proof video (below) |
| Blink | blink_L/R exercised in safeguard proof + approved closeup |
| Voice | Not stored in model; locked Kokoro `am_michael` speed 0.95, weights in repo `voice/kokoro/` (model sha256 `6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb`) — untouched by this change |
| Self-collision / stretch gate | gate.json: penetration max 0mm kept, exact-region stretch p99 down in all poses |

Safeguard proof (static_v4 face closeup, REST/smile -> AA -> OH -> EE ->
MM -> FV -> blink, jaw talk bob, labels burned in):
- `kevin-v4-safeguard-proof-dec20.mp4` (640x360, 12fps, 6.0s, decode OK) sha256 `2a9fbe33dd1fd74b39f9eb8ec4e99242239adb889cb4c295d4945798743a7035`
- `kevin-v4-safeguard-sheet-dec20.jpg` sha256 `f31f0e46404ab789ecd54110e89708ee2be20d50f5bdc90676e8434fc619a732` (eye-checked: AA teeth/jaw open, blink eyes closed; other visemes subtle at this scale — binary identity above is the decisive proof)
- Render script: `render_safeguard.py` in this pack.

Conclusion: safeguard PASS — supersede/delete old Kevin (parent lands).
