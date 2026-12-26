#!/usr/bin/env python3
"""Commit files to branch via GitHub API (base_tree) - local blobless clone
cannot fetch missing trees over throttled network. Usage:
api_commit.py <parent_sha> <branch> <message> <repo_path=local_path>..."""
import base64, json, subprocess, sys, pathlib
parent, branch, msg = sys.argv[1], sys.argv[2], sys.argv[3]
pairs = [a.split("=", 1) for a in sys.argv[4:]]
REPO = "repos/mhvnsnt/God-Molecule-Show-Studio"
def api(method, path, payload=None):
    cmd = ["gh", "api", "-X", method, f"{REPO}/{path}", "--input", "-"]
    r = subprocess.run(cmd, input=json.dumps(payload or {}), capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"{method} {path}: {r.stderr} {r.stdout}")
    return json.loads(r.stdout)
base_tree = api("GET", f"git/commits/{parent}")["tree"]["sha"]
tree = []
for repo_path, local in pairs:
    data = pathlib.Path(local).read_bytes()
    blob = api("POST", "git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": repo_path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", repo_path, len(data), blob["sha"][:8], flush=True)
new_tree = api("POST", "git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
commit = api("POST", "git/commits", {"message": msg, "tree": new_tree, "parents": [parent]})["sha"]
try:
    api("POST", "git/refs", {"ref": f"refs/heads/{branch}", "sha": commit})
    print("ref created", branch)
except SystemExit:
    api("PATCH", f"git/refs/heads/{branch}", {"sha": commit, "force": False})
    print("ref updated", branch)
print("COMMIT", commit)
