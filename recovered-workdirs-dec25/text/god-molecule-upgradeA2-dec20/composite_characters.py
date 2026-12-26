"""UpgradeA2: exact Mars/Kevin performance from gapB3d chunk04 (same rigs,
poses, lip-sync curves, camera, grade as render_gapB3d.py chunk04) rasterized
into live Godot 3D world frames instead of the 2D planetgen plate.
Subtitles: exact existing .ass. Audio: stream copy from original chunk."""
import json, math, os, subprocess, sys, glob
import numpy as np
from PIL import Image
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W = "/home/hatch/workspace/god-molecule-promo-redo/work"
E = "/home/hatch/workspace/god-molecule-ep1"
A2 = "/home/hatch/workspace/god-molecule-upgradeA2-dec20"
FPS = 12; DUR = 15.2; NF = int(round(DUR * FPS))
mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
kposes = json.loads(open(os.path.join(W, "kevin_poses.json")).read()[6:])
kev_cues = json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))['mouthCues']
POSE = {"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS = ["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
def smooth(u): u = min(1, max(0, u)); return u*u*(3-2*u)
def lerp_pose(a, b, u):
    return {k: tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}
def blink_at(t, seed_off):
    ph = (t+seed_off) % 3.4
    return max(0.0, 1-abs(ph-0.12)/0.09) if ph < 0.25 else 0.0
def curve(cues):
    tgt = np.zeros((NF, 9))
    for a, b, v in cues:
        p = POSE.get(v, POSE['X'])
        for i in range(max(0,int(a*FPS)), min(NF,int(b*FPS)+1)):
            for k in KEYS:
                if k in p: tgt[i, KEYS.index(k)] = p[k]
            tgt[i,-1] = p.get('jaw', 0)
    sm = np.zeros_like(tgt); al = (1/FPS)/((1/FPS)+0.045)
    for i in range(NF): sm[i] = tgt[i] if i == 0 else sm[i-1]+al*(tgt[i]-sm[i-1])
    return sm

frames = sorted(glob.glob(os.path.join(A2, "frames", "world*.png")))
assert len(frames) >= NF, f"world frames {len(frames)} < {NF}"
kcurve = curve([(3.2+q['start'], 3.2+q['end'], q['value']) for q in kev_cues])
mcurve = curve([])
START = int(sys.argv[1]) if len(sys.argv) > 1 else 0
raw = os.path.join(A2, "out", sys.argv[2] if len(sys.argv) > 2 else "upgradeA2-video-only.mp4")
raster = subprocess.Popen([f"{E}/fixed/raster3fast", os.path.join(W, "static")],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
    "-s","854x480","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-preset","veryfast",
    "-pix_fmt","yuv420p", raw], stdin=subprocess.PIPE)
C = np.array([0.,-0.05,0.40])
gm, ga, sat, bgdim, tint = (0.9,1,1.05), (0,0.002,0.004), 1.1, 0.92, (0.95,1.02,1.05)
az0, dist0, xf = 8, 3.8, 0.34
for i in range(START, NF):
    t = i/FPS; prog = t/DUR
    az = math.radians(az0+16*prog-8+3*math.sin(t*0.5)); dist = dist0*(1.12-0.30*prog+0.04*math.sin(t*0.6))
    cam = C+np.array([math.sin(az)*dist, -math.cos(az)*dist, 0.06+0.03*math.sin(t*0.4)])
    focal = 854*0.5/(18/50); xf_t = xf+0.16*math.sin(prog*math.pi*1.3)
    ctgt = C+np.array([(0.5-xf_t)*dist*854/focal, 0, 0.02+0.05*math.sin(t*0.8)])
    kev_on = t >= 1.2-0.01
    hdr = np.array([*cam, *ctgt, 50, *tint, *gm, *ga, sat, 0.55, bgdim, 1.0 if kev_on else 0.0], np.float32)
    if kev_on: hdr[19] = 2.0
    bg = np.ascontiguousarray(np.asarray(Image.open(frames[i]).convert("RGB").resize((854,480))))
    look = 0.5 if kev_on else 0.0
    head = np.array([0.06*math.sin(t*1.6)+0.04*math.sin(t*0.7), 0.14*math.sin(t*0.45)+look*0.7, 0.05*math.sin(t*1.1+2)])
    kv = {k: float(mcurve[i,j]) for j,k in enumerate(KEYS)}; jaw = float(mcurve[i,-1])
    kv['blink_L'] = kv['blink_R'] = blink_at(t, 0.7); kv['smile'] = 0.3
    rots = {"head": tuple(head), "neck": tuple(head*0.35), "jaw": (jaw*0.261799,0,0),
            "eye.L": (0,look*0.75,0), "eye.R": (0,look*0.75,0)}
    for d, nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
        rots[nm] = (0.06*math.sin(t*1.1+d), 0.05*math.sin(t*0.9+d*1.7), 0)
    pose = mars.pose_matrices(rots, {"jaw": (0,0,-0.045*jaw)})
    kpose = np.array([np.eye(4)]*len(kev.bones)); model = np.eye(4); kkv = {}
    if kev_on:
        u = smooth((t-1.2)/1.2); gest = 0.5+0.5*math.sin(t*1.7)
        kp = lerp_pose(kposes["relaxed"], kposes["gesture"], gest*0.8)
        he = np.array(kp.get("Head",[0,0,0]), float); he[2] += 0.05*math.sin(t*0.8); he[0] += 0.03*math.sin(t*1.1+1); kp["Head"] = tuple(he)
        kjaw = float(kcurve[i,-1]); kp["Jaw"] = (kjaw*0.18,0,0)
        kkv = {"blink_R": blink_at(t,2.1), "blink_L": blink_at(t,2.1),
               "AA": float(kcurve[i,KEYS.index('AA')]), "OH": float(kcurve[i,KEYS.index('OH')]),
               "EE": float(kcurve[i,KEYS.index('EE')]), "MM": float(kcurve[i,KEYS.index('MM')]),
               "FV": 0.0, "smile": 0.3}
        kpose = kev.pose_matrices(kp)
        model = np.eye(4); kscale = 0.58+0.22*prog; model[:3,:3] = Rz(-math.pi/2)*kscale
        model[:3,3] = np.array([1.85-1.05*u-0.25*prog, 0.45-0.18*prog, 0.02+0.045*abs(math.sin(t*3.2))])
    keyvals = np.zeros(25, np.float32)
    for j, k in enumerate(KEYS): keyvals[j] = kv[k]
    for j, k in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]): keyvals[17+j] = kkv.get(k, 0.0)
    allpose = np.vstack([pose.reshape(-1,16), kpose.reshape(-1,16)]).astype(np.float32)
    raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
    raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes()); raster.stdin.write(model.astype(np.float32).tobytes())
    raster.stdin.flush()
    frame = raster.stdout.read(854*480*3)
    assert len(frame) == 854*480*3, f"raster died frame {i}"
    img = np.frombuffer(frame, np.uint8).reshape(480,854,3).copy()
    rng = np.random.default_rng(1000+i//2)
    for _ in range(30):  # foreground rain streaks in front of characters (original had 46)
        x = int(rng.integers(0,854)); y = int((rng.integers(0,480)+t*260) % 480); ln = int(rng.integers(6,20))
        img[y:min(480,y+ln), x] = np.clip(img[y:min(480,y+ln), x].astype(int)+55, 0, 255)
    ff.stdin.write(img.tobytes())
    if i % 30 == 0: print("frame", i, flush=True)
raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
print("done", raw)
