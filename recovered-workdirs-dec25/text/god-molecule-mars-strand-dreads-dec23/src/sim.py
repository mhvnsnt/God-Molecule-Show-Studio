import numpy as np, json, math, time
from scipy.spatial import cKDTree
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64)
st=np.load(f"{ROOT}/work/strands.npz",allow_pickle=False)
hair=st["hair"]; guides,radii=st["guides"],st["radii"]; K=len(guides)
sim_old=json.load(open("/home/hatch/workspace/god-molecule-mars-restored-dec23/work/sim_frames.json"))
def rot(axis,ang):
    axis=np.asarray(axis,float); axis/=np.linalg.norm(axis)
    Kx=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+math.sin(ang)*Kx+(1-math.cos(ang))*(Kx@Kx)
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
rest=guides.copy(); seg_rest=np.linalg.norm(np.diff(rest,axis=1),axis=2)
# collision radius: measured tube radius capped by rest spacing to nearest other strand
rad=np.clip(radii*0.62,0.012,0.030)
for j in range(5):
    pts=rest[:,j]; d,_=cKDTree(pts).query(pts,k=2)
    rad[:,j]=np.minimum(rad[:,j],0.40*d[:,1])
rad=np.clip(rad,0.010,0.030)
print("collision radius mm med",np.median(rad)*1000)
# rest signed distance to non-hair surface (guides sit inside fused mass; collision = no deeper than rest-8mm)
nonhair_pos=pos[~hair]; nv=z["p0_vn"].astype(float)[~hair]; nv/=np.linalg.norm(nv,axis=1,keepdims=True)
tree=cKDTree(nonhair_pos)
def signed_dist(flat):
    dd,idx=tree.query(flat)
    return np.sum((flat-nonhair_pos[idx])*nv[idx],axis=1),idx,dd
rest_signed,_,_=signed_dist(rest[:,1:].reshape(-1,3)); rest_signed=rest_signed.reshape(K,4)
print("rest signed mm pct",np.percentile(rest_signed*1000,[0,50,100]).round(1))
ELL_C=np.array([-0.02,0.0,0.42]); ELL_R=np.array([0.30,0.32,0.37])
rest_ell=np.linalg.norm((rest-ELL_C)/ELL_R,axis=2)
p=rest.copy(); pp=rest.copy(); C=np.array([0,0,0.42])
frames=[]; stats={"max_strain":0.0,"contacts":0,"head_contacts":0}
damp=np.array([0.0,0.16,0.12,0.09,0.07])[None,:,None]
shape_k=np.array([1.0,0.70,0.50,0.34,0.20])[None,:,None]
t0=time.time()
for f in range(192):
    fr=sim_old["frames"][f]; tt=f/24.0
    yaw,pitch,bob=fr["yaw"],fr["pitch"],fr["bob"]; roll=0.05*math.sin(tt*2*math.pi*0.35)
    R=rot([0,0,1],yaw)@rot([1,0,0],pitch)@rot([0,1,0],roll)
    T=C+np.array([0,0,bob])-R@C; rest_w=rest@R.T+T
    gust=ss((f-40)/18)*(1-ss((f-104)/18))
    wind=np.array([math.sin(tt*2.1),0.55*math.cos(tt*1.7),0.25*math.sin(tt*3.3)])*(1.6*gust)
    for sub in range(4):
        dt=1/96.0
        vel=(p-pp)*(1-damp); pp=p.copy(); p=p+vel
        p[:,:,2]-=9.8*0.26*dt*dt
        p+=wind[None,None,:]*dt*dt*ss(np.linspace(0,1,5))[None,:,None]
        p+=(rest_w-p)*shape_k*0.35
        p[:,0]=rest_w[:,0]
        for it in range(12):
            for s in range(4):
                a,b=p[:,s],p[:,s+1]; dv=b-a; L=np.maximum(np.linalg.norm(dv,axis=1),1e-9)
                diff=(L-seg_rest[:,s])/L
                if s==0: p[:,s+1]=b-dv*diff[:,None]
                else: p[:,s]=a+dv*(0.5*diff)[:,None]; p[:,s+1]=b-dv*(0.5*diff)[:,None]
            p[:,0]=rest_w[:,0]
            if it in (3,7):  # collision mid-solve, final iterations distance-only
                # dread-dread
                pts=p[:,1:].reshape(-1,3); pr=rad[:,1:].ravel()
                pairs=cKDTree(pts).query_pairs(0.075,output_type='ndarray')
                if len(pairs):
                    i,j=pairs[:,0],pairs[:,1]; keep=(i//4)!=(j//4); i,j=i[keep],j[keep]
                    if len(i):
                        dv=pts[j]-pts[i]; dist=np.maximum(np.linalg.norm(dv,axis=1),1e-9)
                        pen=(pr[i]+pr[j])-dist; hit=pen>0
                        if hit.any():
                            stats["contacts"]+=int(hit.sum())
                            corr=(dv/dist[:,None])*(0.35*np.maximum(pen,0))[:,None]
                            np.add.at(pts,i,-corr); np.add.at(pts,j,corr); p[:,1:]=pts.reshape(K,4,3)
                # head: ellipsoid no-deeper-than-rest + SDF no-deeper-than-rest
                local=(p-T)@R
                rel=(local-ELL_C)/ELL_R; n=np.linalg.norm(rel,axis=2)
                floor=np.minimum(rest_ell,1.0)-0.03
                inside=n<floor; inside[:,0]=False
                if inside.any():
                    stats["head_contacts"]+=int(inside.sum())
                    scale=np.where(inside,floor/np.maximum(n,1e-9),1.0)
                    local=ELL_C+(local-ELL_C)*scale[:,:,None]; local[:,0]=rest[:,0]; p=local@R.T+T
                local=(p-T)@R; flat=local[:,1:].reshape(-1,3)
                signed,idx,sdd=signed_dist(flat)
                need=np.minimum(rest_signed-0.008,0.010).ravel()  # cap: guides far outside surface need no huge clearance
                bad=(signed<need)&(sdd<0.06)&(rest_signed.ravel()>-0.06)  # SDF only near surface
                if bad.any():
                    stats["head_contacts"]+=int(bad.sum())
                    flat[bad]+=nv[idx[bad]]*(np.minimum(need[bad]-signed[bad],0.02)[:,None])
                    local[:,1:]=flat.reshape(K,4,3); local[:,0]=rest[:,0]; p=local@R.T+T
    strain=np.abs(np.linalg.norm(np.diff(p,axis=1),axis=2)/seg_rest-1)
    stats["max_strain"]=max(stats["max_strain"],float(strain.max()))
    local=(p-T)@R; rots=np.zeros((K,4,3,3))
    for i in range(K):
        for s in range(4):
            a=rest[i,s+1]-rest[i,s]; a/=np.linalg.norm(a)
            b=local[i,s+1]-local[i,s]; b/=max(np.linalg.norm(b),1e-9)
            v=np.cross(a,b); sn=np.linalg.norm(v); cs=float(np.dot(a,b))
            if sn<1e-8: rots[i,s]=np.eye(3)
            else:
                Kx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
                rots[i,s]=np.eye(3)+Kx+Kx@Kx*((1-cs)/(sn*sn))
    frames.append({"yaw":yaw,"pitch":pitch,"bob":bob,"roll":roll,"wind_gust":float(gust),
      "particles_local":local.tolist(),"seg_rots":rots.tolist(),
      "jaw_open":fr["jaw_open"],"vis":fr["vis"],"blink":fr["blink"]})
pens=[]; travels=[]
for f in range(192):
    loc=np.array(frames[f]["particles_local"])
    travels.append(np.linalg.norm(loc[:,4]-rest[:,4],axis=1))
    if f%8==0:
        pts=loc[:,1:].reshape(-1,3); pr=rad[:,1:].ravel()
        pairs=cKDTree(pts).query_pairs(0.075,output_type='ndarray')
        if len(pairs):
            i,j=pairs[:,0],pairs[:,1]; keep=(i//4)!=(j//4); i,j=i[keep],j[keep]
            pen=(pr[i]+pr[j])-np.linalg.norm(pts[j]-pts[i],axis=1)
            pens.append(float(np.maximum(pen,0).max()*1000) if len(pen) else 0)
stats["max_pen_after_mm"]=max(pens) if pens else 0
stats["tip_travel_mm_max"]=float(np.max(travels)*1000)
stats["tip_travel_mm_p95"]=float(np.percentile(np.array(travels),95)*1000)
stats["collision_radius_mm_med"]=float(np.median(rad)*1000)
print("sim stats",json.dumps(stats,indent=1),"secs",round(time.time()-t0,1))
json.dump({"guides":guides.tolist(),"radii":radii.tolist(),"collision_radii":rad.tolist(),"frames":frames,"stats":stats},
 open(f"{ROOT}/work/sim_frames.json","w"))
json.dump(stats,open(f"{ROOT}/work/sim_gates.json","w"),indent=1)
