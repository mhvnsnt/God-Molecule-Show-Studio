# Approval Registry — God Molecule

Every character / concept / rig / cut version is tracked here as
**APPROVED**, **NOT APPROVED**, or **SUPERSEDED**, with date and the owner's
words. Nothing NOT APPROVED or SUPERSEDED may be used as a build base or
shown as canon. Merging a branch to `main` preserves the work; it does not
approve it. Approval is the owner's verdict only, recorded here.

| Date (CST) | Item | Verdict | Build base? | Owner words / basis |
|---|---|---|---|---|
| 2026-12-19 13:06 | Wave4D promo cut — `promo/god-molecule-wave4d-promo-dec19.mp4` (branch `muse/god-molecule-dec19-wave4d`, head `247dc91`) | **NOT APPROVED** — unapproved draft concept only | **No. Never canon, never a build base.** | Owner verdict Dec 19 13:06 CST (summary of his words): promo is NOT APPROVED — lazy fake-blink 2D cutout; keep it only as an unapproved draft concept, never canon/build base. Owner also said yes Dec 19 to merge promo + wave4a to main and keep going — merge preserves the draft and its voice/transcript/Rhubarb assets; it is not approval of the cut. |
| 2026-12-19 13:06 | Wave4A Mars rig route — `tools/character/wave4a-dec19/` + `MARS_proper_v2_auto.blend` updates (branch `muse/god-molecule-dec19-wave4a`, head `02efa9c`) | **BUILD BASE for the promo redo** (rig route, not a finished cut) | **Yes — this is the route the redo performs on.** | Owner direction Dec 19: merge wave4a to main and keep going; the promo redo performs on the real Mars rig (mouth corners/tongue/lid/dreads work in wave4A), under `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md`. Wave4A's own honest gates still stand (Kevin shirt GATE A FAIL; Mars gum slab remains) — build base does not mean finished. |
| 2026-12-19 04:42–04:43 | Kevin voice — Kokoro `am_michael`, speed 0.95 (`voice/voices.json`, weights in `voice/kokoro/`) | **APPROVED / LOCKED** | Yes — locked default | Owner: "That's works don't regress his voice or voice weights." Regression gate: `voice/check_kevin_voice_gate.py`. (Recorded here from `docs/DEVLOG_2026-12-19.md`.) |
| 2026-12-19 04:56–04:58 | Mars voice for promo lines L1–L4 — owner recorded lines (`voice/mars/owner-lines/`) | **APPROVED source** (voice/assets, not the promo cut) | Yes — audio/transcript/Rhubarb assets are the redo's input | Owner recorded Mars lines L1–L4; Mars voice = owner recorded voice, never TTS-replaced. The NOT APPROVED verdict above is on the wave4D cut's performance method, not on these recordings. |
| 2026-12-19 (redo, same day) | Promo REDO real-3D cut v1 — SUPERSEDED by v2 oral-rig fix below (owner defect Dec 19 14:07/14:17 CST: teeth/gums/tongue floated horizontally out of cheeks on head turns) | — `promo/PROMO-REDO-REAL3D-2026-12-19.md`, proof `god-molecule-promo-real3d-dec19.mp4` (854×480, 24fps, 119.45s) | **SUPERSEDED** — oral double-transform defect, do not show as proof | No | Redo performed on the real wave4A Mars rig (validated skinning, max 0.22mm vs Blender evaluated mesh; real lid blink, Rhubarb visemes + jaw driver, dread springs, look-around, Kevin real-rig beats) in the dive world, under `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md`. Wave4D cut above remains NOT APPROVED draft concept; this redo does not change that verdict. Kevin voice lock untouched; Mars owner voice. |

| 2026-12-19 (redo v2, same day) | Promo REDO real-3D cut v2 oral-rig fix — proof `god-molecule-promo-real3d-v2-dec19.mp4` (854x480, 24fps, 2867f, 119.46s, sha256 `3b6ce7c5ceb146e825dfab0637944c0524cdfe4b21c772aeb87298f900af2a43`), gate sheet `god-molecule-oral-gate-sheet-v2-dec19.jpg` | **PENDING OWNER VERDICT** — not approved until owner says so | No — pending verdict | Same lines/voice/world/performance as v1; single-deform-path oral fix (upper teeth/gums rigid head, lower teeth/gums/tongue rigid jaw=head+jaw-driver, sock blended). Oral gate PASS: 67 poses yaw -0.8..0.8/pitch -0.3..0.4/roll +-0.3/jaw 0-1, rigid-frame deviation 0.0001mm, cheek margins L145mm/R160mm both turn directions, zero cheek clip. Kevin voice lock (Kokoro am_michael) untouched; Mars owner voice. |

## Rules
- New verdicts get a row here the same session, with date (CST) and the
  owner's words. Do not paraphrase a verdict into a softer one.
- A NOT APPROVED item stays in the repo as a labeled draft concept (no
  deletion of owner/agent work) and is never presented as canon, proof of
  performance, or a base for new work.
- Superseding a version: mark the old row SUPERSEDED and add the new row;
  never silently overwrite history.
- 3D performance proof is judged under
  `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md`. A cut that fails that gate
  cannot be entered as APPROVED.

| 2026-12-19 15:03 | Promo v3 clean title — proof `god-molecule-promo-real3d-v3-dec19.mp4` sha256 `a9113b42cd554facc629da391722116e15bdeec3fd3c0f599bdecca1f617f84c` | **PENDING OWNER VERDICT** (v2 meta subtitle removed) | No — pending | Owner: remove production-conversation subtitle under title, breaks immersion, shows don't do that. No-meta-text gate PASS. Facial dials added Mars mesh. |

| 2026-12-19 19:53-19:59 | Promo v5 God Voice 2 — proof `god-molecule-promo-v5-godvoice2-dec19.mp4` | **SUPERSEDED by v6** — opaque black strip behind subtitles (owner did not ask for it, obstructs show) and "ideas" still cut: he hears I and D, no EAS, "these are my ID" then stops, then "you don't want to mess with those" | No | Owner correction Dec 19 19:59 CST: do exactly what he said, no added interpretation. Do not duck music, do not change any other sounds. Just put ideas back, let it play out. |
| 2026-12-19 19:53-19:59 | Promo v6 — proof `god-molecule-promo-v6-dec19.mp4` | **PENDING OWNER VERDICT** | No — pending | Two fixes only, everything else exact v5: (1) subtitle strip removed, clean text outline/shadow only, gate `promo/redo-real3d-dec19/subtitle_gate.py`; (2) missing EAS restored from raw line-2 16.39-16.66s (word ends 16.66s, not 16.39s as v5 fix claimed) through God Voice 2 at promo 37.30-37.72s, music and all other sounds untouched. God Voice 1/2 selectable presets verified on origin/main `voice/chains/chains.json`. |
