# WORKLOG — Mars Dec 2026 push

## 2026-12-06 — Push all Mars face work to main (Git LFS)

- Owner go-ahead: tapped "Push everything, with LFS" in chat, Dec 6, 2026.
- Source: `workspace/god-molecule/stream2/derived/` (741 MB excl. `.blend1`),
  plus `stream2/*.py` method scripts, `STREAM2-PROGRESS.md`,
  `rigged_v1_dump.json`, `stream2/references/`, and
  `workspace/god-molecule/GOD-MOLECULE-STUDIO-PRODUCTION-SYSTEM.md`.
- Destination: `tools/character/mars-dec2026/` (mirrors `derived/`
  layout), `docs/GOD-MOLECULE-STUDIO-PRODUCTION-SYSTEM.md`, repo-root
  `.gitattributes` (LFS: `*.blend *.glb *.mp4 *.npz *.h5`).
- Commits are incremental (docs/text, then renders, then LFS binaries).
  Deletions in this push: none — additions only.
- Excluded: `.blend1`, `__pycache__`, `venv/`, Blender binary, `tmp/`,
  raw GNM donor files, MediaPipe `.task` model, commercial rips,
  `scene-001/` (separate decision, not in this push).
- Known limits (see `tools/character/mars-dec2026/README.md`): blink is a
  visual FAIL (white still shows when closed); hair clip is on the old
  blend, not `eyes_fixed`; a separate eyes/blink/hair redo job was
  ordered Dec 6, 2026 — its output will need a follow-up push.
