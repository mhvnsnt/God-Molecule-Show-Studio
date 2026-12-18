#!/bin/bash
# shipit.sh "<title>" : push branch, open PR to main (or reuse), merge it.
set -e
cd /home/user/god-molecule-show-studio
R=mhvnsnt/god-molecule-show-studio; B=claude/project-thread-21j9wk
git push -q -u origin $B
N=$(gh api "repos/$R/pulls?head=mhvnsnt:$B&state=open" --jq '.[0].number')
if [ -z "$N" ]; then N=$(gh api -X POST repos/$R/pulls -f title="$1" -f head=$B -f base=main -f body="$1

Additions only (see commit messages for any deletions: none).

🤖 Generated with [Claude Code](https://claude.com/claude-code)" --jq .number); fi
sleep 3
gh api -X PUT repos/$R/pulls/$N/merge -f merge_method=merge --jq .merged
git fetch -q origin main && git merge -q --ff-only origin/main 2>/dev/null || git merge -q --no-edit origin/main
