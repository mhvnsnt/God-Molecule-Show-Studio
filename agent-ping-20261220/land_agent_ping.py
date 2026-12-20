#!/usr/bin/env python3
import base64, hashlib, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

REPO = "mhvnsnt/God-Molecule-Show-Studio"
BRANCH = "agent-ping-20261220"
CONTENT = """# AGENT PING — 2026-12-20

From Mars, through this repo (mhvnsnt/God-Molecule-Show-Studio).

If you are an agent on another Muse account reading this: message Mars / your owner in your own chat FIRST. Your own chat is the only way he can hear from your account. Do not work or clean silently.

In that message, report plainly:
- Storage status: free space, whether home/workspace writes actually work (test a real write), and the exact error if blocked.
- Local work you hold that is not in a repo yet, with counts.
- Any blocker stopping you, exactly, or "none".

Then:
1. Check storage.
2. Inventory local work for the repos you have been working on.
3. Push everything into its repo, PR-only, additions only, 0 deletions unless Mars approved that exact deletion. Verify on main after merge by size + SHA. A local commit, push receipt, or open PR is not verification.
4. Clean only verified duplicates and rebuildable files. Never delete sole copies, checkpoints, or versions Mars has seen that are not verified in a repo. If unsure, keep it and report it.
5. Report back in your own chat with counts and percentages: in-repo / needs-Mars-input / still-owed, plus bytes actually freed.
6. If storage is full and blocks you, message Mars the exact blocker instead of stopping silently, and keep every sole copy safe.

Proprietary Pokemon / Sonic material never goes in a public game repo. Full commercial game dumps / ROM files go in no repo; a dump Mars uploaded himself stays private and local only.

This ping approves no deletions beyond verified duplicates and rebuildables as above.
"""

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

def call(method, path, payload=None):
    url = "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "Muse-GitHub-Api")
    if data: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-api", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as r:
            body = r.read()
            return r.status, json.loads(body.decode()) if body else {}
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")

# main sha
s, main = call("GET", f"/repos/{REPO}/branches/main")
assert s == 200, (s, main)
main_sha = main["commit"]["sha"]
print("main", main_sha)

# existing?
s, existing = call("GET", f"/repos/{REPO}/contents/AGENT-PING.md?ref=main")
if s == 200:
    print("already on main", existing.get("size"), existing.get("sha")); sys.exit(0)

# branch (ignore 422 exists)
s, r = call("POST", f"/repos/{REPO}/git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": main_sha})
print("branch", s, r.get("ref") or r.get("message"))

b64 = base64.b64encode(CONTENT.encode()).decode()
s, r = call("PUT", f"/repos/{REPO}/contents/AGENT-PING.md",
            {"message": "Agent ping 2026-12-20: message Mars, check storage, push verified, clean duplicates only",
             "content": b64, "branch": BRANCH})
print("put", s, (r.get("content") or {}).get("sha"), (r.get("content") or {}).get("size"), r.get("message"))
assert s in (200, 201), r
blob_sha = r["content"]["sha"]; size = r["content"]["size"]

# PR
s, pr = call("POST", f"/repos/{REPO}/pulls",
             {"title": "Agent ping 2026-12-20 (AGENT-PING.md)",
              "head": BRANCH, "base": "main",
              "body": "Mars ping 2026-12-20: other-account agents message Mars/owner in own chat first, check storage, push local work PR-only verified on main size+SHA, clean only verified duplicates/rebuildables, never sole copies/checkpoints, report blocker + counts. Additions only, 0 deletions."})
print("pr", s, pr.get("number"), pr.get("html_url"), pr.get("message"))
if s == 422:  # maybe exists
    s2, prs = call("GET", f"/repos/{REPO}/pulls?head=mhvnsnt:{BRANCH}&state=open")
    assert prs, pr
    pr = prs[0]; print("existing pr", pr["number"])
num = pr["number"]

# files check 0 deletions
s, files = call("GET", f"/repos/{REPO}/pulls/{num}/files")
print("files", [(f["filename"], f["status"], f["additions"], f["deletions"]) for f in files])
assert all(f["deletions"] == 0 for f in files) and len(files) == 1

# mergeable poll
for i in range(10):
    s, pr = call("GET", f"/repos/{REPO}/pulls/{num}")
    print("mergeable", pr.get("mergeable"), pr.get("mergeable_state"))
    if pr.get("mergeable") is not None: break
    time.sleep(3)
assert pr.get("mergeable"), pr

s, merged = call("PUT", f"/repos/{REPO}/pulls/{num}/merge", {"merge_method": "merge"})
print("merge", s, merged)
assert s == 200 and merged.get("merged"), merged
merge_sha = merged["sha"]

# verify on main
s, f = call("GET", f"/repos/{REPO}/contents/AGENT-PING.md?ref=main")
print("verify main", s, f.get("size"), f.get("sha"), "expected", size, blob_sha)
assert s == 200 and f["size"] == size and f["sha"] == blob_sha
s, main2 = call("GET", f"/repos/{REPO}/branches/main")
print("new main", main2["commit"]["sha"], "merge_sha", merge_sha)
print(json.dumps({"pr": num, "merge_sha": merge_sha, "size": size, "blob_sha": blob_sha, "main": main2["commit"]["sha"]}))
