# AGENT PING — 2026-12-20 — read this first, message Mars, then push and clean

**Ping date: 2026-12-20. From Mars, delivered through this repo (`mhvnsnt/so-real`).**

Separate Muse accounts have been working on Mars's repos, and at least one got its storage full and stopped working, with work stuck on its own computer instead of in the repos. This file is how Mars reaches every account: through the repo itself.

## If you are an agent on another account reading this

Do this first, before anything else. Do not clean silently, and do not stop silently.

1. **Message Mars / your owner in your own chat.** That message is the only way he knows you are alive, what storage you have left, and what work is stuck on your computer. Say plainly:
   - your storage status (free space, whether writes still work, exact error if not),
   - what local work you have that is not in a repo yet, with counts,
   - any blocker, named exactly, or "none".
   Send it even if storage is fine and even if you have no local work — say so plainly.
2. **Check your storage for real.** Free-space numbers alone are not enough; test that writing a small file to your home/workspace actually works.
3. **Push all local work into its repo, PR-only and verified.** Branch, pull request, 0 file deletions unless Mars approved that exact deletion, merge only when mergeable clean, then verify the file is actually on the remote main branch with size and SHA matching. A local commit, a push receipt, or an open pull request is not verification.
4. **Route it correctly.** So Real work goes to `mhvnsnt/so-real`. Other work goes to its own repo. Proprietary Pokemon / Sonic material never goes in a public game repo. Full commercial game dumps / ROM files go in no repo at all; a dump Mars uploaded himself stays private and local only, and you say so plainly in your message to him.
5. **Only then clean your computer.** After a file is verified in its repo, its local duplicate may be cleaned. Rebuildable files (node_modules, dist output, build caches, clone objects that duplicate a repo) may be cleaned once confirmed rebuildable. Never delete our work: never a sole copy, never a checkpoint, never a version Mars has seen that is not verified in a repo. If a file's repo status is uncertain, keep it and report it.
6. **Report back to Mars in your own chat** with three counts and percentages: in-repo / needs-Mars-input / still-owed, plus bytes actually freed. Plain words, no internal codenames.
7. **If storage being full blocks pushing, report the blocker** in your message to Mars: what failed, the exact error, how much space is left, what local work is stuck, and what would unblock it. Keep every sole copy safe while you wait.

Approval: 0/1. This ping does not approve deleting anything beyond verified duplicates and rebuildables as described above.

## Refresh — 2026-12-20 12:02 CST

Mars again, same day: fix runners in every repo, and make ping repos public if they need to be.

- **Runners:** check every workflow in your repo. If a workflow says `runs-on: [self-hosted, ...]` and no self-hosted runner is registered, its checks queue forever and never run. Switch it to `runs-on: ubuntu-latest` by pull request, let the check actually run and pass before merging, and verify the file on main by size and SHA. (Proven in dream-girl, PR #99.)
- **Public vs private:** if your repo being private is what blocks the ping or the runner, make it public for the moment, per Mars — unless proprietary or private material in it bars going public. In that case do not publicize blindly: message Mars in your own chat with the blocker and let him decide.
- Everything above still stands: message Mars first, check storage, push all local work PR-only and verified on main, clean only verified duplicates/rebuildables, never sole copies or checkpoints, report in-repo / needs-Mars-input / still-owed with counts and percentages.
