# God Molecule Studio — Production System Spec
Source: Marquis, Dec 6, 2026. This is the spec for turning the God Molecule Studio from a cool demo / viewport proof-of-concept into a real production operating system: canon-aware, scene-aware, animation-aware, Gaussian-aware, audio-aware, and able to execute and prove work rather than merely display controls.
Status: SPEC ONLY — not built yet, not in GitHub yet. Do not present any of this as done.

## 0. Mouth first — weighted shard / deformation, not just rim
Marquis / Claude Code correction, Dec 6, 2026: the mouth problem is a DEFORMATION problem across the whole mouth, not just a rim problem. A "weighted shard" is a face that is fine at rest and gets stretched into a spike when the jaw opens, and that can happen anywhere the weights are badly blended. Measure it that way: rest vs jaw-open deformation, per-vertex, not just the aperture edge.
Claude Code was to put handoff documents updating its work — where it was doing the mouth correctly before it started messing it up. Those handoffs have NOT been received / verified in this chat yet — check for them before re-doing mouth work, do not overwrite correct earlier work with a new guess.

## 1. Music — real scoring system
Lyria must not just make a 30-second track. Per scene/shot: timecode, BPM/tempo, mood, intensity curve, musical motifs, character themes, world themes, transition cues, loop points, stems where available, music → dialogue ducking, music → SFX ducking, scene-length adaptation, versioning.
Structure: EP01_SC04 → dialogue / SFX / ambience / score (tension, comedy, cosmic, character motif) / master mix.
Motif continuity is the point: if Kevin has a musical identity, the system must know that later instead of inventing an unrelated sound every time.

## 2. TTS — character-performance data
Voice generation needs more than "say this sentence": CHARACTER, DIALOGUE, EMOTION, INTENTION, PACE, PAUSE, EMPHASIS, VOLUME, DELIVERY, SHOT, TIMECODE.
Example — MARS, "Oh, hey.": casual, slightly surprised, fourth-wall aware, pause before line.
Generated audio gets a receipt and can be synchronized against animation.
Eventually: dialogue → phonemes → mouth animation → facial expression → head/gaze performance. Especially useful for MARS because he doesn't need a body performance system.

## 3. Voice Director — safety layer
Microphone director: e.g. "Move the camera closer, have Mars look left, pause for two seconds, then bring Kevin through the forehead door."
Do NOT let raw transcription directly mutate the scene. Pipeline: VOICE → TRANSCRIPTION → INTENT PARSER → CANON CHECK → SCENE COMMAND → PREVIEW → EXECUTION → RECEIPT. Prevents a misheard command wrecking a scene.

## 4. 3D reconstruction — provenance / Artifact Lineage
Media 3D Recon must preserve where every reconstruction came from: SOURCE VIDEO → frames → landmarks → camera reconstruction → Gaussian reconstruction → cleanup → scene.
Every world remembers: source media, source hash, reconstruction settings, camera calibration, coordinate system, scale, generated splat format, conversion history, modifications, final hash.
Critical when mixing real footage, generated worlds, Blender geometry, and splats.

## 5. Gaussian asset pipeline
Full pipeline, not "Gaussian renderer → world": PHOTO / VIDEO / SCAN → INGEST → FRAME SELECTION → CAMERA SOLVE → POINT / SPLAT RECONSTRUCTION → CLEANUP → DENSITY / OUTLIER FILTER → COORDINATE NORMALIZATION → LOD GENERATION → COMPRESSION → MATERIAL / LIGHTING INTEGRATION → BLENDER / WEB VIEWER → SHOT → RENDER.
Support multiple reconstruction backends (pull in open source aggressively), not lock to one.

## 6. Splat animation
Static Gaussian environments are only half. Need: camera animation, character animation (Blender-controlled), splat transforms (whole environments move), splat deformation (parts morph), splat visibility (layers appear/disappear), splat interpolation (transitions), procedural splat generation (molecular clouds, cosmic matter, energy, particles, impossible environments).

## 7. Hybrid rendering — first-class
A shot can contain Gaussian world + Blender world, with MARS as an accurately controlled 3D asset in a Gaussian environment, plus VFX / compositing / grade. Or: Gaussian environment + procedural molecular geometry + MARS + volumetric effects + generated sky.

## 8. Physics — two modes
Distinguish: Scientific/structural mode (actual molecular structures) vs God Molecule artistic physics (intentionally breaks physical rules).
PHYSICS_MODE: measured / physically-inspired / stylized / impossible. Otherwise the AI will eventually "correct" something intentionally impossible.

## 9. AI Director — persistent scene state
Director must know WHAT JUST HAPPENED / WHAT IS HAPPENING / WHAT MUST HAPPEN NEXT. Example: EP1 Scene 1 Mars introduced → acknowledges camera → transition → Scene 2 Mars enters internal world → Kevin event. Director cannot randomly regenerate Scene 2 without knowing Scene 1.

## 10. Continuity engine
Every generated shot checked against: CHARACTER, PROP, LOCATION, COLOR, LIGHT, CAMERA, DIALOGUE, STORY, WORLD-STATE continuity. Especially MARS. Catch "Why does Mars suddenly have a body?" BEFORE rendering 500 frames.

## 11. Storyboard → animation bridge
Storyboard (LOOK LEFT, LOOK AWAY, LOOK RIGHT, LOOK CAMERA, PAUSE, DIALOGUE) becomes ACTION TRACK / GAZE TRACK / CAMERA TRACK / DIALOGUE TRACK / FACIAL TRACK / TIMING TRACK, then Blender/Gaussian gets the executable version. Author scenes conversationally without losing precise performance.

## 12. Animation library
Reusable MARS performances: idle_float, look_left, look_right, look_away, look_camera, blink, squint, eyebrow_raise, skeptical, confused, amused, deadpan, surprised, talking, listening, world_transition. Compound performances: LOOK_LEFT → PAUSE → LOOK_CAMERA → SPEAK. AI does not regenerate basic animation every scene.

## 13. Facial animation — phoneme + expression layering
For MARS, dialogue layers: phoneme/mouth layer, expression layer, eye layer, brow layer, gaze layer, head-performance layer. Far better than generating a new face every shot. Protects the work done on eyes, eyelids, brows, nostrils, mouth, and GNM oral anatomy.

## 14. Audio system
Beyond music and TTS: DIALOGUE, MUSIC, AMBIENCE, FOLEY, SFX, WORLD SOUNDS, VOICE EFFECTS, TRANSITIONS, with a timeline and mixer. Example: "Make this transition feel like reality is folding" → low-frequency rumble + reverse texture + spatial movement + music transition + environmental shift + voice processing.

## 15. Show Asset Registry — biggest addition
Everything needs a canonical ID: MARS_HEAD_V007, KEVIN_V003, MARS_WORLD_VOID_V002, EP01_SC01_SHOT07, MARS_THEME_V002, GM_BLUE_GRADE_V004, MARS_FACE_RIG_V003.
Each asset records: source, version, hash, dependencies, canon status, creator, tool, parameters, date, parent asset, child assets.

## 16. QA philosophy stays
GENERATE → EXECUTE → INSPECT → MEASURE → ACCEPT/REJECT. Not GENERATE → looks cool → call it done.
Example: AI says "MARS animation complete." System checks: Did Blender actually execute? Did the animation change? Did the render change? Do the pixels show the intended expression? Does MARS still match canon? SHA artifact → RECEIPT. Same principle just applied to the mouth.

## Architecture
GOD MOLECULE STUDIO
  SHOW CANON + AI DIRECTOR (voice/chat, high thinking)
    → SCENE GRAPH
      → MARS (face/gaze/expression/dialogue) / KEVIN (character animation) / WORLD (Gaussian, Blender, procedural)
    → ANIMATION → CAMERA / AUDIO (Lyria/TTS) / VFX
    → COMPOSITING → COLOR/GRADE → PIXEL INSPECTION → SHA/LINEAGE → RECEIPT / PROMOTION

Existing 15-file prototype is a good viewport / proof-of-concept foundation. Next evolution is the production OS above.
