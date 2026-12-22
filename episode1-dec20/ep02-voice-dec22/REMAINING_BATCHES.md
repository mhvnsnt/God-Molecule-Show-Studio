# God Molecule Ep2 remaining batches (Dec 22, 2026)

## Where Ep2 actually stands

Ep2 THE CUSTOMER (is always right) picture is BUILT. All 6 chunks
exist in the 3D version and landed in PR #114:

| Chunk | Duration | Mars lines (owner records) |
|---|---|---|
| 1 | 72 s | M2-01..09 |
| 2 | 72 s | M2-10..16 |
| 3 | 72 s | M2-17..20 |
| 4 | 72 s | M2-21..25 |
| 5 | 72 s | M2-26..28 |
| 6 | 50 s | M2-29..30 |
| **Total** | **410 s = 6:50** | M2-01..30 |

**Ep2 picture batches left to build: 0 chunks.** Nothing below is a
new chunk build. What remains is, in order: one fix pass on the built
picture, the owner's voice recordings (waiter voice decision made Dec 22: owner records), two
animation/polish plates, final assembly, and then Ep3.

Already done and not remaining: all 7 real-3D props built with blend +
GLB + alpha loops (props/REPORT.md); living restaurant house and
vulture waiter owner-approved and locked as OFFICIAL rigs
(OFFICIAL_RIGS.md); Kevin Kokoro `am_michael` voice complete
(K2-01..21 + chant, approved); Mars/waiter lines present as exact
silent subtitle cards at their timed positions, so voice drops in
without re-editing picture.

## Ranked remaining work

### 1. Square-crop / layering fix rerender (IN PROGRESS)
The current fix pass on the built chunks. Owner laws driving it:
square crop / invisible crop window permanently banned; Mars corner
floating on clean alpha with circular faded gradient / ombre falloff,
distant, no square window or fade box; layering as true depth
occlusion. Includes reframing the living-restaurant loop, whose old
854x480 framing touches top and bottom edges on all 48 frames (alpha
bbox y 0..480) and slightly crops the MENU board bottom. The house
and waiter rigs themselves do not change (official, locked); only
camera/framing/compositing does.
Done when: every alpha plate/loop passes `gate_no_square_crop.py`
(alpha > 10 clears every edge by >= 20 px), corner Mars reads as a
distant ombre-faded floating head with no rectangular edge, layers
occlude in depth order, and side-by-side vs the PR #114 cut shows no
flattening or quality drop. Then show clips to the owner before the
next batch, per his Dec 22 order.

### 2. Owner Mars recordings, per chunk (owner)
Mars is always the owner's own voice, never TTS. 30 lines, recorded
chunk by chunk while the fix pass and polish run:
chunk1 M2-01..09, chunk2 M2-10..16, chunk3 M2-17..20,
chunk4 M2-21..25, chunk5 M2-26..28, chunk6 M2-29..30.
Slots, subtitles and timing already exist in the cut; each chunk's
audio drops into its exact positions when recorded, picture untouched.
Chunk 1 first, since it unblocks a fully voiced opening chunk.

### 3. Waiter voice: OWNER RECORDS (decided Dec 22, 2026 09:44 CST)
Owner chose to record waiter lines W2-01..04 himself along with Mars
chunk 1, over an AI waiter voice. No AI waiter voice. Separate dry
files W2-01..04 in the Mars chunk 1 session, drop into existing
timed slots, lip-sync the official waiter rig's jaw as a timing
pass on top, rig unchanged. See VOICE_DECISIONS_EP02.md.

### 4. Rhubarb Kevin lip plate (owed)
Kevin's mouth currently does not move to his finished Kokoro lines.
Route already proven feasible Dec 22 (integration/README.md): held
Rhubarb 1.14.0 generates timed mouth cues per K2 line (K2-06 proven,
3.86 s line, cues in 27.8 s; all 21 lines + chant, about 62 s of
audio, roughly 7 min sequential, parallel per line). Cues map A-H/X
to the `static_v6_approved` shape keys (AA, OH, EE, MM, FV + jaw;
C/E/H nearest-key approximations, named as such). Application means
re-rendering Kevin speaking segments from `static_v6_approved` with
the cue curves, matching the existing crops and desert grade, as a
plate swap at the same integration point. Never paste a mouth onto
baked plates. Audio, subtitles and timing do not change. Same route
applies to Mars once his recordings land, if he wants Mars lip-sync.

### 5. Farm Kevin chant animation (owed)
The 21 farm Kevins are the actual approved Kevin mesh instanced
(rows 5/7/9, no sprites), but in static pose with phase-varied
bob/rock only: no chant mouth, no arm movement (armature was removed
for instancing). Owed: chant animation on the instanced Kevins
(mouth + arms in phase-varied unison), keeping the actual 3D Kevin
model and the farm build as-is otherwise.

### 6. Final Ep2 assembly + cards
After 1-5 (voice items as they land): assemble the six fixed chunks
into the full 6:50, discovery/title cards (title text only:
God Molecule), exact subtitles, no em dashes, final loudnorm/mix
check, full watch-through gate, owner verdict. Ep1 on YouTube stays
unchanged; nothing here touches it.

### 7. Ep3 NINTH LIFE (not built)
Script/storyboard landed (6 scenes, PR #96) with Mars recording list
M3; connective dialogue is draft, not canon, until the owner approves.
No Ep3 chunks are built. Ep3 production starts after the Ep2 fix pass
is shown and the owner calls the next batch; it inherits every law
above (official house/waiter rigs, square-crop ban + gate, clean-alpha
ombre corner Mars, depth-occlusion layering, Mars = owner recordings,
Kevin = Kokoro `am_michael` + Rhubarb lip plate).

## Explicitly not remaining / not to redo
- No Ep2 chunk needs building from scratch: 6/6 built, 0 left.
- House and waiter rigs: official, quality locked, no upgrade or
  redraw until the owner says so (OFFICIAL_RIGS.md).
- Kevin voice: done. Mars TTS: never. Waiter voice: owner records, decided Dec 22,
  never AI-generated.
- Flat 2D/procedural prop overlays: replaced by the 3D props; never
  reintroduced as a fallback, least of all for waiter/restaurant.
