#!/usr/bin/env python3
"""God Molecule PROMO cut L1-L4 (owner improvised lines; Ep1 reuses scenes extended).
Visuals: existing dive v3 splat world + Mars rig-render exemplars (voice A/B plate)
selected per Rhubarb viseme + jaw warp + blink; Kevin plate for fears/ideas beats.
Subtitles from Whisper word timestamps mapped through mastering EDL."""
import json, os, subprocess, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
W,H,FPS=854,480,24
edl=json.load(open(os.path.join(BASE,"edl.json")))
tr=json.load(open(os.path.join(BASE,"transcript_raw.json")))["lines"]
seq_dur=edl["sequence"]["duration"]; offsets=edl["sequence"]["offsets"]
TAIL=3.0; TOTAL=seq_dur+TAIL

def map_time(ln,raw):
    for s in edl[str(ln)]["segments"]:
        if s["raw_start"]-0.01<=raw<=s["raw_end"]+0.01:
            return offsets[str(ln)]+s["master_start"]+(raw-s["raw_start"])
    # nearest segment
    best=min(edl[str(ln)]["segments"],key=lambda s:min(abs(raw-s["raw_start"]),abs(raw-s["raw_end"])))
    return offsets[str(ln)]+best["master_start"]+max(0,min(raw-best["raw_start"],best["raw_end"]-best["raw_start"]))

_tl=json.load(open(os.path.join(BASE,"promo_timeline.json")))
sub_list=_tl["subs"]; words=[]
# rhubarb cues per line (mastered line timeline) -> sequence
OPEN={"A":0.85,"B":0.12,"C":0.45,"D":1.0,"E":0.55,"F":0.3,"G":0.18,"H":0.65,"X":0.0}
cues=[]
for ln in range(1,5):
    p=os.path.join(BASE,f"rhubarb_line{ln}.json")
    if os.path.exists(p):
        d=json.load(open(p))
        for c in d["mouthCues"]:
            cues.append((offsets[str(ln)]+c["start"],offsets[str(ln)]+c["end"],c["value"]))
cues.sort()
def openness(t):
    for a,b,v in cues:
        if a<=t<b: return OPEN.get(v,0.3),v
    return 0.0,"X"

def find_word(line,substr,after=0):
    for w in sub_list:
        if w["line"]==line and substr.lower() in w["text"].lower() and w["start"]>=after:
            return w["start"]
    return None

# scene beats (sequence time, dive range, grade, mars scale/x, kevin mode, label)
L={i:offsets[str(i)] for i in range(1,5)}
beats=[
 (0.0,            (0.0,1.6),  "space",  1.0, 0.50, None,      "L1 direct address"),
 (find_word(1,"universe") or L[1]+8, (0.0,3.2),"space",0.72,0.30,None,"L1 vast universe / into head"),
 (L[2],           (3.0,5.6),"world",0.62,0.24,None,"L2 inside my head"),
 (find_word(2,"thoughts") or L[2]+6,   (4.6,6.9),"world",0.62,0.24,"small","L2 thoughts/ideas Kevin"),
 (find_word(2,"shit") or L[2]+14, (6.2,7.6),  "dark",   1.0, 0.50, None,      "L2 oh shit"),
 (find_word(2,"behind") or L[2]+4,   (7.0,8.2),"fear", 0.85,0.36,"loom","L2 behind me / fears"),
 (find_word(2,"ignore") or L[2]+9,   (3.2,5.2),"world",0.8,0.42,None,"L2 ignore that"),
 (L[3],           (8.0,9.6),  "mol",    0.78,0.30,None,      "L3 worlds on worlds"),
 (find_word(3,"spark") or L[3]+12,   (8.6,10.4),"mol", 0.66,0.26,None,"L3 spark/atom"),
 (find_word(3,"molecule") or L[3]+16,(8.2,9.4),"mol",  0.0,0.5,None, "L3 the molecule"),
 (L[4],           (9.8,11.8), "space",  1.05,0.50,None,     "L4 I know nothing"),
 (find_word(4,"You are.") or L[4]+10,    (0.0,1.8),"space",1.1,0.50,None,"L4 you are real"),
 (seq_dur-0.4,    (10.4,11.8),"space",  0.9,0.50,None,      "title"),
]
beats=[b for b in beats if b[0] is not None]
beats.sort(key=lambda b:b[0])
print("beats",[(round(b[0],2),b[6]) for b in beats],flush=True)
print("seq",seq_dur,"total",TOTAL,"subs",len(sub_list),"cues",len(cues),flush=True)

# --- assets
dive_dir=os.path.join(BASE,"diveframes")
dive_files=sorted(os.listdir(dive_dir))
dive=[Image.open(os.path.join(dive_dir,f)).convert("RGB").resize((W,H)) for f in dive_files]
print("dive frames",len(dive),flush=True)
def dive_frame(t,a,b):
    # pingpong within [a,b] seconds of dive (24fps source), slowed 0.55x
    span=max(b-a,0.1); ph=(t*0.55)%(2*span)
    tt=a+(ph if ph<span else 2*span-ph)
    idx=min(len(dive)-1,max(0,int(tt*24)))
    return dive[idx]

def key_black(im):
    a=np.asarray(im.convert("RGB")).astype(np.float32)
    lum=a.max(axis=2)
    alpha=np.clip((lum-14)/46.0,0,1)
    fade=np.ones(a.shape[0]); fade[-40:]=np.linspace(1,0.15,40)
    alpha*=fade[:,None]
    alpha=np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    out=np.dstack([a.astype(np.uint8),alpha])
    return Image.fromarray(out,"RGBA")

mars_ex={}
for name,fn in [("closed","f0027.png"),("mid","f0082.png"),("open","f0169.png"),("wide","f0359.png")]:
    mars_ex[name]=key_black(Image.open(os.path.join(BASE,"marsframes",fn)))
def key_kevin(im):
    a=np.asarray(im.convert("RGB")).astype(np.float32)
    bg=np.array([34.,40.,52.])
    dist=np.sqrt(((a-bg)**2).sum(axis=2))
    alpha=np.clip((dist-18)/38.0,0,1)
    # feather bottom edge
    fade=np.ones(a.shape[0]); fade[-46:]=np.linspace(1,0,46)
    alpha*=fade[:,None]
    alpha=np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    return Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
kev=key_kevin(Image.open(os.path.join(BASE,"frames","kevin_plate.png"))) if os.path.exists(os.path.join(BASE,"frames","kevin_plate.png")) else None

def mars_plate(op,blink):
    name="closed" if op<0.15 else "mid" if op<0.45 else "open" if op<0.8 else "wide"
    im=mars_ex[name].copy()
    if op>0.05:  # jaw warp: stretch below mouth line (y=212/340) down
        drop=int(op*14)
        top=im.crop((0,0,340,212)); jaw=im.crop((0,212,340,340)).resize((340,128+drop))
        im=Image.new("RGBA",(340,340+drop),(0,0,0,0)); im.paste(top,(0,0)); im.paste(jaw,(0,212))
        im=im.resize((340,340))
    if blink>0:  # lids over glowing eyes (eye ROI approx)
        d=ImageDraw.Draw(im)
        for cx in (128,212):
            d.rounded_rectangle([cx-34,118,cx+34,118+int(26*blink)],radius=10,fill=(18,42,92,235))
    return im

plate_cache={}
def get_plate(op_q,blink_q,scale):
    key=(op_q,blink_q,round(scale,2))
    if key not in plate_cache:
        p=mars_plate(op_q/10.0,blink_q/2.0)
        s=int(430*scale); plate_cache[key]=p.resize((s,s),Image.LANCZOS)
    return plate_cache[key]

font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",27)
font_small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",19)
font_title=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",64)
font_sub=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",26)

def grade(im,kind):
    if kind=="dark": im=ImageEnhance.Brightness(im).enhance(0.62)
    elif kind=="fear":
        im=ImageEnhance.Brightness(im).enhance(0.55); im=ImageEnhance.Color(im).enhance(1.25)
        red=Image.new("RGB",(W,H),(70,8,18)); im=Image.blend(im,red,0.22)
    elif kind=="world": im=ImageEnhance.Brightness(im).enhance(0.82)
    elif kind=="mol": im=ImageEnhance.Brightness(im).enhance(0.9)
    else: im=ImageEnhance.Brightness(im).enhance(0.78)
    return im

grade_cache={}
out_path=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser("~/workspace/your_files/god-molecule-wave4d-promo-dec19.mp4")
proc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
    "-r",str(FPS),"-i","-","-i",os.path.join(BASE,"mastered","mars_promo_sequence_mastered.wav"),
    "-filter_complex","[1:a]alimiter=limit=0.78:level=false,apad=pad_dur=3[a]","-map","0:v","-map","[a]",
    "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
    "-c:a","aac","-b:a","192k","-shortest",out_path],stdin=subprocess.PIPE)
nframes=int(TOTAL*FPS)
for fi in range(nframes):
    t=fi/FPS
    beat=beats[0]
    for b in beats:
        if t>=b[0]: beat=b
    _,rng,kind,mscale,mx,kevmode,_label=beat
    span=max(rng[1]-rng[0],0.1); ph=(t*0.55)%(2*span)
    tt=rng[0]+(ph if ph<span else 2*span-ph)
    didx=min(len(dive)-1,max(0,int(tt*24)))
    gkey=(didx,kind)
    if gkey not in grade_cache: grade_cache[gkey]=grade(dive[didx],kind)
    frame=grade_cache[gkey].copy()
    if kevmode and kev is not None:
        if kevmode=="loom":
            ks=int(300+120*min(1,max(0,(t-beat[0])/2.5)))
            kp=kev.resize((ks,ks),Image.LANCZOS)
            frame.paste(kp,(W-ks-30,40),kp)
        else:
            kp=kev.resize((210,210),Image.LANCZOS)
            frame.paste(kp,(W-240,H-250),kp)
    if mscale>0 and t<seq_dur+0.6:
        op,_v=openness(t)
        # smooth openness with neighbours
        op2,_=openness(t-0.04); op3,_=openness(t+0.04)
        op=(op+op2+op3)/3
        blink_phase=(t%3.7)
        blink=1.0 if blink_phase<0.07 else 0.5 if blink_phase<0.13 else 0.0
        bob=int(4*math.sin(t*1.4))
        plate=get_plate(int(round(op*10)),int(blink*2),mscale)
        px=int(W*mx-plate.width/2); py=int(H*0.46-plate.height/2)+bob
        frame.paste(plate,(px,py),plate)
    d=ImageDraw.Draw(frame,"RGBA")
    # promo tag
    d.rounded_rectangle([18,16,318,50],radius=8,fill=(0,0,0,150))
    d.text((30,23),"GOD MOLECULE — PROMO",font=font_small,fill=(170,220,255))
    # subtitles
    for s in sub_list:
        if s["start"]-0.05<=t<=s["end"]+0.15:
            txt=s["text"]
            tw=d.textlength(txt,font=font)
            x=(W-tw)/2; y=H-58
            d.rounded_rectangle([x-14,y-6,x+tw+14,y+40],radius=10,fill=(0,0,0,165))
            d.text((x,y),txt,font=font,fill=(255,255,255))
            break
    # title tail
    if t>seq_dur-0.2:
        a=min(1,(t-(seq_dur-0.2))/0.8)
        overlay=Image.new("RGBA",(W,H),(2,4,14,int(215*a)))
        frame=Image.alpha_composite(frame.convert("RGBA"),overlay).convert("RGB")
        d=ImageDraw.Draw(frame)
        for txt,fnt,y,col in [("GOD MOLECULE",font_title,150,(190,230,255)),
                              ("You are real.",font_sub,240,(255,255,255)),
                              ("PROMO — Episode 1 reuses these scenes, extended",font_small,300,(160,190,220))]:
            tw=d.textlength(txt,font=fnt); d.text(((W-tw)/2,y),txt,font=fnt,fill=col)
    proc.stdin.write(np.asarray(frame).tobytes())
    if fi%240==0: print(f"frame {fi}/{nframes} t={t:.1f}",flush=True)
proc.stdin.close(); proc.wait()
print("done",out_path,proc.returncode)
