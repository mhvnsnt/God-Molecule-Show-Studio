# God-Molecule-Show-Studio — repo state (Dec 23, 2026)

Repo: `mhvnsnt/God-Molecule-Show-Studio`
Checked: 2026-12-23 ~14:39-14:41 CST. No push, no delete, no approval-card writes.
Methods used: `git ls-remote` (origin HEAD/main), plain-text reads of the existing
clone's root files, and the public GitHub repo page fetched as text
(crawled 2026-12-23 20:40 UTC). No secrets values are recorded here.

## Execution-risk stop (read first)

The first local-git inspection of `~/workspace/gm-kevin-face-land` returned a
system execution-risk flag on that content. Per that notice, no further git
commands were run inside the clone, and no fresh clone/checkout was made under
`~/workspace/god-molecule-sweep-dec23/repo-check`. Plain file viewing and the
public web page were used instead.

Consequences — these sub-items could NOT be completed in this lane and need
the owner's plain yes naming the exact step (fresh shallow/sparse clone of
God-Molecule-Show-Studio and git log/tree search inside it, despite the
execution-risk check) before an agent does them:

- Exact commit timestamp/message of origin/main HEAD (date below is from
  project memory, not from git log).
- Full recursive tree / subtree file lists (only the root tree is verified).
- A definitive full-tree search for chunk/base64 files (precedent below is
  from project records + root tree, not a full-tree grep).
- Current-main contents of `AGENT_COMMS.md` / `HANDOFF.md` past the local
  clone's commit (local copies are at PR #122, see below).

This same repo has tripped this flag before (Dec 19 and Dec 21, 2026, per
project memory); prior yeses were not treated as covering this new flag.

## Origin / main HEAD

- `git ls-remote` HEAD and `refs/heads/main`:
  `8d690e34bb49155cb16f5f4daded0442293c3f06`
- Public GitHub page agrees: default branch `main`, current commit
  `8d690e34bb49155cb16f5f4daded0442293c3f06`, 440 commits, visibility Public,
  created 2026-09-11T17:03:10Z, 0 stars/forks/releases/tags, not archived.
- Date: project memory (2026-12-23 notes) identifies `8d690e34` as the
  PR #130 merge (Peanut mouth-clamp/weights/gums) landed Dec 23, 2026.
  Exact time not verified in this lane (see stop note above).
- Recent merge sequence from project memory, consistent with that HEAD:
  PR #126 merge `3558e41` (So Real-systems world quality),
  PR #127 merge `2f97e1c` (Mars restored, NOT APPROVED),
  PR #128 merge `57c270d2` (Kevin eyes/mouth/anatomy v2, NOT APPROVED),
  PR #129 merge `18107c92` (worlds upgrade/registry, gate 52/52),
  PR #130 merge `8d690e34` (Peanut mouth-clamp, current HEAD).

## Existing clone: ~/workspace/gm-kevin-face-land

- Remote: `https://github.com/mhvnsnt/God-Molecule-Show-Studio.git`
  (fetch + push), fetch refspec only `refs/heads/main`.
- Partial clone: `remote.origin.promisor=true`,
  `remote.origin.partialclonefilter=blob:none` (`[blob:none]` on fetch).
- Local HEAD at inspection: `bd9ee5afb5b5bd2a272f50a2a29fe760fe754289`,
  2026-12-22 23:57:41 -0600, "Merge pull request #122 from
  mhvnsnt/peanut-collision-jaw-dec22". Status was clean
  (`## main...origin/main`) against its stale local origin ref.
- So the clone is BEHIND origin/main (PR #122 vs PR #130) — do not treat its
  files as current main.
- Working tree materialized root files only (no subdirectories present on
  disk at inspection): `.env.example`, `.gitattributes`, `.gitignore`,
  `2026-09-11-oral-protrusion-gate (1).md`, two root PNGs, `AGENT-PING.md`,
  `AGENTS.md`, `AGENT_COMMS.md`, `ANIMATION-REFERENCE.md`, `HANDOFF.md`,
  `WORKING-METHOD.md`, `build_mars_oral_bridge (1).py`, `download_drive.cjs`,
  `firebase-applet-config.json`, `index.html`, `metadata.json`,
  `package.json`, `server.ts`, `survey_oral_aperture (1).py`, `test.py`,
  `tsconfig.json`, `vite.config.ts`.
  `git sparse-checkout list` printed nothing before the stop; whether the
  root-only tree is a sparse pattern or an unmaterialized partial checkout
  was not verified further.

## Top-level tree on main (origin, 8d690e34, via public page)

Directories:
`.github`, `.mspawn`, `.trippedd_assets`, `agent-ping-20261220`,
`ai-body-replace`, `archive/work_container_dec18`, `artifacts/evidence`,
`assets/characters/kevin`, `config`, `docs`, `episode1-dec19`,
`episode1-dec20`, `face/gnm`, `infra`, `mars-restored-dec23`,
`ops/autonomous-studio`, `production`, `production_conversations`, `promo`,
`src`, `systems-layer-dec20`, `tools`, `voice`, `world`

Root files:
`.env.example`, `.gitattributes`, `.gitignore`,
`2026-09-11-oral-protrusion-gate (1).md`,
`6b9612a8-1f78-4b39-96a6-175b9fb18fc3.png`, `AGENT-PING.md`, `AGENTS.md`,
`AGENT_COMMS.md`, `ANIMATION-REFERENCE.md`, `HANDOFF.md`,
`WORKING-METHOD.md`, `build_mars_oral_bridge (1).py`, `download_drive.cjs`,
`f4724cea-263e-4b09-9438-0328c8c0749d.png`, `firebase-applet-config.json`,
`index.html`, `metadata.json`, `package.json`, `server.ts`,
`survey_oral_aperture (1).py`, `test.py`, `tsconfig.json`, `vite.config.ts`

Note: some directory entries above are shown by the page as nested paths
(e.g. `archive/work_container_dec18`, `assets/characters/kevin`,
`ops/autonomous-studio`); their parents (`archive/`, `assets/`, `ops/`) are
the actual top-level dirs. No other root entries were listed.

## AGENT_COMMS / HANDOFF presence and last entries

- `AGENT_COMMS.md`: present at root on main.
- `HANDOFF.md`: present at root on main.
- `HANDOFF_INDEX.md`: NOT present in the root tree on main (no such entry).
  Coordination files at root are `AGENT_COMMS.md`, `HANDOFF.md`,
  `AGENT-PING.md`, `AGENTS.md`, `WORKING-METHOD.md`, `ANIMATION-REFERENCE.md`.
- Local clone copies (at PR #122, 2026-12-22 — may lag current main):
  - `AGENT_COMMS.md` contains a single dated entry:
    "2026-12-21 14:01 CST — owner order (verbatim…)" (everything pushed/
    merged cleanly into repos, nothing held hostage), plus standing rules
    and God Molecule canon reminders. It states the file was created
    Dec 21, 2026 because the repo had handoffs but no `AGENT_COMMS.md`.
    Project memory agrees: created via PR #110, merged main `d82af44d49d8`.
    Whether PRs #123-#130 appended entries is unverified in this lane.
  - `HANDOFF.md` head: "Dec 19, 2026 wave (read first)" pointing to
    `docs/DEVLOG_2026-12-19.md` and `docs/TOOLS_SYSTEMS_REGISTRY.md`;
    "Last updated: 2026-12-18 22:20 CT"; repo described there as
    "PUBLIC, ~303 MB", default branch `main`. Body covers Dec 14-18 state,
    key paths (`docs/`, `production_conversations/`, `src/`, `tools/`,
    `config/`, `infra/`, `ops/`, `artifacts/`, `.trippedd_assets/`,
    `ai-body-replace/`), branch→PR→merge rule, anti-clobber/no-data-loss.

## How previous packs landed (path pattern)

Pattern: dated, self-contained pack folders, landed branch→PR→merge to main
(main is PR-protected per project memory), with a manifest/report and
read-back verification on origin/main; binaries often excluded (see LFS).

Verified examples from project records + root tree:

- `episode1-dec20/ep02-3d-v2-dec22/` — PR #115, main `60b1eb23`, 8 files
  (REPORT_V2, OFFICIAL_RIGS, REMAINING_BATCHES, gate script, rerender
  script, contact, side-by-side, `MANIFEST.sha256`), read-back 8/8 sha256
  verified; deliverable clips and official rig sources stayed local-active.
- `episode1-dec20/ep02-voice-dec22/` — PR #116, main `17af2882`, 5 files,
  read-back sha256 5/5 verified.
- `episode1-dec19/` and `episode1-dec20/` — top-level dated episode packs.
- `systems-layer-dec20/`, `agent-ping-20261220/` — dated top-level packs.
- `mars-restored-dec23/` — newest dated top-level pack (present on main at
  HEAD; matches PR #127 Mars-restored era).
- `archive/work_container_dec18/` — Dec 18 working-container archive pack.
- `docs/game-file-pull-dec20/` — PR #99, main `928e8b85`, sha256 manifest.
- Lean-pack precedent: PR #108 main `d566c357185b` (Godot physics v2, lean
  dataset with MANIFEST/REPORT/gate artifacts); PR #112 main `89b0e534`
  (Dec 21 wave packs, 63/63 files blob-hash verified).
- Scripts/proof/manifests-only precedent: Peanut PR #119/#120 landed
  scripts/proof/manifests only, binaries local-active; PR #130 (HEAD)
  likewise notes binaries local-active.

So a new sweep pack fits the established pattern as e.g.
`<topic>-dec23/` at root or nested under `episode1-dec20/<topic>-dec23/`,
with `MANIFEST.sha256` + report, PR-merged, read-back verified — not a
direct push to main.

## Chunking / base64 precedent

- No base64-chunk / `source_chunks`-style precedent was found for THIS repo
  in project memory or the root tree. (That chunking precedent is XXXSL /
  XXXSL-assets, a different repo — do not assume it exists here.)
- This repo's established large-binary handling is the opposite: exclude the
  binary, land scripts/proof/manifests/hashes, keep the binary local-active
  with rebuild instructions. Examples: three tree GLBs excluded in PR #112
  for lack of git-lfs, staying local-active with rebuild scripts and hashes;
  Ep2 v2 clips/rig sources local-active (PR #115); Peanut binaries
  local-active (PR #119/#120, #130).
- Caveat: a definitive full-tree filename search for chunk/base64 files was
  not run (execution-risk stop above), so absence is "none found in records
  searched", not proven for every subtree.

## LFS presence (.gitattributes)

Present at root. Local copy (PR #122) contents, in full:

```
*.blend filter=lfs diff=lfs merge=lfs -text
*.glb filter=lfs diff=lfs merge=lfs -text
*.mp4 filter=lfs diff=lfs merge=lfs -text
*.npz filter=lfs diff=lfs merge=lfs -text
*.h5 filter=lfs diff=lfs merge=lfs -text
```

So LFS is configured for `.blend`, `.glb`, `.mp4`, `.npz`, `.h5` — but
project records repeatedly show lanes lacking git-lfs locally and excluding
GLBs/binaries rather than pushing LFS objects (PR #112, #115, #119/#120).
Whether any LFS objects actually exist on origin, and LFS quota/bandwidth
state, were not verified in this lane.

## Repo size

- Only recorded figure: `HANDOFF.md` (2026-12-18) says "~303 MB", public.
- Current size at HEAD `8d690e34` (440 commits) was not shown on the public
  page fetch and was not measured locally (no clone made; existing partial
  clone is blob:none and root-only, so its disk size is not the repo size).
  Treat ~303 MB as a Dec 18 floor, not current.

## Bottom line for the sweep lane

- Origin/main is `8d690e34` (PR #130, Dec 23); the existing clone is stale
  at PR #122 and partial/root-only — do not land from it as-is.
- No `HANDOFF_INDEX.md`; use `AGENT_COMMS.md` + `HANDOFF.md`.
- Land as a dated pack folder with `MANIFEST.sha256`/report via PR, read-back
  verify; expect binaries to stay local-active unless git-lfs is proven
  working in the landing lane.
- Deeper verification (HEAD timestamp, subtree lists, full chunk/base64
  search, current AGENT_COMMS tail) needs the owner's plain yes for a fresh
  clone + git inspection despite the execution-risk flag.
