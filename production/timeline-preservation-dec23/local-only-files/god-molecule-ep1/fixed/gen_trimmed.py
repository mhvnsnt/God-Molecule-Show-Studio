import json, math, os
import numpy as np
# (source, start, end, subtitle, grade, dive, kev)
L="lines"; B="back"
CH=[(L,0.0,14.4,"Ah, okay... before anyone panics, this is still my face.","space",(0,0.9),0),
(L,16.4,30.6,"I used to think consciousness was a room. Turns out the room has different rooms, and the rooms have weather systems.","world",(2.2,4.2),0),
(L,30.7,35.8,"Oh... there's a climate in here.","world",(4.6,6.9),0),
(L,37.5,43.4,"When I open my mouth, I'm not expressing myself.","dark",(3.5,4.2),0),
(L,44.7,47.2,"I'm doing construction.","dark",(5.4,7.4),0),
(L,50.6,55.2,"Do you see this? It's called infrastructure.","world",(5.4,7.4),0),
(L,59.7,65.2,"This right here... this is what we call systems.","mol",(8.0,9.6),0),
(L,69.2,74.2,"I like to call this over here... architecture.","mol",(8.2,9.8),0),
(L,75.4,76.4,"Yes.","space",(0.2,1.2),0),
(L,79.7,84.4,"Also, I might have swallowed a guy named Kevin in 2019.","space",(0,0.9),1),
(L,86.2,88.4,"We're still mapping that district.","space",(0.2,1.2),1),
(L,89.7,94.4,"He's the mayor of that area. He owns it.","space",(0.2,1.2),1),
("kevin",0,6.3,"Hey. Hi. I'm Kevin. I live in here now. It's honestly not bad. The rent is zero and the view is mostly thoughts.","space",(0,0.9),2),
(L,99.1,108.6,"Yeah, that happens sometimes. This used to be a thought.","mol",(7.0,8.2),0),
(L,110.8,114.8,"We're over occupancy.","mol",(8.0,9.6),0),
(L,118.4,123.2,"If I'm the dreamer, the rent is still due.","space",(9.5,10.4),0),
(L,123.2,126.2,"It's time to pay the price.","fear",(7.0,8.2),0),
(L,125.8,132.2,"Stop looking at me like that... you're furniture.","space",(0.2,1.2),1),
(L,132.4,140.2,"Kevin... chill out.","space",(0,0.9),1),
(L,140.0,146.4,"This is God Molecule.","mol",(8.2,9.4),0),
(B,14.2,16.8,"Oh shit, my fucking back.","dark",(3.5,4.2),0),
(B,19.5,22.2,"Oh God...","fear",(7.0,8.2),0),
(B,23.0,26.4,"Hold up... we forgot...","dark",(3.5,4.2),0),
(B,27.3,28.4,"I don't have a back?","dark",(5.4,7.4),0),
(B,28.0,35.6,"And I am God... fuck, why does it feel like I have a fucking back?","fear",(7.0,8.2),0),
(B,37.5,40.6,"Never feels like anyone else has my back.","space",(0,0.9),0),
(B,45.4,48.0,"God damn it... it sucks.","space",(0.2,1.2),0)]
TITLE=3.0; GAP=0.35; FPS=12
tl=[]; t=TITLE
for src,a,b,sub,grade,dive,kev in CH:
    dur=b-a; tl.append(dict(src=src,a=a,b=b,sub=sub,grade=grade,dive=dive,kev=kev,start=t,end=t+dur)); t+=dur+GAP
DUR=t+1.0; NF=int(round(DUR*FPS)); print("DUR",DUR,"NF",NF)
json.dump(dict(title=TITLE,gap=GAP,dur=DUR,chunks=tl),open(os.path.join(os.path.dirname(__file__),"timeline.json"),"w"),indent=1)
# cues remapped
cues=[]
for c in tl:
    if c["src"]=="kevin": continue
    d=json.load(open(os.path.join(os.path.dirname(__file__),f"{c['src']}_cues.json")))
    shift=12.0 if c["src"]=="back" else 0.0
    for q in d["mouthCues"]:
        s,e=q["start"]+shift,q["end"]+shift
        if e>c["a"] and s<c["b"]:
            cues.append((c["start"]+max(s,c["a"])-c["a"],c["start"]+min(e,c["b"])-c["a"],q["value"]))
POSE={"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2,"tongue_up":0.8},"X":{"jaw":0.0}}
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
GRADES={"space":((0.85,0.9,1.1),(0,0,0.004),1.05,0.62,(1,1,1)),"world":((0.9,1,1.05),(0,0.002,0.004),1.1,0.66,(0.95,1.02,1.05)),"dark":((0.7,0.75,0.95),(0,0,0.002),0.95,0.38,(0.78,0.82,0.98)),"fear":((1.05,0.55,0.6),(0.004,0,0),1.2,0.5,(1.06,0.82,0.82)),"mol":((0.8,1.05,1.15),(0,0.002,0.006),1.15,0.8,(0.9,1.05,1.1))}
def chunk_at(t):
    for i,c in enumerate(tl):
        if c["start"]-GAP<=t<c["end"]+GAP: return i,c
    return len(tl)-1,tl[-1]
def blink_curve(seed):
    rng=np.random.default_rng(seed); v=np.zeros(NF); tt=1.2
    while tt<DUR-0.5:
        for i in range(max(0,int((tt-0.09)*FPS)),min(NF,int((tt+0.09)*FPS)+1)):
            v[i]=max(v[i],1-abs(i/FPS-tt)/0.09)
        tt+=rng.uniform(2.6,4.8)
    return v
blink=blink_curve(7); kev_blink=blink_curve(11)
tgt=np.zeros((NF,9))
for a,b,v in cues:
    for i in range(max(0,int(a*FPS)),min(NF,int(b*FPS)+1)):
        p=POSE.get(v,POSE["X"])
        for k in KEYS:
            if k in p: tgt[i,KEYS.index(k)]=p[k]
        tgt[i,-1]=p.get("jaw",0)
sm=np.zeros_like(tgt); alpha=(1/FPS)/((1/FPS)+0.045)
for i in range(NF): sm[i]=tgt[i] if i==0 else sm[i-1]+alpha*(tgt[i]-sm[i-1])
head=np.zeros((NF,3)); hdr=np.zeros((NF,20)); bgidx=np.zeros(NF,int); kev_mode=np.zeros(NF,int); kev_phase=np.zeros(NF); eye=np.zeros((NF,2))
C=np.array([0.,-0.05,0.40])
for i in range(NF):
    t=i/FPS; idx,c=chunk_at(t); age=t-c["start"]
    az=-18+ (idx*7)%36; dist=(2.7+0.3*((idx*3)%4))*1.35; xf=0.5 if c["kev"]==0 else 0.34
    if t<TITLE: az,dist,xf=-10,4.0,0.5
    azr=math.radians(az); cam=C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.06]); focal=854*0.5/(18/50)
    ctgt=C+np.array([(0.5-xf)*dist*854/focal,0,0.02]); gm,ga,sat,bgdim,tint=GRADES[c["grade"]]
    kev=1 if c["kev"] else 0
    hdr[i]=[*cam,*ctgt,50,*tint,*gm,*ga,sat,0.55,bgdim,kev]
    a,b=c["dive"]; span=max(b-a,0.1); ph=(t*0.55)%(2*span); tt=a+(ph if ph<span else 2*span-ph)
    bgidx[i]=min(283,int(tt*24)); kev_mode[i]=kev; kev_phase[i]=age
    look=(0.5,0) if kev else (0,0)
    head[i]=[0.03*math.sin(t*1.3)+look[1],0.05*math.sin(t*0.7+1)+look[0],0.02*math.sin(t*0.9+2)]
    sm[i,KEYS.index("smile")]=0.25; sm[i,0]=blink[i]; sm[i,1]=blink[i]
    eye[i]=[look[1]*0.7,look[0]*0.75]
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
np.savez_compressed(os.path.join(os.path.dirname(__file__),"curves_trim.npz"),keys=sm,head=head,dread=dread,eye=eye,hdr=hdr.astype(np.float32),bgidx=bgidx,kev_mode=kev_mode,kev_phase=kev_phase,kev_blink=kev_blink,rms=np.zeros(NF),NF=NF)
print("cues",len(cues))
