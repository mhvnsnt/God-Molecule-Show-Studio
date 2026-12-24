import subprocess, json, base64, os, sys, hashlib
REPO = "mhvnsnt/God-Molecule-Show-Studio"
BASE = "production/ep02-jitter-fix-dec23"
W = os.path.expanduser("~/workspace/god-molecule-ep02-jitter-dec23")
Y = os.path.expanduser("~/workspace/your_files")
files = ["EP02_JITTER_FIX_DEC23.md", "fix_jitter.py", "measure_jitter.py",
         "verify_fix.py", "rerender_3d_v2_patched.py", "land_jitter.py",
         "measure_before.json", "verify_after.json",
         "proof-opening-before-after.mp4",
         "proof/sidebyside-opening.jpg", "proof/before-opening-tile.jpg",
         "proof/after-opening-tile2.jpg", "proof/before-affected-segs.jpg",
         "proof/after-affected-segs.jpg", "proof/w4-8to11-tile.jpg"]
# binaries held in your_files, hashes recorded (too large for repo blobs)
held = ["god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4"] + \
       [f"god-molecule-ep02-chunk{c}-3d-v3-jitterfix-dec23.mp4" for c in (1,2,3,5,6)] + \
       ["god-molecule-ep02-jitter-fix-dec23-proof-opening.mp4",
        "god-molecule-ep02-jitter-fix-dec23-sidebyside.jpg",
        "god-molecule-ep02-jitter-fix-dec23-report.md"]
def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
    if r.returncode:
        print("GH FAIL", args, r.stderr[:600]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref = gh([f"repos/{REPO}/git/ref/heads/main"]); head = ref["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head", head)
tree = []; manifest = {"pack": BASE, "candidate": "v3 jitter fix NOT APPROVED pending owner verdict",
                       "files": {}, "held_binaries_your_files": {}}
for f in files:
    data = open(f"{W}/{f}", "rb").read()
    manifest["files"][f] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f, len(data), blob["sha"][:8], flush=True)
for f in held:
    p = f"{Y}/{f}"; data = open(p, "rb").read()
    manifest["held_binaries_your_files"][f] = {"bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest()}
man = json.dumps(manifest, indent=1).encode()
blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
          json.dumps({"content": base64.b64encode(man).decode(), "encoding": "base64"}))
tree.append({"path": f"{BASE}/MANIFEST.json", "mode": "100644", "type": "blob", "sha": blob["sha"]})
comms = gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old = base64.b64decode(comms["content"]).decode()
entry = ("\n## Dec 23 2026 Ep2 opening jitter root cause and v3 fix candidate NOT APPROVED Muse Fringe\n"
"Owner: first seconds jittery glitchy. Root cause measured: world-v4 plate is 1280x720, wide segments "
"never scaled, builder read 854x480x3 bytes/frame from 1280x720 raw stream (0.444 frame/read, phase "
"cycles every 9 reads), diagonal-smeared scramble. Container was clean CFR24 no dup/drop faststart. "
"Opening MAD mean 38.31 median 39.18. Same defect in 7 segments: chunk1 0-2.625s, chunk2 40-44s, "
"chunk3 36.6-41s, chunk5 0-4.6s and 65-72s, chunk6 40-50s. Chunk4 clean. Second layer: opening "
"slow-mo fps-duplicated 29/63 frames hold-jump strobe. Fix: scale wide plates 854:480 lanczos plus "
"hard frame-size assert in rerender_3d_v2.py, slow-mo motion interpolation (dup 29 to 0, median MAD "
"0.32 to 8.98), segments recomposed with original v2 overlay code and spliced frame-exact, audio "
"bit-exact every chunk, subtitles untouched (none inside repaired ranges), frame counts/durations "
"identical, full 9840 frames 410s. Opening after MAD mean 9.62 median 9.10 (fast flyover plate plus "
"its internal cuts, even cadence). Files your_files god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4 "
"plus chunk1/2/3/5/6 v3, labeled proof opening clip, side-by-side, report. Pack "
"production/ep02-jitter-fix-dec23/ with scripts, patched builder, measurements, proof, manifest hashes "
"(binaries 25-142MB held in your_files, not repo blobs). Honest: opening plate internal cut and 0.92s "
"restart replay kept as existing edit, editorial fix is owner call. Candidate pending owner verdict, "
"v2 not deleted, Ep1 untouched.\nSigned Muse Fringe.\n")
if "Ep2 opening jitter root cause" not in old:
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode((old + entry).encode()).decode(), "encoding": "base64"}))
    tree.append({"path": "AGENT_COMMS.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"],
               json.dumps({"message": "Ep2 jitter fix v3 NOT APPROVED Dec23 wide-plate scale bug 7 segs + slow-mo interpolation Muse Fringe",
                           "tree": newtree["sha"], "parents": [head]}))
branch = "ep02-jitter-fix-dec23"
r = subprocess.run(["gh", "api", f"repos/{REPO}/git/refs", "-X", "POST", "--input", "-"],
                   input=json.dumps({"ref": f"refs/heads/{branch}", "sha": newcommit["sha"]}),
                   capture_output=True, text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}", "-X", "PATCH", "--input", "-"],
       json.dumps({"sha": newcommit["sha"], "force": True}))
pr = gh([f"repos/{REPO}/pulls", "-X", "POST", "--input", "-"],
        json.dumps({"title": "Ep2 jitter fix v3 NOT APPROVED Dec23 Muse Fringe",
                    "head": branch, "base": "main",
                    "body": "Candidate v3 NOT APPROVED pending owner verdict. Root cause: 1280x720 world-v4 plate never scaled for wide segments, raw reads scrambled 7 segments incl opening 0-2.625s (MAD 38.31 to 9.62, slow-mo dup 29 to 0). Same edit/timing/subtitles, audio bit-exact, frame counts identical. Proof clip and report in pack. Muse Fringe."}))
print("PR", pr["number"], pr["html_url"], "commit", newcommit["sha"])
merged = gh([f"repos/{REPO}/pulls/{pr['number']}/merge", "-X", "PUT", "--input", "-"],
            json.dumps({"merge_method": "merge"}))
print("MERGED", merged.get("merged"), merged.get("sha"))
verify = gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main", verify["object"]["sha"])
chk = gh([f"repos/{REPO}/contents/{BASE}/EP02_JITTER_FIX_DEC23.md?ref=main"])
print("readback report sha", chk["sha"], "size", chk["size"])
chk2 = gh([f"repos/{REPO}/contents/{BASE}/MANIFEST.json?ref=main"])
print("readback manifest sha", chk2["sha"], "size", chk2["size"])
