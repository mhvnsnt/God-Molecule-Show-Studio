# God Molecule Ep2 3D prop rerender: integration plan (Dec 22)

Goal: swap the flat cartoon prop overlays in the Dec 21 Ep2 chunks for
3D prop renders, under the exact same edit. Nothing else changes.

## Hard rule (owner, Dec 22): waiter + restaurant full 3D, no flat fallback

The waiter and the living restaurant must be full 3D throughout all
clips. Every waiter/restaurant overlay occurrence is replaced by a 3D
sequence; there is no flat fallback for these two in any segment.
`composite_props.py` enforces this in preflight, before rendering a
single frame: if any of the 18 occurrences below is uncovered by a 3D
PNG sequence, it exits with a HARD 3D GATE FAIL listing each gap.
`--allow-flat-fallback` cannot cover waiter/restaurant (proven by
`--selftest` and a live chunk3 gate demo). The render loop also strips
the waiter/restaurant flags before calling the original `overlays()`,
so flat waiter/restaurant pixels cannot reach a frame even if a
sequence later goes missing.

Restaurant occurrences (12): chunk2 seg9 (40.0-44.0s), seg10
(44.0-49.0), seg11 (49.0-52.4), seg13 (58.0-61.6), seg14
(61.6-67.0), seg15 (67.0-72.0); chunk3 seg1 (3.2-8.6), seg2
(8.6-12.8), seg3 (12.8-18.8), seg4 (18.8-25.8), seg5 (25.8-31.0);
chunk5 seg4 (24.2-31.2, the concept eats the restaurant, shrink
baked into the 3D sequence). Note chunk2 seg12 and chunk3 seg0/seg6
have no restaurant in the Dec 21 edit; this plan replaces every
existing occurrence and does not add new ones (adding presence would
be an edit change, owner call).

Waiter occurrences (6): chunk2 seg14, seg15; chunk3 seg0 (0.0-3.2,
Kevin framing, waiter alone), seg1, seg3, seg4. Same 3D vulture
waiter model, bow tie and I SERVE WHO WAITS duty text carried by the
3D prop, in every one. Restaurant breathing, blinking window eyes,
mouth sign and the chunk5 eaten shrink are baked into the 3D
sequences (fullframe mode), not re-applied by the compositor.

## What was inspected

- `god-molecule-ep02-cut-dec21/work/build_ep02.py`: chunk1 (Scenes
  1-2, 72s). Flat overlays: service bell (seg1, 3, 17, 18), forehead
  door glow (seg5), God Molecule title (seg4), double-head thought
  composite, fade. Kevin K2-01..05 Kokoro, Mars M2-01..09 silent.
- `god-molecule-ep02-chunks-dec21/work/build_chunks.py` (579 lines):
  chunks 2-6. All flat props are PIL branches inside `overlays()`
  (lines 199-270) driven by per-segment flags in `CHUNKS` (lines
  279-354): sandwich, glass, restaurant, paper, waiter, farm,
  concept, bell, door/window, void, thought, fades. Subtitles
  `SUBS`, Kevin placements `KEVIN`, SFX `SFX`, mix in `mix_chunk()`
  (ASS burn + adelay + loudnorm). `assemble_full.py` only concats
  chunk mp4s and adds discovery cards.
- Timelines verified: chunk1 72.0, chunks 2-5 72.0 each, chunk6
  50.0, full clean 410.0s (6:50), 854x480 native 24fps, delivered
  mp4 durations match exactly. ASS files have zero em/en dashes.
- 68 prop occurrences total: farm 13, restaurant 12, bell 10,
  concept 8, waiter 6, paper 5, window 5, glass 4, sandwich 3,
  door 2. Full list with times/frames/flags: `prop_manifest.json`
  (generated from the builders, not hand-copied).

## Exact integration points

1. Picture: re-render from the same source plates
   (static/hair/nextcut native24 raw + world-v4 ember), same crops
   (`CROPS`), same desert grade, same segment starts/durations,
   imported from the Dec 21 builders so timing cannot drift. The
   delivered mp4s cannot be used as plates (props are baked in).
2. Swap point is `overlays()` flag branches only. For each segment,
   replaced prop flags are stripped before calling the original
   `overlays()`, which still draws the retained layer: double Mars
   head thought-projection (feature, kept), void grade/stars, fades,
   chunk1 title, and optional effects (glass sparkle, door/window
   glow) unless 3D sequences are supplied for them. 3D prop layers
   then alpha-composite in the original z-order: door/window,
   sandwich, glass, restaurant, paper, waiter, farm, concept, bell,
   then fades re-applied over everything.
3. Audio + subtitles are not re-mixed. The delivered `.ass` is
   re-burned unchanged (hash + em dash gate in `mux()`) and the
   delivered chunk audio stream is copied verbatim (`-c:a copy`).
   That preserves by construction: Mars silent exact subtitle cards
   M2-01..30 (owner recording slots chunk1 M2-01..09, chunk2
   M2-10..16, chunk3 M2-17..20, chunk4 M2-21..25, chunk5
   M2-26..28, chunk6 M2-29..30; Mars never TTS), waiter W2-01..04
   silent cards, Kevin Kokoro am_michael 0.95 K2-01..21 + chant at
   their exact adelay positions, SFX, Nosferatu bed and loudnorm.
   When owner Mars recordings land, only the audio stream changes;
   picture/props do not need a re-render.
4. Title only: the only title text remains God Molecule (chunk1
   seg4; discovery cards are a separate assembly step). Diegetic
   text already in the cut (DESERT SANDWICH flag, UNAUTHORIZED
   EXISTENCE paper, I SERVE WHO WAITS) must be on the 3D props
   themselves. No new text, no em dashes anywhere.

## Prop sequence contract (what the 3D lane delivers)

```
props/<prop>/chunk<C>_seg<S>/frame_%04d.png   per-segment clip, or
props/<prop>/loop/frame_%04d.png              looping idle
props/<prop>/prop.json  {"mode":"fullframe"|"sprite","fps":24,"loop":bool}
```

- fullframe (preferred, required in spirit for waiter/restaurant):
  854x480 RGBA at 24fps, camera matched to the segment framing,
  anchor and all motion baked (sandwich assemble/bite, restaurant
  breathe/blink/eaten-shrink, farm rise, concept pulse, bell ring,
  paper slide-in, void bell float). Compositor applies no transform.
- sprite: cropped RGBA scaled into the flat anchor bbox in
  `prop_manifest.json` (`anchors_854x480`); motion still baked.
- Frame count must cover the segment (manifest lists exact frames
  per occurrence) unless loop=true. Per-segment clips win over loop.
- Caveats the 3D lane must bake, because they live inside other
  flat branches today: farm sequences must include fence, barn and
  the multiplied Kevin rows (and the small flag sandwich on chunk3
  seg13 / chunk4 seg0); concept sequences on chunk5 seg3 must
  include the eaten farm/sandwich shrink toward the mouth; window
  sequences (chunk4 seg5-10) must include the forehead glow and its
  mini service bell, or that glow stays a retained flat effect.
  Glass-teeth sparkle (chunk2 seg3/5/7, chunk6 seg1) likewise stays
  flat unless a glass sequence is supplied. None of these optional
  effects are waiter/restaurant, so the hard rule is unaffected.

## Rhubarb lip-sync feasibility

Feasible for cue generation, not as a paste-on. Verified Dec 22: the
held Rhubarb 1.14.0 binary
(`god-molecule-wave4c/work/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb`)
ran on Kevin K2-06 (Kokoro 24kHz wav converted to 16kHz mono, dialog
file supplied) and produced timed mouth cues for the 3.86s line in
27.8s wall. All 21 lines + chant (about 62s of audio) is roughly
7 minutes sequential, parallel per line. `rhubarb_kevin.py` generates
cues for every K2 line and maps A-H/X to the approved rig shape keys
(AA, OH, EE, MM, FV + jaw; C/E/H are nearest-key approximations,
named as such).

The blocker is application, not cues: Dec 21 Kevin is baked approved
performance plates (static_v6_approved in static/hair/nextcut raws),
so his mouth cannot be re-posed in the PIL composite, and pasting a
mouth would break the clean-model rule. Real lip-sync means
re-rendering Kevin segments in Blender/Godot from static_v6_approved
with the cue curves, matching the kevin/wide/nextwide crops and
desert grade, then using those renders as the plate for Kevin
speaking segments. That is a plate swap at the same integration
point (step 1), so it composes with the 3D prop swap and does not
touch audio, subtitles or timing. Mars stays silent regardless; when
owner Mars recordings land, the same Rhubarb route applies to the
Mars head rig.

## Run

```
python3 composite_props.py --selftest
python3 composite_props.py --manifest --preflight-only   # gate check
python3 composite_props.py --chunk 3 --props-dir props --out-dir out
python3 rhubarb_kevin.py K2-06                            # one line
```

Proven Dec 22: manifest generation (68 occurrences, 18 hard-3D),
selftest (composite + hard gate firing with flat fallback on),
chunk3 hard-gate demo listing all 9 uncovered waiter/restaurant
occurrences, and a 48-frame synthetic-prop render of chunk3 seg0
through the real plate decode/grade/composite path (854x480 24fps).
No deliverable art was rendered; synthetic test props live in /tmp.

## Ranked next steps

1. 3D lane delivers waiter + restaurant fullframe sequences for all
   18 occurrences first (hard rule, longest pole), then sandwich,
   concept, farm, bell, paper.
2. Composite chunk by chunk as sequences land; preflight + duration
   + ASS hash gates per chunk; contact sheets eye-checked against
   the Dec 21 cut side by side (upgrade must not look flatter).
3. Kevin Rhubarb re-render plate swap for speaking segments, then
   full 410s assembly from the six 3D chunks.
