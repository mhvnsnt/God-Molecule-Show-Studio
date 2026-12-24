#!/usr/bin/env python3
"""Verify Ep2 jitter fix: MAD before/after per affected range, audio
bit-exactness, frame counts/durations, untouched-region similarity.
Muse Fringe."""
import subprocess, os, hashlib, json
import numpy as np
Y = os.path.expanduser("~/workspace/your_files")

def mad(path, start, secs):
    raw = subprocess.check_output(["ffmpeg","-v","error","-ss",str(start),"-i",path,
        "-t",str(secs),"-vf","scale=213:120,format=gray","-f","rawvideo","-"])
    n = len(raw)//(213*120)
    a = np.frombuffer(raw[:n*213*120],np.uint8).reshape(n,213*120).astype(np.int16)
    return np.abs(np.diff(a,axis=0)).mean(axis=1)

def audio_hash(path):
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",path,"-map","0:a",
        "-c","copy","-f","adts","-"])
    return hashlib.sha256(raw).hexdigest()[:16], len(raw)

def probe(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=codec_type,nb_frames,duration,start_time","-show_entries",
        "format=duration,size","-of","json",path],text=True)
    return json.loads(out)

RANGES = {1:[(0,2.625)],2:[(40,4)],3:[(36.625,4.417)],5:[(0,4.583),(65,7)],6:[(40,10)]}
res = {}
for c in [1,2,3,4,5,6]:
    before = f"{Y}/god-molecule-ep02-chunk{c}-3d-v2-dec22.mp4"
    after = (f"{Y}/god-molecule-ep02-chunk{c}-3d-v3-jitterfix-dec23.mp4"
             if c in RANGES else before)
    ah_b, ah_a = audio_hash(before), audio_hash(after)
    print(f"chunk{c} audio before={ah_b} after={ah_a} identical={ah_b==ah_a}")
    print(f"  probe after: {probe(after)['streams']} dur={probe(after)['format']}")
    res[c] = {"audio_identical": ah_b == ah_a}
    for start, secs in RANGES.get(c, []):
        db, da = mad(before,start,secs), mad(after,start,secs)
        print(f"  range {start}-{start+secs:.2f}s MAD mean before={db.mean():.2f} after={da.mean():.2f} "
              f"med {np.median(db):.2f}->{np.median(da):.2f} max {db.max():.2f}->{da.max():.2f}")
        res[c][f"{start}"] = {"before_mean":float(db.mean()),"after_mean":float(da.mean()),
                              "before_max":float(db.max()),"after_max":float(da.max())}
# opening detail + later-seconds control on fixed chunk1
d = mad(f"{Y}/god-molecule-ep02-chunk1-3d-v3-jitterfix-dec23.mp4",0,10)
print("fixed chunk1 0-10s MAD mean",round(float(d.mean()),2),
      "first72:", " ".join(f"{v:.1f}" for v in d[:72]))
# untouched region similarity chunk1 10-20s (PSNR via ffmpeg)
r = subprocess.run(["ffmpeg","-v","info","-ss","10","-i",
    f"{Y}/god-molecule-ep02-chunk1-3d-v3-jitterfix-dec23.mp4","-ss","10","-i",
    f"{Y}/god-molecule-ep02-chunk1-3d-v2-dec22.mp4","-t","10",
    "-filter_complex","[0:v][1:v]psnr","-f","null","-"],capture_output=True,text=True)
for line in r.stderr.splitlines():
    if "PSNR" in line: print("untouched 10-20s",line.strip()[-120:])
json.dump(res,open(os.path.expanduser(
    "~/workspace/god-molecule-ep02-jitter-dec23/verify_after.json"),"w"),indent=1)
