import json, math, os, shutil, subprocess, sys, time
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W="/home/hatch/workspace/god-molecule-promo-redo/work"
E="/home/hatch/workspace/god-molecule-ep1"; Y="/home/hatch/workspace/your_files"
L=os.path.dirname(os.path.abspath(__file__))
FPS=24; ARM_DZ=float(sys.argv[1]) if len(sys.argv)>1 else 0.25
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))

# ---------- Kevin shirt/shoulder weight fix -> static-laneA ----------
def build_static():
    out=os.path.join(L,"static-laneA"); os.makedirs(out,exist_ok=True)
    for f in ["tri.bin","lv.bin","cols.bin","meta.txt","skin.json"]:
        shutil.copy(os.path.join(W,"static",f),os.path.join(out,f))
    b=kev.parts[0]; pos=b["basis"]; W0=b["W"].copy(); Wm=W0.copy()
    cols=np.zeros((len(pos),3),np.float32); cnt=np.zeros(len(pos),np.float32)
    np.add.at(cols,b["lv"],b["cols"]); np.add.at(cnt,b["lv"],1); cols/=np.maximum(cnt,1)[:,None]
    dark=cols.max(1)<0.12
    bi=kev.bidx
    # 1) shirt core must not follow arms: transfer arm/forearm weight to spine
    core=dark&(np.abs(pos[:,1])<0.20)&(pos[:,2]>-0.05)&(pos[:,2]<0.48)
    armcols=[bi[n] for n in ["LeftArm","LeftForeArm","RightArm","RightForeArm"]]
    fall=np.clip((0.20-np.abs(pos[core,1]))/0.06,0,1)*np.clip((0.48-pos[core,2])/0.08,0,1)
    fall=0.25+0.75*fall
    moved=Wm[core][:,armcols].sum(1)*fall
    Wm[np.ix_(core,armcols)]*= (1-fall)[:,None]
    hi=core&(pos[:,2]>0.25); lo=core&(pos[:,2]<=0.25)
    Wm[hi,bi["Spine2"]]+=moved[pos[core,2]>0.25]*0.8; Wm[hi,bi["Spine1"]]+=moved[pos[core,2]>0.25]*0.2
    Wm[lo,bi["Spine1"]]+=moved[pos[core,2]<=0.25]*0.8; Wm[lo,bi["Spine"]]+=moved[pos[core,2]<=0.25]*0.2
    # 2) Laplacian weight smoothing over shirt/shoulder/sleeve band (jagged triangles)
    vt=b["lv"][b["tri"]]
    edges=np.unique(np.sort(np.vstack([vt[:,[0,1]],vt[:,[1,2]],vt[:,[2,0]]]),axis=1),axis=0)
    sel=dark&(np.abs(pos[:,1])<0.52)&(pos[:,2]>-0.05)&(pos[:,2]<0.62)
    e=edges[sel[edges[:,0]]|sel[edges[:,1]]]
    deg=np.zeros(len(pos),np.float32); np.add.at(deg,e[:,0],1); np.add.at(deg,e[:,1],1)
    smooth_cols=[bi[n] for n in ["Hips","Spine","Spine1","Spine2","Neck","LeftShoulder","LeftArm","RightShoulder","RightArm"]]
    for _ in range(110):
        acc=np.zeros((len(pos),len(smooth_cols)),np.float32)
        np.add.at(acc,e[:,0],Wm[e[:,1]][:,smooth_cols]); np.add.at(acc,e[:,1],Wm[e[:,0]][:,smooth_cols])
        avg=acc/np.maximum(deg,1)[:,None]
        Wm[np.ix_(sel,smooth_cols)]=0.55*Wm[sel][:,smooth_cols]+0.45*avg[sel]
    Wm=np.maximum(Wm,0); Wm/=np.maximum(Wm.sum(1,keepdims=True),1e-9)
    # metrics: shoulder-band edge weight gradient before/after
    band=dark&(np.abs(pos[:,1])>0.10)&(np.abs(pos[:,1])<0.40)&(pos[:,2]>0.30)&(pos[:,2]<0.62)
    eb=edges[band[edges[:,0]]&band[edges[:,1]]]
    def grad(Wx):
        g=np.abs(Wx[eb[:,0]][:,smooth_cols]-Wx[eb[:,1]][:,smooth_cols]).sum(1)
        return float(g.mean()),float(np.percentile(g,95))
    metrics={"core_verts":int(core.sum()),"sel_verts":int(sel.sum()),
             "shoulder_grad_before":grad(W0),"shoulder_grad_after":grad(Wm),
             "core_arm_weight_before":float(W0[core][:,armcols].mean()),
             "core_arm_weight_after":float(Wm[core][:,armcols].mean())}
    json.dump(metrics,open(os.path.join(L,"shirt_metrics.json"),"w"),indent=1)
    print("shirt metrics",metrics,flush=True)
    kev.parts[0]["W"]=Wm
    # prep_skin equivalent with fixed weights
    rigs=[mars,kev]; NB=sum(len(r.bones) for r in rigs)
    basis=[];vn=[];woff=[0];wbone=[];wval=[];parts=[];keys=[];kidx=[];kdelta=[];keyval_names=[]
    voff=0;boff=0
    for ri,r in enumerate(rigs):
        for part in r.parts:
            nv=len(part["basis"]); basis.append(part["basis"]); vn.append(part["vn"])
            Wp=part["W"]
            for vi in range(nv):
                nz=np.where(Wp[vi]>0.001)[0]
                s=Wp[vi,nz].sum()
                for bj in nz: wbone.append(boff+int(bj)); wval.append(float(Wp[vi,bj]/s))
                woff.append(len(wbone))
            pm=part["meta"]; has=bool((Wp>0).any())
            parent=boff+r.bidx[pm["parent_bone"]] if (pm["parent_type"]=="BONE" and pm["parent_bone"] in r.bidx and not has) else -1
            parts.append([voff,voff+nv,parent,ri]+list(part["mw"].astype(np.float32).ravel()))
            for kname,(idx,delta) in part["keys"].items():
                if (ri,kname) not in keyval_names: keyval_names.append((ri,kname))
                keys.append([len(kidx),len(idx),voff,keyval_names.index((ri,kname))])
                kidx.extend(idx.tolist()); kdelta.append(delta)
            voff+=nv
        boff+=len(r.bones)
    rest_inv=np.vstack([r.rest_inv.reshape(len(r.bones),16) for r in rigs]).astype(np.float32)
    with open(os.path.join(out,"skin.bin"),"wb") as f:
        np.array([voff,NB,len(keys),len(parts),len(wbone),len(kidx),len(keyval_names)],np.int32).tofile(f)
        np.vstack(basis).astype(np.float32).tofile(f); np.vstack(vn).astype(np.float32).tofile(f)
        np.array(woff,np.int32).tofile(f); np.array(wbone,np.uint8).tofile(f)
        pad=(4-len(wbone)%4)%4; f.write(b"\0"*pad)
        np.array(wval,np.float32).tofile(f)
        for p in parts:
            np.array(p[:4],np.int32).tofile(f); np.array(p[4:],np.float32).tofile(f)
        np.array(keys,np.int32).tofile(f); np.array(kidx,np.int32).tofile(f)
        if kdelta: np.vstack(kdelta).astype(np.float32).tofile(f)
        rest_inv.tofile(f)
    return out

# ---------- timeline / phoneme cues (native 24) ----------
T08=0.4; D08=9.53; T09=T08+D08+0.2; D09=4.42; TK=T09+D09+0.2; DK=8.09; DUR=TK+DK+0.6
def cues(path,off): return [(off+q["start"],off+q["end"],q["value"]) for q in json.load(open(path))["mouthCues"]]
mars_cues=cues(os.path.join(L,"mars_line08_rhubarb.json"),T08)+cues(os.path.join(L,"mars_line09_rhubarb.json"),T09)
kev_cues=cues("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json",TK)
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
def curve(cuelist,NF):
    tgt=np.zeros((NF,9))
    for a,b,v in cuelist:
        p=POSE.get(v,POSE["X"])
        for i in range(max(0,int(a*FPS)),min(NF,int(b*FPS)+1)):
            for k in KEYS:
                if k in p: tgt[i,KEYS.index(k)]=p[k]
            tgt[i,-1]=p.get("jaw",0)
    sm=np.zeros_like(tgt); al=(1/FPS)/((1/FPS)+0.035)  # ~35ms articulator, sampled every 24fps frame
    for i in range(NF): sm[i]=tgt[i] if i==0 else sm[i-1]+al*(tgt[i]-sm[i-1])
    return sm
def blink_at(t,off):
    ph=(t+off)%3.4; return max(0.0,1-abs(ph-0.12)/0.09) if ph<0.25 else 0.0
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
def lerp_pose(a,b,u):
    return {k:tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}

# starfield layers (same starfield element as scene, 3 depths for traversal parallax)
rng=np.random.default_rng(2019)
LAYERS=[]
for n,spd,sz,bright in [(1600,6,1,170),(900,18,1,220),(320,46,2,255)]:
    LAYERS.append((rng.uniform(0,854,n),rng.uniform(0,480,n),spd,sz,bright))
def starfield(t,upto=3):
    img=np.zeros((480,854,3),np.uint8); img[:]=[4,8,26]
    yy=np.linspace(0,1,480)[:,None]
    img[:,:,2]=np.clip(img[:,:,2]+(1-yy)*22,0,255).astype(np.uint8)
    for xs,ys,spd,sz,br in LAYERS[:upto]:
        x=((xs-t*spd)%854).astype(int); y=((ys+t*spd*0.22)%480).astype(int)
        img[y,x]=[br,br,255]
        if sz==2:
            img[np.minimum(y+1,479),x]=[br//2,br//2,200]
            img[y,np.maximum(x-1,0)]=[br//3,br//3,160]  # motion streak tail
    return img
def near_streaks(img,t):
    r=np.random.default_rng(77)
    for i in range(26):
        x0=r.uniform(0,854); y0=r.uniform(0,480); spd=r.uniform(160,320)
        x=int((x0-t*spd)%854); y=int((y0+t*spd*0.22)%480); ln=int(spd/14)
        for j in range(ln):
            xx=x+j; yy2=y-int(j*0.22)
            if 0<=xx<854 and 0<=yy2<480:
                v=200-int(j/ln*150); img[yy2,xx]=[v,v,255]
    return img

def main():
    static=os.path.join(L,"static-laneA")
    if not os.path.exists(os.path.join(static,"skin.bin")): static=build_static()
    NF=int(round(DUR*FPS)); mc=curve(mars_cues,NF); kc=curve(kev_cues,NF)
    print("dur",DUR,"frames",NF,"mars cues",len(mars_cues),"kev cues",len(kev_cues),flush=True)
    r1=subprocess.Popen([f"{E}/fixed/raster3fast",static],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    r2=subprocess.Popen([f"{E}/fixed/raster3fast",static],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","854x480",
        "-r",str(FPS),"-i","-","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p",
        os.path.join(L,"after-video.mp4")],stdin=subprocess.PIPE)
    C=np.array([0.,-0.05,0.40]); t0=time.time()
    for i in range(NF):
        t=i/FPS; prog=t/DUR
        kv={k:float(mc[i,j]) for j,k in enumerate(KEYS)}; jaw=float(mc[i,-1])
        kv["blink_L"]=kv["blink_R"]=blink_at(t,0.7); kv["smile"]=0.22
        # PASS 1: giant dimensional thought-projection Mars head, front, same lip sync,
        # kept exactly as feature; slow parallax against foreground travel
        az1=math.radians(-4+7*prog); dist1=1.95-0.22*prog
        cam1=C+np.array([math.sin(az1)*dist1+0.10*prog,-math.cos(az1)*dist1,0.10])
        tgt1=C+np.array([0.16-0.10*prog,0,0.06])
        head1=np.array([0.05*math.sin(t*1.3),0.10+0.06*math.sin(t*0.5),0.03*math.sin(t*0.9)])
        rots1={"head":tuple(head1),"neck":tuple(head1*0.35),"jaw":(jaw*0.261799,0,0),
               "eye.L":(0,0.1,0),"eye.R":(0,0.1,0)}
        for d,nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
            rots1[nm]=(0.05*math.sin(t*1.0+d),0.04*math.sin(t*0.8+d*1.7),0)
        pose1=mars.pose_matrices(rots1,{"jaw":(0,0,-0.045*jaw)})
        kpose_id=np.array([np.eye(4)]*len(kev.bones))
        hdr1=np.array([*cam1,*tgt1,50,0.82,0.88,1.12,0.85,0.88,1.08,0,0,0.004,1.05,0.35,0.62,0.0],np.float32)
        keyvals=np.zeros(25,np.float32)
        for j,k in enumerate(KEYS): keyvals[j]=kv[k]
        allpose1=np.vstack([pose1.reshape(-1,16),kpose_id.reshape(-1,16)]).astype(np.float32)
        r1.stdin.write(hdr1.tobytes()); r1.stdin.write(starfield(t,1).tobytes())
        r1.stdin.write(allpose1.tobytes()); r1.stdin.write(keyvals.tobytes())
        r1.stdin.write(np.eye(4,dtype=np.float32).tobytes()); r1.stdin.flush()
        bg=np.frombuffer(r1.stdout.read(854*480*3),np.uint8).reshape(480,854,3).copy()
        # mid/near star layers pass in FRONT of projection, behind characters = traversal depth
        mid=starfield(t,3); mask=mid.max(2)>40
        bg[mask]=np.maximum(bg[mask],mid[mask])
        # PASS 2: foreground Mars (floating head, profile toward Kevin) + Kevin,
        # travelling through the environment: camera tracks alongside, characters
        # translate/bob, azimuth swings; not a plate push-in
        az=math.radians(-16+26*prog+3*math.sin(t*0.5)); dist=3.9-0.7*prog
        cam=C+np.array([math.sin(az)*dist,-math.cos(az)*dist,0.10+0.05*math.sin(t*0.4)])
        xf=0.40+0.10*math.sin(prog*math.pi*1.2); focal=854*0.5/(18/50)
        ctgt=C+np.array([(0.5-xf)*dist*854/focal,0,0.02+0.04*math.sin(t*0.8)])
        look=0.55
        head=np.array([0.06*math.sin(t*1.6)+0.04*math.sin(t*0.7),look+0.10*math.sin(t*0.45),0.05*math.sin(t*1.1+2)])
        rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
              "eye.L":(0,look*0.7,0),"eye.R":(0,look*0.7,0)}
        for d,nm in enumerate(["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]):
            rots[nm]=(0.06*math.sin(t*1.1+d),0.05*math.sin(t*0.9+d*1.7),0)
        pose=mars.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
        gest=0.5+0.5*math.sin(t*1.7)
        kp=lerp_pose(kposes["relaxed"],kposes["gesture"],gest*0.8)
        # self-collision fix: arms held clear of shirt sides (measured: forearm/shirt
        # <8mm contacts 75->30 relaxed, 76->24 gesture at x+0.22)
        la=list(kp["LeftArm"]); la[0]+=0.16; la[2]-=0.15; kp["LeftArm"]=tuple(la)
        ra=list(kp["RightArm"]); ra[0]+=0.16; ra[2]+=0.15; kp["RightArm"]=tuple(ra)
        he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8); he[0]+=0.03*math.sin(t*1.1+1); kp["Head"]=tuple(he)
        kjaw=float(kc[i,-1]); kp["Jaw"]=(kjaw*0.18,0,0)
        kkv={"blink_R":blink_at(t,2.1),"blink_L":blink_at(t,2.1),
             "AA":float(kc[i,KEYS.index('AA')]),"OH":float(kc[i,KEYS.index('OH')]),
             "EE":float(kc[i,KEYS.index('EE')]),"MM":float(kc[i,KEYS.index('MM')]),"FV":0.0,"smile":0.3}
        kpose=kev.pose_matrices(kp)
        model=np.eye(4); kscale=0.72+0.14*prog; model[:3,:3]=Rz(-math.pi/2)*kscale
        model[:3,3]=np.array([0.95-0.30*prog,0.42-0.10*prog,0.02+0.045*abs(math.sin(t*3.2))])
        for j,k in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]): keyvals[17+j]=kkv.get(k,0.0)
        hdr2=np.array([*cam,*ctgt,50,1,1,1,1,1,1,0,0,0,1.0,0.25,1.0,2.0],np.float32)
        allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
        r2.stdin.write(hdr2.tobytes()); r2.stdin.write(bg.tobytes())
        r2.stdin.write(allpose.tobytes()); r2.stdin.write(keyvals.tobytes())
        r2.stdin.write(model.astype(np.float32).tobytes()); r2.stdin.flush()
        img=np.frombuffer(r2.stdout.read(854*480*3),np.uint8).reshape(480,854,3).copy()
        img=near_streaks(img,t)  # nearest layer streaks past camera
        ff.stdin.write(img.tobytes())
        if i%48==0: print(i,"/",NF,round(time.time()-t0,1),"s",flush=True)
    for p in (r1,r2): p.stdin.close(); p.wait()
    ff.stdin.close(); ff.wait()
    print("render done",round(time.time()-t0,1),flush=True)
    # audio + exact subtitles (God Voice mastered Mars, locked Kevin am_michael)
    def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    subs=[(T08,T08+5.4,"Also, I might have swallowed a guy named Kevin in 2019."),
          (T08+5.4,T08+D08,"We're still mapping out that district."),
          (T09,T09+D09,"He's the mayor of that area. He owns it."),
          (TK,TK+3.8,"Hey. Hi. I'm Kevin. I live in here now."),
          (TK+3.8,TK+DK,"It's honestly not bad. The rent is zero and the view is mostly thoughts.")]
    ass=os.path.join(L,"after.ass")
    lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
      "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
      "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26","","[Events]",
      "Format: Layer, Start, End, Style, Text"]
    for a,b,txt in subs: lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{txt}")
    open(ass,"w").write("\n".join(lines)+"\n")
    ev=[(f"{E}/lines/mastered/mars_ep1_line08_godvoice2.wav",T08,D08),
        (f"{E}/lines/mastered/mars_ep1_line09_godvoice2.wav",T09,D09),
        ("/home/hatch/workspace/god-molecule-wave4c/work/kevin_am_michael_16k.wav",TK,DK)]
    inputs=["-i",os.path.join(L,"after-video.mp4")]; filt=[]; labels=[]
    for j,(f,delay,td) in enumerate(ev):
        inputs+=["-t",str(td),"-i",f]
        filt.append(f"[{j+1}:a]aresample=48000,adelay={int(delay*1000)}|{int(delay*1000)}[a{j}]"); labels.append(f"[a{j}]")
    filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.89,apad,atrim=0:{DUR}[aout]")
    after=os.path.join(L,"after.mp4")
    subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",f"[0:v]ass={ass}[vout];"+";".join(filt),
        "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","21","-r",str(FPS),
        "-c:a","aac","-b:a","128k","-movflags","+faststart","-t",str(DUR),after],check=True)
    # side-by-side: BEFORE = fixwave Kevin segment (projection masked, plate), AFTER = this render
    out=f"{Y}/god-molecule-upgradeA-kevin-mars-traversal24-dec20.mp4"
    fc=(f"[0:v]trim=1.2:20.2,setpts=PTS-STARTPTS,fps={FPS},scale=640:360,tpad=stop_mode=clone:stop_duration=10,"
        f"trim=0:{DUR},drawtext=text='BEFORE':x=12:y=10:fontsize=26:fontcolor=white:borderw=2[b];"
        f"[1:v]fps={FPS},scale=640:360,drawtext=text='AFTER':x=12:y=10:fontsize=26:fontcolor=white:borderw=2[a];"
        f"[b][a]hstack=inputs=2[vout]")
    subprocess.run(["ffmpeg","-y","-v","error","-i",f"{Y}/god-molecule-ep1-character-fix-wave-dec20.mp4",
        "-i",after,"-filter_complex",fc,"-map","[vout]","-map","1:a","-c:v","libx264","-preset","veryfast",
        "-crf","23","-r",str(FPS),"-c:a","aac","-b:a","128k","-movflags","+faststart","-t",str(DUR),out],check=True)
    print("WROTE",out,flush=True)
if __name__=="__main__": main()
