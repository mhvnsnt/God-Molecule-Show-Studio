# God Molecule Claude Duet Inventory
Date: 2026-12-19 (CST evening). Repo: mhvnsnt/God-Molecule-Show-Studio main 17e091e.
Owner board carried: Mars mouth 90, teeth 85, blink 90, lip-sync 75, dreads 30. Kevin face 85, talking 70, body 40, shirt pinch. Nested splat 60. Promo/episode 5.

## 1. Extracted Duet clips (in ~/workspace/your_files/)
Extracted byte-exact from origin/main blobs (git show), sizes match repo tree.

| File | Repo source | Bytes | ffprobe | Audio |
|---|---|---|---|---|
| god-molecule-duet-dive-cycles.mp4 | world/god_molecule_nested/renders/god_molecule_dive_cycles.mp4 | 4,940,425 | 11.04s, 640x360, 24fps h264, 3.58 Mbps | NO audio stream |
| god-molecule-duet-mars-line01-talk.mp4 | tools/character/mars-dec2026/rebuild_dec18/round3/mars/mars_line01_talk.mp4 | 333,070 | 5.41s, 640x480, 24fps h264 | AAC mono 22050Hz, mean -15.4dB, max -0.1dB |
| god-molecule-duet-kevin-line01-talk.mp4 | assets/characters/kevin/face_rig/renders/kevin_line01_kokoro_fresh_rhubarb_talking.mp4 | 605,776 | 8.09s, 640x480, 24fps h264 | AAC mono 24000Hz, mean -24.6dB, max -4.8dB (quiet, lift in mix) |

SHA256: dive 896632799f6d564290b939ec79cfadfb4d539802bcc1037d4b187de727841ed1; mars 69a42b0303877937798568e7778fe5661478818cb5791370b4e0e3ac591ae299; kevin 8bb08c4117c5c584558a36b3b769c2989fb4a20992765dcf68a8dfa2e8f18122.
Contact sheets (1fps tiles, viewed): god-molecule-duet-dive-cycles-contact.jpg, god-molecule-duet-mars-line01-talk-contact.jpg, god-molecule-duet-kevin-line01-talk-contact.jpg in the same folder.

What the stills show (eye check, 1fps):
- Dive cycles: blue Mars head in starfield, push into forehead symbol and white glowing eyes, splat world reveal, Kevin full body on island with pink/cyan pillars and bubbles, Kevin closeup grimace, then molecular/wireframe cage with spheres. Real nested dive, no sound. Splat look matches board 60: painterly, soft, pillars read as slabs.
- Mars line01 talk: blue floating head on black, dreads as chunky tubes (board dreads 30), eyes mostly white/closed in stills, small mouth movement, teeth visible early frames. Line text (mars_line01.txt): "Also, I might have swallowed a guy named Kevin in twenty nineteen. We're still mapping that district." Voice in this clip is the Duet AI placeholder wav (mars_line01.wav, 238,636B), NOT owner voice. Per standing law Mars is owner recorded voice, never TTS. This clip is a lip-sync proof only until owner re-records the line (see section 4).
- Kevin line01 talk (fresh Rhubarb, best held): head and shoulders on dark grey, beard/face solid (board face 85), blink visible, mouth opening is small in 1fps stills (talking 70), shirt bottom edge jagged/pinched (board body 40, shirt pinch visible at frame bottom). Approved Kokoro am_michael voice, fresh Rhubarb 1.14.0 cues, not a retime.

## 2. kevin_line01_talk_cycles.mp4 (419kB in owner screenshot): NOT FOUND anywhere reachable
Exact state, checked 2026-12-19 evening via gh (authed mhvnsnt) and repo trees:
- NOT in main of Show-Studio: full recursive main tree searched, the only "cycles" file in main is world/god_molecule_nested/renders/god_molecule_dive_cycles.mp4. (Parent already verified absent from main of God-molecule-production-stage, TRIPPEDD-Animation-Studio, TRIPPEDD-Production-studios-, code search 0.)
- NOT on any claude/* branch in Show-Studio. Three exist:
  - claude/project-thread-21j9wk (the Duet branch): ahead 0, behind 15 vs main. Fully merged. Last commit 74308c4, 2026-12-19 14:22 UTC, merge of origin/main. Its tree holds dive_cycles, mars_line01_talk, and the three Kevin talking variants, but no talk_cycles file. Nothing unmerged on it.
  - claude/project-thread-4570q6: ahead 1, behind 52, last commit 2026-12-14 (M Spawn add). No talk/cycles files.
  - claude/trippedd-toolchain-provisioning-8pccfc: ahead 1, behind 218, last commit 2026-09-12 (Next.js conversion). No talk/cycles files.
- NOT in recent PRs. Duet PRs #43, #44, #45, #46, #47, #49 all MERGED from claude/project-thread-21j9wk. PR #49 "Push everything: dive video, work archive, handoff" (merged 2026-12-19 19:21 UTC) landed the dive video and archive/work_container_dec18, no talk_cycles mp4 in its file list. Only open PR in the repo is #35 (Ashes turnfix, Oct 30), unrelated. No unmerged Duet work exists in GitHub.
- Conclusion: the 419kB file exists only where the owner screenshot saw it, in the Duet session/device. We do not have access to it and do not claim access. Fetch routes, in order: (1) owner re-uploads kevin_line01_talk_cycles.mp4 from the Duet session or device; (2) Duet session exports/pushes it to a claude/* branch; (3) regenerate an equivalent Cycles render from held assets (Kevin rig plus fresh Rhubarb cues are in main). Until one of those happens, best held Kevin talking clip is the fresh Rhubarb one extracted above (605,776B, 8.09s). Other held variants: kevin_line01_talking.mp4 482,862B (original Duet), kevin_line01_kokoro_talking.mp4 311,186B (proportional retime, superseded by fresh).

## 3. Episode 1 material inventory (all in Show-Studio main unless noted)
Written lines: full index at ~/workspace/god-molecule-lines/GOD-MOLECULE-EPISODE-INDEX-AND-WRITTEN-LINES-2026-12-19.md. Two stagings, owner reconcile pending: Bible A (Scene 001 Void, Mars "Oh, hey."; Scene 002 Door, Kevin enters, no Kevin dialogue) and Recursive Room (CO cold open, SC-01 Awakening, SC-02 Tonno Pass, SC-03 Room Recurses, SC-04 Observer). Ep1 reuses all promo scenes extended.

Kevin voice: LOCKED. Kokoro-82M am_michael, speed 0.95, owner approved 2026-12-19 04:43 CST (voice/voices.json). Weights in repo once: voice/kokoro/kokoro-v1.0.int8.onnx (92,361,116B) and voices-v1.0.bin (28,214,398B), loader voice/speak.py. Kevin line01 text: "Hey. Hi. I'm Kevin. I live in here now. It's honestly not bad. The rent is zero and the view is mostly thoughts." (assets/characters/kevin/face_rig/voice/kevin_line01.txt). No owner recording needed for Kevin, ever: new Kevin lines generate with the same locked voice.

Mars voice: owner recorded voice only, never TTS (voice/voices.json). Held owner material in voice/mars/owner-lines/: raw L1-L4 wavs, mastered L1-L4 plus layers plus full promo sequence wav, TRANSCRIPT.md, dialog_line1-4.txt, transcript.srt, edl.json, promo_timeline.json. Mars AI-voice material held but superseded/provisional only: mars_line01.wav plus talk clip (Duet placeholder), Kokoro A/B wavs voice/ab/mars_kokoro_am_fenrir.wav, am_onyx, bm_george. None of these may ship as Mars voice.

Lip-sync assets held:
- Kevin: kevin_line01_kokoro_rhubarb_fresh.json (fresh Rhubarb 1.14.0, dialog-hinted, on am_michael audio, duration 8.085s) is the current best. Older: kevin_line01_kokoro_rhubarb.json (proportional retime, superseded), kevin_line01_rhubarb.json (original voice). Wavs: voice/ab/kevin_kokoro_am_michael.wav (approved), am_puck/am_adam (candidates only), assets/.../kevin_line01.wav (original robot tier, superseded).
- Mars owner lines: rhubarb_line1.json, rhubarb_line2.json, rhubarb_line3.json, rhubarb_line4.json, rhubarb_layers.json, all in voice/mars/owner-lines/. Mars line01: mars_line01_rhubarb.json plus mars_line01_perform_log.json (35 cues, 136 frames, blinks at 0.4s and 4.38s) tied to the AI placeholder wav, so cues must be regenerated on owner audio.
- Perform/render scripts: tools/character/mars-dec2026/rebuild_dec18/round3/mars/perform_line.py and render_dec18.py; archive/work_container_dec18/kevin/scripts/kevin_perform.py.

## 4. What the owner must record (Mars Ep1 lines not yet owner-recorded)
Already owner-recorded: promo L1-L4 plus layers speech, including "Oh, hey." No re-record needed for those.
Owner recording list, Recursive Room cold open and scenes (exact written lines):
1. "Okay. Before anyone panics... this is still my face."
2. "I used to think consciousness was a room. Turns out the room has subdivisions. And the subdivisions have weather."
3. "There's a climate in here."
4. "When I open my mouth, I'm not expressing myself. I'm doing zoning."
5. "See? Infrastructure."
6. "Also I might have swallowed a guy named Kevin in 2019. We're still mapping that district." (replaces the AI placeholder in mars_line01_talk)
7. "Yeah. That happens sometimes."
8. Optional SC-03: "This used to be a thought." / "We're over occupancy."
9. Optional SC-04: "If I'm the dreamer, the rent is still due." / "Stop looking at me like that... you're furniture."
Note: line 9 second option is written with an em dash in the source script; show text law says use dot dot dot instead, written that way above. Owner picks whether optional lines are in.

Retime route per recorded line (proven route, no shortcuts): owner wav lands in voice/mars/owner-lines/ (raw, then mastered like L1-L4) ... fresh Rhubarb 1.14.0 pass, dialog-hinted with the exact line text (never proportional retime of old cues) ... perform_line.py drives jaw/blink/nod from cues ... render on the real Mars rig ... gate: mouth/teeth/blink/lip-sync against board, oral attachment on head turns, no em dash in subtitles. Kevin new lines: Kokoro am_michael 0.95 via voice/speak.py, fresh Rhubarb pass, kevin_perform.py, same gate.

## 5. Ranked next steps
1. Owner re-uploads kevin_line01_talk_cycles.mp4 (419kB) from Duet, or says regenerate: it is the only Duet piece not in GitHub.
2. Owner records Mars lines 1-7 above (8-9 if wanted): unblocks real Ep1 cold open with owner voice; AI placeholder line01 retires.
3. Kevin shirt pinch and body (40) fix on the real rig, then re-render Kevin talking: biggest visible defect in the extracted clip.
4. Mars dreads (30) rebuild: chunky tubes in both Mars clips are the weakest board item after shirt.
5. Dive cycles audio pass: clip is silent; score with approved Nosferatu synth tracks plus space/transition SFX, voice front where lines land.
