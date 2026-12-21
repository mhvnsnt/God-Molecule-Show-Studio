"""Kevin natural arm swing + finger fold proof, native24, Dec 20.
Owner 20:16 CST: more natural human arm sway/swing walking, bend/fold
fingers, close hands. static_v6_approved ONLY, Episode 1 untouched,
next cuts preset (nextcut environment/shadow/Mars reused).
Timeline 16s: 0-1.2 breathe open hands, 1.2-5.85 talk locked voice +
hand gestures (open->fist->point->open palm, hand inset), 5.85-6.35
turn, 6.35-10 walk +x natural swing (arm inset), 10-10.7 turn,
10.7-14 walk back, 14-16 turn front, fist pump, open settle."""
import json, math, os, subprocess, sys, time
import numpy as np
D = "/home/hatch/workspace/god-molecule-armfinger-dec20"
sys.path.insert(0, D)
sys.path.insert(0, "/home/hatch/workspace/god-molecule-nextcut-native24-dec20")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/controllers")
import render_nextcut as nc
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance, skin_idx, dom
from rig import Rz
from leg_anatomy import gait_leg, autocorrect_pose
from arm_anatomy import walk_arms, finger_pose, blend_hand, autocorrect_arms, FLEX_SIGN
from PIL import Image, ImageDraw, ImageFilter

assert "static_v6_approved" in STATIC
FPS, DUR, W, H = 24, 16.0, 854, 480
X0, X1 = 0.10, 1.45
sm = nc.sm

def state(t):
    face, x, walk, dist = -math.pi/2, X0, 0., 0.
    if 5.85 <= t < 10.0:
        face = -math.pi/2 + sm((t-5.85)/.5)*math.pi/2
        x = X0 + (X1-X0)*sm((t-6.35)/3.3)
        walk = sm((t-6.35)/.4)*(1-sm((t-9.6)/.4)); dist = x-X0
    elif 10.0 <= t < 14.0:
        face = sm((t-10.0)/.7)*math.pi
        x = X1 - (X1-X0)*sm((t-10.7)/3.0)
        walk = sm((t-10.7)/.4)*(1-sm((t-13.6)/.4)); dist = (X1-X0)+(X1-x)
    elif t >= 14.0:
        face = math.pi + sm((t-14.0)/.6)*math.pi/2
        x, dist = X0, 2*(X1-X0)
    return x, face, walk, dist

def hand_curl_at(t):
    """Right hand gesture track: (poseA, poseB, u) ; left mirrors softer."""
    keys = [(0.0,"open"),(1.6,"open"),(2.3,"fist"),(3.0,"fist"),
            (3.5,"point"),(4.2,"point"),(4.7,"open"),(5.4,"relaxed"),
            (14.7,"relaxed"),(15.1,"fist"),(15.5,"fist"),(16.0,"open")]
    for i in range(len(keys)-1):
        if keys[i][0] <= t < keys[i+1][0]:
            u = sm((t-keys[i][0])/(keys[i+1][0]-keys[i][0]))
            return keys[i][1], keys[i+1][1], u
    return "open","open",0.

def pose_at(t):
    x, face, walk, dist = state(t)
    breathe = math.sin(t*2*math.pi/3.6)
    p = dict(clean_pose(0, .30, .30))
    def add(b,i,v):
        e=list(p.get(b,(0,0,0))); e[i]+=v; p[b]=tuple(e)
    def blend(b, e, u):
        n=p.get(b,(0,0,0)); p[b]=tuple(n[i]*(1-u)+e[i]*u for i in range(3))
    add("Spine1",0,.018*breathe); add("Spine2",0,.022*breathe)
    add("LeftShoulder",0,-.02*breathe); add("RightShoulder",0,-.02*breathe)
    add("Head",0,.012*breathe); add("Head",1,.05*math.sin(t*.7))
    # talk / gesture phase: forearms raised so hands read, fingers fold
    g = sm((t-0.4)/.6)*(1-sm((t-5.6)/.5)) + sm((t-14.5)/.4)
    g = min(1.0, g)
    a,b,u = hand_curl_at(t)
    if g > 0:
        for side, amt in (("Right",1.0),("Left",0.55)):
            s = FLEX_SIGN[side]
            # raise: shoulder flex 18deg, elbow flex 58deg, wrist slight
            blend(side+"Arm", (p[side+"Arm"][0]+0.30, p[side+"Arm"][1],
                  p[side+"Arm"][2] + s*math.radians(12)), g*amt)
            blend(side+"ForeArm", (p[side+"ForeArm"][0], p[side+"ForeArm"][1],
                  p[side+"ForeArm"][2] + s*math.radians(42)
                  + s*0.10*math.sin(t*4.2)*amt), g*amt)
            hp = blend_hand(side, a, b, u)
            if side=="Left":  # left softer: halfway to relaxed
                rl = blend_hand(side,"relaxed","relaxed",0)
                hp = {k: tuple(hp[k][i]*.6+rl[k][i]*.4 for i in range(3)) for k in hp}
            for k,e in hp.items(): blend(k, e, g)
    knee_deg = []
    if walk > 0:
        ph = dist/0.90
        for side, off in (("Left",0.0),("Right",0.5)):
            lp, fx = gait_leg(side, ph+off); assert not fx, fx
            knee_deg.append(math.degrees(lp[side+"Leg"][2]))
            for bn,e in lp.items(): blend(bn, e, walk)
        wa = walk_arms(ph, amp=1.0, t=t)
        hips_yaw = wa.pop("HipsYaw")
        for bn,e in wa.items():
            if bn in ("Spine1","Spine2","Head"):
                for i in range(3): add(bn,i,e[i]*walk)
            elif "Shoulder" in bn:
                for i in range(3): add(bn,i,e[i]*walk)
            else:
                # arm/forearm/hand/fingers: blend neutral->swing pose.
                # neutral arm euler carries abduction solver (x); keep x.
                n = p.get(bn,(0,0,0))
                tgt = (n[0], e[1], n[2]+e[2]) if bn.endswith(("Arm","ForeArm","Hand")) else e
                blend(bn, tgt, walk)
        add("Hips",1,hips_yaw*walk)
        add("Hips",0,math.radians(2.0)*math.sin(2*math.pi*ph)*walk)
    else:
        # idle fingers relaxed sway when not gesturing
        if g < 1:
            for side in ("Left","Right"):
                hp = finger_pose(side, 0.32+0.04*math.sin(t*1.4), 0.25, 0.3)
                for k,e in hp.items(): blend(k, e, (1-g)*0.9)
    p, fixes = autocorrect_pose(p); assert not fixes, fixes
    p, afixes = autocorrect_arms(p); assert not afixes, afixes
    return p, x, face, walk, dist, knee_deg

nc.state = state
nc.pose_at = pose_at
nc.DUR = DUR

def gate():
    g = {"rig":"static_v6_approved","fps":FPS,"frames":int(DUR*FPS)}
    clears, knees = [], []
    hand_fwd = {"Left":[], "Right":[]}; hip_flex = {"Left":[], "Right":[]}
    for i in range(int(DUR*FPS)):
        t=i/FPS; p,x,face,walk,dist,kd = pose_at(t); knees += kd
        if i%6==0:
            clears.append(min(clearance(p,"Left").min(), clearance(p,"Right").min())*1000)
        if walk>0.9:
            pm = kev.pose_matrices(p)
            for side in ("Left","Right"):
                hand_fwd[side].append(float(pm[kev.bidx[side+"Hand"]][0,3]))
                hip_flex[side].append(-math.degrees(p[side+"UpLeg"][2]))
    g["clearance_min_mm"] = round(min(clears),1)
    g["knee_deg"] = {"min":round(min(knees),1),"max":round(max(knees),1),
                     "hyperextension_frames":int(sum(1 for k in knees if k<0))}
    g["arm_swing"] = {}
    for side in ("Left","Right"):
        hf, hp_ = np.array(hand_fwd[side]), np.array(hip_flex[side])
        corr = float(np.corrcoef(hf, hp_)[0,1]) if len(hf)>3 else 0
        g["arm_swing"][side] = {"hand_forward_excursion_m":round(float(hf.max()-hf.min()),3),
            "corr_handfwd_vs_same_side_hipflex":round(corr,3),
            "counter_phase": bool(corr < -0.5)}
    # finger fold: fingertip verts distance to palm (hand joint) open vs fist
    g["finger_fold"] = {}
    for side in ("Left","Right"):
        row={}
        for name in ("open","relaxed","fist"):
            p=dict(clean_pose(0,.30,.30)); p.update(blend_hand(side,name,name,0))
            pm = kev.pose_matrices(p)
            palm = pm[kev.bidx[side+"Hand"]][:3,3]
            ds=[float(np.linalg.norm(pm[kev.bidx[f"{side}Hand{f}3"]][:3,3]-palm))
                for f in ("Index","Middle","Ring","Pinky")]
            row[name+"_tipjoint_to_palm_m"] = round(float(np.mean(ds)),3)
        row["fist_closes"] = bool(row["fist_tipjoint_to_palm_m"] < row["open_tipjoint_to_palm_m"]*0.6)
        g["finger_fold"][side]=row
    json.dump(g, open(f"{D}/gate.json","w"), indent=1)
    print("GATE", json.dumps(g), flush=True); return g

def render(out_mp4, start=0, end=None):
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
        env={**os.environ,"OMP_NUM_THREADS":"3"}, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def one(t, inset=None):
        hdr,bgf,allpose,kv,model,meta = nc.frame_inputs(t)
        kp,x,face,walk,cam,C = meta
        if inset:
            pm = kev.pose_matrices(kp)
            joint = "RightHand" if inset=="hand" else "RightArm"
            hw = model[:3,:3]@pm[kev.bidx[joint]][:3,3] + model[:3,3]
            off = np.array([0.18,-1.0,0.12])
            off = off/np.linalg.norm(off)*(0.55 if inset=="hand" else 1.6)
            C2 = hw + (np.array([0,0,-0.05]) if inset=="hand" else np.array([0,0,-0.25]))
            cam2 = C2 + off
            hdr = np.array([*cam2,*C2,50,.95,1.02,1.05,.9,1,1.05,0,.002,.004,1.1,.55,.92,2.],np.float32)
            mpose = nc.mars_pose(t,x).copy(); mpose[:,:3,3]+=np.array([0.,6.,6.])
            allpose = np.vstack([mpose.reshape(-1,16),
                        pm.reshape(-1,16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bgf.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(kv.tobytes())
        raster.stdin.write(model.tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(W*H*3)
        if len(frame)<W*H*3: raise RuntimeError("raster died")
        return np.frombuffer(frame,np.uint8).reshape(H,W,3).copy(), meta
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18",
        "-preset","veryfast","-pix_fmt","yuv420p",out_mp4], stdin=subprocess.PIPE)
    want={24:"open hands",60:"fist",84:"point",114:"open palm",180:"walk swing",
          228:"walk swing2",276:"walk back",348:"fist pump",378:"settle"}
    stills={}; t0=time.time()
    for i in range(start, end or int(DUR*FPS)):
        t=i/FPS
        frame,(kp,x,face,walk,cam,C) = one(t)
        frame,_ = nc.add_contact_shadow(frame,t,x,face,walk,kp,cam,C)
        inset = "hand" if (0.4<=t<5.9 or t>=14.4) else None  # walk swing reads in main side view; arm inset cut for render speed
        if inset:
            if i%2==0 or not hasattr(render,"_ins"):
                render._ins,_ = one(t, inset=inset)
            ins = render._ins
            crop = Image.fromarray(ins).crop((237,60,617,440)).resize((266,266))
            im=Image.fromarray(frame); im.paste(crop,(W-282,H-282))
            dr=ImageDraw.Draw(im)
            dr.rectangle([W-282,H-282,W-17,H-17],outline=(255,255,255),width=2)
            dr.text((W-274,H-278), "HAND" if inset=="hand" else "ARM SWING",
                    fill=(255,255,255))
            frame=np.asarray(im)
        if i in want: stills[i]=frame.copy()
        ff.stdin.write(frame.tobytes())
        if i%96==0: print(i, round(time.time()-t0,1),"s",flush=True)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    sheet=Image.new("RGB",(854,268*5),(10,10,14)); dr=ImageDraw.Draw(sheet)
    for n,(i,lab) in enumerate([(i,l) for i,l in sorted(want.items()) if i in stills]):
        im=Image.fromarray(stills[i]).resize((427,240))
        x0,y0=(n%2)*427,(n//2)*268; sheet.paste(im,(x0,y0))
        dr.text((x0+8,y0+246),f"{i/FPS:.1f}s {lab}",fill=(255,255,255))
    sheet.save(f"{D}/out/contact.jpg",quality=90)
    for i,lab in want.items():
        if i not in stills: continue
        Image.fromarray(stills[i]).save(f"{D}/out/frame-{i}.jpg",quality=92)
    print("WROTE",out_mp4,round(time.time()-t0,1),"s")

if __name__=="__main__":
    gate()
    if len(sys.argv)>1 and sys.argv[1]=="gate": sys.exit()
    import os as _os
    _s=int(_os.environ.get("START","0")); _e=int(_os.environ.get("END",str(int(DUR*FPS))))
    render(f"{D}/out/armfinger-raw-{_s}-{_e}.mp4", _s, _e)
