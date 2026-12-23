# HANDOFF — God-Molecule-Show-Studio

## Dec 19, 2026 wave (read first)
Owner orders + honest board: `docs/DEVLOG_2026-12-19.md`. Tools/systems registry: `docs/TOOLS_SYSTEMS_REGISTRY.md`.
- Dive video landed: `world/god_molecule_nested/renders/god_molecule_dive.mp4` (265f, 11s) + contact sheet. Rebuild: `scripts/ply_to_npz.py` then `scripts/splat_dive.c`.
- Kevin talking landed: `assets/characters/kevin/face_rig/renders/kevin_line01_talking.mp4` (151f, voice) + contact sheet. Route: kevin_export.py + kevin_frames_export.py + kevin_prep.py + kevin_render.c (Cycles OOM / Eevee no-GPU on VM; Blender 5.3.1 wired).
- Next: Mars/Kevin defects to 100% (mouth corners, tongue spike, lid slivers, Kevin shirt pinch gate FAIL, dreads physics), then world dressing quality (lighting/water/weather/vegetation/particles/god rays/physics-breaking), promo + episode. Video proof every wave.

**Last updated: 2026-12-18 22:20 CT (America/Chicago); previous update 2026-11-22.**
**Repo:** `mhvnsnt/God-Molecule-Show-Studio` (PUBLIC, ~303 MB), default branch `main`.
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 0. Latest state (Dec 14 to Dec 18 2026): cast blinking, talking, and the nested world

Marq, Dec 18 2026 10:20 PM CT (verbatim): "Alright, it's 10:20 p.m. right now, and you gotta get all the work pushed to the repo. Don't hold anything hostage. Get all the handoff documents saying everything you got done, and get everything on your computer into all the appropriate repos. Get all the documents made, and get everything merged into main and clean. And then we keep working on everything."

Every Marq quote for this work is logged verbatim in `tools/character/mars-dec2026/rebuild_dec18/WORKLOG.md`. Gates (the bar nothing may regress past) are in `tools/character/mars-dec2026/rebuild_dec18/GATES.md` (18 gates).

| Area | % to 100 | Proof | What is left |
|---|---|---|---|
| Mars mouth cavity (auto-placed, gated) | 90 | `rebuild_dec18/round3/mars/build_g_mouthrim_log.json` | faint upper-lip texture streaks (rebake from MARS_source.glb) |
| Mars teeth / gums / tongue (GNM, Apache-2.0) | 85 | same | tongue tip shape pass |
| Mars blink (sealed, lids read as skin) | 90 | blink + lidskin logs | none blocking |
| Mars lip sync from a voice (Rhubarb) | 75 | `round3/mars/mars_line01_talk.mp4` | real voice; jaw/tongue polish |
| Mars dread physics | 30 | spring-dampers in the talk clip | per-strand sim |
| Kevin face rig (landmarks, blink, mouth, teeth, jaw) | 85 | `assets/characters/kevin/face_rig/` | eye shards in the Tripo scan texture |
| Kevin talking clip | 70 | `face_rig/renders/kevin_line01_talk.mp4` | real voice (test voice is CC BY-NC-SA, internal only) |
| Kevin body motion (full skeleton) | 40 | GATE A log | shirt pinch with arms down: needs a re-skin |
| Nested splat world (5 levels, Mars to molecule) | 60 | `world/god_molecule_nested/` (PLY, stills, dive video, viewer) | modelled sets per level; viewer browser test |
| Promo | 5 | | cut from talk clips + dive |
| Episode | 5 | | scenes, script, voices |

How each piece is made: Mars chain `tools/character/mars-dec2026/rebuild_dec18/` (README + WORKLOG); Kevin chain `assets/characters/kevin/face_rig/scripts/` (a -> b -> body_c -> perform); world `world/god_molecule_nested/README.md`.

Everything from the working computer that was not already in a repo is in `archive/work_container_dec18/` (Mars derived builds and proofs, Kevin intermediate blends and face crops, diagnostic scripts, probe renders). Left out on purpose, with how to get them back: decoded GLBs (`gltf-transform copy` on the repo GLBs), Rhubarb 1.14 and Piper (public releases; tools/voice has the install notes), the "ryan" Piper voice (CC BY-NC-SA, never ship), the GNM clone (public Apache-2.0 repo).

Sister work: TRIPPEDD-Production-Studios- main also has real-time EEVEE God Molecule builders (void, door, Kevin, molecule) from another session (PR 326, Dec 18).

## 1. What this repo is

The God Molecule show studio — "God molecule by TRIPPEDD Production studios". A show repo under the TRIPPEDD umbrella: production work, rigs, animation references, and the tooling around the God Molecule show. (Do not confuse it with `God-molecule-production-stage`, the separate private tooling repo — see §5.)

## 2. Where we're at

### DONE
- **Clobber recovery (2026-10-17):** `recover/god-molecule-clobber-2026` merged — the repo was recovered after a clobber, and the anti-clobber laws landed in `AGENTS.md` the same day.
- **Working method statement (2026-10-27):** `WORKING-METHOD.md` landed.

### IN PROGRESS
- **Open PRs — the Ashes rig repair thread:** #34 (Ashes standard rig: full part-separation repair — braids, hood outer/inner, jaw, neck, bust); #35 (Ashes TURNFIX: real mesh-deform head turn + nod, follow-on to #34). Next step: land #34 first, then #35 — the turn fix builds on the part-separation repair.
- Last push 2026-11-20 (method sync). No new show work recorded since 2026-10-27 beyond the rig PRs.

### BLOCKED
- Nothing recorded as blocked. If the rig repair stalls, the blocker and the route around it must be written down here — not left as a silent gap.

## 3. What we're working toward

The God Molecule show, built to the TRIPPEDD studio standard: rigs that actually turn (real mesh-deform head turn + nod, not a fake), parts properly separated, and every model assembled perfectly like its source or it does not ship. Bar for done: the Ashes rig passes its part-separation repair and turn fix, proven on the real model with his eyes on it.

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **Real-source-only:** every part comes from the actual source code and files, wired up fully. No hand-tooled lookalikes, no fake panels.
- **Anti-clobber / no-data-loss:** never wipe or overwrite another lane's work — this repo was already clobbered once (2026-10-17) and recovered.
- **Pre-made parts first:** use existing parts/kits before building anything new.
- **No-gaps / solve-it law:** a gap or block is never the end of the work — route-switch until it's done or every reasonable route is exhausted with exact errors recorded.

## 5. Key files and paths

| What | Where |
|---|---|
| Agent rules (read first) | `AGENTS.md`, `WORKING-METHOD.md`, `ANIMATION-REFERENCE.md` |
| Docs | `docs/`, `production_conversations/` |
| App / source | `src/`, `index.html`, `server.ts`, `package.json` |
| Tooling | `tools/`, `config/`, `infra/`, `ops/` |
| Artifacts | `artifacts/`, `.trippedd_assets/`, `ai-body-replace/` |
| Sister repo (tooling, private) | `mhvnsnt/God-molecule-production-stage` — animation and Blender tooling |

## 6. Open decisions needing the owner

- **Rig repair scope (#34 / #35):** the part list (braids, hood, jaw, neck, bust) and the turn fix are the PRs' scope — if he wants more or less, that's his call, not a lane's.
- **Show direction past the rig:** what the next God Molecule milestone is after the rig passes — his call.

## 7. How to pick up

1. Read this HANDOFF.md first, then `AGENTS.md` and `ANIMATION-REFERENCE.md`.
2. Check the two open rig PRs (#34, then #35) before starting anything — land them in order.
3. Resume from the stated next step — never restart, never re-derive finished work.
4. Land work branch → PR → merge, add-only. Stage finished work to the repo as it lands.
5. Update this HANDOFF.md in the same PR when the state changes. Verify with your own eyes before claiming anything done.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->

## Flora/fauna Dec 23 2026
See world/flora-fauna-dec23/REPORT.md + FLORA_FAUNA_REGISTRY_DEC23.json. NOT APPROVED. Next: owner verdict; rig/articulate static fauna or pull rigged CC0 fauna; lower proof camera for creature closeups; Mars grade desaturate.

## Peanut topology Dec 23 (candidate, NOT APPROVED)
- Pack: `episode1-dec20/peanut-topology-dec23/PEANUT_TOPOLOGY_DEC23.md` — weld/stitch/flips/orientation/seal-skirt cure, gate + before/after contact + talk video, binaries local-active with MANIFEST.sha256 hashes and rebuild route.
- Remaining: black mouth-corner gap in talk + wrinkly corner outline extreme closeup; next cure = corner seam re-bridge if owner wants it gone. Teeth size perfect/unchanged, do not resize. Episode 1 untouched.
