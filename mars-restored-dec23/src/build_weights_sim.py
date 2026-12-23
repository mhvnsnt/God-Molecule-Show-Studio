import numpy as np, json, math, heapq, hashlib
SRC="/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz"
OUT="/home/hatch/workspace/god-molecule-mars-restored-dec23/work"
z=np.load(SRC,allow_pickle=False); pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; tri=lv[z["p0_tri"]]
hair=w[:,6:].sum(1)>0.01
# geodesic distance from hair/skin boundary through hair edges
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.unique(np.sort(e,axis=1),axis=0)
cross=e[hair[e[:,0]]!=hair[e[:,1]]]
bnd=np.zeros(len(pos),bool)
bnd[np.unique(cross[hair[cross[:,0]],0])]=True; bnd[np.unique(cross[hair[cross[:,1]],1])]=True
he=e[hair[e[:,0]]&hair[e[:,1]]]
adj=[[] for _ in range(len(pos))]
for a,b in he:
    d=float(np.linalg.norm(pos[a]-pos[b])); adj[a].append((b,d)); adj[b].append((a,d))
geo=np.full(len(pos),np.inf); pq=[]
for i in np.where(bnd)[0]: geo[i]=0.0; heapq.heappush(pq,(0.0,int(i)))
while pq:
    d,i=heapq.heappop(pq)
    if d>geo[i]: continue
    for j,dd in adj[i]:
        nd=d+dd
        if nd<geo[j]: geo[j]=nd; heapq.heappush(pq,(nd,j))
print("geo hair median/p90/max",np.median(geo[hair]),np.percentile(geo[hair],90),geo[hair].max())
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
weld=ss(geo/0.055)                                   # 0 at boundary -> 1 at 55mm in
free=ss((geo-0.06)/0.14)*ss((0.58-pos[:,2])/0.18)    # tips far from boundary + low
dread_total=np.where(hair, weld*(0.40+0.55*free), 0.0)
# clumps by azimuth
az=np.degrees(np.arctan2(pos[:,0]+0.02,pos[:,1]-0.03))
centers=np.linspace(-127.5,127.5,18)
curves=[]
for c in centers:
    m=hair&(np.abs(((az-c+180)%360)-180)<7.5); pts=[]
    for zlo,zhi in [(0.66,0.90),(0.50,0.66),(0.34,0.50)]:
        mm=m&(pos[:,2]>=zlo)&(pos[:,2]<zhi)
        pts.append(pos[mm].mean(0) if mm.sum()>20 else None)
    for i in range(3):
        if pts[i] is None:
            ref=next(p for p in pts if p is not None); pts[i]=ref+np.array([0,0,(0.72,0.58,0.42)[i]-ref[2]])
    curves.append(pts)
curves=np.array(curves)
t=np.clip(ss((0.74-pos[:,2])/0.38)*0.7+ss(geo/0.30)*0.3,0,1)
W=np.zeros((len(pos),60))
W[~hair,2]=w[~hair,2]; W[~hair,3]=w[~hair,3]       # non-hair EXACT prior
W[hair,2]=1.0-dread_total[hair]
cw=np.exp(-0.5*((t[:,None]-np.array([0.12,0.52,0.92])[None,:])/0.30)**2); cw/=cw.sum(1,keepdims=True)
d=np.abs(((az[:,None]-centers[None,:]+180)%360)-180); order=np.argsort(d,axis=1)
blend_prev=None
for k in range(2):
    ci=order[:,k]; dd=d[np.arange(len(pos)),ci]
    blend=ss(1-dd/15.0)
    if k==1: blend=1.0-blend_prev
    else: blend_prev=blend.copy()
    amp=dread_total*blend
    for s in range(3): np.add.at(W,(np.arange(len(pos)),6+ci*3+s),amp*cw[:,s])
# gates
fh=hair&(pos[:,1]<-0.02)&(pos[:,2]>0.52)
fore=(~hair)&(pos[:,2]>0.50)&(pos[:,2]<0.72)&(pos[:,1]<-0.12)
mouth=(~hair)&(pos[:,2]>0.15)&(pos[:,2]<0.40)&(pos[:,1]<-0.15)
gate={
 "nonhair_verts":int((~hair).sum()),"nonhair_head_jaw_maxdiff_vs_prior":float(np.abs(W[~hair,2:4]-w[~hair,2:4]).max()),
 "nonhair_changed_verts":int((np.abs(W[~hair,2:4]-w[~hair,2:4]).max(1)>0).sum()),
 "nonhair_dread_weight_max":float(W[~hair,6:].max()),
 "forehead_nonhair_n":int(fore.sum()),"forehead_changed_verts":int((np.abs(W[fore,2:4]-w[fore,2:4]).max(1)>0).sum()),
 "mouth_jaw_nonhair_n":int(mouth.sum()),"mouth_changed_verts":int((np.abs(W[mouth,2:4]-w[mouth,2:4]).max(1)>0).sum()),
 "boundary_hair_n":int(bnd.sum()),"boundary_dread_w_max":float(W[bnd,6:].sum(1).max()),
 "front_high_hair_n":int(fh.sum()),"front_high_dread_w_mean":float(W[fh,6:].sum(1).mean()),"front_high_dread_w_max":float(W[fh,6:].sum(1).max()),
 "hair_dread_w_mean":float(W[hair,6:].sum(1).mean()),"hair_dread_w_max":float(W[hair,6:].sum(1).max()),
 "weight_sum_min":float(W.sum(1).min()),"weight_sum_max":float(W.sum(1).max()),
 "geo_median_m":float(np.median(geo[hair])),"curves":curves.tolist(),"centers":centers.tolist()}
print(json.dumps({k:v for k,v in gate.items() if k not in("curves","centers")},indent=1))
np.savez_compressed(f"{OUT}/restored_weights.npz",W=W.astype(np.float32),hair=hair,geo=geo.astype(np.float32),curves=curves,centers=centers)
# ---- own verlet spring chains (standard AnimDynamics-style), 192 frames
def rot(axis,ang):
    axis=np.asarray(axis,float); axis/=np.linalg.norm(axis)
    K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*(K@K)
end=curves[:,2]+(curves[:,2]-curves[:,1])*0.8
rest_p=np.concatenate([curves,end[:,None]],1)
p=rest_p.copy(); pp=rest_p.copy(); seg=np.linalg.norm(np.diff(rest_p,axis=1),axis=2)
ELL_C=np.array([-0.02,0,0.42]); ELL_R=np.array([0.335,0.355,0.40])
frames=[]
for f in range(192):
    tt=f/24.0
    yaw=0.55*math.sin(tt*2*math.pi/8*2)*ss((f-24)/24)* (1-ss((f-120)/24)) + 0.18*math.sin(tt*1.1)
    pitch=0.10*math.sin(tt*1.7); bob=0.02*math.sin(tt*2*math.pi*0.5)
    R=rot([0,1,0],0.05*math.sin(tt*2.2))@rot([1,0,0],pitch)@rot([0,0,1],yaw)
    C=np.array([0,0,0.42]); T=C+np.array([0,0,bob])-R@C
    rest_w=rest_p@R.T+T
    for sub in range(2):
        dt=1/48
        vel=(p-pp)*0.94; pp=p.copy(); p=p+vel; p[:,1:,2]-=2.6*dt*dt
        k=np.array([1.0,0.35,0.18,0.09])[None,:,None]
        p+=(rest_w-p)*k*0.45; p[:,0]=rest_w[:,0]
        for _ in range(6):
            for s in range(3):
                a,b=p[:,s],p[:,s+1]; dv=b-a; L=np.maximum(np.linalg.norm(dv,axis=1),1e-9)
                diff=(L-seg[:,s])/L
                if s==0: p[:,s+1]=b-dv*diff[:,None]
                else:
                    p[:,s]=a+dv*(0.5*diff)[:,None]; p[:,s+1]=b-dv*(0.5*diff)[:,None]
            p[:,0]=rest_w[:,0]
            local=(p-T)@R; rel=(local-ELL_C)/ELL_R; n=np.linalg.norm(rel,axis=2); inside=n<1.02
            if inside.any():
                scale=np.where(inside,1.02/np.maximum(n,1e-9),1.0)
                local=ELL_C+(local-ELL_C)*scale[:,:,None]; local[:,0]=rest_p[:,0]; p=local@R.T+T
    local=(p-T)@R; rots=[]
    for c in range(18):
        rr=[]
        for s in range(3):
            a=rest_p[c,s+1]-rest_p[c,s]; a/=np.linalg.norm(a)
            b=local[c,s+1]-local[c,s]; b/=max(np.linalg.norm(b),1e-9)
            v=np.cross(a,b); sn=np.linalg.norm(v); cs=float(np.dot(a,b))
            if sn<1e-8: rr.append(np.eye(3))
            else:
                K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
                rr.append(np.eye(3)+K+K@K*((1-cs)/(sn*sn)))
        rots.append(rr)
    # talk: frames 120-168, prior-style jaw_open 0..0.55 smooth, visemes crossfade
    jaw=0.0; vis={k:0.0 for k in ("AA","OH","EE","MM","smile")}
    if 120<=f<=168:
        ph=(f-120)/48.0; env=ss(ph/0.12)*(1-ss((ph-0.88)/0.12))
        jaw=env*(0.28+0.27*math.sin(ph*math.pi*6)**2)
        seq=["AA","EE","OH","MM","AA","OH","smile","EE"]
        x=ph*8; i=min(7,int(x)); frac=x-i
        vis[seq[i]]=max(vis[seq[i]],0.75*env*min(1,frac*3))
        if i>0: vis[seq[i-1]]=max(vis[seq[i-1]],0.75*env*max(0,1-frac*3))
    blink=0.0
    for c in (36,110,150,184): blink=max(blink,math.exp(-((f-c)/2.2)**2))
    frames.append({"yaw":float(yaw),"pitch":float(pitch),"bob":float(bob),
      "particles_local":local.tolist(),"seg_rots":np.array(rots).tolist(),
      "jaw_open":float(jaw),"vis":vis,"blink":float(blink)})
json.dump({"curves":curves.tolist(),"frames":frames},open(f"{OUT}/sim_frames.json","w"))
json.dump(gate,open(f"{OUT}/weight_gates.json","w"),indent=1)
print("sim frames",len(frames),"jaw max",max(fr['jaw_open'] for fr in frames))
