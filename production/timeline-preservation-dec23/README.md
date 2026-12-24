# God Molecule full timeline preservation pack (Dec 23, 2026)

Signed: Muse Fringe. Owner order: full timeline in repo, Ep1+Ep2
video/3D/rendering/engine editable studio, never lose it.

Start here. This folder is the map. It does not replace the episode
folders already in the repo; it ties them together in one place and
says plainly what is in the repo, what is still only on the local
disk, and how to reopen, edit and re-render each episode.

## Files in this pack

- `README.md` — this plain-language guide.
- `EPISODE_TIMELINE_REGISTRY.md` — Ep1 + Ep2 scenes/chunks, durations,
  dialogue, voice, rigs, worlds, render settings, builders, paths.
- `episode_timeline_registry.json` — same registry, machine-readable,
  with every subtitle cue and hash.
- `BIG_MEDIA_MANIFEST.json` — final videos, chunks, .blend/.glb rigs
  and audio stems: exact local path, bytes, sha256, ffprobe, plus
  Dec 24 release-asset name/download URL for every file.
- `MASTERS_RELEASE_MANIFEST.json` — Dec 24 masters batch: 121 actual
  master binaries landed as GitHub Release assets
  (masters-2026-12-24), every asset digest sha256 verified equal to
  local sha256. Binaries are release assets, not git blobs in main.
- `LOCAL_ONLY_MANIFEST.json` — the 107 timeline/edit/subtitle/script/
  builder text files, copied Dec 24 into `local-only-files/` below
  (owner plain yes Dec 24 00:23 CST, sha256 verified, 0 secrets).
- `local-only-files/` — those 107 files, workspace-relative structure
  preserved (god-molecule-ep1/, god-molecule-ep02-*/, proactivity/).
- `MANIFEST.sha256` — hashes of this pack's own files.

## Canon locks (do not break when editing)

- Mars is a floating head, no body ever.
- Double Mars head is a feature, occasional only (owner Dec 23 21:51
  CST). Default is ONE Mars.
- Square crops permanently banned. Clean alpha only. Mars corner =
  circular faded gradient/ombre, distant.
- Exact subtitles, no em dash, outline text only, no strip/box.
  Title card says only "God Molecule".
- Mars voice = owner recordings only, never TTS. Kevin = Kokoro
  `am_michael` locked (Ep2 speed 0.95). Waiter = owner records.
- Episode 1 posted on YouTube (https://youtu.be/S7nCM2DOVkI) stays
  untouched. Upgrades go in new cuts, never over the posted cut.

## Episode 1: how to reopen / edit / re-render

Editable assembly of record: coherent v2, 254.0s (4:14), 854x480,
24fps, H.264 crf27 maxrate 900k + AAC 96k, faststart.
Local final: `~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4`
sha256 `162148c71123d9a4be6581e4f16120f6f22c1eeacc5005d4bd1d9db79b16e5fc`
(matches repo `episode1-dec20/coherent-v2/MANIFEST.txt`).

In repo: `episode1-dec20/coherent-v2/` — timeline doc, builder
`build_coherent_v2.py`, corrected subtitles `b1.ass`..`b5.ass`,
systems registry. Full segment table (15 segments, starts/durations/
lines) is in the registry and in
`episode1-dec20/coherent-v2/TIMELINE_COHERENT_V2_DEC20.md`.

Re-render (needs the local chunk media restored first, see
BIG_MEDIA_MANIFEST.json; the builder alone cannot invent the chunks):

```bash
# check the final you have is the right file
sha256sum ~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 \
  ~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4
# rebuild the assembly from restored chunks (repo builder)
python3 episode1-dec20/coherent-v2/build_coherent_v2.py
```

Edit rule: whole cuts only, trimmed at cut boundaries, every line
once in script order, Kevin answers right after Mars introduces him.
Audio/God Voice/music already inside chunks, no re-mix in coherent v2.

## Episode 2: how to reopen / edit / re-render

THE CUSTOMER IS ALWAYS RIGHT. Picture built: 6 chunks, 72x5+50 =
410s (6:50), 854x480 native 24fps. Current version = 3D v2
(PR #113 full, #114 flat-to-3D, #115 v2 square-crop/layering fix).
Local final v2: `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4`
410.01s, with all six v2 chunks. Newer v3 jitterfix candidate
(PR #144, NOT owner-approved): `god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4`
410s + chunk1/2/3/5/6 v3 (chunk4 unchanged v2). Both fulls and all
chunks landed Dec 24 as release assets, see MASTERS_RELEASE_MANIFEST.json.

In repo: script + storyboard
`docs/episodes/ep02-the-customer-is-always-right/`, chunk timelines
and subtitles `episode1-dec20/ep02-cut/` + `episode1-dec20/ep02-chunks/`,
3D builders `episode1-dec20/ep02-3d-dec22/` +
`episode1-dec20/ep02-3d-v2-dec22/` (incl. `gate_no_square_crop.py`,
OFFICIAL_RIGS.md), voice `episode1-dec20/ep02-voice-dec22/`.

Voice state, plain: Kevin K2-01..21 + chant done (Kokoro). Mars
M2-01..30 and waiter W2-01..04 are silent exact subtitle slots;
owner records them (chunk 1 M2-01..09 + waiter first), dry, God
Voice in post, drop into existing slots, no picture re-edit.
Script is a draft pending owner approval; connective dialogue is
not canon until he approves.

Re-render (needs local prop .blend/.glb + media restored, hashed in
BIG_MEDIA_MANIFEST.json; props were Blender 4.0.2 headless, Eevee,
AgX, 48-frame alpha loops):

```bash
python3 episode1-dec20/ep02-chunks/src/build_chunks.py
python3 episode1-dec20/ep02-3d-v2-dec22/rerender_3d_v2.py
python3 episode1-dec20/ep02-3d-v2-dec22/gate_no_square_crop.py
# join chunks without re-encoding picture (example, check list first)
ffmpeg -f concat -safe 0 -i chunk-list.txt -c copy ep02-full.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ep02-full.mp4
# open a prop rig in Blender (example: official waiter)
blender ~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.blend
```

Godot world/studio projects already in repo:
`episode1-dec20/godot-realtime/`, `godot-world/`, `godot-world-v2/`,
`godot-physics/`, `godot-kevin-mars/` (project.godot + main.tscn +
main.gd each). Open with Godot 4: `godot --path <project folder>`.
Note: VM has no Vulkan, FFT ocean did not execute there; Gerstner
fallback was the proof. Do not claim realtime fps from that proof.

## What is where (short version)

In repo already (verified on origin/main tree before this pack):
Ep1 coherent-v2 timeline/builder/subtitles/manifest, Ep2 script/
storyboard/timelines/subtitles/builders/gate/official-rigs registry,
Kevin K2-01..05 wavs, voice registries/recording sheets, Godot
projects, world/rig registries. This pack adds the unified registry,
manifests and this guide on top.

Landed Dec 24 (owner plain yes): the 107 small text files are now in
`local-only-files/` in this pack, and 121 master binaries (all
final/chunk videos incl. Ep2 v3, Ep2 prop .blend/.glb rigs,
Cape/Pantera cameo GLBs, curves .npz, all 76 audio stems) are GitHub
Release assets under tag masters-2026-12-24, digest-verified.
Restore = download asset, sha256sum against MASTERS_RELEASE_MANIFEST.json.

## Honest gaps, ranked

1. CLOSED Dec 24: owner plain yes Dec 24 00:23 CST, 107/107 files
   copied into local-only-files/, merged, origin/main readback.
2. CLOSED Dec 24 for the listed masters: 121 binaries landed as
   release assets masters-2026-12-24, digest-verified. They are not
   git blobs in main (Ep2 fulls exceed the 100MB git limit); repo +
   release together hold everything listed. Source plates/inputs
   beyond the BIG_MEDIA list were not in this batch.
3. Ep2 Mars + waiter recordings do not exist yet. Ep2 is
   picture-complete, not fully voiced.
4. Which local file is byte-identical to the posted YouTube Ep1
   upload is not proven in repo records. Coherent v2 matches its
   repo manifest hash; the posted cut stays untouched either way.
5. Kevin Rhubarb phoneme lip plate and farm chant mouth/arms still
   owed; a pre-existing square inset in the nextcut plate is named
   in the v2 report.

Signed Muse Fringe.
