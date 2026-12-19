# Chatterbox Nano — CANDIDATE ONLY (Dec 19, 2026 wave4c)

Kevin's voice is LOCKED: Kokoro `am_michael` speed 0.95, owner approved
2026-12-19 04:43 CST. Gate: `python3 voice/check_kevin_voice_gate.py`
(PASS before/after wave4c). Chatterbox is an ear-pick candidate only; it
never replaces Kevin's default without owner verdict.
Mars: owner recorded voice (Dec 19 04:56 CST) supersedes Mars TTS —
no Mars TTS candidate is generated or used.

## Candidate A/B video (wave4c)
`voice/ab/god-molecule-wave4c-voice-ab.mp4` (26.0s):
1. Kevin Kokoro `am_michael` 0.95 — APPROVED LOCKED
2. Kevin Kokoro `am_puck` — CANDIDATE ONLY (held alternate)
3. Mars Kokoro `am_fenrir` — SUPERSEDED by owner recorded voice
4. Kevin Chatterbox Nano — CANDIDATE card: weights download blocked by
   measured network rate Dec 19 (HF ~60–190 KB/s shared; ~1.94 GB needed).
   No Chatterbox audio is claimed in this cut.

## Chatterbox Nano pinned route (ready to run when bandwidth allows)
- ResembleAI Chatterbox-Nano, 110M, English, MIT code+weights, CPU,
  retired Aug 2026 (still public), PerTh-watermarked output.
- HF `ResembleAI/chatterbox-nano` revision
  `71ccd1d0081b430592cea481f4307e764e07bc64`. Needed files only:
  `t3_nano_v1.safetensors` 869,899,204 B, `s3gen_meanflow.safetensors`
  1,064,875,036 B, `ve.safetensors` 5,695,784 B, `conds.pt`, tokenizer
  files (~1.94 GB total; skip unused `s3gen.safetensors` 1.06 GB).
- Code: PyPI `chatterbox-tts` 0.1.7 is Turbo-only; Nano needs repo code
  (github.com/resemble-ai/chatterbox, `from_local(dir, device="cpu",
  nano=True)`), torch/torchaudio 2.6.0 CPU. Voice-clone prompt =
  approved `voice/ab/kevin_kokoro_am_michael.wav`, same Kevin line01 text.
- Weights NOT stored in this repo: full HF ~2.8 GB / needed ~1.94 GB is
  impractical under GitHub limits; manifest/hash-pinned route above.
  Kokoro weights stay stored once in `voice/kokoro/`, never swapped.

## Rhubarb fresh pass (wave4c, done)
Rhubarb Lip Sync 1.14.0 Linux (MIT, free), zip sha256
`a9a9074862cff47b2d59b8bf399a678a3b0b74f9452ad6ad94cb292913dd8667`.
Fresh dialog-hinted cues on approved am_michael audio:
`assets/characters/kevin/face_rig/voice/kevin_line01_kokoro_rhubarb_fresh.json`
(47 cues, replaces proportional retime for lip-sync; retime kept).
Kevin talking re-rendered from these cues (203f, 640x480, eye-checked;
mouth opening subtle under beard):
`assets/characters/kevin/face_rig/renders/kevin_line01_kokoro_fresh_rhubarb_talking.mp4`.
