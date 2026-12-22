# God Molecule — Promo Cut Plan (Lane 3, 2026-12-21)

Repo: `mhvnsnt/God-Molecule-Show-Studio` (public). No push from this lane; local proof only.
Top laws honored: light ffmpeg assembly only (no slow CPU render), in-engine/GPU for any re-render.

## Source assets (from HANDOFF.md Dec 19 wave)
| Clip | Repo path | Spec |
|---|---|---|
| Nested-world dive | `world/god_molecule_nested/renders/god_molecule_dive.mp4` | 265f / 11s, 5 levels Mars→molecule |
| Kevin talking | `assets/characters/kevin/face_rig/renders/kevin_line01_talking.mp4` | 151f, test voice |
| Mars talk | `tools/character/mars-dec2026/rebuild_dec18/round3/mars/mars_line01_talk.mp4` | Rhubarb lip-sync, test voice |

⚠️ **Voice rights blocker:** test voice ("ryan" Piper) is **CC BY-NC-SA — internal only, never ship**.
This promo cut is an INTERNAL proof. Public promo requires real voice (record owner/cast,
re-run Rhubarb lip-sync + Kevin perform chain) or a commercially-licensed TTS voice.
Do not publish this cut publicly with test voice audible. A muted/music-only public teaser
from the dive + title cards is rights-clean if needed before real voice lands.

## Edit structure — 30s internal promo (16:9, 1920×1080 master; 9:16 crop notes below)
1. **0:00–0:02 Title card** — black, "TRIPPEDD Production Studios presents" (fade in/out)
2. **0:02–0:08 Dive hook** — god_molecule_dive.mp4, first ~6s (Mars→world push-in), slight saturation/contrast grade, music bed starts
3. **0:08–0:15 Mars talk** — mars_line01_talk.mp4 full line, dialogue up, music ducked
4. **0:15–0:22 Kevin talking** — kevin_line01_talking.mp4 full line, dialogue up
5. **0:22–0:28 Dive climax** — dive final ~6s (deepest molecule level), grade punchier, music swell
6. **0:28–0:30 End card** — "GOD MOLECULE" + "Coming soon" (fade to black)

Cuts on action/line ends; 6-frame crossfades between segments; loudness normalize dialogue
segments (loudnorm), music bed is placeholder tone/silence until a cleared track is chosen —
script accepts `MUSIC=/path/to/track` env var.

## Assembly
`assemble_promo.sh` — probes each clip (ffprobe), normalizes to 1920×1080/24fps/H.264,
generates title/end cards with ffmpeg drawtext (DejaVu Sans fallback), applies light grade
(eq saturation/contrast) to dive segments, concats with crossfades, writes:
- `out/god_molecule_promo_internal.mp4`
- `out/contact_sheet.jpg` (1 frame / 2s tile) — visual proof
- `out/probe_report.txt`

Vertical 9:16 variant: center-crop dive (subject is centered push-in), talk clips pillarbox
with blurred background — add `-vf crop=ih*9/16:ih` variant once real voice lands; not in v1.

## Proof / gates
- Contact sheet inspected: title legible, dive levels visible, Mars/Kevin faces framed, end card clean.
- No black gaps >6f except intentional cards; audio present on talk segments.
- File labeled INTERNAL (test voice). Public version blocked on real voice — flagged above.

## Next steps
1. Owner records real Mars/Kevin lines (or picks licensed TTS) → re-lip-sync → re-run script.
2. Pick cleared music bed; set MUSIC env.
3. Lane 1 defect fixes (mouth corners, tongue, Kevin shirt) improve close-ups before public cut.
4. Lane 2 world dressing improves dive segment; swap new dive render in same path, re-run.
