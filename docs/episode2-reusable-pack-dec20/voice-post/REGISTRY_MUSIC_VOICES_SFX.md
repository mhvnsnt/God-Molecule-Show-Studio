# God Molecule registry: music, voices, vocal chains, synthesizers, vocaloids, SFX

Created Dec 19, 2026 (owner recordings lane, Episode 1). One registry so no agent
re-asks or re-downloads. Status words are exact: HELD = file verified on this
machine, APPROVED = owner verdict, LOCKED = never regress without owner ear
pick, CANDIDATE = named route not yet pulled/wired, never present as held.
No passwords or credential values in this doc, ever.

## 1. Character voices

| Character | Voice | Status | Notes |
|---|---|---|---|
| Mars | Owner's own recorded voice | APPROVED, law | Never TTS, never replaced. Promo lines + layers speech + Ep1 lines in `lines/` (this lane). Kokoro `am_fenrir` was provisional placeholder only, superseded Dec 19. |
| Kevin | Kokoro-82M v1.0 int8 ONNX, `am_michael`, speed 0.95 | APPROVED + LOCKED Dec 19 | Owner: "That works don't regress his voice or voice weights." Weights stored once in repo `voice/kokoro/` (model sha256 `6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb`, voices sha256 `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d`, Apache-2.0). Loader `voice/speak.py`, registry `voice/voices.json`. Mars chains never touch Kevin. |
| Kevin alternates | Kokoro `am_puck`, `am_adam` | CANDIDATE only | A/B rendered Dec 19. Never swap in without owner ear pick. |
| Mars placeholder alternates | Kokoro `bm_george`, `am_onyx`, `am_fenrir` (0.90) | SUPERSEDED for Mars | Keep only as scratch/previz timing voices if a line is unrecorded; final Mars is always owner recording. |
| New / other characters | Owner-voiced first, AI second | LAW for casting | Owner records any character he wants in his own voice (same route as Mars: transcribe, cut at sentence stops, chain, Rhubarb). AI characters come from the Kokoro 54-voice bank first (weights already held, zero new download), owner picks by ear from an A/B before any voice locks. |
| AI voice candidates beyond Kokoro | Chatterbox Nano (MIT, next A/B), Piper (fallback only, owner rejected robot tier), F5-TTS (rejected: CC-BY-NC + size), Dia/Orpheus (rejected: too heavy for this VM) | CANDIDATE / REJECTED as marked | From repo `voice/README.md` evaluation Dec 19. Chatterbox A/B still owed; candidate only, never replaces Kevin. |

Ep1 Kevin locked line 01 (Kokoro `am_michael`): "Hey. Hi. I'm Kevin. I live
in here now. It's honestly not bad. The rent is zero and the view is mostly
thoughts."

## 2. Vocal chains (named, reusable, repo `voice/chains/chains.json`)

Law (owner Dec 19): every treatment is a named reusable chain, dry voice front,
actor tone/range preserved, FX in parallel layers behind/on top, never
overpowering intelligibility. No one-off unrecorded FX. New moment = new named
chain + A/B example in `voice/chains/examples/`.

| Chain | When | Recipe (summary, exact ffmpeg graph in chains.json) |
|---|---|---|
| GOD VOICE 1, Layers Cave Omniscient | Layers speech, inside/outside the mind, echoey wet cave | HPF70, afftdn denoise, de-ess, EQ, 3:1 compression, cave/hall multitap reverb 45ms predelay, loudnorm -14 LUFS, limiter -1.5 dBTP. Original convolution IR not saved; chains.json graph is the reproducible reconstruction. |
| GOD VOICE 2, Parallel Omniscient God | Promo/episode Mars omniscient moments, godlike + atmospheric | Dry front 1.0 + octave-down (rubberband pitch 0.5, LP900) 0.16 + formant-down (pitch 0.84) 0.10 + slapback 95ms / dotted delay 375ms throws + hall/cave reverb 55ms predelay, wet-only stereo widening + parallel tanh saturation 0.12, bus compressor 2.5:1, limiter 0.89. Applied to every Ep1 Mars line in `lines/mastered/` this lane. |
| underwater | Inside fluid / brain-ocean / molecular submersion | LP520, phaser, short echoes. |
| distorted | Fears entity, glitch, corrupted thought | Parallel bitcrush 9-bit + tanh, dry kept. |
| musical | Sung/chanted/mantra, synth-score blend | Detuned double-track chorus (+/-0.6 percent, 18/27ms) + dotted echo. |
| atmospheric | Space void, universe narration, dream | Long multitap echoes to 2.1s, wet stereo widening. |
| dramatic | Revelations, title lines, deepest fears | Octave-down 0.20 + hall, 3:1 bus compression. |

Word-tail gate (owner Dec 19, "ideas" lesson): edits never cut word endings,
pauses mid-line are performance, cuts land only at actual sentence stops with
full tails kept. Verify on the final file, not the edit alone.

## 3. Mixing / mastering standard (Mars owner recordings)

Applied this lane to Ep1 lines, same order every time:
1. Cut at sentence stops only, 0.25s head / 0.45s tail room kept, no pause
   trimming inside a line.
2. Clean: highpass 70Hz, afftdn denoise (light, nr=8), de-ess via dynamic EQ
   band cut is chain-dependent; keep owner tone first.
3. God Voice 2 parallel chain (above) for mastered versions; dry cuts kept
   alongside in `lines/` so assembly can re-chain.
4. Bus: compressor in chain, limiter 0.89 ceiling, loudnorm to -14 LUFS
   integrated / -1.5 dBTP for dialogue masters (promo v4 measured -15.2 LUFS
   with music bed; dialogue-only lines master hotter, music ducks under).
5. Music/SFX duck under voice by sidechain, voice always front. Bare
   voice-only promo was rejected Dec 19; scored is the standard.
6. Subtitles: dot dot dot ... for pauses, no em dash ever, no opaque
   subtitle strip, clean text with outline/shadow only.

## 4. Music

| Item | Status | Notes |
|---|---|---|
| Nosferatu synthwave score, `nosferatu-t01-opening-credits.mp3` | HELD + APPROVED for God Molecule promo | Cape Jones approved track: Nosferatu 1922 VHS-transfer synth score, 80s synth, futuristic dark cyberpunk trap / dramatic space Odyssey feel (owner words Dec 19). Cape-jones source `nosferatu-video5-20261101/nosferatu-t01-opening-credits.mp3`, matched in cape-jones `docs/research/EP01-NOSFERATU-SCORE-IDENTIFICATION.md`, soundtrack registry cape-jones `docs/soundtracks/SOUNDTRACKS.md`. Copy held at `~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3`. Promo v4 mix: bed ducked under Mars voice (sidechain), pink-noise space ambience low, fades, loudnorm -15.2 LUFS, TP -1.24. |
| Further Nosferatu / synth tracks (plural, owner approved set) | APPROVED set, verify per track | Pull exact track list from cape-jones SOUNDTRACKS.md before use; only t01 verified held in God Molecule folders this lane. Never claim a track held from the approval alone. |
| Score direction | LAW | Synthwave / 80s synth / dark cyberpunk trap / space Odyssey backing where it fits, ducked under dialogue, space sounds + transition noises + moment SFX on top, voice front. |

## 5. Synthesizers (score + SFX instruments)

None wired into the God Molecule repo yet. Free top-level routes to pull and
wire once (weights/presets stored once, license recorded here when landed),
in priority order for the Nosferatu synthwave sound:
1. Surge XT (free, open source, huge preset library, VST3/CLAP/LV2 + headless
   render routes) ... first pull for pads, basses, arps.
2. Vital (free tier wavetable, synthwave preset packs exist) ... check license
   tier before shipping renders.
3. Dexed (free DX7 FM) + OB-Xd (free Oberheim-style) + TAL-Noisemaker (free)
   ... 80s keys/pads/bass layer.
4. Cardinal / VCV Rack free modules ... modular space textures, generative
   ambience, transition risers.
5. DAW/render host: Reaper-style headless is not free; use Ardour (free) or
   ffmpeg/sox synthesis for beds until a host is wired. Record the exact host
   + preset + MIDI in the repo per cue so cues are reproducible.
Rule: a synth cue lands with preset file + MIDI + rendered wav + license note,
never a mystery bounce.

## 6. Vocaloids / singing voices

None held or wired yet. Routes, candidate only until owner ear pick:
1. OpenUtau (free, open source) + free UTAU/DiffSinger voicebanks ... the
   vocaloid-style route; check each voicebank license + character terms
   before any public use, record them here per bank.
2. DiffSinger (open source singing synthesis) via OpenUtau ... AI singing for
   musical-chain moments, owner-voiced reference preferred where possible.
3. Kokoro `musical` chain on owner/Kevin voice ... held today, no new
   download, first choice for chant/mantra before any vocaloid pull.
Commercial Vocaloid (Yamaha) voices are paid and character-licensed; never
collect or present as free. Any singing character gets an owner A/B pick and
a lock entry in section 1 before use in an episode.

## 7. SFX

| Item | Status | Notes |
|---|---|---|
| Space ambience bed | HELD method | Pink-noise space ambience low under score (promo v4). Reproducible with ffmpeg anoisesrc; record level + filter per cue. |
| Transition noises / whooshes / risers | ORDERED, build per beat | Owner Dec 19: space sounds, transition noises, moment SFX at beats. Synthesize (filtered noise sweeps, synth risers section 5) or generated SFX kept (Cape Jones precedent: generated SFX kept, generated voice out). |
| Moment hits (reveal, dive, molecule zoom) | ORDERED | Land each hit as named wav + cue sheet entry (scene, timecode, source/license) in repo `sfx/` when built. |
| Library SFX | CANDIDATE | Free libraries only with license recorded per file (e.g. Freesound CC0/CC-BY with attribution noted). Never present a library sound as held until the file + license are in the repo. |
| Foley / body sounds (back crack scene etc.) | BUILD | Owner line "oh god my back" scene: body/room foley under dry-forward Mars voice, God Voice 2 light or dry so the joke lands human first, omniscient layer after. |

## 8. Transcription + lip sync route (held)

- Whisper large-v3-turbo int8 via faster-whisper/CTranslate2, weights held
  once at `~/workspace/god-molecule-wave4d/work/models/turbo-int8/`
  (814MB, manifest+hash in repo `voice/transcription/`; base model also in
  HF cache for light CPU passes). Word timestamps always.
- Rhubarb Lip Sync 1.14.0 Linux held at
  `~/workspace/god-molecule-wave4d/work/rhubarb/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb`.
  Fresh Rhubarb pass per line with dialog text file; retimed cues are labelled
  retimed, never passed off as fresh.
- Kevin Kokoro audio gets fresh Rhubarb too; Mars owner audio retimes the rig
  to the recording, never the recording to placeholder timing.
