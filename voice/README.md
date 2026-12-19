# God Molecule voice — Kokoro-82M wired in (Dec 19, 2026)

Owner verdict Dec 19 03:21 CST: Kevin's previous voice "sounds too AI/robot,
bad prosody, not good voice weights." Order: more human, better free
industry-standard voice weights, wired into the repo so weights are never
re-downloaded over and over.

## Held before this wave
Only Piper `en_US-amy-medium` (So Real ep1 work folder) — the robot tier.
No Kokoro/F5/Chatterbox/StyleTTS2 weights were held in God Molecule/TRIPPEDD/
So Real. That is why the voice sounded robotic.

## Candidates evaluated (license / size / CPU / prosody)
| Model | License | Size | CPU here | Verdict |
|---|---|---|---|---|
| **Kokoro-82M v1.0 int8 ONNX** | Apache-2.0 weights+voices | 88MB model + 27MB voices (54 voices) | Yes, ONNX Runtime, ~30-80s/line under shared-CPU contention, faster uncontended | **WIRED — winner** |
| Chatterbox Nano/Turbo (Resemble) | MIT code+weights | 110M/350M, torch stack GBs | Nano CPU-capable but torch install heavy; retired Aug 2026, watermarked output | Next A/B candidate, not yet wired |
| F5-TTS | CC-BY-NC weights | ~1.2GB | Torch, voice-clone needs reference | Rejected for now: NC license + size |
| StyleTTS2 | MIT | torch stack | Setup-heavy; Kokoro is its descendant | Superseded by Kokoro |
| Dia / Orpheus | Apache | 1.6B/3B | Too heavy for this VM CPU | Rejected here |
| Piper | MIT | ~60MB/voice | Fast | Robot tier — fallback only, owner rejected |

## Weights stored once, in this repo (regular blobs, each under GitHub 100MB limit; LFS push route failed on sparse clone)
- `voice/kokoro/kokoro-v1.0.int8.onnx` 92,361,116 B
  sha256 `6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb`
- `voice/kokoro/voices-v1.0.bin` 28,214,398 B (54 voices)
  sha256 `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d`
- Source: github.com/thewh1teagle/kokoro-onnx release `model-files-v1.0`;
  model hexgrad/Kokoro-82M, Apache-2.0. Loader: `voice/speak.py`
  (pip: `kokoro-onnx soundfile`; weights resolve from this repo, no download).

## Voice registry (A/B rendered Dec 19, owner picks)
`voice/ab/god-molecule-voice-ab-kokoro-dec19.mp4` — 1 original robot,
2 Kevin `am_michael`, 3 Kevin `am_puck`, 4 Kevin `am_adam`,
5 Mars `bm_george`, 6 Mars `am_fenrir`, 7 Mars `am_onyx`.
Provisional defaults until owner verdict: Kevin `am_michael` speed 0.95,
Mars `am_fenrir` speed 0.90. Registry: `voice/voices.json`.

## Lip sync
Rhubarb cue file retimed to the new Kevin audio duration
(`assets/characters/kevin/face_rig/voice/kevin_line01_kokoro_rhubarb.json`,
same text, proportional retime — labelled retimed, not a fresh Rhubarb pass;
Rhubarb binary not held, download is a named next job).
