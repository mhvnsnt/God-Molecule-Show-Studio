# God Molecule full timeline in repo — preservation pack Dec 23, 2026

Signed Muse Fringe.

Landed: PR #142 https://github.com/mhvnsnt/God-Molecule-Show-Studio/pull/142 merged, origin/main `c991cebc4c4eff62fc696f82141c31661914cbf7`, pack `production/timeline-preservation-dec23/` (6 files, each read back on origin/main with matching blob sha/size), AGENT_COMMS.md entry signed Muse Fringe. Ep1 posted YouTube untouched. Disk was 61% at start.

## Now in repo (this pack, verified readback)

- `production/timeline-preservation-dec23/README.md` — plain reopen/edit/re-render guide (ffmpeg/Blender/Godot commands, canon locks, gaps).
- `production/timeline-preservation-dec23/EPISODE_TIMELINE_REGISTRY.md` + `episode_timeline_registry.json` — Ep1 coherent v2 254.0s, 15 segments with starts/durations/lines, Mars dialogue 01-17 + back scene, b1-b5 subtitle cues; Ep2 72x5+50=410s, 6 chunks scenes/Mars lines, all chunk subtitle cues; voice, rigs, worlds, render settings, repo builders/paths, rebuild commands.
- `production/timeline-preservation-dec23/BIG_MEDIA_MANIFEST.json` — big media hashes/paths/ffprobe (below).
- `production/timeline-preservation-dec23/LOCAL_ONLY_MANIFEST.json` — 107 local-only small text files, hashes/paths (not copied, gap 1).
- `production/timeline-preservation-dec23/MANIFEST.sha256`.

## Already in repo before this pack (verified in origin/main tree, 3,692 blobs)
- Ep1: `episode1-dec20/coherent-v2/` timeline, `build_coherent_v2.py`, `b1.ass`..`b5.ass`, MANIFEST.txt (coherent v2 sha256 matches local final), systems registry.
- Ep2: script+storyboard `docs/episodes/ep02-the-customer-is-always-right/`, timelines/subtitles/builders in `episode1-dec20/ep02-cut/` + `ep02-chunks/`, 3D builders/gate/OFFICIAL_RIGS in `ep02-3d-dec22/` + `ep02-3d-v2-dec22/`, voice registry/recording sheet, Kevin K2-01..05 wavs.
- Studio/engine: Godot projects `episode1-dec20/godot-realtime|godot-world|godot-world-v2|godot-physics|godot-kevin-mars/`, world/rig registries. VM no Vulkan: FFT ocean not executed, Gerstner fallback proof, no realtime fps claimed.

## Local-only big media (NOT in repo, hashed)

- `~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4` 20428788 bytes sha256 `162148c71123d9a4be6581e4f16120f6f22c1eeacc5005d4bd1d9db79b16e5fc`
- `~/workspace/your_files/god-molecule-ep1-gap-complete-dec19.mp4` 20877035 bytes sha256 `5129a9578f1f6a0c893e9da76b6c129c1181d5264ab7d0e61c4423a522c07375`
- `~/workspace/your_files/god-molecule-ep1-quality-wave-dec20.mp4` 30304398 bytes sha256 `8ae64920e72c08b3a834689c6b794183bb9cbd42808aa23b76cabae771993ecf`
- `~/workspace/your_files/god-molecule-ep1-character-fix-wave-dec20.mp4` 27551364 bytes sha256 `ea21667450a8627e3b1c69861b2ec123acb3079e5ffdbff1ca8513f8baa41dc4`
- `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4` 138632328 bytes sha256 `259a7551efc41e6b6ed2b862c32306fa7537e93364e0e8fb96fecf8875de2e8b`
- `~/workspace/your_files/god-molecule-ep02-full-3d-dec22-clean.mp4` 134181731 bytes sha256 `3b39b5c43c087552ddc34b2300f7abd9167fb77be70526580f37b5a53cc3be78`
- `~/workspace/your_files/god-molecule-ep02-full-dec21-clean.mp4` 113879355 bytes sha256 `3bd3a4ef94a78636e226c84076d96df09f811f22d77224b952ed6d70e1fd6b01`
- `~/workspace/your_files/god-molecule-ep02-full-dec21-cards.mp4` 105872061 bytes sha256 `752af68c73d9fb657d9f3e22a9081f27384847fbfc143d925c79e75c768f6ff6`
- `~/workspace/your_files/god-molecule-ep02-cut-dec21-clean.mp4` 20479626 bytes sha256 `68820a8a960b93458654eadeba18c675bd97c8acd09997f11179ec5a830f235c`
- `~/workspace/your_files/god-molecule-ep02-chunk1-3d-v2-dec22.mp4` 25361905 bytes sha256 `26d92bb0c23a2f2dff4e87c40e46afa7d4ff642db3fb946860717ebf443ca0f9`
- `~/workspace/your_files/god-molecule-ep02-chunk2-3d-v2-dec22.mp4` 23100242 bytes sha256 `ebb47c6eef1f03629494436cebd1959c88b6e4ee0ce7d388403aeb194df2f249`
- `~/workspace/your_files/god-molecule-ep02-chunk3-3d-v2-dec22.mp4` 28308933 bytes sha256 `dc9ef7a8a15bfd051dd043a5484e41c26ccdebd25699bc167d469b379bd0a3a2`
- `~/workspace/your_files/god-molecule-ep02-chunk4-3d-v2-dec22.mp4` 23117939 bytes sha256 `edfbb1ba1505cb10904d83102394449b12ca2cc6f1ff6d2537afb64338f83f50`
- `~/workspace/your_files/god-molecule-ep02-chunk5-3d-v2-dec22.mp4` 30062966 bytes sha256 `b0f6b67b37dd428fa1a4cb08a8e9d67123767cd39e10fbb814274e0aa325a652`
- `~/workspace/your_files/god-molecule-ep02-chunk6-3d-v2-dec22.mp4` 8684452 bytes sha256 `5a8b4d17e694ac62f67728e4e1968a17d5645f7b5bd845f0dd08978a3eb9b24c`
- `~/workspace/your_files/god-molecule-ep02-chunk2-dec21.mp4` 20460927 bytes sha256 `1ec3ebe107644db62037dd087509ba09f666be52c1aaa3ef5b830f76fc05a47a`
- `~/workspace/your_files/god-molecule-ep02-chunk3-dec21.mp4` 23651154 bytes sha256 `6f8a2990a2d9ab41b1394df6395c4635e976e63b90815d76e8439c0c8bc49435`
- `~/workspace/your_files/god-molecule-ep02-chunk4-dec21.mp4` 22320363 bytes sha256 `6bd804e2e7e688f09ed43acfeb3be97cc6618a67f03419ebbed4f5fc8ce54428`
- `~/workspace/your_files/god-molecule-ep02-chunk5-dec21.mp4` 29368387 bytes sha256 `e474dd3ede9b2e7e98ba9b704567273ebccba80f09c2b5d671c5b13429653978`
- `~/workspace/your_files/god-molecule-ep02-chunk6-dec21.mp4` 8130353 bytes sha256 `2d7809011013c433750bab6832cb61f8d7620586f99f61af5e201538ddbfe007`

Blends/GLBs local-only:
- `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.blend` 5109252 bytes sha256 `aa7fc7eabad924faf1f473906c87ad736d2da33251f6e00772e484edba1ff406`
- `~/workspace/god-molecule-ep02-3d-dec22/props/ep02-props-master.blend` 39652120 bytes sha256 `dbfbdc2ad9ab53937485d720d43ef4518f10825cc08037d1916960b6431ae181`
- `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.blend` 17086544 bytes sha256 `0de7b61010a58f6ba4b96c61cd18ed00e1e336a9a5162a296496ce425733cc19`
- `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.blend` 5651772 bytes sha256 `5d8d61fc297203c7a2059010fdbc96b6f6639208dc7bf3914c35d85ebc477b4e`
- `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.blend` 11090312 bytes sha256 `e575d9caf46f1eebe7b1f5f32374812ce6eb0c053ddf8529b0662f7e522a81ce`
- `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.blend` 8426208 bytes sha256 `88a95b291b7934cc41b3619140af67c370d3f4cb005ae1a429f3f24f088d8f1c`
- `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.blend` 4144500 bytes sha256 `1f2e60e5f6885b32f09519cbd3ace490fedf86efa7a47f59bcdbddb634c54ea1`
- `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.blend` 9346340 bytes sha256 `ce725a19d21816b825eabd0a9ae8a9735acc0b64a8e13bc2b7b1ea614c4631ab`
- `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.glb` 565072 bytes sha256 `2e0513cdecc8b4abd0b7cfc1d625992acd947c756407a1178df76325a864163e`
- `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.glb` 6077028 bytes sha256 `b65f68b1beda0c91dad8661c4fdde64501fd660fcf15bdf76f6bcffd5c50b694`
- `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.glb` 869976 bytes sha256 `be8ee0dc16ac6402b6c7bb21cece13b33cf158da21b96b68286362851e9a6a4d`
- `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.glb` 3794324 bytes sha256 `b4fb3fa839b3339ec80ec0c072e3c37628506c3b6eb81dbc744669204aef30c2`
- `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.glb` 1670956 bytes sha256 `aa79d34cfe372538dab95481c962d2064d22c75d372f4c3bca55af679aef0d10`
- `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.glb` 200224 bytes sha256 `6590b4d0efcb6da13f3779cad2e733582cb6698a588567917fab071b886c65fe`
- `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.glb` 1921388 bytes sha256 `4ba9746249a648c780880d62ed17ca9e24f2ca69c43b3e45e8d026db781ffc74`
- `~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb` 48276016 bytes sha256 `1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd`
- `~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb` 10065072 bytes sha256 `4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a`
- `~/workspace/god-molecule-ep1/fixed/curves_ep1.npz` 441032 bytes sha256 `fb9fceaab47e667f187e55039136a885acbc42e3e11c5668c272a14959cea819`
- `~/workspace/god-molecule-ep1/fixed/curves_trim.npz` 165034 bytes sha256 `52ecf6f0ef2ad16555c229cdd08a38f37ddcb6b0f567706181dd8d23c72bc053`

Audio stems local: 76 files, 134224666 bytes, each hashed in BIG_MEDIA_MANIFEST.json (Ep1 Mars wavs, Kevin K2-06..21+chant, SFX).

## Honest gaps ranked

1. 107 local-only timeline/edit/subtitle/script/builder text files (hashes in LOCAL_ONLY_MANIFEST.json) were NOT copied into repo in this pack: an execution-risk check on the inventory output prohibited copying/moving that content into a repository without owner plain yes. They remain local-only; content is at risk if disk is lost. Next: owner yes, then copy batched and verify origin/main.
2. Final/chunk videos, prop .blend/.glb, Kevin K2-06..21 wavs, SFX and Ep1 Mars wavs are local-only big media (hashes+paths in manifests), not in repo. Repo alone cannot re-render bit-identical episodes without restoring them or rebuilding from repo builders + re-pulled assets.
3. Ep2 Mars M2-01..30 and waiter W2-01..04 recordings do not exist yet (owner records); Ep2 is picture-complete with silent subtitle slots, not fully voiced.
4. Which local file is byte-identical to the posted YouTube Ep1 upload is not proven in repo records; coherent v2 hash matches its repo MANIFEST.txt, posted cut stays untouched either way.
5. Kevin Rhubarb phoneme lip plate and farm chant mouth/arms still owed (REMAINING_BATCHES.md); nextcut plate square inset pre-existing defect named in v2 report.

## Ranked next
1. Owner plain yes to copy the 107 local-only text files into repo (386,323 bytes total), then batched land + origin/main verify — this closes the only content-loss risk for timelines/builders.
2. Chunk/base64 or release-asset route for finals + prop blends if owner wants binaries themselves in repo; until then hashes+rebuild only, never claim binary in repo.
3. Owner records Mars M2-01..09 + waiter W2-01..04, then remaining Mars chunks; drop into existing slots.
4. Kevin Rhubarb lip plate + farm chant animation, then final Ep2 assembly/cards and owner verdict.

Signed Muse Fringe.
