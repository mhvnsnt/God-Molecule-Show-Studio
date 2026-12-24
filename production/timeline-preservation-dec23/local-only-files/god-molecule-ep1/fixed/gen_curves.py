import json, math, os, wave
import numpy as np
FPS=24; TITLE=3.0; LINES=148.15975; BACK=38.23975; DUR=TITLE+LINES+BACK; NF=int(round(DUR*FPS))
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
cues=[]
for fn,off in [("lines_cues.json",TITLE),("back_cues.json",TITLE+LINES)]:
    d=json.load(open(os.path.join(os.path.dirname(__file__),fn)))
    for c in d["mouthCues"]: cues.append((off+c["start"],off+c["end"],c["value"]))
cues.sort(); print("cues",len(cues))
# beats: t,dist,az,xfrac,dive,grade,kev,look,smile  (new scenes per line group)
GRADES={"space":((0.85,0.9,1.1),(0,0,0.004),1.05,0.62,(1,1,1)),"world":((0.9,1,1.05),(0,0.002,0.004),1.1,0.66,(0.95,1.02,1.05)),"dark":((0.7,0.75,0.95),(0,0,0.002),0.95,0.38,(0.78,0.82,0.98)),"fear":((1.05,0.55,0.6),(0.004,0,0),1.2,0.5,(1.06,0.82,0.82)),"mol":((0.8,1.05,1.15),(0,0.002,0.006),1.15,0.8,(0.9,1.05,1.1))}
B=[(0,3.4,-18,0.5,(0,1.6),"space",None,(-0.4,0.05),0.1),
(3,2.8,-10,0.5,(0,0.9),"space",None,(0,0),0.15),          # still my face
(19,3.6,8,0.42,(2.2,4.2),"world",None,(0.3,0),0.1),       # consciousness room
(33,3.4,16,0.38,(4.6,6.9),"world",None,(0.45,-0.05),0.2), # climate/weather
(45,2.7,-8,0.5,(3.5,4.2),"dark",None,(0,0.05),0.1),       # mouth/zoning
(64,3.8,14,0.36,(5.4,7.4),"world",None,(0.4,0),0.25),     # infrastructure
(82,4.2,-16,0.30,(3.0,5.6),"world","small",(0.55,0),0.3), # swallowed Kevin
(92,3.6,-6,0.34,(4.6,6.9),"world","small",(0.5,0.05),0.35),# mayor
(102,3.0,10,0.5,(7.0,8.2),"mol",None,(-0.3,0),0.1),       # thought
(113,2.6,0,0.5,(8.0,9.6),"mol",None,(0,0),0.2),           # over occupancy
(121,2.9,-14,0.5,(9.5,10.4),"space",None,(-0.35,0.08),0.1),# dreamer rent
(132,2.7,6,0.5,(0.2,1.2),"space",None,(0,0),0.3),         # furniture/Kevin chill
(145,3.2,0,0.5,(8.2,9.4),"mol",None,(0,0),0.4),           # this is God Molecule
(151.16,2.6,18,0.44,(3.5,4.2),"dark",None,(0.5,0.1),0.0), # oh god my back
(165,2.8,-18,0.5,(7.0,8.2),"fear",None,(-0.6,0.1),0.0),
(180,3.4,0,0.5,(0,0.9),"space",None,(0,0),0.15)]
def beat_vals(t):
    idx=max(i for i,b in enumerate(B) if t>=b[0]); cur=B[idx]; prev=B[idx-1] if idx else cur
    u=min(1,max(0,(t-cur[0])/1.2)); u=u*u*(3-2*u)
    L=lambda a,b:a+(b-a)*u
    dist=L(prev[1],cur[1])*1.35; az=L(prev[2],cur[2]); xf=L(prev[3],cur[3])
    dive=(L(prev[4][0],cur[4][0]),L(prev[4][1],cur[4][1])); look=(L(prev[7][0],cur[7][0]),L(prev[7][1],cur[7][1])); smile=L(prev[8],cur[8])
    age=t-cur[0]; dist*=1-0.055*min(1,age/6); az+=3*min(1,age/8)
    return dist,az,xf,dive,cur[5],cur[6],look,smile,age
def blink_curve(seed):
    rng=np.random.default_rng(seed); v=np.zeros(NF); t=1.2+rng.uniform(0,1.5)
    while t<DUR-0.5:
        for i in range(max(0,int((t-0.09)*FPS)),min(NF,int((t+0.09)*FPS)+1)):
            dt=abs(i/FPS-t); v[i]=max(v[i],1-dt/0.09)
        t+=rng.uniform(2.6,4.8)
    return v
blink=blink_curve(7); kev_blink=blink_curve(11)
rng=np.random.default_rng(3); sac=np.zeros((NF,2)); cur=np.zeros(2); nxt=0
for i in range(NF):
    if i>=nxt: cur=rng.uniform(-0.06,0.06,2); nxt=i+int(rng.uniform(0.7,1.6)*FPS)
    sac[i]=cur
sac=np.array([np.convolve(sac[:,k],np.ones(3)/3,mode="same") for k in range(2)]).T
tgt=np.zeros((NF,len(KEYS)+1)); ci=0
for i in range(NF):
    t=i/FPS
    while ci<len(cues)-1 and cues[ci][1]<=t: ci+=1
    val="X"
    for a,b,v in cues[max(0,ci-2):ci+3]:
        if a<=t<b: val=v; break
    p=POSE.get(val,POSE["X"])
    for k in KEYS:
        if k in p: tgt[i,KEYS.index(k)]=p[k]
    tgt[i,-1]=p.get("jaw",0)
sm=np.zeros_like(tgt); alpha=(1/FPS)/((1/FPS)+0.045)
for i in range(NF): sm[i]=tgt[i] if i==0 else sm[i-1]+alpha*(tgt[i]-sm[i-1])
head=np.zeros((NF,3)); hdr=np.zeros((NF,20)); bgidx=np.zeros(NF,int); kev_mode=np.zeros(NF,int); kev_phase=np.zeros(NF); eye=np.zeros((NF,2))
C=np.array([0.,-0.05,0.40])
for i in range(NF):
    t=i/FPS; dist,az,xf,dive,grade,kev,look,smile,age=beat_vals(t); azr=math.radians(az)
    cam=C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.06]); focal=854*0.5/(18/50)
    ctgt=C+np.array([(0.5-xf)*dist*854/focal,0,0.02]); gm,ga,sat,bgdim,tint=GRADES[grade]
    hdr[i]=[*cam,*ctgt,50,*tint,*gm,*ga,sat,0.55,bgdim,1.0 if kev else 0.0]
    a,b=dive; span=max(b-a,0.1); ph=(t*0.55)%(2*span); tt=a+(ph if ph<span else 2*span-ph)
    bgidx[i]=min(283,int(tt*24)); kev_mode[i]=0 if kev is None else 1; kev_phase[i]=age
    head[i]=[0.03*math.sin(t*1.3)+look[1],0.05*math.sin(t*0.7+1)+look[0],0.02*math.sin(t*0.9+2)]
    sm[i,KEYS.index("smile")]=smile; sm[i,KEYS.index("blink_L")]=blink[i]; sm[i,KEYS.index("blink_R")]=blink[i]
    eye[i]=[look[1]*0.7+sac[i,1],look[0]*0.75+sac[i,0]]
for k in range(3): head[:,k]=np.convolve(head[:,k],np.ones(5)/5,mode="same")
dread=np.zeros((NF,6,2)); st=np.zeros((6,4)); prev=head[0]; prevv=np.zeros(3)
for i in range(NF):
    ang=head[i]; vel=(ang-prev)*FPS; acc=(vel-prevv)*FPS; prev,prevv=ang,vel
    for d in range(6):
        s=st[d]
        for _ in range(8):
            dt=1/FPS/8; ax=-120*s[0]-9*s[2]-0.9*acc[0]-2.0; az2=-120*s[1]-9*s[3]-0.9*acc[1]
            s[2]+=ax*dt; s[3]+=az2*dt; s[0]+=s[2]*dt; s[1]+=s[3]*dt
        dread[i,d]=[np.clip(s[0],-0.4,0.4),np.clip(s[1],-0.4,0.4)]
np.savez_compressed(os.path.join(os.path.dirname(__file__),"curves_ep1.npz"),keys=sm,head=head,dread=dread,eye=eye,hdr=hdr.astype(np.float32),bgidx=bgidx,kev_mode=kev_mode,kev_phase=kev_phase,kev_blink=kev_blink,rms=np.zeros(NF),NF=NF)
print("NF",NF,"DUR",DUR)
