#!/usr/bin/env python3
"""Measure Ep2 opening jitter: frame pts cadence, duplicate frames,
inter-frame motion (mean abs diff), spikes. Muse Fringe."""
import subprocess, json, sys, os
import numpy as np

def probe_frames(path, seconds=15):
    out = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-read_intervals",f"%+{seconds}","-show_entries",
        "frame=pts_time,duration_time,key_frame,pict_type","-of","csv=p=0",path],text=True)
    rows=[]
    for line in out.strip().splitlines():
        p=line.split(",")
        if len(p)>=4:
            try: rows.append((float(p[1]),float(p[2]),int(p[0]),p[3]))
            except ValueError: pass
    return rows

def diffs(path, start, seconds):
    """Decode gray 213x120 raw, mean abs diff between consecutive frames."""
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path,"-t",str(seconds),
         "-vf","scale=213:120,format=gray","-f","rawvideo","-"]
    raw=subprocess.check_output(cmd)
    n=len(raw)//(213*120)
    a=np.frombuffer(raw[:n*213*120],np.uint8).reshape(n,213*120).astype(np.int16)
    d=np.abs(np.diff(a,axis=0)).mean(axis=1)
    return d

def summarize(name,path):
    print(f"\n== {name} {os.path.basename(path)}")
    fr=probe_frames(path,15)
    pts=np.array([r[0] for r in fr]); dur=np.array([r[1] for r in fr])
    gaps=np.diff(pts)
    print(f"frames(15s)={len(fr)} pts0={pts[0]:.4f} gap min/med/max={gaps.min():.4f}/{np.median(gaps):.4f}/{gaps.max():.4f} "
          f"dur unique={sorted(set(np.round(dur,4)))[:6]} keyframes={[round(r[0],2) for r in fr if r[2]][:8]}")
    for label,start,secs in [("0-3s",0,3),("0-10s",0,10),("10-20s",10,10),("30-40s",30,10),("60-70s",60,10)]:
        d=diffs(path,start,secs)
        dup=int((d<0.05).sum()); near=int((d<0.5).sum())
        # alternation: fraction of adjacent diff pairs where one is <25% of other (stutter signature)
        r=np.minimum(d[:-1],d[1:])/np.maximum(np.maximum(d[:-1],d[1:]),1e-9)
        alt=float((r<0.25).mean())
        print(f" {label}: n={len(d)} MAD mean={d.mean():.2f} med={np.median(d):.2f} p95={np.percentile(d,95):.2f} max={d.max():.2f} "
              f"exactdup={dup} nearstatic={near} alternation={alt:.2f}")
    d=diffs(path,0,10)
    print(" first10s MAD per frame:", " ".join(f"{v:.1f}" for v in d[:72]))
    return d

if __name__=="__main__":
    Y=os.path.expanduser("~/workspace/your_files")
    res={}
    for name,f in [("chunk1-v2","god-molecule-ep02-chunk1-3d-v2-dec22.mp4"),
                   ("full-v2","god-molecule-ep02-full-3d-v2-dec22-clean.mp4"),
                   ("chunk1-v1","god-molecule-ep02-chunk1-3d-dec22.mp4"),
                   ("dec21-clean","god-molecule-ep02-cut-dec21-clean.mp4")]:
        p=f"{Y}/{f}"
        if os.path.exists(p): res[name]=summarize(name,p).tolist()
    json.dump(res,open(os.path.expanduser(
        "~/workspace/god-molecule-ep02-jitter-dec23/measure_before.json"),"w"))
