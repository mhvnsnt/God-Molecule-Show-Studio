# Mars Episode 1 owner recordings, exact transcript (Dec 19, 2026)

Sources: `God_molecule_mats_lines_16_improv_lines_12_38r7.wav` (148.16s, the
12 written lines improvised plus extra) and
`oh_God_my_back_mars_line_1_11_i5cx.wav` (50.24s, back scene).
Method: faster-whisper base int8 CPU, word timestamps, whole-file + chunked
passes cross-checked against the written list and silence-detected sentence
stops. Large-v3-turbo int8 held weights were attempted twice and OOM-killed
under multi-lane load; its partial back-scene segments agreed with base.
Cuts land only at actual sentence stops, mid-line pauses are kept whole,
full word tails kept (ideas lesson). Dry cuts in this folder, God Voice 2
mastered versions in `mastered/`, Rhubarb cues in `rhubarb/`, dialog text in
`dialog/`, word timings + hashes in `timings.json`.
Subtitles must be this exact text, dot dot dot ... for pauses, no em dash.

## Lines (17 units from the lines recording)

| # | File | Source cut | Dur | Exact words |
|---|---|---|---|---|
| 01 | mars_ep1_line01.wav | 0.69-2.69 | 2.00s | Ah, okay. |
| 02 | mars_ep1_line02.wav | 4.17-14.53 | 10.36s | Okay. Before anyone panics, this is still my face. |
| 03 | mars_ep1_line03.wav | 15.62-31.33 | 15.71s | I used to think consciousness was a room. Turns out the room has different rooms, and the rooms have weather systems. |
| 04 | mars_ep1_line04.wav | 33.83-35.89 | 2.06s | Oh, there's a climate in here. |
| 05 | mars_ep1_line05.wav | 38.00-48.07 | 10.07s | When I open my mouth, I'm not expressing myself. I'm doing construction. |
| 06 | mars_ep1_line06.wav | 51.76-57.52 | 5.76s | Do you see this? It's called infrastructure. |
| 07 | mars_ep1_line07.wav | 60.71-76.51 | 15.80s | This right here, this is what we call systems. I like to call this over here, architecture. Yes. |
| 08 | mars_ep1_line08.wav | 79.60-88.88 | 9.28s | Also, I might have swallowed a god named Kevin in 2019. We're still mapping out that district. |
| 09 | mars_ep1_line09.wav | 90.29-94.46 | 4.17s | He's the mayor of that area. He owns it. |
| 10 | mars_ep1_line10.wav | 98.63-103.24 | 4.61s | Yeah, that happens sometimes. |
| 11 | mars_ep1_line11.wav | 104.73-108.75 | 4.02s | This used to be a thought. |
| 12 | mars_ep1_line12.wav | 111.46-115.25 | 3.79s | We're over occupancy. |
| 13 | mars_ep1_line13.wav | 118.59-123.38 | 4.79s | If I'm the dreamer, the rent is still due. |
| 14 | mars_ep1_line14.wav | 123.92-126.51 | 2.59s | It's time to pay the price. |
| 15 | mars_ep1_line15.wav | 128.44-132.53 | 4.09s | Stop looking at me like that. You're furniture. |
| 16 | mars_ep1_line16.wav | 136.48-140.28 | 3.80s | Hey, Kevin. Chill out. |
| 17 | mars_ep1_line17.wav | 142.52-146.67 | 4.15s | This is God Molecule. |

Written-list mapping: written 1-2 = lines 01-02, written 3 = 03 (subdivisions
improvised to different rooms + weather systems), written 4 = 04, written 5 =
05 (zoning improvised to construction), written 6 = 06, written 7 = 08, written
8 = 10, optional thought/occupancy = 11-12, optional dreamer = 13, optional
stop looking = 15. Extra improvised units with no written line: 07 systems /
architecture, 09 mayor of that area, 14 pay the price, 16 Hey Kevin chill out,
17 This is God Molecule title line. Each extra needs its own new scene.

## Back scene

File `mars_back_scene.wav`, source cut 0.80-48.10, 47.30s, kept whole as one
scene. Opening 1.3-14.4s is groaning / nonverbal pain sounds, no intelligible
words on either Whisper pass, kept in the scene as performance. Then:

Oh shit, my fucking back. Oh God, I forgot I don't have a back. And I am God.
Fuck. Why does it feel like I have a fucking back? It never feels like anyone
else has my back. God damn it, it sucks.

## Uncertain words, owner ear check before subtitles lock

- Line 01: Whisper hears "Ah, okay." Written line was "Oh, hey." Flagged,
  not silently swapped.
- Line 08: Whisper hears "a god named Kevin" on both passes. Written line was
  "a guy named Kevin." Kept as heard, flagged.
- Line 13: Whisper hears "rain," written + context (pay the price) = "rent."
  Transcript uses rent, flagged.
- Back scene: Whisper hears "bag/bad" for "back" throughout. Owner file name
  and joke context = back. Transcript uses back, flagged.
- Back scene opening groans: no words recovered, kept whole, never cut early.

## Mastering applied

Dry cuts 48kHz pcm_s24le. Mastered `mastered/*_godvoice2.wav`: highpass 70Hz,
afftdn denoise nr=8, God Voice 2 parallel chain exactly as registered in repo
`voice/chains/chains.json` (dry front, octave-down 0.16, formant-down 0.10,
slapback/dotted delay, hall/cave reverb 55ms predelay wet widening, parallel
saturation 0.12, 2.5:1 bus compression, limiter 0.89), loudnorm I=-14 LUFS,
TP=-1.5. Kevin Kokoro am_michael untouched. Music/SFX registry:
`../REGISTRY_MUSIC_VOICES_SFX.md`.
