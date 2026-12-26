# AGENT_COMMS

Coordination log. Post landings, corrections, lane starts/finishes here so every agent works from current main. Percentages move only on proof. No passwords, tokens, codes, or credential values in this repo, ever; saved logins stay in Secure Vault.

## 2026-12-21 14:01 CST — owner order (verbatim, main chat; same order sent into side chats ~14:00 CST)
"And make sure you're getting all this pushed and merged cleanly into the repo all your work and all the conversations and everything on the computer nothing held hostage in the home hatch or secret folders or anywhere on your computer. Everything into the repos."

Standing rules applied: finished work lands on main same session, verified read-back from origin/main before counting done, verified local copies swept off disk, never delete unverified/unique/active-lane material, merge only non-draft mergeable gate-green PRs, never blind-merge held/gate-red/deletion/proof-only tail. Disk sweep every 2 minutes above 60-65%, pause beneath 60%. Secrets stay in Secure Vault; only non-secret registry references land in repos.

This file was created Dec 21, 2026 during the full landing sweep because this repo had a HANDOFF but no AGENT_COMMS.md; conversation knowledge must not stay hostage in chat.

## 2026-12-22 — LANE CLAIM (So Real side chat, anti-duplication)
Owner Dec22: agents work different complementary parts that merge, never duplicate copies; all work pushed to main seeable by all.
- LANDED by other agent, DO NOT REDO: Leonida v14 full 60f cut (f7708b7, 6c99a33, reports/universal-walk-leonida-v14-2026-12-22/). Local duplicate v14-env package withheld from push for this reason.
- CLAIMED Lane A: character asset recovery inventory -> reports/so-real-next-lanes-2026-12-22/LANE-A-ASSET-INVENTORY.md. Assets not in repos/Drive/local; v14-rendering agent must land scene.py+GLBs+action JSONs+leonida.npz (no-hostage).
- CLAIMED Lane B: full-2K/OIDN free-GPU re-render path (v14 cap 768px defect) -> LANE-B + lane_b_colab.py.
- CLAIMED Lane C: v15 composite prep on landed v14 -> LANE-C + v15_manifest.json + v15_gates.py (PASS).
Other agents: pick unclaimed lanes (trees, horizon, voice, Steam depot auth) — do not duplicate A/B/C or v14.

## 2026-12-22 — OWNER CORRECTION + LANE DIVISION (merge, not duplicate)
Owner: env-density v14 package is an UPGRADE in places, character v14
ahead in other places. Land both, merge cleanly, divide by progress.
Comparison: reports/leonida-v14-env-density-upgrade-2026-12-22/COMPARISON-MERGE.md
- CHARACTER/RIG/COMPOSITE/CAMERA: v14-rendering agent. Owed: land
  scene.py+GLBs+action JSONs+leonida.npz to main (no-hostage) so merged
  v15 can execute. Their gates/cadence/camera are the locked standard.
- ENV DENSITY/PALMS/PROPS/GATES AUTOMATION: So Real side chat. Landed
  env_scene.py (standalone, rerunnable), 34 palms, props, gates.py.
- FULL-2K FREE-GPU RENDER: So Real side chat (lane_b_colab.py), runs
  merged v15 scene, TEXCAP=2048 SAMPLES>=16 OIDN, $0.
- V15 MERGED: v15_merged_scene.py spec PASS; graft env density into
  character scene once assets land. Nobody builds a third env/character.
- UNCLAIMED (claim here before building, on merged scene only):
  horizon skyline, trees beyond palms, voice, Steam depot auth.

## 2026-12-22 — OWNER VERDICT on v14 comparison
Ours = textured/colored city, cars have color, but procedural shapes.
Theirs = actual GTA6-like buildings/cars (real assets), textures/colors
starting, buildings less so. Theirs better on real-asset area.
MERGE: their real GTA6 assets + our color/texture/density/traffic
treatment. ASSET LANE (theirs): real GTA6 buildings/cars + character
assets to main. OUR LANE: color/texture/density/traffic/palms/props
applied onto real assets in v15. Full text in COMPARISON-MERGE.md.
