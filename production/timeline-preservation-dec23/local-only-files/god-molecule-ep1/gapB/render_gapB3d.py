import json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W="/home/hatch/workspace/god-molecule-promo-redo/work"
E="/home/hatch/workspace/god-molecule-ep1"; Y="/home/hatch/workspace/your_files"
FPS=12
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
sys.path.insert(0,"/home/hatch/workspace/god-molecule-quality2")
import planetgen as pg, scenes as qscenes
def make_env(kind):
    if kind=="leonida": return ("leonida",qscenes.LeonidaCity(),(0.80,0.40))
    if kind=="orbital_frost": return ("orbital",qscenes.Orbital(pg.planet_spec(8881,"frost"),cx=580,cy=230,r=200,ship=True),(0.16,0.18))
    if kind=="micro_atoms": return ("micro",qscenes.Micro("atoms",42429,["#ffd97a","#5fd4ff","#ff9a5f","#b79aff"],"#081426","#241040"),(0.82,0.22))
    if kind=="surface_lush": return ("surface",pg.Surface(pg.planet_spec(7771,"lush"),horizon=0.46,speed=0.055,sun_x=0.72),(0.72,0.30))
    if kind=="orbital_ember":
        sp=pg.planet_spec(27181,"ember"); sp["ring"]=True
        return ("orbital",qscenes.Orbital(sp,cx=520,cy=250,r=185,ship=False),(0.20,0.24))
    raise ValueError(kind)
def env_frame(env,t,dur):
    kind,scene,sun=env
    img=scene.frame(t) if kind=="surface" else scene.frame(t,dur,zoom=0.18) if kind=="orbital" else scene.frame(t,dur)
    img=qscenes.post_grade(img,sun_xy=sun,rays=0.45,bloom=0.32)
    return np.ascontiguousarray(pg.to_uint8(img))
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
cuts={c['name']:c for c in json.load(open(f"{E}/work/cuts.json"))}
lb=json.load(open(f"{E}/work/lines_base.json")); words=[w for s in lb['segments'] for w in s['words']]
def sub_for(n):
    c=cuts[f'mars_ep1_line{n:02d}']
    return ''.join(w['w'] for w in words if w['end']>c['start'] and w['start']<c['end']).strip()
lines_cues=json.load(open(f"{E}/fixed/lines_cues.json"))['mouthCues']
back_cues=json.load(open(f"{E}/fixed/back_cues.json"))['mouthCues']
kev_cues=json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))['mouthCues']
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
GRADES={"space":((0.85,0.9,1.1),(0,0,0.004),1.05,0.62,(1,1,1)),"world":((0.9,1,1.05),(0,0.002,0.004),1.1,0.66,(0.95,1.02,1.05)),"dark":((0.7,0.75,0.95),(0,0,0.002),0.95,0.38,(0.78,0.82,0.98)),"fear":((1.05,0.55,0.6),(0.004,0,0),1.2,0.5,(1.06,0.82,0.82)),"mol":((0.8,1.05,1.15),(0,0.002,0.006),1.15,0.8,(0.9,1.05,1.1)),"gold":((1.12,0.95,0.72),(0.006,0.002,0),1.12,0.58,(1.08,0.98,0.86)),"teal":((0.72,1.08,1.02),(0,0.004,0.002),1.14,0.6,(0.88,1.06,1.02))}
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp_pose(a,b,u):
    return {k:tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}

# chunk spec: name, dur, grade, dive range, az, dist, xf, kev_entry(or None), kev_mode
# audio events: (file, delay, trim_start, trim_dur) ; mars cues list (a,b,val); kev cues; subs (a,b,text)
def line_chunk(name,nums,grade,dr,az,dist,kev_entry=None,pad=0.7):
    ev=[]; cues=[]; subs=[]; t=pad
    for n in nums:
        c=cuts[f'mars_ep1_line{n:02d}']
        ev.append((c['mastered'],t,0,None))
        for q in lines_cues:
            if q['end']>c['start'] and q['start']<c['end']:
                cues.append((t+max(q['start'],c['start'])-c['start'], t+min(q['end'],c['end'])-c['start'], q['value']))
        subs.append((t,t+c['duration']+0.3,sub_for(n)))
        t+=c['duration']+0.4
    dur=t-0.4+1.45  # last reverb tail
    return dict(name=name,dur=dur,grade=grade,dive=dr,az=az,dist=dist,xf=0.36 if kev_entry is not None else 0.5,
                kev_entry=kev_entry,kev_mode=1,ev=ev,mars_cues=cues,kev_cues=[],subs=subs,smile=0.25)

chunks=[
 line_chunk("god-molecule-gapB3d-chunk01-lines09-11",[9,10,11],"gold","leonida",-14,3.6,kev_entry=0.4),
 line_chunk("god-molecule-gapB3d-chunk02-lines12-14",[12,13,14],"teal","orbital_frost",12,3.3,pad=1.7),
 line_chunk("god-molecule-gapB3d-chunk03-lines15-17",[15,16,17],"fear","micro_atoms",-8,3.1,kev_entry=4.2),
]
# Kevin interaction: Mars reacts, Kevin enters and talks (locked am_michael voice), Mars hold
kev_ev=[("/home/hatch/workspace/god-molecule-wave4c/work/kevin_am_michael_16k.wav",3.2,0,None)]
chunks.append(dict(name="god-molecule-gapB3d-chunk04-kevin-interaction",dur=15.2,grade="world",dive="surface_lush",az=8,dist=3.8,xf=0.34,
  kev_entry=1.2,kev_mode=1,ev=kev_ev,mars_cues=[],kev_cues=[(3.2+q['start'],3.2+q['end'],q['value']) for q in kev_cues],
  subs=[(3.2,7.0,"Hey. Hi. I'm Kevin. I live in here now."),(7.0,11.3,"It's honestly not bad. The rent is zero and the view is mostly thoughts.")],smile=0.3))
# Back scene: mastered excerpt orig 14.2-30.6 (mastered offset 0.8)
bb=json.load(open(f"{E}/work/back_base.json"))
bsubs=[]
for s in bb['segments']:
    a,b=max(s['start'],14.2),min(s['end'],30.6)
    if b>a:
        txt=s['text'].strip()
        if s['start']>=27.98: txt="and I am God"
        bsubs.append((a-14.2,b-14.2,txt))
chunks.append(dict(name="god-molecule-gapB3d-chunk05-oh-god-my-back",dur=16.4,grade="dark",dive="orbital_ember",az=18,dist=3.0,xf=0.5,
  kev_entry=None,kev_mode=1,ev=[(cuts['mars_back_scene']['mastered'],0,13.4,16.4)],
  mars_cues=[(q['start']+12-14.2,q['end']+12-14.2,q['value']) for q in back_cues if q['end']+12>14.2 and q['start']+12<30.6],
  kev_cues=[],subs=bsubs,smile=0.0))

def blink_at(t,seed_off):
    # deterministic pseudo blink every ~3.4s
    ph=(t+seed_off)%3.4
    return max(0.0,1-abs(ph-0.12)/0.09) if ph<0.25 else 0.0

def render(ch):
    NF=int(round(ch['dur']*FPS)); name=ch['name']
    # mouth targets smoothed
    def curve(cues):
        tgt=np.zeros((NF,9))
        for a,b,v in cues:
            p=POSE.get(v,POSE['X'])
            for i in range(max(0,int(a*FPS)),min(NF,int(b*FPS)+1)):
                for k in KEYS:
                    if k in p: tgt[i,KEYS.index(k)]=p[k]
                tgt[i,-1]=p.get('jaw',0)
        sm=np.zeros_like(tgt); al=(1/FPS)/((1/FPS)+0.045)
        for i in range(NF): sm[i]=tgt[i] if i==0 else sm[i-1]+al*(tgt[i]-sm[i-1])
        return sm
    mcurve=curve(ch['mars_cues']); kcurve=curve(ch['kev_cues'])
    raw=f"{E}/gapB/{name}-video.mp4"
    raster=subprocess.Popen([f"{E}/fixed/raster3fast",os.path.join(W,"static")],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","854x480","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
    C=np.array([0.,-0.05,0.40]); gm,ga,sat,bgdim,tint=GRADES[ch['grade']]; bgdim=0.92
    print("building env",ch['dive'],flush=True); env=make_env(ch['dive']); bg=None
    t0=time.time()
    for i in range(NF):
        t=i/FPS
        prog=t/max(ch['dur'],1); az=math.radians(ch['az']+16*prog-8+3*math.sin(t*0.5)); dist=ch['dist']*(1.12-0.30*prog+0.04*math.sin(t*0.6))
        cam=C+np.array([math.sin(az)*dist,-math.cos(az)*dist,0.06+0.03*math.sin(t*0.4)])
        focal=854*0.5/(18/50); xf_t=ch['xf']+0.16*math.sin(prog*math.pi*1.3); ctgt=C+np.array([(0.5-xf_t)*dist*854/focal,0,0.02+0.05*math.sin(t*0.8)])
        kev_on = ch['kev_entry'] is not None and t>=ch['kev_entry']-0.01
        hdr=np.array([*cam,*ctgt,50,*tint,*gm,*ga,sat,0.55,bgdim,1.0 if kev_on else 0.0],np.float32)
        if kev_on: hdr[19]=2.0
        if bg is None or i%3==0: bg=env_frame(env,t,ch['dur'])
        look=0.5 if kev_on else 0.0
        head=np.array([0.06*math.sin(t*1.6)+0.04*math.sin(t*0.7),0.14*math.sin(t*0.45)+look*0.7,0.05*math.sin(t*1.1+2)])
        kv={k:float(mcurve[i,j]) for j,k in enumerate(KEYS)}; jaw=float(mcurve[i,-1])
        kv['blink_L']=kv['blink_R']=blink_at(t,0.7); kv['smile']=ch['smile']
        rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
              "eye.L":(0,look*0.75,0),"eye.R":(0,look*0.75,0)}
        for d,nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
            rots[nm]=(0.06*math.sin(t*1.1+d),0.05*math.sin(t*0.9+d*1.7),0)
        pose=mars.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
        kpose=np.array([np.eye(4)]*len(kev.bones)); model=np.eye(4); kkv={}
        if kev_on:
            u=smooth((t-ch['kev_entry'])/1.2); gest=0.5+0.5*math.sin(t*1.7)
            kp=lerp_pose(kposes["relaxed"],kposes["gesture"],gest*0.8)
            he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8); he[0]+=0.03*math.sin(t*1.1+1); kp["Head"]=tuple(he)
            kjaw=float(kcurve[i,-1]); kp["Jaw"]=(kjaw*0.18,0,0)
            kkv={"blink_R":blink_at(t,2.1),"blink_L":blink_at(t,2.1),"AA":float(kcurve[i,KEYS.index('AA')]),
                 "OH":float(kcurve[i,KEYS.index('OH')]),"EE":float(kcurve[i,KEYS.index('EE')]),
                 "MM":float(kcurve[i,KEYS.index('MM')]),"FV":0.0,"smile":0.3}
            kpose=kev.pose_matrices(kp)
            model=np.eye(4); kscale=0.58+0.22*prog; model[:3,:3]=Rz(-math.pi/2)*kscale
            model[:3,3]=np.array([1.85-1.05*u-0.25*prog,0.45-0.18*prog,0.02+0.045*abs(math.sin(t*3.2))])
        keyvals=np.zeros(25,np.float32)
        for j,k in enumerate(KEYS): keyvals[j]=kv[k]
        for j,k in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]): keyvals[17+j]=kkv.get(k,0.0)
        allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes()); raster.stdin.write(model.astype(np.float32).tobytes())
        raster.stdin.flush()
        frame=raster.stdout.read(854*480*3)
        if len(frame)<854*480*3: raise RuntimeError(f"raster died {name} frame {i}")
        img=np.frombuffer(frame,np.uint8).reshape(480,854,3).copy()
        rng=np.random.default_rng(1000+i//2)
        for _ in range(46):  # fg weather/dust streaks, faster than bg = parallax
            x=int(rng.integers(0,854)); y=int((rng.integers(0,480)+t*260)%480); ln=int(rng.integers(6,20))
            img[y:min(480,y+ln),x]=np.clip(img[y:min(480,y+ln),x].astype(int)+55,0,255)
        ff.stdin.write(img.tobytes())
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print(name,"frames",NF,"render",round(time.time()-t0,1),"s",flush=True)
    # audio mix + subs
    def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    ass=f"{E}/gapB/{name}.ass"
    L=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
       "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26","","[Events]",
       "Format: Layer, Start, End, Style, Text"]
    L.append(f"Dialogue: 0,{ts(0.1)},{ts(1.4)},Sub,God Molecule")
    for a,b,txt in ch['subs']: L.append(f"Dialogue: 0,{ts(a)},{ts(min(b,ch['dur']))},Sub,{txt}")
    open(ass,"w").write("\n".join(L)+"\n")
    inputs=["-i",raw]; filt=[]; labels=[]
    for j,(f,delay,ss,td) in enumerate(ch['ev']):
        if ss: inputs+=["-ss",str(ss)]
        if td: inputs+=["-t",str(td)]
        inputs+=["-i",f]
        filt.append(f"[{j+1}:a]aresample=48000,adelay={int(delay*1000)}|{int(delay*1000)}[a{j}]"); labels.append(f"[a{j}]")
    filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.89,apad,atrim=0:{ch['dur']}[aout]")
    out=f"{Y}/{name}.mp4"
    cmd=["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",f"[0:v]ass={ass}[vout];"+";".join(filt),
        "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","ultrafast","-crf","24","-threads","2","-c:a","aac","-b:a","128k",
        "-movflags","+faststart","-t",str(ch['dur']),out]
    subprocess.run(cmd,check=True)
    print("WROTE",out,round(ch['dur'],2),flush=True)
    return out

if __name__=="__main__":
    sel=sys.argv[1:] or None
    for ch in chunks:
        if sel and not any(s in ch['name'] for s in sel): continue
        print(ch['name'],round(ch['dur'],2),ch['subs'],flush=True)
        render(ch)
