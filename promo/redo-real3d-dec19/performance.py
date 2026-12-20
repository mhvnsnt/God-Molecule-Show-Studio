"""Performance + camera curves for God Molecule promo redo (real 3D rig).
Cue->pose map from perform_line.py; beats/grades from wave4d render_promo.py."""
import json, math, os, wave
import numpy as np
BASE="/home/hatch/workspace/god-molecule-wave4d/work"
FPS=24; DUR=116.45+3.0; NF=int(round(DUR*FPS))
OFF={1:0.0,2:23.95,3:57.7,4:91.3}
POSE={ # key: dict shapekeys + jaw (perform_line.py)
 "A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},
 "C":{"EE":0.35,"AA":0.3,"jaw":0.25},"D":{"AA":0.8,"jaw":0.5},
 "E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
 "G":{"MM":0.35,"EE":0.3,"jaw":0.05},
 "H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
cues=[]
for ln in range(1,5):
    d=json.load(open(os.path.join(BASE,f"rhubarb_line{ln}.json")))
    for c in d["mouthCues"]: cues.append((OFF[ln]+c["start"],OFF[ln]+c["end"],c["value"]))
cues.sort()
# audio RMS for head nods
w=wave.open(os.path.join(BASE,"mastered/mars_promo_sequence_mastered.wav"))
sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels(); sw=w.getsampwidth()
raw=np.frombuffer(w.readframes(n),dtype=np.int16 if sw==2 else np.int32).astype(np.float32)
if ch>1: raw=raw.reshape(-1,ch).mean(1)
rms=np.zeros(NF)
for i in range(NF):
    seg=raw[int(i/FPS*sr):int((i+1)/FPS*sr)]
    rms[i]=np.sqrt((seg**2).mean())/32768 if len(seg) else 0
rms_s=np.convolve(rms,np.ones(5)/5,mode="same")
# beats: t,dist,azim,xfrac,dive(a,b),grade,kevin,look(yaw,pitch),smile
GRADES={ # gradeMul, gradeAdd, sat, bgdim, charTint
 "space":((0.85,0.9,1.1),(0,0,0.004),1.05,0.62,(1.0,1.0,1.0)),
 "world":((0.9,1.0,1.05),(0,0.002,0.004),1.1,0.66,(0.95,1.02,1.05)),
 "dark":((0.7,0.75,0.95),(0,0,0.002),0.95,0.38,(0.78,0.82,0.98)),
 "fear":((1.05,0.55,0.6),(0.004,0,0),1.2,0.5,(1.06,0.82,0.82)),
 "mol":((0.8,1.05,1.15),(0,0.002,0.006),1.15,0.8,(0.9,1.05,1.1))}
BEATS=[
 (0.0,3.0,-22,0.50,(0,1.6),"space",None,(-0.55,0.05),0.0),
 (5.2,2.7,-12,0.50,(0,1.6),"space",None,(0.0,0.0),0.1),
 (7.3,2.5,-6,0.50,(0,0.9),"space",None,(0.0,0.0),0.45),
 (11.0,2.6,6,0.50,(0,0.9),"space",None,(0.05,0.0),0.25),
 (14.0,2.8,14,0.42,(0.2,1.2),"space",None,(0.28,0.02),0.15),
 (17.7,3.9,20,0.32,(0,2.5),"space",None,(0.4,-0.1),0.15),
 (21.3,3.2,10,0.40,(2.2,4.2),"space",None,(0.0,0.0),0.3),
 (23.95,4.3,-16,0.26,(3.0,5.6),"world",None,(0.35,0.0),0.2),
 (30.0,4.3,-10,0.26,(4.6,6.9),"world","small",(0.55,0.0),0.25),
 (33.8,4.1,-4,0.26,(4.6,6.9),"world","small",(0.55,0.05),0.2),
 (37.7,3.6,8,0.34,(5.4,7.4),"world","small",(0.3,0.0),0.0),
 (40.9,2.6,0,0.50,(3.5,4.2),"dark",None,(0.0,0.05),0.0),
 (44.5,3.0,18,0.42,(7.0,8.2),"fear","loom",(-0.75,0.0),0.0),
 (50.6,3.2,24,0.40,(7.0,8.2),"fear","loom",(-0.5,-0.08),0.0),
 (54.4,3.8,-14,0.30,(3.2,5.2),"world",None,(0.45,0.0),0.2),
 (57.7,4.0,16,0.30,(8.0,9.6),"mol",None,(0.3,-0.05),0.15),
 (68.0,3.8,10,0.32,(8.2,9.8),"mol",None,(0.25,0.0),0.15),
 (79.2,3.4,8,0.34,(8.6,10.4),"mol",None,(0.2,0.1),0.2),
 (88.7,5.5,0,1.35,(8.2,9.4),"mol",None,(0.0,0.0),0.1),
 (91.3,2.9,-10,0.50,(9.5,10.4),"space",None,(0.0,0.0),0.1),
 (95.3,2.6,0,0.50,(9.5,10.4),"space",None,(0.0,0.05),0.3),
 (99.1,2.8,10,0.50,(9.8,10.6),"space",None,(0.2,0.0),0.15),
 (103.8,3.4,-14,0.42,(0,0.9),"space",None,(-0.35,0.08),0.0),
 (106.3,3.0,0,0.50,(0,0.9),"space",None,(0.0,0.0),0.1),
 (109.1,2.7,-6,0.50,(0.2,1.2),"space",None,(0.0,0.0),0.35),
 (112.2,2.45,0,0.50,(0,0.9),"space",None,(0.0,-0.03),0.6),
 (114.5,2.6,4,0.50,(0.2,1.2),"space",None,(0.05,0.0),0.5),
 (116.45,3.7,0,0.50,(9.5,10.4),"space",None,(0.0,0.0),0.4)]
def beat_vals(t):
    cur=BEATS[0]; prev=BEATS[0]
    for b in BEATS:
        if t>=b[0]: prev=cur if b is not BEATS[0] else b; cur=b
    # prev = beat before cur
    idx=BEATS.index(cur); prev=BEATS[idx-1] if idx>0 else cur
    u=min(1.0,max(0.0,(t-cur[0])/1.2)); u=u*u*(3-2*u)
    def L(a,b): return a+(b-a)*u
    dist=L(prev[1],cur[1])*1.35; az=L(prev[2],cur[2]); xf=L(prev[3],cur[3])
    dive=(L(prev[4][0],cur[4][0]),L(prev[4][1],cur[4][1]))
    look=(L(prev[7][0],cur[7][0]),L(prev[7][1],cur[7][1])); smile=L(prev[8],cur[8])
    # within-beat push-in + azim drift
    age=t-cur[0]; dist*=1-0.055*min(1,age/6.0); az+=3.0*min(1,age/8.0)
    return dist,az,xf,dive,cur[5],cur[6],look,smile,age
# blinks
def blink_curve(seed,extra=()):
    rng=np.random.default_rng(seed); v=np.zeros(NF); t=1.2+rng.uniform(0,1.5)
    times=list(extra)
    while t<DUR-0.5:
        times.append(t); t+=rng.uniform(2.6,4.8)
    for bt in times:
        for i in range(NF):
            dt=abs(i/FPS-bt)
            if dt<0.09: v[i]=max(v[i],1-dt/0.09)
    return v
blink=blink_curve(7,extra=(5.3,41.05,41.45,88.9,112.25))
kev_blink=blink_curve(11)
# saccades
rng=np.random.default_rng(3); sac=np.zeros((NF,2)); cur=np.zeros(2); nxt=0
for i in range(NF):
    if i>=nxt: cur=rng.uniform(-0.06,0.06,2); nxt=i+int(rng.uniform(0.7,1.6)*FPS)
    sac[i]=cur
sac=np.array([np.convolve(sac[:,k],np.ones(3)/3,mode="same") for k in range(2)]).T
# viseme targets + coarticulation smoothing
tgt=np.zeros((NF,len(KEYS)+1))  # keys + jaw
ci=0
for i in range(NF):
    t=i/FPS
    while ci<len(cues)-1 and cues[ci][1]<=t: ci+=1
    val="X"
    for a,b,v in cues[max(0,ci-2):ci+3]:
        if a<=t<b: val=v; break
    p=POSE.get(val,POSE["X"])
    for k,idx in [(k,KEYS.index(k)) for k in KEYS if k in p]: tgt[i,idx]=p[k]
    tgt[i,-1]=p.get("jaw",0.0)
sm=np.zeros_like(tgt); alpha=(1/FPS)/((1/FPS)+0.045)
for i in range(NF):
    sm[i]=tgt[i] if i==0 else sm[i-1]+alpha*(tgt[i]-sm[i-1])
# dreads spring (k120 c9, gravity sag, wave4a law) driven by head angular accel
head=np.zeros((NF,3)); cam=np.zeros((NF,3)); ctgt=np.zeros((NF,3))
hdr=np.zeros((NF,20)); bgidx=np.zeros(NF,int); kev_mode=np.zeros(NF,int) #0 none 1 small 2 loom
kev_phase=np.zeros(NF)
C=np.array([0.0,-0.05,0.40])  # Mars head centre
for i in range(NF):
    t=i/FPS
    dist,az,xf,dive,grade,kev,look,smile,age=beat_vals(t)
    azr=math.radians(az)
    cam[i]=C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.06])
    # target x shifted so head sits at xfrac: screen dx = -(tgt_x-Cx)*focal/dist approx (az small)
    focal=854*0.5/(18/50)
    ctgt[i]=C+np.array([(0.5-xf)*dist*854/focal,0,0.02])
    gm,ga,sat,bgdim,tint=GRADES[grade]
    hdr[i]=[*cam[i],*ctgt[i],50,*tint,*gm,*ga,sat,0.55,bgdim,1.0 if kev else 0.0]
    a,b=dive; span=max(b-a,0.1); ph=(t*0.55)%(2*span); tt=a+(ph if ph<span else 2*span-ph)
    bgidx[i]=min(283,int(tt*24))
    kev_mode[i]=0 if kev is None else (1 if kev=="small" else 2)
    kev_phase[i]=age
    # head: float + look + RMS nod
    nod=min(0.09,rms_s[i]*0.55)
    head[i]=[0.03*math.sin(t*1.3)+look[1]+nod, 0.05*math.sin(t*0.7+1.0)+look[0], 0.02*math.sin(t*0.9+2.0)]
    sm[i,KEYS.index("smile")]=smile
    sm[i,KEYS.index("blink_L")]=blink[i]; sm[i,KEYS.index("blink_R")]=blink[i]
# smooth head look transitions already via beat lerp; light extra smoothing
for k in range(3): head[:,k]=np.convolve(head[:,k],np.ones(5)/5,mode="same")
DREADS=["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
dread=np.zeros((NF,6,2)); st=np.zeros((6,4)); prev=head[0]; prevv=np.zeros(3)
for i in range(NF):
    ang=head[i]; vel=(ang-prev)*FPS; acc=(vel-prevv)*FPS; prev,prevv=ang,vel
    for d in range(6):
        s=st[d]
        for _ in range(8):
            dt=1/FPS/8
            ax=-120*s[0]-9*s[2]-0.9*acc[0]-2.0
            az2=-120*s[1]-9*s[3]-0.9*acc[1]
            s[2]+=ax*dt; s[3]+=az2*dt; s[0]+=s[2]*dt; s[1]+=s[3]*dt
        dread[i,d]=[np.clip(s[0],-0.4,0.4),np.clip(s[1],-0.4,0.4)]
eye=np.zeros((NF,2))
for i in range(NF):
    t=i/FPS; dist,az,xf,dive,grade,kev,look,smile,age=beat_vals(t)
    eye[i]=[look[1]*0.7+sac[i,1], look[0]*0.75+sac[i,0]]  # pitch,yaw

# facial dials (wave5): nostril flare, brow lift/furrow, nose wrinkle, cheek, chin
DIALNAMES=["nostrilFlare_L","nostrilFlare_R","browLift_L","browLift_R","browFurrow","noseWrinkle","cheekRaise_L","cheekRaise_R","chinRaise"]
def pulse(t,a,b,c,d):
    if t<a or t>d: return 0.0
    if t<b: u=(t-a)/(b-a)
    elif t<c: u=1.0
    else: u=1-(t-c)/(d-c)
    return u*u*(3-2*u)
dials=np.zeros((NF,len(DIALNAMES)))
for i in range(NF):
    t=i/FPS
    brow=max(pulse(t,5.0,5.6,10.5,12.0),pulse(t,40.8,41.3,43.5,45.0),pulse(t,112.0,112.4,114.5,115.5))
    flare=max(pulse(t,40.8,41.4,53.0,55.0),0.55*pulse(t,17.5,18.5,22.0,23.5),0.4*pulse(t,88.5,89.5,91.0,92.0))
    furrow=pulse(t,44.0,45.0,53.0,55.5)
    cheek=max(pulse(t,7.0,8.0,13.0,15.0),pulse(t,112.0,113.0,116.4,117.5))
    vals=[flare,flare,brow,brow,furrow,0.8*furrow,cheek,cheek,0.6*furrow]
    dials[i]=vals
np.savez_compressed(os.path.join(os.path.dirname(__file__),"curves.npz"),dials=dials,dialnames=np.array(DIALNAMES),
  keys=sm,head=head,dread=dread,eye=eye,hdr=hdr.astype(np.float32),bgidx=bgidx,
  kev_mode=kev_mode,kev_phase=kev_phase,kev_blink=kev_blink,rms=rms_s,NF=NF)
print("NF",NF,"cues",len(cues),"blink peaks",int((blink>0.9).sum()),"kev frames",int((kev_mode>0).sum()))
# ASS subtitles + title
tl=json.load(open(os.path.join(BASE,"promo_timeline.json")))
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","",
"[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
"Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H64000000,-1,1,2,1,2,40,40,26",
"Style: Title,DejaVu Sans,64,&H00FFE6BE,&H00000000,&H64000000,-1,1,3,2,5,20,20,0",
"Style: TitleSub,DejaVu Sans,24,&H00DCBEA0,&H00000000,&H64000000,0,1,2,1,5,20,20,0",
"","[Events]","Format: Layer, Start, End, Style, Text"]
for s in tl["subs"]:
    lines.append(f"Dialogue: 0,{ts(s['start'])},{ts(s['end'])},Sub,{s['text']}")
lines.append(f"Dialogue: 0,{ts(116.7)},{ts(119.35)},Title,{{\\pos(427,190)}}GOD MOLECULE")
open(os.path.join(os.path.dirname(__file__),"promo.ass"),"w").write("\n".join(lines)+"\n")
print("ass written",len(tl["subs"]),"subs")
