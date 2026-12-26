import numpy as np, os, sys, json, subprocess, math, wave, random
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-promo-redo/work"))
from rig import Rig
from PIL import Image, ImageDraw, ImageFilter

W = os.path.expanduser("~/workspace/god-molecule-promo-redo/work")
G = os.path.expanduser("~/workspace/god-molecule-gapA")
OUT = os.path.expanduser("~/workspace/your_files")
FPS = 12; VW, VH = 854, 480; OVERLAP = 0.7
mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
KEYS = ["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
DREADS = ["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
POSE = {"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
CUTS = {1:(0.69,2.69),2:(4.17,14.53),3:(15.62,31.33),4:(33.83,35.89),5:(38.00,48.07),
        6:(51.76,57.52),7:(60.71,76.51),8:(79.60,88.88)}
# segment: (line, file_start, file_end or None)  line07 split at 8.4s pause
CHUNKS = [
 dict(name="god-molecule-gapA-chunk01", env="rooftop", segs=[(1,0,None),(2,0,None)],
      az=(-14,6), dist=(3.6,3.05), xf=0.50, smile=0.30,
      subs=[(1,0.69,2.69,"Ah, okay..."),(2,5.68,14.30,"before anyone panics, this is still my face.")]),
 dict(name="god-molecule-gapA-chunk02", env="room", segs=[(3,0,None)],
      az=(12,-8), dist=(3.25,2.80), xf=0.42, smile=0.22,
      subs=[(3,16.54,19.90,"I used to think consciousness was a room."),
            (3,20.64,24.94,"Turns out the room has different rooms,"),
            (3,24.94,30.90,"and the rooms have weather systems.")]),
 dict(name="god-molecule-gapA-chunk03", env="storm", segs=[(4,0,None),(5,0,None)],
      az=(-20,-4), dist=(3.85,3.20), xf=0.58, smile=0.18,
      subs=[(4,33.83,35.89,"Oh... there's a climate in here."),
            (5,37.58,43.90,"When I open my mouth, I'm not expressing myself."),
            (5,44.78,47.90,"I'm doing construction.")]),
 dict(name="god-molecule-gapA-chunk04", env="construction", segs=[(6,0,None),(7,0,8.4)],
      az=(16,2), dist=(3.45,2.90), xf=0.44, smile=0.28,
      subs=[(6,50.72,52.78,"Do you see this?"),(6,53.38,57.10,"It's called infrastructure."),
            (7,60.71,61.74,"This right here..."),(7,62.90,66.70,"this is what we call systems.")]),
 dict(name="god-molecule-gapA-chunk05", env="district", segs=[(7,8.4,None),(8,0,None)],
      az=(-8,14), dist=(3.05,2.60), xf=0.50, smile=0.35,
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

def seg_audio(seg):
    ln, a, b = seg
    v, sr = read_wav(os.path.expanduser(f"~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line{ln:02d}_godvoice2.wav"))
    i0 = int(a*sr); i1 = len(v) if b is None else int(b*sr)
    return v[i0:i1], sr

def build_audio(chunk):
    parts, offsets, t = [], [], 0.0
    for seg in chunk["segs"]:
        v, sr = seg_audio(seg); parts.append(v); offsets.append(t)
        t += len(v)/sr - OVERLAP
    total = t + OVERLAP
    out = np.zeros((int(total*sr)+sr//2, 2), np.float32)
    for v, off in zip(parts, offsets):
        i0 = int(off*sr); seg = v.copy()
        # fade in over overlap zone (except first) / fade out tail into next
        fl = int(OVERLAP*sr)
        if off > 0: seg[:fl] *= np.linspace(0, 1, fl, dtype=np.float32)[:,None]
        out[i0:i0+len(seg)] += seg
    out = out[:int(total*sr)]
    out = np.clip(out, -0.95, 0.95)
    path = os.path.join(G, chunk["name"]+".wav")
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
    return path, total, offsets, out, sr

# ---------- NEW environments (static plate + animated overlays) ----------
def gradient(top, mid, bot):
    y = np.linspace(0, 1, VH)[:,None]
    img = np.zeros((VH, VW, 3), np.float32)
    for c in range(3):
        img[:,:,c] = np.where(y < 0.55, top[c]+(mid[c]-top[c])*(y/0.55),
                                       mid[c]+(bot[c]-mid[c])*((y-0.55)/0.45))
    return Image.fromarray(img.astype(np.uint8))

def plate(env):
    rng = random.Random(hash(env) & 9999)
    if env == "rooftop":
        im = gradient((8,10,38),(24,34,78),(70,40,80)); d = ImageDraw.Draw(im, "RGBA")
        d.ellipse([688,36,756,104], fill=(235,240,255)); d.ellipse([668,28,736,96], fill=(16,20,52))
        for _ in range(140): x,y=rng.randrange(VW),rng.randrange(230); d.point((x,y),fill=(255,255,255,180))
        x = -10
        while x < VW:
            bw, bh = rng.randrange(46,110), rng.randrange(120,300)
            d.rectangle([x, VH-70-bh, x+bw, VH-70], fill=(10,12,30))
            for _ in range(bw*bh//260):
                wx, wy = x+rng.randrange(6,bw-8), VH-70-bh+rng.randrange(8,bh-10)
                d.rectangle([wx,wy,wx+4,wy+6], fill=rng.choice([(255,205,120,235),(150,220,255,235),(255,150,190,220)]))
            x += bw + rng.randrange(2,14)
        d.rectangle([58,150,150,178], outline=(255,70,170), width=3)
        d.rectangle([700,205,806,232], outline=(60,230,255), width=3)
        d.rectangle([0,VH-72,VW,VH], fill=(16,14,26))
        d.rectangle([0,VH-72,VW,VH-64], fill=(52,46,72))
        for _ in range(60):
            x,y=rng.randrange(VW),rng.randrange(VH-58,VH-6)
            d.line([x,y,x+rng.randrange(14,60),y], fill=rng.choice([(255,70,170,110),(60,230,255,110),(255,205,120,90)]), width=2)
    elif env == "room":
        im = gradient((74,48,34),(112,74,46),(58,36,26)); d = ImageDraw.Draw(im, "RGBA")
        for i in range(7):  # receding doorways
            m = i*44; d.rectangle([120+m, 40+m*0.62, VW-120-m, VH-40-m*0.30],
                                   outline=(196-14*i,138-10*i,84-6*i), width=10)
        d.rectangle([330,120,524,372], fill=(38,52,84))  # far window room
        d.ellipse([452,140,500,188], fill=(230,238,255))
        for _ in range(70): d.point((rng.randrange(336,518),rng.randrange(126,300)),fill=(255,255,255,200))
        d.polygon([(0,VH),(VW,VH),(560,372),(294,372)], fill=(88,52,34))
        for i in range(9): d.line([294+i*33,372, i*107, VH], fill=(60,34,22), width=3)
        d.polygon([(350,430),(504,430),(560,VH),(294,VH)], fill=(128,44,52))
        for (x,y) in [(96,120),(706,110),(150,250),(660,246)]:
            d.rectangle([x,y,x+52,y+70], outline=(220,180,110), width=4)
            d.rectangle([x+7,y+7,x+45,y+63], fill=rng.choice([(70,100,140),(140,80,70),(80,130,100)]))
    elif env == "storm":
        im = gradient((10,26,44),(22,58,78),(36,74,84)); d = ImageDraw.Draw(im, "RGBA")
        for _ in range(46):
            x,y,r = rng.randrange(-80,VW), rng.randrange(0,190), rng.randrange(46,130)
            d.ellipse([x-r,y-r//3,x+r,y+r//3], fill=(28,44,66,225))
        for _ in range(30):
            x,y,r = rng.randrange(-60,VW), rng.randrange(20,170), rng.randrange(34,90)
            d.ellipse([x-r,y-r//3,x+r,y+r//3], fill=(52,76,102,200))
        d.polygon([(0,392),(150,300),(300,392),(470,286),(640,392),(760,318),(854,392),(854,VH),(0,VH)], fill=(16,38,48))
        d.polygon([(428,286),(470,286),(452,318),(486,318)], fill=(220,238,250))
        d.rectangle([0,420,VW,VH], fill=(12,30,40))
        for _ in range(50):
            x,y=rng.randrange(VW),rng.randrange(426,VH-4); d.line([x,y,x+34,y],fill=(140,220,240,120),width=2)
        # weather gauge arcs
        for (cx,cy) in [(112,330),(742,330)]:
            d.arc([cx-52,cy-52,cx+52,cy+52],180,360,fill=(255,205,120),width=4)
            d.line([cx,cy,cx+34,cy-30],fill=(255,120,90),width=4)
    elif env == "construction":
        im = gradient((16,26,58),(92,58,66),(196,106,58)); d = ImageDraw.Draw(im, "RGBA")
        for x in range(0,VW,42): d.line([x,0,x,VH],fill=(120,180,255,36),width=1)
        for y in range(0,VH,42): d.line([0,y,VW,y],fill=(120,180,255,36),width=1)
        d.ellipse([60,300,190,430],fill=(255,170,90,120))
        for bx in [30,180,640,760]:  # scaffold towers
            for dx in [0,64]:
                d.line([bx+dx,90,bx+dx,VH-40],fill=(30,30,40),width=7)
            for y in range(110,VH-40,64):
                d.line([bx,y,bx+64,y],fill=(30,30,40),width=5)
                d.line([bx,y,bx+64,y+64],fill=(44,44,58),width=3)
            d.rectangle([bx-6,86,bx+70,100],fill=(240,170,60))
        for i in range(6):  # girders
            y=120+i*54; d.rectangle([250,y,610,y+12],fill=(36,38,52))
        d.rectangle([0,VH-44,VW,VH],fill=(24,20,26))
        for _ in range(26):
            rx=rng.randrange(VW-60); d.rectangle([rx,VH-40,rx+rng.randrange(20,60),VH-34],fill=(90,80,70))
    else:  # district / architecture
        im = gradient((22,16,58),(64,36,96),(150,74,84)); d = ImageDraw.Draw(im, "RGBA")
        for _ in range(170): d.point((rng.randrange(VW),rng.randrange(300)),fill=(255,255,255,190))
        d.ellipse([96,44,158,106],fill=(240,232,255))
        for cx in [90,250,604,764]:  # columns + arches
            d.rectangle([cx-16,150,cx+16,420],fill=(58,44,84))
            d.rectangle([cx-24,138,cx+24,156],fill=(210,170,120))
            d.rectangle([cx-24,408,cx+24,426],fill=(210,170,120))
        d.arc([74,60,266,240],180,360,fill=(210,170,120),width=12)
        d.arc([588,60,780,240],180,360,fill=(210,170,120),width=12)
        d.arc([330,30,524,220],180,360,fill=(240,200,150),width=10)
        for i in range(8):  # impossible stairs
            d.rectangle([300+i*30,420-i*22,340+i*30,434-i*22],fill=(84,62,110))
            d.rectangle([554-i*30,420-i*22,594-i*30,434-i*22],fill=(84,62,110))
        x=-6
        while x<VW:  # district rooftops
            bw,bh=rng.randrange(58,118),rng.randrange(46,96)
            d.rectangle([x,VH-bh,x+bw,VH],fill=(26,20,44))
            d.polygon([(x-4,VH-bh),(x+bw//2,VH-bh-30),(x+bw+4,VH-bh)],fill=(44,30,66))
            for _ in range(7):
                wx,wy=x+rng.randrange(8,bw-10),VH-bh+rng.randrange(10,bh-12)
                d.rectangle([wx,wy,wx+6,wy+8],fill=(255,205,120,240))
            x+=bw+rng.randrange(2,10)
    return im.filter(ImageFilter.GaussianBlur(0.6))

def animate(env, base, t, seed):
    im = base.copy(); d = ImageDraw.Draw(im, "RGBA"); rng = random.Random(seed)
    if env in ("rooftop","storm"):
        n = 150 if env=="storm" else 110; sp = 620 if env=="storm" else 460
        for i in range(n):
            x = (rng.randrange(VW+120) + t*90) % (VW+120) - 60
            y = (rng.randrange(VH+80) + t*sp) % (VH+80) - 40
            d.line([x,y,x-7,y+20], fill=(175,220,255,130), width=2)
        if env=="storm":
            for i in range(70):
                x=(rng.randrange(VW)+t*36)%VW; y=(rng.randrange(VH)+t*70)%VH
                d.ellipse([x,y,x+4,y+4],fill=(255,255,255,190))
            ph = t % 5.3
            if ph < 0.16:  # lightning flash + bolt
                d.rectangle([0,0,VW,VH],fill=(220,235,255,70))
                bx=610+int(30*math.sin(t*7))
                d.line([(bx,60),(bx-26,150),(bx+8,150),(bx-34,268)],fill=(255,255,220),width=5)
        else:
            for i in range(5):  # drifting clouds
                x=((i*230+t*22)%(VW+320))-160; y=34+i*30
                d.ellipse([x,y,x+220,y+44],fill=(30,36,74,150))
            if int(t*2)%2==0: d.rectangle([58,150,150,178],outline=(255,120,210),width=3)
    elif env == "room":
        for i in range(90):  # dust motes
            x=(rng.randrange(VW)+t*14*(1+i%3))%VW; y=(rng.randrange(VH)+math.sin(t+i)*18)%VH
            d.ellipse([x,y,x+3,y+3],fill=(255,226,170,150))
        for cx in [210,644]:  # swaying lamps
            sway=math.sin(t*1.4+cx)*22
            d.line([cx,0,cx+sway,104],fill=(40,26,18),width=3)
            d.polygon([(cx+sway-30,140),(cx+sway+30,140),(cx+sway+14,104),(cx+sway-14,104)],fill=(255,196,110))
            d.ellipse([cx+sway-58,96,cx+sway+58,196],fill=(255,196,110,44))
        for i in range(60):  # rain on far window
            x=336+(rng.randrange(182)); y=126+(rng.randrange(240)+t*300)%240
            d.line([x,y,x-3,y+12],fill=(180,220,255,140),width=2)
    elif env == "construction":
        hookx=430+math.sin(t*0.45)*150; loady=210+math.sin(t*0.9)*16
        d.line([120,66,760,66],fill=(24,24,34),width=9)          # crane jib
        d.line([120,66,120,300],fill=(24,24,34),width=9)
        d.line([120,66,300,20],fill=(24,24,34),width=4); d.line([300,20,760,66],fill=(24,24,34),width=3)
        d.line([hookx,66,hookx,loady],fill=(20,20,28),width=3)
        d.rectangle([hookx-56,loady,hookx+56,loady+16],fill=(240,170,60))  # girder load
        for i in range(46):  # sparks
            x=(rng.randrange(VW)); y=(rng.randrange(VH)+t*260)%VH
            d.line([x,y,x+3,y+9],fill=(255,190,90,200),width=2)
        for i in range(12):  # string bulbs
            x=40+i*70; y=104+math.sin(i*1.1+t*1.6)*7
            d.ellipse([x,y,x+9,y+9],fill=(255,214,140))
    else:  # district
        for i in range(26):  # string lights
            x=20+i*33; y=118+math.sin(i*0.55)*26+math.sin(t*1.8+i)*4
            c=[(255,205,120),(255,150,190),(140,230,255)][i%3]
            d.ellipse([x,y,x+8,y+8],fill=c+(235,))
        for i in range(40):  # rising embers / fireflies
            x=(rng.randrange(VW)+math.sin(t+i)*24)%VW; y=VH-((rng.randrange(VH)+t*34)%VH)
            d.ellipse([x,y,x+4,y+4],fill=(255,220,150,170))
        # floating door glow pulse
        a=int(90+60*math.sin(t*2.2))
        d.rectangle([402,196,452,286],outline=(255,220,160,a+80),width=4)
    return im

def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"

def render(idx):
    chunk = CHUNKS[idx]
    wav, total, offsets, audio, sr = build_audio(chunk)
    nf = int(round(total*FPS))
    # lip cues mapped from source time
    cues_all = json.load(open(os.path.expanduser("~/workspace/god-molecule-ep1/fixed/lines_cues.json")))["mouthCues"]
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
    rms = np.array([np.sqrt((mono[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if i/FPS*sr < len(mono) else 0
                    for i in range(nf)])
    rms = np.convolve(rms, np.ones(5)/5, mode="same")
    # subtitles ASS
    seg_off = {}
    for (ln, fa, fb), off in zip(chunk["segs"], offsets): seg_off.setdefault(ln, []).append((fa, off))
    L = ["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
         "Style: Sub,DejaVu Sans,29,&H00FFFFFF,&H00000000,&H64000000,-1,1,2,1,2,40,40,24","","[Events]",
         "Format: Layer, Start, End, Style, Text"]
    for ln, sa, sb, text in chunk["subs"]:
        fa, off = min(seg_off[ln], key=lambda x: abs((CUTS[ln][0]+x[0])-sa))
        a = off + sa - (CUTS[ln][0]+fa); b = off + sb - (CUTS[ln][0]+fa)
        a = max(0.05, a); b = min(total-0.05, max(b, a+0.9))
        assert "—" not in text
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{text}")
    ass = os.path.join(G, chunk["name"]+".ass"); open(ass,"w").write("\n".join(L)+"\n")
    base = plate(chunk["env"])
    out_mp4 = os.path.join(OUT, chunk["name"]+".mp4")
    raster = subprocess.Popen([os.path.expanduser("~/workspace/god-molecule-ep1/fixed/raster3fast"),
                               os.path.join(W,"static")], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{VW}x{VH}",
        "-r",str(FPS),"-i","-","-i",wav,"-filter_complex",f"[0:v]ass={ass}[v]",
        "-map","[v]","-map","1:a","-c:v","libx264","-preset","ultrafast","-crf","24","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","128k","-movflags","+faststart","-t",f"{total:.3f}",out_mp4], stdin=subprocess.PIPE)
    os.makedirs(os.path.join(G,"stills"), exist_ok=True)
    still_at = {int(2*FPS), nf//2, nf-int(2*FPS)}
    C = np.array([0.,-0.05,0.40]); focal = 854*0.5/(18/50)
    for i in range(nf):
        t = i/FPS; u = t/max(total,0.01); su = u*u*(3-2*u)
        az = chunk["az"][0]+(chunk["az"][1]-chunk["az"][0])*su + 2.5*math.sin(t*0.5+idx)
        dist = (chunk["dist"][0]+(chunk["dist"][1]-chunk["dist"][0])*su)*1.35
        azr = math.radians(az)
        cam = C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.06+0.03*math.sin(t*0.4)])
        ctgt = C+np.array([(0.5-chunk["xf"])*dist*854/focal,0,0.02])
        hdr = np.array([*cam,*ctgt,50, 1,1,1, 1,1,1, 0,0,0, 1.02,0.35,0.92,0], np.float32)
        nod = min(0.09, rms[i]*0.55)
        head = np.array([0.03*math.sin(t*1.3)+nod, -azr*0.55+0.05*math.sin(t*0.7+1+idx),
                         0.02*math.sin(t*0.9+2)])
        kv = {k: float(sm[i,j]) for j,k in enumerate(KEYS)}; jaw = float(sm[i,-1])
        kv["blink_L"] = kv["blink_R"] = float(blink[i])
        kv["smile"] = chunk["smile"] + 0.10*math.sin(t*0.6+idx*2)
        rots = {"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
                "eye.L":(0.02*math.sin(t*0.8),-azr*0.3,0),"eye.R":(0.02*math.sin(t*0.8),-azr*0.3,0)}
        for di,name in enumerate(DREADS):
            rots[name] = (0.06*math.sin(t*1.7+di*1.3+idx), 0.06*math.sin(t*1.3+di), 0)
        pose = mars.pose_matrices(rots, {"jaw":(0,0,-0.045*jaw)})
        kpose = np.array([np.eye(4)]*len(kev.bones))
        keyvals = np.zeros(25, np.float32)
        for j,k in enumerate(KEYS): keyvals[j] = kv[k]
        allpose = np.vstack([pose.reshape(-1,16), kpose.reshape(-1,16)]).astype(np.float32)
        bg = np.asarray(animate(chunk["env"], base, t, 500+idx), dtype=np.uint8)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(np.ascontiguousarray(bg).tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(np.eye(4,dtype=np.float32).tobytes()); raster.stdin.flush()
        raw = raster.stdout.read(VW*VH*3)
        if len(raw) < VW*VH*3: raise RuntimeError(f"raster died {chunk['name']} frame {i}")
        ff.stdin.write(raw)
        if i in still_at:
            Image.frombytes("RGB",(VW,VH),raw).save(os.path.join(G,"stills",f"{chunk['name']}-f{i:04d}.jpg"),quality=88)
        if i % 60 == 0: print(chunk["name"], i, "/", nf, flush=True)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print("DONE", chunk["name"], round(total,2), "frames", nf, "rc", ff.returncode, flush=True)

if __name__ == "__main__":
    render(int(sys.argv[1]))
