# God Molecule upgrade B2 Dec20: Kevin self-collision solver + shoulder smoothing.
# Before = charfix static_fixed, no solver. After = static_v2 + per-side abduction
# push-out solver (delta precomputed by gate.py) + clavicle follow on raise.
# Same choreo/framing/env/grade both sides. Mars floating head only (canon),
# Kevin locked Kokoro am_michael line, Rhubarb cues, exact subtitles.
import json, math, os, subprocess, sys, time, copy
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W="/home/hatch/workspace/god-molecule-promo-redo/work"
D="/home/hatch/workspace/god-molecule-upgradeB2-dec20"
CH="/home/hatch/workspace/god-molecule-charfix-dec20"
FPS=24; DUR=13.1; TALK=5.0
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
kev_cues=json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))['mouthCues']
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp_pose(a,b,u):
    return {k:tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}
def blink_at(t,off):
    ph=(t+off)%3.4
    return max(0.0,1-abs(ph-0.12)/0.09) if ph<0.25 else 0.0
def base_pose(t):
    if t<4.0:
        kp={k:tuple(v) for k,v in kposes["down"].items()}
        raise_amt=1.35*(smooth((t-1.0)/1.5)-smooth((t-3.0)/1.0))
        for b in ["LeftArm","RightArm"]:
            e=list(kp[b]); e[0]+=raise_amt; kp[b]=tuple(e)
        kp["Head"]=(0,0,0); kp["Jaw"]=(0.02,0,0)
        return kp
    u=smooth((t-4.0)/1.0)
    gest=0.5+0.5*math.sin(t*1.7)
    talk=lerp_pose(kposes["relaxed"],kposes["gesture"],gest*0.8)
    kp=lerp_pose(kposes["down"],talk,u)
    he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8)*u; he[0]+=0.03*math.sin(t*1.1+1)*u
    kp["Head"]=tuple(he)
    return kp
def apply_solver(kp,dL,dR):
    kp={k:tuple(v) for k,v in kp.items()}
    for side,d in [("Left",dL),("Right",dR)]:
        for bone in [side+"Arm",side+"ForeArm"]:
            e=list(kp.get(bone,[0,0,0])); e[0]+=d; kp[bone]=tuple(e)
        # clavicle follow on raise beyond relaxed
        armx=kp[side+"Arm"][0]
        kp[side+"Shoulder"]=(-0.18*min(1.0,max(0.0,armx+0.62)),0,0)
    return kp
def curve(cues,NF,off):
    tgt=np.zeros((NF,9))
    for q in cues:
        a,b,v=off+q['start'],off+q['end'],q['value']; p=POSE.get(v,POSE['X'])
        for i in range(max(0,int(a*FPS)),min(NF,int(b*FPS)+1)):
            for kk in KEYS:
                if kk in p: tgt[i,KEYS.index(kk)]=p[kk]
            tgt[i,-1]=p.get('jaw',0)
    sm=np.zeros_like(tgt); al=(1/FPS)/((1/FPS)+0.045)
    for i in range(NF): sm[i]=tgt[i] if i==0 else sm[i-1]+al*(tgt[i]-sm[i-1])
    return sm
bgcache=np.load(f"{CH}/bg_surface_lush_15.2.npy",mmap_mode="r")
print("bgcache",bgcache.shape,flush=True)
def render_side(name,static,solver):
    NF=int(round(DUR*FPS)); kcurve=curve(kev_cues,NF,TALK)
    deltas=np.load(f"{D}/deltas.npz")["deltas"] if solver else np.zeros((NF,2))
    raw=f"{D}/{name}-video.mp4"
    raster=subprocess.Popen([f"{CH}/raster_omp",static],env={**os.environ,"OMP_NUM_THREADS":"2"},stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","854x480","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
    C=np.array([0.,-0.05,0.40]); gm,ga,sat,tint=(0.9,1,1.05),(0,0.002,0.004),1.1,(0.95,1.02,1.05)
    t0=time.time()
    for i in range(NF):
        t=i/FPS; prog=t/DUR
        azr=math.radians(8+16*prog-8+3*math.sin(t*0.5)); d=3.8*(1.12-0.30*prog+0.04*math.sin(t*0.6))
        cam=C+np.array([math.sin(azr)*d,-math.cos(azr)*d,0.06+0.03*math.sin(t*0.4)])
        focal=854*0.5/(18/50); xf_t=0.34+0.16*math.sin(prog*math.pi*1.3)
        ctgt=C+np.array([(0.5-xf_t)*d*854/focal,0,0.02+0.05*math.sin(t*0.8)])
        hdr=np.array([*cam,*ctgt,50,*tint,*gm,*ga,sat,0.55,0.92,2.0],np.float32)
        bg=np.ascontiguousarray(bgcache[min(int(t*4),len(bgcache)-1)])
        head=np.array([0.06*math.sin(t*1.6)+0.04*math.sin(t*0.7),0.14*math.sin(t*0.45)+0.35,0.05*math.sin(t*1.1+2)])
        rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(0,0,0),"eye.L":(0,0.38,0),"eye.R":(0,0.38,0)}
        for dd,nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
            rots[nm]=(0.06*math.sin(t*1.1+dd),0.05*math.sin(t*0.9+dd*1.7),0)
        pose=mars.pose_matrices(rots)
        kp=base_pose(t)
        if solver: kp=apply_solver(kp,float(deltas[min(i,len(deltas)-1),0]),float(deltas[min(i,len(deltas)-1),1]))
        kjaw=float(kcurve[i,-1]); kp["Jaw"]=(kjaw*0.18,0,0)
        kpose=kev.pose_matrices(kp)
        model=np.eye(4); kscale=0.58+0.22*prog; model[:3,:3]=Rz(-math.pi/2)*kscale
        model[:3,3]=np.array([0.80-0.25*prog,0.45-0.18*prog,0.02+0.045*abs(math.sin(t*3.2))*(1 if t>=4 else 0)])
        keyvals=np.zeros(25,np.float32)
        kv={"blink_L":blink_at(t,0.7),"blink_R":blink_at(t,0.7),"smile":0.3}
        for j,kk in enumerate(KEYS): keyvals[j]=kv.get(kk,0.0)
        kkv={"blink_R":blink_at(t,2.1),"blink_L":blink_at(t,2.1),"AA":float(kcurve[i,KEYS.index('AA')]),
             "OH":float(kcurve[i,KEYS.index('OH')]),"EE":float(kcurve[i,KEYS.index('EE')]),
             "MM":float(kcurve[i,KEYS.index('MM')]),"FV":0.0,"smile":0.3}
        for j,kk in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]): keyvals[17+j]=kkv.get(kk,0.0)
        allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes()); raster.stdin.write(model.astype(np.float32).tobytes())
        raster.stdin.flush()
        frame=raster.stdout.read(854*480*3)
        if len(frame)<854*480*3: raise RuntimeError(f"raster died {name} {i}")
        img=np.frombuffer(frame,np.uint8).reshape(480,854,3).copy()
        rng=np.random.default_rng(1000+i//2)
        for _ in range(46):
            x=int(rng.integers(0,854)); y=int((rng.integers(0,480)+t*260)%480); ln=int(rng.integers(6,20))
            img[y:min(480,y+ln),x]=np.clip(img[y:min(480,y+ln),x].astype(int)+55,0,255)
        ff.stdin.write(img.tobytes())
        if i%48==0: print(name,i,"/",NF,round(time.time()-t0,1),"s",flush=True)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print("WROTE",raw,round(time.time()-t0,1),"s",flush=True)
if __name__=="__main__":
    sel=sys.argv[1]
    if sel=="before": render_side("b2-before",f"{CH}/static_fixed",False)
    elif sel=="after": render_side("b2-after",f"{D}/static_v2",True)
