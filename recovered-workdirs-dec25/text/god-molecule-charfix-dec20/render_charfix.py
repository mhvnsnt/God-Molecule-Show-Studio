# God Molecule charfix Dec20: exact fixes only, same framing/grade/env as gapB3d
# chunk04 (Kevin) + chunk05 (back). Mars floating head only, no body.
# Changes vs gapB3d: 24fps native, Kevin shirt weights (static_fixed),
# Rhubarb phoneme cues (Kevin existing fresh + Mars back full), full back
# scene 35.355s head acting, Kevin bg has no second Mars head.
import json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W="/home/hatch/workspace/god-molecule-promo-redo/work"
E="/home/hatch/workspace/god-molecule-ep1"; Y="/home/hatch/workspace/your_files"
D="/home/hatch/workspace/god-molecule-charfix-dec20"
FPS=24
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
sys.path.insert(0,"/home/hatch/workspace/god-molecule-quality2")
import planetgen as pg, scenes as qscenes
def make_env(kind):
    if kind=="surface_lush": return ("surface",pg.Surface(pg.planet_spec(7771,"lush"),horizon=0.46,speed=0.055,sun_x=0.72),(0.72,0.30))
    if kind=="orbital_ember":
        sp=pg.planet_spec(27181,"ember"); sp["ring"]=True
        return ("orbital",qscenes.Orbital(sp,cx=520,cy=250,r=185,ship=False),(0.20,0.24))
    raise ValueError(kind)
def env_frame(env,t,dur):
    kind,scene,sun=env
    img=scene.frame(t) if kind=="surface" else scene.frame(t,dur,zoom=0.18)
    img=qscenes.post_grade(img,sun_xy=sun,rays=0.45,bloom=0.32)
    return np.ascontiguousarray(pg.to_uint8(img))
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
kev_cues=json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))['mouthCues']
back_cues=json.load(open(f"{D}/back_rhubarb.json"))['mouthCues']
old_back_cues=json.load(open(f"{E}/fixed/back_cues.json"))['mouthCues']
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
GRADES={"world":((0.9,1,1.05),(0,0.002,0.004),1.1,0.66,(0.95,1.02,1.05)),
"dark":((0.7,0.75,0.95),(0,0,0.002),0.95,0.38,(0.78,0.82,0.98))}
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp_pose(a,b,u):
    return {k:tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}
def blink_at(t,seed_off):
    ph=(t+seed_off)%3.4
    return max(0.0,1-abs(ph-0.12)/0.09) if ph<0.25 else 0.0
def curve(cues,NF):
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

def render(name,dur,grade,envkind,az,dist,xf,kev_entry,mars_cues,kev_cue_list,subs,ev,static,back_acting=False,shirt_test=False,bg_override=None,smile=0.3,outdir=None):
    NF=int(round(dur*FPS))
    mcurve=curve(mars_cues,NF); kcurve=curve(kev_cue_list,NF)
    raw=f"{D}/{name}-video.mp4"
    raster=subprocess.Popen([f"{D}/raster_omp",static],env={**os.environ,"OMP_NUM_THREADS":"2"},stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","854x480","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
    C=np.array([0.,-0.05,0.40]); gm,ga,sat,bgdim,tint=GRADES[grade]; bgdim=0.92
    env=None; bg=None; bgcache=None
    if bg_override is None:
        cf=f"{D}/bg_{envkind}_{dur}.npy"
        if os.path.exists(cf): bgcache=np.load(cf,mmap_mode="r")
        else:
            env=make_env(envkind); frames=[]
            for fi in range(0,NF,6): frames.append(env_frame(env,fi/FPS,dur))
            bgcache=np.array(frames); np.save(cf,bgcache); print("bg cached",cf,bgcache.shape,flush=True)
    t0=time.time()
    for i in range(NF):
        t=i/FPS; prog=t/max(dur,1)
        azr=math.radians(az+16*prog-8+3*math.sin(t*0.5)); d=dist*(1.12-0.30*prog+0.04*math.sin(t*0.6))
        cam=C+np.array([math.sin(azr)*d,-math.cos(azr)*d,0.06+0.03*math.sin(t*0.4)])
        focal=854*0.5/(18/50); xf_t=xf+0.16*math.sin(prog*math.pi*1.3)
        ctgt=C+np.array([(0.5-xf_t)*d*854/focal,0,0.02+0.05*math.sin(t*0.8)])
        kev_on = kev_entry is not None and t>=kev_entry-0.01
        hdr=np.array([*cam,*ctgt,50,*tint,*gm,*ga,sat,0.55,bgdim,2.0 if kev_on else 0.0],np.float32)
        if bg_override is not None:
            bg=bg_override(i,t)
        elif i%6==0 or bg is None:
            bg=np.ascontiguousarray(bgcache[min(i//6,len(bgcache)-1)])
        look=0.5 if kev_on else 0.0
        # Mars floating-head acting (back scene): hunch, droop, shake, sink
        extra=np.zeros(3); rootloc=None
        if back_acting:
            # beats: wince 1-7, droop 8-14, shake 15-19, ache sway 19-26, resigned 26+
            wince=math.exp(-((t-3.5)/2.2)**2)+0.8*math.exp(-((t-10.5)/2.5)**2)
            shake=0.10*math.sin(t*22)*math.exp(-((t-16.5)/1.1)**2)
            extra=np.array([0.22*wince+0.10*math.sin(t*0.9), shake+0.12*math.sin(t*0.55), 0.16*wince*math.sin(t*1.4)+0.08*math.sin(t*0.7)])
            rootloc=(0.05*math.sin(t*0.8),-0.10*wince+0.02*math.sin(t*1.3),0)
        head=np.array([0.06*math.sin(t*1.6)+0.04*math.sin(t*0.7),0.14*math.sin(t*0.45)+look*0.7,0.05*math.sin(t*1.1+2)])+extra
        kv={k:float(mcurve[i,j]) for j,k in enumerate(KEYS)}; jaw=float(mcurve[i,-1])
        kv['blink_L']=kv['blink_R']=blink_at(t,0.7); kv['smile']=smile if not back_acting else 0.0
        rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
              "eye.L":(0,look*0.75,0),"eye.R":(0,look*0.75,0)}
        for dd,nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
            rots[nm]=(0.06*math.sin(t*1.1+dd)-extra[0]*0.35,0.05*math.sin(t*0.9+dd*1.7),0)
        locs={"jaw":(0,0,-0.045*jaw)}
        if rootloc: locs["root"]=rootloc
        if shirt_test: locs["root"]=(-6,0,0)  # Mars out of frame, Kevin only
        pose=mars.pose_matrices(rots,locs)
        kpose=np.array([np.eye(4)]*len(kev.bones)); model=np.eye(4); kkv={}
        if kev_on:
            u=smooth((t-kev_entry)/1.2)
            if shirt_test:
                # arms down -> up -> down, same both sides of sbs
                ph=smooth(min(1,max(0,(t-0.8)/1.6)))-smooth(min(1,max(0,(t-3.4)/1.6)))
                kp=lerp_pose(kposes["down"],kposes["relaxed"],0.3)
                for b in ["LeftArm","RightArm"]:
                    e=list(kp.get(b,[0,0,0])); e[0]+=-1.85*ph; kp[b]=tuple(e)
                kp["Head"]=(0,0,0); kp["Jaw"]=(0.02,0,0)
                kpose=kev.pose_matrices(kp)
                model=np.eye(4); model[:3,:3]=Rz(-math.pi/2)*0.95; model[:3,3]=np.array([0.55,0.30,-0.18])
            else:
                gest=0.5+0.5*math.sin(t*1.7)
                kp=lerp_pose(kposes["relaxed"],kposes["gesture"],gest*0.8)
                he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8); he[0]+=0.03*math.sin(t*1.1+1); kp["Head"]=tuple(he)
                kjaw=float(kcurve[i,-1]); kp["Jaw"]=(kjaw*0.18,0,0)
                kpose=kev.pose_matrices(kp)
                model=np.eye(4); kscale=0.58+0.22*prog; model[:3,:3]=Rz(-math.pi/2)*kscale
                model[:3,3]=np.array([1.85-1.05*u-0.25*prog,0.45-0.18*prog,0.02+0.045*abs(math.sin(t*3.2))])
            kkv={"blink_R":blink_at(t,2.1),"blink_L":blink_at(t,2.1),"AA":float(kcurve[i,KEYS.index('AA')]),
                 "OH":float(kcurve[i,KEYS.index('OH')]),"EE":float(kcurve[i,KEYS.index('EE')]),
                 "MM":float(kcurve[i,KEYS.index('MM')]),"FV":0.0,"smile":0.3}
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
        for _ in range(46):
            x=int(rng.integers(0,854)); y=int((rng.integers(0,480)+t*260)%480); ln=int(rng.integers(6,20))
            img[y:min(480,y+ln),x]=np.clip(img[y:min(480,y+ln),x].astype(int)+55,0,255)
        ff.stdin.write(img.tobytes())
        if i%120==0: print(name,i,"/",NF,round(time.time()-t0,1),"s",flush=True)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print(name,"frames",NF,"render",round(time.time()-t0,1),"s",flush=True)
    def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    ass=f"{D}/{name}.ass"
    L=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
       "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26","","[Events]",
       "Format: Layer, Start, End, Style, Text"]
    if subs:
        L.append(f"Dialogue: 0,{ts(0.1)},{ts(1.4)},Sub,God Molecule")
        for a,b,txt in subs:
            assert "—" not in txt
            L.append(f"Dialogue: 0,{ts(a)},{ts(min(b,dur))},Sub,{txt}")
    open(ass,"w").write("\n".join(L)+"\n")
    inputs=["-i",raw]; filt=[]; labels=[]
    for j,(f,delay,ss,td) in enumerate(ev):
        if ss: inputs+=["-ss",str(ss)]
        if td: inputs+=["-t",str(td)]
        inputs+=["-i",f]
        filt.append(f"[{j+1}:a]aresample=48000,adelay={int(delay*1000)}|{int(delay*1000)}[a{j}]"); labels.append(f"[a{j}]")
    if labels:
        filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.89,apad,atrim=0:{dur}[aout]")
        af=f"[0:v]ass={ass}[vout];"+";".join(filt); maps=["-map","[vout]","-map","[aout]"]
    else:
        af=f"[0:v]ass={ass}[vout]"; maps=["-map","[vout]"]
    out=f"{outdir or Y}/{name}.mp4"
    cmd=["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",af]+maps+["-c:v","libx264","-preset","ultrafast","-crf","20","-threads","2","-c:a","aac","-b:a","128k","-movflags","+faststart","-r",str(FPS),"-t",str(dur),out]
    subprocess.run(cmd,check=True)
    print("WROTE",out,round(dur,2),flush=True)
    return out

FIXED=f"{D}/static_fixed"; OLD=os.path.join(W,"static")
KEV_EV=[("/home/hatch/workspace/god-molecule-wave4c/work/kevin_am_michael_16k.wav",3.2,0,None)]
KEV_SUBS=[(3.2,7.0,"Hey. Hi. I'm Kevin. I live in here now."),(7.0,11.3,"It's honestly not bad. The rent is zero and the view is mostly thoughts.")]
BACK_SUBS=[(0.96,6.92,"Oh shit, my fucking back. Oh..."),(7.92,13.58,"God, I forgot I don't have a back."),
(14.58,17.9,"And I am God. Fuck."),(17.9,22.2,"Why does it feel like I have a fucking back?"),
(22.2,25.64,"It never feels like anyone else has my back."),(25.64,34.04,"God damn it, it sucks.")]

if __name__=="__main__":
    sel=sys.argv[1]
    if sel=="kevin":
        render("god-molecule-charfix-kevin-dec20",15.2,"world","surface_lush",8,3.8,0.34,1.2,[],
               [(3.2+q['start'],3.2+q['end'],q['value']) for q in kev_cues],KEV_SUBS,KEV_EV,FIXED)
    elif sel=="back":
        render("god-molecule-charfix-back-full-dec20",35.355,"dark","orbital_ember",18,3.0,0.5,None,
               [(q['start'],q['end'],q['value']) for q in back_cues],[],BACK_SUBS,
               [(f"{E}/lines/mastered/mars_back_scene_godvoice2.wav",0,13.4,35.355)],FIXED,back_acting=True,smile=0.0)
    elif sel=="sbs-shirt-before":
        render("sbs-shirt-before",5.6,"world","surface_lush",8,3.8,0.34,0.0,[],[],[],[],OLD,shirt_test=True,outdir=D)
    elif sel=="sbs-shirt-after":
        render("sbs-shirt-after",5.6,"world","surface_lush",8,3.8,0.34,0.0,[],[],[],[],FIXED,shirt_test=True,outdir=D)
    elif sel=="sbs-kevin-before":
        # double-head background is FEATURE (owner Dec20 01:05), never removed;
        # this pair keeps gapB3d chunk04 framing/bg exact, weights only differ
        render("sbs-kevin-before",6.0,"world","surface_lush",8,3.8,0.34,1.2,[],
               [(3.2+q['start'],3.2+q['end'],q['value']) for q in kev_cues],KEV_SUBS,KEV_EV,OLD,outdir=D)
    elif sel=="sbs-kevin-after":
        render("sbs-kevin-after",6.0,"world","surface_lush",8,3.8,0.34,1.2,[],
               [(3.2+q['start'],3.2+q['end'],q['value']) for q in kev_cues],KEV_SUBS,KEV_EV,FIXED,outdir=D)
    elif sel=="sbs-back-before":
        # old word-timed cues excerpt timing (chunk05), gentle head, same framing
        cues=[(q['start']+12-14.2,q['end']+12-14.2,q['value']) for q in old_back_cues if q['end']+12>14.2 and q['start']+12<22.2]
        render("sbs-back-before",6.0,"dark","orbital_ember",18,3.0,0.5,None,cues,[],BACK_SUBS[:2],
               [(f"{E}/lines/mastered/mars_back_scene_godvoice2.wav",0,13.4,8.0)],OLD,smile=0.0,outdir=D)
    elif sel=="sbs-back-after":
        render("sbs-back-after",6.0,"dark","orbital_ember",18,3.0,0.5,None,
               [(q['start'],q['end'],q['value']) for q in back_cues if q['start']<8.0],[],BACK_SUBS[:2],
               [(f"{E}/lines/mastered/mars_back_scene_godvoice2.wav",0,13.4,8.0)],FIXED,back_acting=True,smile=0.0,outdir=D)
