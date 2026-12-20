# God Molecule Episode 1 coherent v2 assembly Dec 20 2026

Output: `your_files/god-molecule-ep1-coherent-v2-dec20.mp4`, target about 253.9s
(4:14), 854x480, 24fps, H.264 + AAC, faststart, small encode (crf27,
maxrate 900k, audio 96k). Build script `build_coherent_v2.py` in this folder,
corrected subtitle files `b1.ass` to `b5.ass` beside it.

## Why this order (coherence, no duplicated lines)
Old cuts go in whole, trimmed only at cut boundaries. New-lines chunks are the
core. Every spoken line appears once, in script order. Kevin answers right
after Mars introduces him (mayor of that area), instead of after the title
line as in gap-complete. Promo v6 (119.5s, old improvised lines) and layers
full (48.2s, neurons speech) are NOT inserted: whole, either one pushes the
episode past the point where the new-lines story reads as one episode, their
themes repeat the room/thoughts material the new lines already cover, layers
subtitle exactness is unverified, and promo v6 carries the Kevin double-head
defect. They stay whole-cut candidates for a promo/layers special, not
stapled into Ep1. Fixed-small (154.6s, 2:35) is superseded as the Ep1 base:
exact subtitles but recycled dive visuals under new lines. Gap-complete
(209.5s) is superseded: B-chunk subtitles were burned-in wrong whisper text
("Yeah, the app and sometimes this", "the rain is still due", "stop looking
I'm like that you furniture a Kevin", "Don't have a bag") plus a repeated
"God Molecule" title strip at every B and C chunk. This v2 rebuilds B chunks
from their clean silent video with corrected exact subtitles and uses C
silent video so no title repeats.

## Timeline (segment starts, whole cuts only)
| Start | Dur | Segment | Lines / content |
|---|---|---|---|
| 0:00.0 | 2.5 | Title card | "God Molecule" only, no subtitle, no other text |
| 0:02.5 | 14.6 | gapA3d chunk01 whole | Lines 01-02 Ah, okay... Before anyone panics, this is still my face. |
| 0:17.1 | 17.2 | gapA3d chunk02 whole | Line 03 consciousness room, different rooms, weather systems |
| 0:34.3 | 14.3 | gapA3d chunk03 whole | Lines 04-05 climate in here, mouth, construction |
| 0:48.6 | 14.9 | gapA3d chunk04 whole | Lines 06-07 infrastructure, systems |
| 1:03.5 | 18.9 | gapA3d chunk05 whole | Lines 07-08 architecture, Yes, swallowed a guy named Kevin |
| 1:22.4 | 15.8 | gapB3d chunk01 clean video + corrected subs | Lines 09-11 mayor, that happens sometimes, used to be a thought |
| 1:38.2 | 15.2 | gapB3d chunk04 Kevin clean video + corrected subs | Kevin: Hey. Hi. I'm Kevin... rent is zero, view is mostly thoughts |
| 1:53.4 | 15.1 | gapB3d chunk02 clean video + corrected subs | Lines 12-14 over occupancy, rent is still due, pay the price |
| 2:08.5 | 15.0 | gapB3d chunk03 clean video + corrected subs | Lines 15-17 furniture, Hey Kevin chill out, This is God Molecule |
| 2:23.5 | 42.0 | planets fly ps5gate clean whole | No dialogue, no subtitles, world fly reveal after title line |
| 3:05.5 | 16.4 | gapB3d chunk05 back clean video + corrected subs | Oh... oh shit, my fucking back... I don't have a back? And I am God... |
| 3:21.9 | 18.0 | gapC chunk01 silent + its audio | Leonida city, hero ship through traffic, music only |
| 3:39.9 | 18.0 | gapC chunk02 silent + its audio | Western Heart arena, Cape and Pantera, music only |
| 3:57.9 | 16.0 | gapC chunk03 silent + its audio | Cape dance, seeded surface world, music only, ends 4:13.9 |

Audio: God Voice chain already inside the chunks, kept as-is, no re-mix, no
new voice. Mars is owner recorded lines, Kevin is approved Kokoro am_michael
inside his chunk. Music beds stay inside their own whole cuts.

## Gates
- Title only "God Molecule", once, at start. No subtitle under it, no
  developer text, no repeated chunk titles (B and C rebuilt from clean video).
- Subtitles exact owner wording from `god-molecule-ep1/lines/transcript.md`,
  dot dot dot ... for pauses, no em dash in any subtitle file or title
  (grep checked), no subtitle strip or backing box (outline text only).
- No line duplicated, no new line over old scene, no old subtitle under new
  speech. Segment order is script order with Kevin moved to his introduction.
- Duration 3 to 5 minutes: about 4:14.
- Known honest defects carried from source chunks, not hidden: Mars is a
  travelling head rig with no body in A/B chunks, worlds are held rendered
  shots with camera moves not live per-frame renders, C city/surface are
  plates with push-in, arena crowd is billboards on 3D tiers, back scene is
  the 16.4s excerpt not the full 47.3s scene, planets segment speech-free
  status is from its clean no-subtitle render and frames, owner ear check
  still welcome. Uncertain transcript words flagged in transcript.md
  (Ah okay vs Oh hey, guy vs god named Kevin, rent) follow owner wording.

## Systems registry and next pulls (owner Dec 20)
Full registry: `god-molecule-ep1/upgrade-dec20/SYSTEMS_PULL_REGISTRY.md`.
Birds, sky, rain, terrains, mountains, all systems NMS/GTA VI class by lawful
open routes: TCA Weather System Godot4 MIT (volumetric clouds, Rayleigh+Mie
sky, precipitation, wetness), Regolith Godot4.7 MPL-2.0 (DEM cube-sphere
terrain, physical atmosphere, rain, lightning), manticorp unrealheightmap
MIT (real elevation heightmaps), heightmap-level-generator MIT (erosion,
rivers, lakes, cliffs, mountains), Godot Boids MIT (bird flocks 2D/3D).
Wiring plan: boid flocks in sky layers, volumetric sky and god rays, rain
particles with wet surfaces and ripples, DEM/seeded mountain terrain with
erosion, water reflection and foam, PBR triplanar, streaming LOD, quality
gate per chunk, no flat procedural plates, no recycled b-roll under new
lines, title only, exact subtitles, God chain.
Next ranked: 1) clone the MIT/MPL systems into the repo registry and verify
licenses on clone, 2) Godot movie-capture test scene birds plus rain plus
mountains, 3) re-render gap chunks inside those world systems wave by wave,
4) full back scene at 47.3s with its own new scene, 5) Mars body rig so the
head stops travelling alone.

## Leonida, Western Heart, Cape new rig (owner Dec 20)
In this cut: Leonida city ship flight (gapC chunk01, held layout, extruded
buildings, traffic and pedestrians in system), Western Heart arena (gapC
chunk02, ring, ropes, crowd tiers, Pantera actual clips, Cape actual clips
including clothsim idle/walk and JoJo stance keys), Cape dance on seeded
surface world (gapC chunk03). Next list: Cape new rig as the cameo base for
Ep1 and beyond (shoulder girdle travel, real hands with finger joints, cloth
collision, no mitten hands), Leonida upgraded from held layout plates to live
streamed city with crowd and traffic systems, Western Heart arena upgraded
with skinned crowd, ring physics and source-exact Cape/Pantera animation
reels named by file and source. These three stay in the landing docs and the
next-suggestions list every Ep1 turn until owner verdict moves them.
