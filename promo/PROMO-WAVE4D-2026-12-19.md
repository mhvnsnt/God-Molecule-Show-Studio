> **NOT APPROVED (owner verdict Dec 19, 2026 13:06 CST)** — this cut is an
> unapproved draft concept only: lazy fake-blink 2D cutout (exemplar plates
> + jaw warp + composited blink), never canon, never a build base. Merged
> to main to preserve the draft and its owner-voice assets, not as
> approval. See `docs/APPROVAL_REGISTRY.md` and
> `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md`. The redo performs Mars on the
> wave4A real rig route in the real 3D world.

# God Molecule PROMO — Mars owner voice L1-L4 (wave4D, Dec 19 2026)

Owner direction: lines labelled line1/2/3/4, lip-sync to them, make scenes;
this cut is the **PROMO scene, not Episode 1**. Show is improv-based though
writing/storyboards exist. **Ep1 reuses ALL promo scenes extended**; Ep1 is
more written than recorded. No invented lines.

## Cut
- `promo/god-molecule-wave4d-promo-dec19.mp4` — 119.4s, 854x480, 24fps,
  owner Mars voice mastered sequence (116.45s) + title tail.
- Audio: pause-trimmed EDL, denoise/de-ess/EQ/compression, cosmic reverb
  12% wet (voice front/human), two-pass loudnorm. Sequence measured
  **-14.13 LUFS integrated, -1.22 dBTP, LRA 4.9** (per-line in
  `voice/mars/owner-lines/manifest.json`).
- Lip-sync: fresh Rhubarb 1.14.0 phonetic pass per mastered line with dialog
  text (`voice/mars/owner-lines/rhubarb_line*.json`, 459 cues total), Mars
  rig-render exemplars selected per viseme + jaw warp + blink, over dive-v3
  splat world material. This is a promo performance pass on existing
  material; full rig re-render of Mars performing L1-L4 remains owed.
- Subtitles burned from Whisper large-v3-turbo word timestamps mapped
  through the mastering EDL, corrected to owner script (differences in
  `voice/mars/owner-lines/TRANSCRIPT.md`).

## Scenes (promo order)
1. L1 direct address in space — "what the fuck is this / oh hey / how long
   were you there / busy working" → universe vast/expansive, dive into head.
2. L2 inside my head / thoughts / ideas (Kevin inside head) → "oh shit,
   he's right behind me" (Kevin looming, fear grade) → deepest darkest
   fears → ignore that.
3. L3 worlds on worlds / thoughts / ideas / imagination → spark / atom /
   atomic scale → the molecule (full-frame molecule world).
4. L4 I know nothing / it's nothing / doesn't exist / I'm not real →
   you are / and I know it → title: GOD MOLECULE — You are real.

## Promo → Ep1 extension map
Source: `docs/GOD-MOLECULE-EPISODE-INDEX-AND-WRITTEN-LINES-2026-12-19.md`
(main 1ebc58e). Ep1 written material extends every promo scene:
| Promo | Ep1 written extension |
|---|---|
| L1 let me show you / universe | Bible A Scene 001 Void, Mars "Oh, hey."; Recursive Room cold open "this is still my face", consciousness room/subdivisions/weather |
| L2 inside head/thoughts/ideas, Kevin | Scene 002 Door (Kevin through forehead symbol); Kevin line01 "I live in here now... rent is zero, view is mostly thoughts"; "swallowed a guy named Kevin in 2019" |
| L2 deepest darkest fears | No exact written fear line found; nearest Void dark stillness look left/right/camera + SC-01 Awakening |
| L3 worlds/thoughts/imagination/molecule | Scale stack thoughts→memories→realities→dimensions→universes→quantum; SC-02 Tonno Pass, SC-03 Room Recurses ("This used to be a thought" / "We're over occupancy") |
| L4 I know nothing / not real / you are | SC-04 Observer Problem questions + options ("If I'm the dreamer, the rent is still due"); central questions Unified Bible |
Ep1 order file-given: CO → SC-01 Awakening → SC-02 Tonno → SC-03 Recurses →
SC-04 Observer (Bible A: Void → Door). Reconcile/merge is owner call.

## Board
Promo/episode was 0 (no cuts). This shown promo cut moves **Promo to ~55**
(owner voice locked in, mastered, lip-sync cues, scenes, subtitles, title;
remaining: full Mars rig performance re-render, world dressing/lighting
upgrade, owner verdict). **Episode stays ~5** (extension map + written
lines indexed, no Ep1 cut yet).

## Eye/ear check defects (named, not hidden)
- Mars plate is a keyed rig-render exemplar set: mouth opening range is
  small in source renders, jaw warp assists; not a full rig performance.
- Kevin plate keying/feathering is promo-grade; shirt/body gate still FAIL
  in Kevin lane.
- Dive world dressing still placeholder in places (flat thought towers,
  sparse molecule) — wave dressing targets remain.
- Quiet owner phrases kept in edit; background stretches excluded (EDL).
