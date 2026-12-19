# Chatterbox Nano — CANDIDATE ONLY (Dec 19, 2026 wave4c)

Kevin's voice is LOCKED: Kokoro `am_michael` speed 0.95, owner approved
2026-12-19 04:43 CST. Gate: `python3 voice/check_kevin_voice_gate.py`
(must PASS before/after any voice work). Chatterbox here is an ear-pick
candidate only; it never replaces Kevin's default without owner verdict.
Mars: owner recorded voice (Dec 19 04:56 CST) supersedes Mars TTS —
no Mars TTS candidate is generated or used.

## Candidate
- ResembleAI Chatterbox-Nano, 110M, English, MIT code+weights, CPU-capable,
  retired Aug 2026 (still public), PerTh-watermarked output.
- Loader: `pip install chatterbox-tts` (torch 2.6.0 CPU pinned),
  `ChatterboxTurboTTS.from_pretrained(device="cpu", nano=True)`,
  voice-clone prompt = approved `voice/ab/kevin_kokoro_am_michael.wav`,
  same Kevin line01 text as the Kokoro A/B.
- A/B video: `voice/ab/god-molecule-wave4c-voice-ab-chatterbox.mp4`
  (1 Kevin Kokoro APPROVED LOCKED, 2 Kevin Chatterbox Nano CANDIDATE,
  3 Mars Kokoro SUPERSEDED reference). Candidate wav:
  `voice/ab/kevin_chatterbox_nano.wav`.

## Weights storage decision (manifest route, not in-repo blobs)
Full HF Nano repo is ~2–2.8 GB including a ~1.06 GB unused decoder;
GGUF T3 quants (283–476 MB) still need the S3Gen companion. In-repo full
weights are impractical under GitHub per-file/repo limits, so weights are
NOT stored in this repo. Pinned route: HF `ResembleAI/chatterbox-nano`
via `chatterbox-tts` first-load cache; record revision + file hashes here
when a candidate is promoted by owner ear pick. Kokoro weights remain
stored once in `voice/kokoro/` and are never re-downloaded/swapped.

## Rhubarb fresh pass (wave4c)
Rhubarb Lip Sync 1.14.0 Linux (MIT, free), zip sha256
`a9a9074862cff47b2d59b8bf399a678a3b0b74f9452ad6ad94cb292913dd8667`.
Fresh dialog-hinted cues on approved am_michael audio:
`assets/characters/kevin/face_rig/voice/kevin_line01_kokoro_rhubarb_fresh.json`
(47 cues, replaces the proportional-retime file for lip-sync; retime kept).
Kevin talking re-rendered from these cues:
`assets/characters/kevin/face_rig/renders/kevin_line01_kokoro_fresh_rhubarb_talking.mp4`.
