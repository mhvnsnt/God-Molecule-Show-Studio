# God Molecule dev log — Dec 19, 2026 (owner orders verbatim + wave state)

## Owner orders (verbatim intent, Dec 19 00:20–00:42 CST)
- "why didn't you show me that as a video? Why didn't you send me that as a video? And also, how can we improve the quality of the world and the setting and everything? Like, make it higher quality, give it more lighting, more reflections, more surfaces, like real, like water stuff. Can you pull in stuff from GTA 6, like the physics, the water, the lighting, all that stuff, the weather, the trees, the dirt, the grass, the ground, the mud, the water, everything in between, and that I'm not mentioning, like, to help build the world... other industry standard real high quality stuff for all of that, to have real physics and real, like, the breaking of physics. This show is going to be real scientific and theoretic, and it's going to be real hypothetical, very ideological, and like really about ideas and thoughts and concepts. It's going to be very conceptual, but we need to bring the quality there. This is the new age Xavier, Archangel, Adult Swim."
- "let's keep working on that and upgrading all the stuff for it because it stopped before it showed me any videos or any work or any of the cuts or anything."
- Sequence: 1) every Mars and Kevin area to 100%: mouth cavity, GNM teeth, blink, lip sync, rigs, dreads physics (industry-standard auto-detection, not hand-tooled); 2) Gaussian splat world + scenes/settings, Kevin living inside Mars's head, nested worlds inside thoughts/concepts to molecular level; 3) wire into repo, render, show video. End goal promo + episode done. Push-first, handoffs, merge main clean, nothing hostage.
- "Yes, go ahead — run it and push it" (00:41 CST, plain yes to run this repo's scripts/renders/.blend files and push back).
- "start making and showing me the work and rendering it for me in the engine in whatever the best industry standard engine is to start rendering and showing me the work and then keep upgrading and showing it to me not just sending me text dumps."
- Expansion (00:42 CST): everything on the honest board to 100% pulling/wiring industry-standard stuff — Toon Boom Harmony, Tahoma2D, Blender, GTA VI-class, WWE 2K26-class, all top-level industry tools for a 3D show; lighting, textures, water, gases, light, particles in air/space/water, reflections, god rays, everything in between. Tools/systems registry in repo.

## Honest boundaries
- Harmony is paid/closed: pipeline/registry + free equivalents (Tahoma2D/OpenToonz/Blender Grease Pencil) wired; never claim Harmony/GTA VI/WWE 2K26 assets or code pulled that we don't hold. Held GTA material = saves/layout/catalogue only, no RAGE/meshes/water/lighting code. 2K26-class = rig/animation standard reference only; God Molecule cast/world stays its own.

## Verified state Dec 19
- Main head before this wave: 3339c54c. Mars rounds 1–3 + Kevin face rig + splat world round 3b merged Dec 18.
- Kevin talking video + space-to-molecule dive video were NOT in repo (stopped 82/151, 75/265, never pushed); world renders/ held 10 stills + contact sheet only. No promo/episode cut.
- Engine: Blender 5.3.1 (~/workspace/tools) — system Blender 4.0.2 cannot open the 5.02 .blend files. Eevee headless has no GPU/Vulkan on this VM (EGL_BAD_MATCH hang); Cycles CPU is the render route here, Eevee under Xvfb/llvmpipe being tested.
- World .npz was missing; rebuilt from the landed 3DGS .ply (1,113,883 splats) by inverting f_dc/opacity/scale encoding; converter script landed with this wave.

## Honest board (start of Dec 19 wave)
| Area | % | Basis |
|---|---|---|
| Mars mouth/teeth/blink/lid/lip sync | ~85 | Gates pass, talk video in repo; jagged pink corners/tongue spike/lid slivers not re-proven fixed |
| Kevin face | ~80 | 478 landmarks, gates pass; no talking video landed before this wave |
| Kevin body/shirt pinch | ~50 | Shoulder gate FAILS |
| Dreads physics | ~10 | Static in renders |
| Splat world 5 levels/10 settings | ~60 | PLY+stills+nesting gate; no dive video before this wave; dressing placeholder |
| Lighting/reflections/water/weather/vegetation/particles/god rays/physics-breaking | ~5 | Registry + first systems this wave |
| Promo/episode | 0 | No cuts exist |

## Wave 1 progress Dec 19
- Dive video DONE: 265 frames, 640x360, 24fps, 11.0s, rendered from the real 1,113,883-splat world. Route: PLY->NPZ rebuild (scripts/ply_to_npz.py) + software Gaussian-splat rasterizer (scripts/splat_dive.c, same camera waypoints/log-distance path as render_world.py) + subtle bloom/glow post (god-ray/glow pass). Why not Cycles/Eevee: Eevee headless has no GPU/Vulkan on this VM (EGL_BAD_MATCH hang, also under Xvfb); Cycles CPU on Kevin OOM-killed twice under shared 6GB memory. Blender 5.3.1 is the wired engine for scene work; splat dive uses a true splat rasterizer (Spark/three.js-class math) which is the correct renderer for 3DGS anyway.
- Eye-check defects (dive): forehead stop reads blue noise, Kevin-close stop speckled, thought towers flat slabs, district has no water/weather/vegetation dressing yet, molecule readable but sparse. These are wave-3 dressing targets, not hidden.
- Kevin talking: export route (rig/shape-keys/Rhubarb pose from kevin_perform.py, software textured rasterizer) after Cycles OOM; perform camera was Mars-scale (z=1.68) vs Kevin's 0.9-unit rig — camera corrected to Kevin scale in render.
- Kevin talking rendered 151 frames/6.3s with voice (Rhubarb cues, blink, jaw, body idle from kevin_perform.py pose logic; software textured rasterizer after Cycles OOM + Eevee no-GPU). First pass had UV-seam dotted lines (per-vertex UV overwrite at atlas seams); fixed by loop-split vertex export and re-render. Shirt/body in framing is upper chest only in this clip; shirt-pinch gate still FAILS (wave 2).

## Waves 2-3 + voice + dive v3 (Dec 19 03:21-03:40 CST owner verdicts)
- Wave1 PR #48 MERGED to main d7ac3b95 (Kevin talking + dive + registry).
- Voice verdict: previous voice too AI/robot, bad prosody. Kokoro-82M int8
  ONNX (Apache-2.0, 88MB+27MB voices) pulled, wired in repo voice/ with
  weights in LFS + manifest/hash + speak.py loader (no re-download).
  A/B video: original vs Kevin am_michael/am_puck/am_adam, Mars
  bm_george/am_fenrir/am_onyx. Provisional Kevin am_michael, Mars am_fenrir,
  owner verdict pending. Chatterbox Nano = next A/B (MIT, retired, torch).
- Dive verdict "very good" + solid-retention/infinite-nesting/GTA-streaming
  orders documented in docs/STREAMING_RENDER_SYSTEMS_2026-12-19.md.
  Dive v3: solid-core splats, frustum culling, subpixel LOD culling,
  960x540, full-circle loop crossfade molecule->Mars in space.
  Render: 264 frames, 3m10s wall 6-way parallel (~0.72s/frame amortized,
  shared 1.5 CPU), playback constant 24fps, no pop-in in delivered cut.
- Board: Mars face ~85, Kevin face ~85 (voice now Kokoro, A/B pending),
  Kevin body/shirt ~50 gate FAIL, dreads ~10, splat world ~70,
  lighting/water/weather/vegetation/particles/god rays/physics ~15,
  promo/episode 0. Mars/Kevin defect fixes + world dressing remain waves
  in progress — not claimed 100%.

## Kevin voice APPROVED + locked (Dec 19 04:42-04:43 CST)
- Owner: "Yes, merge waves 2-3 to main and keep going." PR #50 merged to
  main df9eacf (verified).
- Owner verdict on Kevin Kokoro am_michael video: "That's works don't
  regress his voice or voice weights." Kevin voice LOCKED = Kokoro
  am_michael, speed 0.95, APPROVED default in voice/voices.json.
  Weights stored once in voice/kokoro/, never re-download/replace/swap
  without owner ear pick. Chatterbox etc. = candidate A/B only.
- Regression gate: voice/check_kevin_voice_gate.py (voice id + speed +
  weights sha256). Run before any voice/render wave.

## Wave4D Mars owner voice PROMO (Dec 19 04:56-04:58 CST owner orders)
- Owner recorded Mars lines L1-L4 (improvised): "lines labelled line1/2/3/4 — lip-sync to them, make scenes"; correction: L1-L4 cut is PROMO scene, not Episode 1; Ep1 reuses ALL promo scenes extended, Ep1 more written than recorded; no invented lines. Mars voice = owner recorded voice, never TTS replace; Kokoro Mars provisional superseded for these lines. Kevin voice lock unchanged (Kokoro am_michael 0.95).
- Landed: raw lines + mastered per-line/sequence + manifest/hashes in voice/mars/owner-lines/; Whisper large-v3-turbo (faster-whisper int8) transcript word timestamps + TRANSCRIPT.md/json/srt with honest differences (inside-head passage starts line-2 file; extra "Oh— oh, what?"; quiet phrases recovered); fresh Rhubarb phonetic cues per mastered line (459 cues); transcription weights manifest/hash in voice/transcription/ (814MB weights stored once on workspace, exceeds GitHub per-file limit).
- Mastering: pause-trim EDL, denoise/de-ess/EQ/compression, cosmic reverb 12% wet voice-front, two-pass loudnorm. Sequence 116.45s measured -14.13 LUFS, -1.22 dBTP, LRA 4.9.
- Promo cut: promo/god-molecule-wave4d-promo-dec19.mp4 119.4s 854x480/24fps, scenes L1 direct address/universe -> L2 inside head/thoughts/ideas/Kevin/fears -> L3 worlds/spark/atom/molecule -> L4 know nothing/not real/you are -> title. Promo->Ep1 extension map in promo/PROMO-WAVE4D-2026-12-19.md (Recursive Room cold open, Bible A Oh hey, Kevin line01).
- Board: Promo 0 -> ~55 (shown cut; full Mars rig performance re-render + world dressing + owner verdict remain). Episode ~5 (map/written lines, no Ep1 cut yet).

## Wave4D promo NOT APPROVED + wave4A/4D merge (Dec 19 13:06 CST owner verdict)
- Owner verdict (summary of his words): the wave4D promo cut is NOT
  APPROVED — lazy fake-blink 2D cutout. Keep it only as an unapproved
  draft concept, never canon, never a build base. Owner said yes Dec 19
  to merge promo + wave4a to main and keep going: merging preserves the
  draft plus its owner-voice/transcript/Rhubarb assets; it is not
  approval of the cut. Registry: `docs/APPROVAL_REGISTRY.md`.
- Root cause (coordination failure, ours): the promo lane built the cut
  from exemplar plates — Mars rig-render exemplars selected per viseme,
  jaw warp, composited blink, keyed plates over dive-v3 splat material
  (its own doc said "not a full rig performance") — instead of performing
  Mars on the real rig. In parallel, the wave4A lane was doing the real
  rig route (mouth corners/tongue/lid closure/dread spring sim on
  `MARS_proper_v2_auto.blend`, gated + proof video). The two lanes never
  converged: the promo shipped a 2D composite shortcut while the rig it
  should have performed on was being fixed next door. No lane checked the
  cut against a performance standard before showing it.
- Fix going forward: `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md` — 3D shows
  perform on the real 3D model/rig in the real 3D world (real blink on
  the model, real talk/lip-sync, look-around/eye direction, hair/dreads
  physics, body motion). Floating 2D cutouts, fake blink ovals/pills,
  exemplar/still substitution and jaw-warp composites FAIL the gate and
  are never shown as proof. Promo redo = Mars L1-L4 owner voice performed
  on the wave4A rig route in the real world; lip-sync re-run from the
  chosen audio. Kevin voice lock (Kokoro am_michael) unchanged.
- Board correction: promo cut approval 0 (NOT APPROVED draft concept;
  voice/transcript/Rhubarb assets approved inputs). The earlier "Promo
  ~55" was progress toward a cut, not an approved promo.
