# God Molecule studio pipeline audit — Dec 23, 2026

Signed: Muse Fringe. Repo: `mhvnsnt/God-Molecule-Show-Studio`, main audited
Dec 23, 2026 (3,692 files, 1.54 GB stored). Episode 1 on YouTube
(https://youtu.be/S7nCM2DOVkI) untouched.

## Plain answer first

- The **recipes** are safe in the repo: edit scripts, timelines, subtitle
  files, scripts/storyboards, voice decisions, rigs/models (many via Git
  LFS), Godot project code, and 705 Python build/render scripts.
- The **finished episode videos and the source clips they are cut from are
  NOT in the repo.** All 36 local episode MP4s in `~/workspace/your_files`
  (1.41 GB) exist only on this machine. Zero of them are in repo main.
- So today: **neither episode can be re-opened, re-edited, or re-rendered
  from the repo alone.** From this machine, yes — every input was checked
  and exists locally. If this machine dies, the cuts survive only as
  recipes + YouTube (Ep1) and the Ep2 masters would be gone.
- The fix is one landing job, not a rebuild: upload the episode masters +
  source chunk clips (listed below, about 250 MB for the keepers) into the
  repo under Git LFS, in one batch. That job is ranked #1 below and needs
  no owner tap beyond the standing go-ahead — it just has not been done.

## What is where (per episode asset)

| Asset | In repo main | Local only (this machine) | Missing / not yet made |
|---|---|---|---|
| Ep1 posted cut (YouTube) | No (YouTube only) | Older assemblies in your_files | — |
| Ep1 coherent v2 master 4:14, 254.0s, 20.4 MB, sha256 `162148c7…e5fc` (PR #62) | Script + timeline doc + b1–b5.ass + manifest with hash | The MP4 itself: `your_files/god-molecule-ep1-coherent-v2-dec20.mp4` | — |
| Ep1 coherent v2 source clips (22 files, 91.6 MB: gapA3d 1–5, gapB3d clean video + audio, planets fly, gapC silent + audio) | 0 of 22 | All 22 exist: `your_files/`, `god-molecule-ep1/gapB/`, `god-molecule-gapC/` | — |
| Ep1 script/transcript/bible | Yes: `episode1-dec19/`, `docs/` | — | — |
| Ep1 Mars owner voice raw + mastered | Yes: `voice/mars/owner-lines/` (5 raw, 6 mastered WAV, EDL + SRT) | — | — |
| Ep2 script + storyboard (PR #96) | Yes: `docs/episodes/ep02-the-customer-is-always-right/` | — | Owner approval of draft still pending |
| Ep2 chunk 1 cut 72s (PR #113 pack) | build/assemble scripts, timeline.json, ep02-clean.ass, Kevin K2-01..05 WAV | Clean + cards MP4s in your_files | Mars M2-01..09 + waiter W2-01..04 recordings (owner, per PR #116) |
| Ep2 chunks 2–6 (72/72/72/72/50s) | build_chunks.py, timeline.json (full total 410.0s), chunk2–6 .ass, kevin_lines_rest.json | Chunk MP4s + Kevin K2-06..21 + chant WAV + 13 SFX WAV in `god-molecule-ep02-chunks-dec21/work/` | Mars M2-10..30 recordings |
| Ep2 full assembly 6:50, 410.01s | assemble_full.py (concat recipe) | `god-molecule-ep02-full-dec21-clean.mp4` 113.9 MB sha256 `3bd3a4ef…6b01`, cards version 101 MB | — |
| Ep2 3D v2 full (PR #114/#115) | rerender_3d.py, rerender_3d_v2.py, prop manifest, contact sheets, OFFICIAL_RIGS.md | `god-molecule-ep02-full-3d-v2-dec22-clean.mp4` 138.6 MB sha256 `259a7551…de2e8b` + per-chunk 3D MP4s | — |
| Ep2 raw plates the edit cuts from (static-raw, hair-raw, nextcut-raw, world-v4 plate, Nosferatu bed) | 0 of 5 | All 5 exist in their lane folders / your_files | — |
| Kevin voice (Kokoro am_michael 0.95) | Model weights in repo: `voice/kokoro/` (92 MB onnx + voices), K2-01..05 | K2-06..21 + chant WAV | — |
| Mars / Kevin / Peanut rigs + models | Yes, mixed: 39 .blend (27 are Git LFS pointers, 12 stored raw, 216.9 MB), 78 .glb (65 LFS pointers) | Lane folders hold the working copies | LFS download not re-verified in this audit |
| Godot world projects | 12 project.godot + scenes/scripts under `episode1-dec20/godot-*/`, `world/` | Same projects in lane folders | Addons (Terrain3D etc.) not in repo — see test below |
| Blender scenes | .blend files as above; no single episode .blend (episodes are ffmpeg edits of rendered chunks) | Lane folders | — |
| Subtitles | Yes: 13 .ass + 1 .srt, exact text, in the packs above | — | — |
| Music/SFX stems | Voice chains + examples in `voice/` | Ep2 SFX WAVs + Nosferatu MP3 local | — |

## The studio pipeline (how an episode actually gets made)

1. **Script/storyboard** — `docs/episodes/…` in repo. Ep2 draft pending
   owner approval; connective dialogue not canon until approved.
2. **Record voice** — Mars and waiter: owner records dry on phone, never
   TTS (PR #116, `episode1-dec20/ep02-voice-dec22/RECORDING_SHEET_EP02.md`).
   Kevin: Kokoro am_michael 0.95 from repo weights
   (`voice/kokoro/kokoro-v1.0.int8.onnx`), gen scripts
   `episode1-dec20/ep02-cut/src/gen_kevin.py`,
   `episode1-dec20/ep02-chunks/src/gen_kevin_rest.py`. God Voice chain in
   post; Ep1 stems in `voice/mars/owner-lines/`, `voice/chains/`.
3. **Rigs** — Mars floating head (restored rig
   `mars-restored-dec23/rig/mars_restored_rig_dec23.blend`, LFS 26 MB),
   Kevin static_v6_approved only, Peanut packs under `episode1-dec20/`
   and `production/`. Double Mars head is occasional-only, default one
   Mars (canon lock Dec 23).
4. **Scenes/render** — Blender 5.0.1 headless
   (`~/workspace/tools-blender/blender-5.0.1-linux-x64/blender -b …`,
   also 5.3.1 in `~/workspace/tools/`) renders character/world chunks;
   Godot 4.7.2 (`~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64`)
   holds the realtime world projects. Render scripts live beside each
   pack (207 render/build/assemble scripts in repo).
5. **Edit (ffmpeg)** — there is no GUI timeline project (no Premiere/
   Resolve/Kdenlive file). The timeline IS the Python script + JSON:
   Ep1 `episode1-dec20/coherent-v2/build_coherent_v2.py` +
   `TIMELINE_COHERENT_V2_DEC20.md`; Ep2
   `episode1-dec20/ep02-cut/src/build_ep02.py` +
   `episode1-dec20/ep02-chunks/src/build_chunks.py` + `timeline.json`
   (segment source, in-point, duration, framing per segment), then
   `assemble_full.py` concatenates chunk1 + chunks 2–6. Output standard:
   854x480, 24fps, H.264 + AAC, faststart.
6. **Subtitles** — exact .ass files beside each builder, burned in by
   ffmpeg `ass=` filter. No strip, no em dashes.
7. **Master** — clean MP4 (+ cards version for discovery) into
   `~/workspace/your_files/`. **This is the step that never lands in the
   repo** — masters stop at your_files.

Rebuild commands (from this machine, inputs local):
`python3 ~/workspace/god-molecule-ep1/coherent-v2/…` via repo copy
`episode1-dec20/coherent-v2/build_coherent_v2.py`;
Ep2: `build_ep02.py` → `build_chunks.py` → `assemble_full.py` in
`god-molecule-ep02-cut-dec21/work/` and `god-molecule-ep02-chunks-dec21/work/`
(repo copies under `episode1-dec20/ep02-cut/src/`, `…/ep02-chunks/src/`).
Scripts hard-code `~/workspace/…` paths, so a fresh machine needs the
same folder layout or a path edit.

## Tests run Dec 23 (proof, not claims)

- ffmpeg/ffprobe 9.1 present; 2s title-card test render from the Ep1
  filter recipe: OK (854x480, 2.000s).
- Blender 5.0.1 headless: OK (`BLENDER_HEADLESS_OK 5.0.1`).
- Godot 4.7.2.stable: binary OK, but opening
  `god-molecule-godot-realtime-dec21/project` headless FAILS on missing
  Terrain3D addon types — addons are fetched by `install_addons.sh`,
  not stored in repo. Godot projects do not open clean from repo alone.
- Timeline parse: Ep2 chunk timeline.json totals 72+72+72+72+50 with
  chunk1 = 410.0s; chunk1 timeline 72.0s. Masters probed: Ep1 v2
  254.0s, Ep2 full 410.01s, Ep2 3D v2 410.01s, all 854x480 24fps
  H.264/AAC, hashes above match the Ep1 manifest in repo.
- Input audit: Ep1 v2 needs 22 clip files — 22 exist local, 0 in repo.
  Ep2 raw plates 5/5 local, 0 in repo. Kevin K2-06..21: 16/16 local,
  0 in repo.
- Repo shape: 3,692 files / 1.54 GB; biggest areas tools/ 671 MB,
  world/ 225 MB, voice/ 252 MB, archive/ 195 MB. No README.md at repo
  root — nothing tells a new agent or the owner where episodes live.
  `.gitattributes` puts .blend/.glb/.mp4/.npz/.h5 on Git LFS, but many
  large files were uploaded raw through the API, so storage is mixed
  LFS-pointer and raw-blob; a plain `git clone` without git-lfs gets
  105 pointer files instead of real rigs/models/videos.

## Gaps ranked (fix order)

1. **Land the masters + source clips** (the hostage problem): Ep1 v2
   master + its 22 inputs (112 MB), Ep2 full clean + 3D v2 full +
   chunk MP4s + raw plates + Kevin K2-06..21/chant + SFX (about
   400 MB with chunks, 250 MB masters+plates only). One batch, Git LFS,
   manifest + hashes. Until this lands, episodes are one disk failure
   from recipe-only.
2. **Repo front door**: add root README + this pipeline map + machine
   registry (`docs/studio-pipeline-audit-dec23/studio_registry.json`,
   landed with this audit) so episode access is findable from a phone.
3. **Godot addons**: vendor or pin Terrain3D/Ocean/Sky3D versions in
   repo (or a lockfile + fetch script that is actually run in the gate),
   so projects open clean.
4. **Path portability**: builders hard-code `~/workspace/…`; add a
   `GM_ROOT` env override so a fresh clone rebuilds without surgery.
5. **LFS hygiene**: decide one rule (LFS for all .blend/.glb/.mp4) and
   verify an LFS pull of the Mars restored rig end to end; document
   `git lfs pull` in README.
6. **Voice slots**: Mars M2-01..30 + waiter W2-01..04 recordings are
   the only creative blocker for a voiced Ep2; slots/subtitles already
   timed, drop-in without picture re-edit.
7. **Quiet-window re-render**: Ep2 picture is approved-material edit;
   native24 re-render + Rhubarb lip-sync still owed (named in PR #113
   report), swaps under the same timeline.

## Fixes applied in this audit

- This map + `studio_registry.json` + audit script landed to repo main
  under `docs/studio-pipeline-audit-dec23/` via PR, AGENT_COMMS entry
  signed Muse Fringe, readback verified. No episode media moved or
  re-rendered; Ep1 YouTube untouched; nothing deleted.

Signed Muse Fringe.
