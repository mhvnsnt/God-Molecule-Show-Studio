import numpy as np, os, sys, json, subprocess, math, wave, random, time
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-promo-redo/work"))
from rig import Rig, Rz
from PIL import Image, ImageDraw, ImageFilter

W = os.path.expanduser("~/workspace/god-molecule-promo-redo/work")
G = os.path.expanduser("~/workspace/god-molecule-gapA3d")
OUT = os.path.expanduser("~/workspace/your_files")
FPS = 12; VW, VH = 854, 480; OVERLAP = 0.7
mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
kposes = json.loads(open(os.path.join(W, "kevin_poses.json")).read()[6:])
KEYS = ["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
DREADS = ["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
POSE = {"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
CUTS = {1:(0.69,2.69),2:(4.17,14.53),3:(15.62,31.33),4:(33.83,35.89),5:(38.00,48.07),
        6:(51.76,57.52),7:(60.71,76.51),8:(79.60,88.88)}
# travel keyframes: (u, root_x, root_y_depth[neg=closer/bigger], root_z, cam_az_deg, cam_dist, look_yaw)
# Mars TRAVELS through each world: enters far/small, arcs across frame,
# dives toward camera (scale change), exits toward next beat. No fixed plate.
CHUNKS = [
 dict(name="god-molecule-gapA3d-chunk01", bg="orbital", fg="stars", segs=[(1,0,None),(2,0,None)],
      smile=0.30, grade=(1.02,0.35,0.92),
      travel=[(0.00,-1.55,1.15,0.34,-26,4.4,0.75),(0.18,-0.95,0.55,0.16,-14,4.1,-0.75),
              (0.38,-0.25,0.05,-0.06,4,3.8,0.0),(0.62,0.55,-0.55,0.10,18,3.6,-0.25),
              (0.85,0.95,-0.95,-0.10,10,3.5,0.15),(1.00,0.55,-0.70,0.02,-4,3.7,0.0)],
      subs=[(1,0.69,2.69,"Ah, okay..."),(2,4.25,5.60,"Okay..."),
            (2,5.68,14.30,"Before anyone panics, this is still my face.")]),
 dict(name="god-molecule-gapA3d-chunk02", bg="violet", fg="rain", segs=[(3,0,None)],
      smile=0.22, grade=(0.95,0.30,1.02),
      travel=[(0.00,1.45,1.05,0.30,24,4.3,-0.7),(0.25,0.75,0.35,0.02,10,3.9,0.3),
              (0.50,0.05,-0.25,-0.22,-6,3.7,0.0),(0.75,-0.70,-0.75,0.12,-20,3.6,0.35),
              (1.00,-1.15,-0.35,0.34,-12,3.9,-0.2)],
      subs=[(3,16.54,19.90,"I used to think consciousness was a room."),
            (3,20.64,24.94,"Turns out the room has different rooms,"),
            (3,24.94,30.90,"and the rooms have weather systems.")]),
 dict(name="god-molecule-gapA3d-chunk03", bg="city", fg="embers", segs=[(4,0,None),(5,0,None)],
      smile=0.18, grade=(1.06,0.38,0.88),
      travel=[(0.00,-1.35,0.95,-0.28,-22,4.2,0.65),(0.22,-0.65,0.30,0.18,-8,3.9,-0.3),
              (0.48,0.15,-0.35,0.38,8,3.7,0.0),(0.74,0.85,-0.85,0.05,20,3.6,-0.4),
              (1.00,1.25,-0.45,-0.30,12,3.9,0.2)],
      subs=[(4,33.83,35.89,"Oh... there's a climate in here."),
            (5,37.58,43.90,"When I open my mouth, I'm not expressing myself."),
            (5,44.78,47.90,"I'm doing construction.")]),
 dict(name="god-molecule-gapA3d-chunk04", bg="atoms", fg="orbs", segs=[(6,0,None),(7,0,8.4)],
      smile=0.28, grade=(0.98,0.32,1.05),
      travel=[(0.00,1.25,-0.85,0.26,20,3.6,-0.6),(0.28,0.55,-0.15,-0.12,6,3.9,0.25),
              (0.52,-0.15,0.55,0.14,-8,4.2,0.0),(0.78,-0.80,1.15,-0.06,-18,4.5,0.5),
              (1.00,-0.45,0.65,0.22,-6,4.1,0.0)],
      subs=[(6,50.72,52.78,"Do you see this?"),(6,53.38,57.10,"It's called infrastructure."),
            (7,60.71,61.74,"This right here..."),(7,62.90,66.70,"this is what we call systems.")]),
 dict(name="god-molecule-gapA3d-chunk05", bg="crystal", fg="stars", segs=[(7,8.4,None),(8,0,None)],
      smile=0.35, grade=(1.00,0.34,0.98), kevin=True,
      travel=[(0.00,-1.45,0.85,0.10,-24,4.2,0.7),(0.30,-0.80,0.20,-0.14,-10,3.9,0.45),
              (0.55,-0.45,-0.45,0.12,2,3.7,0.55),(0.80,-0.55,-0.80,-0.05,8,3.6,0.35),
              (1.00,-0.35,-0.55,0.16,0,3.8,0.0)],
      subs=[(7,69.34,71.22,"I like to call this over here..."),(7,72.88,74.40,"architecture."),
            (7,75.48,76.51,"Yes."),
            (8,79.78,85.60,"Also, I might have swallowed a guy named Kevin in 2019."),
            (8,86.34,88.88,"We're still mapping that district.")]),
]

def read_wav(path):
    w = wave.open(path); n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
    raw = np.frombuffer(w.readframes(n), dtype=np.uint8).reshape(-1, 3)
    v = (raw[:,0].astype(np.int32) | (raw[:,1].astype(np.int32)<<8) | (raw[:,2].astype(np.int32)<<16))
    v = np.where(v >= 1<<23, v-(1<<24), v).reshape(-1, ch).astype(np.float32)/8388608.0
    return v, sr

def build_audio(chunk):
    parts, offsets, t = [], [], 0.0
    for ln, a, b in chunk["segs"]:
        v, sr = read_wav(os.path.expanduser(
            f"~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line{ln:02d}_godvoice2.wav"))
        v = v[int(a*sr):(len(v) if b is None else int(b*sr))]
        parts.append(v); offsets.append(t); t += len(v)/sr - OVERLAP
    total = t + OVERLAP
    out = np.zeros((int(total*sr)+sr//2, 2), np.float32)
    for v, off in zip(parts, offsets):
        seg = v.copy(); fl = int(OVERLAP*sr)
        if off > 0: seg[:fl] *= np.linspace(0, 1, fl, dtype=np.float32)[:,None]
        i0 = int(off*sr); out[i0:i0+len(seg)] += seg
    out = np.clip(out[:int(total*sr)], -0.95, 0.95)
    path = os.path.join(G, chunk["name"]+".wav")
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
    return path, total, offsets, out, sr

def smooth(u): u = min(1.0, max(0.0, u)); return u*u*(3-2*u)
def travel_at(chunk, u):
    ks = chunk["travel"]
    for a, b in zip(ks, ks[1:]):
        if u <= b[0]:
            s = smooth((u-a[0])/max(b[0]-a[0], 1e-6))
            v=[a[i]+(b[i]-a[i])*s for i in range(1,7)]; v[0]=max(-1.05,min(1.05,v[0])); v[1]=max(-0.80,min(0.85,v[1])); return tuple(v)
    return ks[-1][1:]

def bg_frame(chunk, i, nf, mars_x):
    files = sorted(os.listdir(os.path.join(G, "bg", chunk["bg"])))
    n = len(files); period = 2*(n-1); j = i % period
    if j >= n: j = period - j
    im = Image.open(os.path.join(G, "bg", chunk["bg"], files[j])).convert("RGB")
    # camera parallax: overscan crop pans opposite Mars travel + slow push-in
    u = i/max(nf-1, 1); scale = 1.16 - 0.07*u
    w2, h2 = int(VW*scale), int(VH*scale)
    im = im.resize((w2, h2), Image.BILINEAR)
    cx = (w2-VW)//2 + int(-mars_x*26 + 18*math.sin(u*math.pi))
    cy = (h2-VH)//2 + int(10*math.sin(u*2*math.pi))
    cx = min(max(cx, 0), w2-VW); cy = min(max(cy, 0), h2-VH)
    return im.crop((cx, cy, cx+VW, cy+VH))

def foreground(im, kind, t, seed, vx):
    """Near-camera depth layer moving faster than Mars/bg = parallax."""
    ov = Image.new("RGBA", (VW, VH), (0,0,0,0)); d = ImageDraw.Draw(ov, "RGBA")
    rng = random.Random(seed)
    if kind == "rain":
        for i in range(170):
            x = (rng.randrange(VW+160) - t*(140+vx*160)) % (VW+160) - 80
            y = (rng.randrange(VH+90) + t*560) % (VH+90) - 45
            d.line([x, y, x-9, y+30], fill=(175,220,255,120), width=3)
        if (t % 6.1) < 0.14: d.rectangle([0,0,VW,VH], fill=(215,232,255,52))
    elif kind == "embers":
        for i in range(90):
            x = (rng.randrange(VW+120) - t*(90+vx*220)) % (VW+120) - 60
            y = VH - ((rng.randrange(VH) + t*(46+i%5*14)) % VH)
            r = 2 + (i % 4)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255,196,110,165))
    elif kind == "orbs":
        for i in range(46):
            x = (rng.randrange(VW+240) - t*(70+vx*260)) % (VW+240) - 120
            y = (rng.randrange(VH) + math.sin(t*1.3+i)*26) % VH
            r = 7 + (i % 6)*6
            c = [(255,217,122),(95,212,255),(255,154,95),(183,154,255)][i % 4]
            d.ellipse([x-r, y-r, x+r, y+r], fill=c+(36,))
    else:  # stars streaking past camera
        for i in range(130):
            x = (rng.randrange(VW+200) - t*(120+vx*300)) % (VW+200) - 100
            y = rng.randrange(VH); ln = 8 + (i % 5)*7
            d.line([x, y, x+ln, y+ln*0.18], fill=(210,235,255,135), width=2)
    ov = ov.filter(ImageFilter.GaussianBlur(1.6)) if kind=="orbs" else ov
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"), (0,0))
    return im

def lerp_pose(a, b, u):
    out = {}
    for k in set(a)|set(b):
        va = np.array(a.get(k,[0,0,0]),float); vb = np.array(b.get(k,[0,0,0]),float)
        out[k] = tuple(va+(vb-va)*u)
    return out

def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"

def render(idx, stills_only=False):
    chunk = CHUNKS[idx]; t_start = time.time()
    wav, total, offsets, audio, sr = build_audio(chunk)
    nf = int(round(total*FPS))
    cues_all = json.load(open(os.path.expanduser(
        "~/workspace/god-molecule-ep1/fixed/lines_cues.json")))["mouthCues"]
    tgt = np.zeros((nf, 9))
    for (ln, fa, fb), off in zip(chunk["segs"], offsets):
        src_a = CUTS[ln][0] + fa
        src_b = CUTS[ln][0] + (fb if fb is not None else (CUTS[ln][1]-CUTS[ln][0]+1.45))
        for q in cues_all:
            if q["end"] > src_a and q["start"] < src_b:
                a = off + max(q["start"], src_a) - src_a; b = off + min(q["end"], src_b) - src_a
                p = POSE.get(q["value"], POSE["X"])
                for i in range(max(0,int(a*FPS)), min(nf,int(b*FPS)+1)):
                    for k in KEYS:
                        if k in p: tgt[i, KEYS.index(k)] = p[k]
                    tgt[i,-1] = p.get("jaw", 0)
    sm = np.zeros_like(tgt); alpha = (1/FPS)/((1/FPS)+0.045)
    for i in range(nf): sm[i] = tgt[i] if i==0 else sm[i-1]+alpha*(tgt[i]-sm[i-1])
    rng = np.random.default_rng(100+idx); blink = np.zeros(nf); bt = 1.0+rng.uniform(0,1.2)
    while bt < total-0.4:
        for i in range(max(0,int((bt-0.09)*FPS)), min(nf,int((bt+0.09)*FPS)+1)):
            blink[i] = max(blink[i], 1-abs(i/FPS-bt)/0.09)
        bt += rng.uniform(2.6,4.8)
    mono = audio.mean(1)
    rms = np.array([np.sqrt((mono[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean())
                    if i/FPS*sr < len(mono) else 0 for i in range(nf)])
    rms = np.convolve(rms, np.ones(5)/5, mode="same")
    seg_off = {}
    for (ln, fa, fb), off in zip(chunk["segs"], offsets): seg_off.setdefault(ln, []).append((fa, off))
    L = ["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
         "Style: Sub,DejaVu Sans,29,&H00FFFFFF,&H00000000,&H64000000,-1,1,2,1,2,40,40,24","","[Events]",
         "Format: Layer, Start, End, Style, Text"]
    for ln, sa, sb, text in chunk["subs"]:
        fa, off = min(seg_off[ln], key=lambda x: abs((CUTS[ln][0]+x[0])-sa))
        a = max(0.05, off + sa - (CUTS[ln][0]+fa)); b = min(total-0.05, max(off + sb - (CUTS[ln][0]+fa), a+0.9))
        assert "—" not in text
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{text}")
    ass = os.path.join(G, chunk["name"]+".ass"); open(ass,"w").write("\n".join(L)+"\n")
    out_mp4 = os.path.join(OUT, chunk["name"]+".mp4")
    raster = subprocess.Popen([os.path.expanduser("~/workspace/god-molecule-ep1/fixed/raster3fast"),
                               os.path.join(W,"static")], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = None
    if not stills_only:
        ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{VW}x{VH}",
            "-r",str(FPS),"-i","-","-i",wav,"-filter_complex",f"[0:v]ass={ass}[v]",
            "-map","[v]","-map","1:a","-c:v","libx264","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","128k","-movflags","+faststart","-t",f"{total:.3f}",out_mp4], stdin=subprocess.PIPE)
    os.makedirs(os.path.join(G,"stills"), exist_ok=True)
    still_at = {int(u*(nf-1)) for u in (0.04,0.28,0.52,0.76,0.97)}
    C = np.array([0.,-0.05,0.40]); focal = 854*0.5/(18/50)
    prev_x = None
    for i in range(nf):
        if stills_only and i not in still_at: continue
        t = i/FPS; u = i/max(nf-1,1)
        rx, ry, rz, az, dist, look = travel_at(chunk, u)
        vx = (travel_at(chunk,min(1,u+1/max(nf-1,1)))[0]-rx)*FPS
        azr = math.radians(az + 2.0*math.sin(t*0.5+idx))
        cam = C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.10+0.05*math.sin(t*0.4)])
        ctgt = C+np.array([-rx*0.22,0,0.02-rz*0.25])
        kev_on = 1.0 if chunk.get("kevin") and u > 0.42 else 0.0
        hdr = np.array([*cam,*ctgt,50, 1,1,1, 1,1,1, 0,0,0,
                        chunk["grade"][0],chunk["grade"][1],chunk["grade"][2], 2.0 if kev_on else 0.0], np.float32)
        nod = min(0.09, rms[i]*0.55)
        head = np.array([0.03*math.sin(t*1.3)+nod,
                         -azr*0.45 + look + 0.05*math.sin(t*0.7+1+idx),
                         0.05*math.sin(t*0.9+2) + vx*0.06])
        kv = {k: float(sm[i,j]) for j,k in enumerate(KEYS)}; jaw = float(sm[i,-1])
        kv["blink_L"] = kv["blink_R"] = float(blink[i])
        kv["smile"] = chunk["smile"] + 0.10*math.sin(t*0.6+idx*2)
        rots = {"root":(vx*0.05, vx*0.10, 0.04*math.sin(t*1.1+idx)),
                "head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
                "eye.L":(0.02*math.sin(t*0.8),look*0.5-azr*0.2,0),
                "eye.R":(0.02*math.sin(t*0.8),look*0.5-azr*0.2,0)}
        for di,name in enumerate(DREADS):
            rots[name] = (0.09*math.sin(t*1.7+di*1.3+idx)-vx*0.05, 0.08*math.sin(t*1.3+di), 0)
        # root channel loc maps world=(lx,-lz,ly): loc=(world_x, world_z, -world_y)
        pose = mars.pose_matrices(rots, {"root":(rx,rz+0.03*math.sin(t*1.6+idx),-ry),
                                         "jaw":(0,0,-0.045*jaw)})
        kpose = np.array([np.eye(4)]*len(kev.bones)); model = np.eye(4); kkv = {}
        if kev_on:
            ku = smooth((u-0.42)/0.30)
            gest = 0.5+0.5*math.sin(t*1.7)
            kp = lerp_pose(kposes["relaxed"], kposes["gesture"], gest*0.8)
            he = np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8); he[0]+=0.03*math.sin(t*1.1+1)
            kp["Head"] = tuple(he); kp["Jaw"] = (0.02,0,0)
            kpose = kev.pose_matrices(kp)
            scale = 0.82
            pos = np.array([2.05-1.33*ku, 0.45-0.70*ku, 0.02+0.05*math.sin(t*1.3)])
            model = np.eye(4); model[:3,:3] = Rz(-math.pi/2)*scale; model[:3,3] = pos
            kkv = {"blink_L":float(blink[(i+7) % nf]),"blink_R":float(blink[(i+7) % nf]),"smile":0.35}
        keyvals = np.zeros(25, np.float32)
        for j,k in enumerate(KEYS): keyvals[j] = kv[k]
        for j,k in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]):
            keyvals[17+j] = kkv.get(k, 0.0)
        allpose = np.vstack([pose.reshape(-1,16), kpose.reshape(-1,16)]).astype(np.float32)
        bg = np.asarray(bg_frame(chunk, i, nf, rx), dtype=np.uint8)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(np.ascontiguousarray(bg).tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
        raw = raster.stdout.read(VW*VH*3)
        if len(raw) < VW*VH*3: raise RuntimeError(f"raster died {chunk['name']} frame {i}")
        im = Image.frombytes("RGB",(VW,VH),raw)
        im = foreground(im, chunk["fg"], t, 500+idx, vx)
        if ff: ff.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
        if i in still_at:
            im.save(os.path.join(G,"stills",f"{chunk['name']}-f{i:04d}.jpg"),quality=88)
        if i % 48 == 0: print(chunk["name"], i, "/", nf, f"{time.time()-t_start:.0f}s", flush=True)
    raster.stdin.close(); raster.wait()
    if ff: ff.stdin.close(); ff.wait()
    print("DONE", chunk["name"], round(total,2), "frames", nf,
          "rc", ff.returncode if ff else "stills", f"{time.time()-t_start:.0f}s", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "stills": render(int(sys.argv[2]), stills_only=True)
    else: render(int(sys.argv[1]))
