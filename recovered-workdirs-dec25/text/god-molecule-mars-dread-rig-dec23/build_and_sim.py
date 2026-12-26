import numpy as np, json, math, os
import mars_dread_rig as M
os.makedirs("work",exist_ok=True)
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=True)
pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
hair,az,centers=M.segment(pos,w)
curves,_=M.clump_curves(pos,hair,az,centers)
W,t=M.build_weights(pos,w,hair,az,centers,curves)
print("hair",hair.sum(),"clump curves root z",curves[:,0,2].round(2))
print("tip anchors\n",curves[:,2].round(3))
print("weight sums",W.sum(1).min(),W.sum(1).max(),"max influences",(W>0.01).sum(1).max())
print("nonhair exact:",np.abs(W[~hair,2]-w[~hair,2]).max(),np.abs(W[~hair,3]-w[~hair,3]).max())
print("hair head_w q",np.quantile(W[hair,2],[0,.5,.9,1]))
np.savez_compressed("work/rig_weights.npz",W=W.astype(np.float32),hair=hair,curves=curves,centers=centers,t=t.astype(np.float32))

# ---- timeline head motion ----
FPS=24; NF=240
def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def head_pose(f):
    yaw=(-0.62*smooth(24,60,f)+1.17*smooth(84,106,f)-0.55*smooth(130,156,f))
    pitch=0.10*math.sin(f/FPS*2*math.pi*0.5)*smooth(0,24,f)*(1-smooth(216,240,f)) \
          +0.16*smooth(156,168,f)*(1-smooth(204,220,f))*math.sin((f-156)/FPS*2*math.pi*1.4)
    roll=0.06*math.sin(f/FPS*2*math.pi*0.35)*(1-smooth(216,240,f))
    bob=0.035*math.sin(f/FPS*2*math.pi*0.55)*(1-smooth(220,240,f))
    R=M.rot([0,0,1],yaw)@M.rot([1,0,0],pitch)@M.rot([0,1,0],roll)
    # rotate about head centre (0,0,0.42), translate bob
    c=np.array([0,0,0.42]); T=c-R@c+np.array([0,0,bob])
    return R,T,yaw,pitch,bob

sub=4; dt=1/(FPS*sub)
sim=M.DreadSim(curves)
for _ in range(96*4): sim.step(*head_pose(0)[:2],dt)  # gravity pre-roll to equilibrium
frames=[]; tip_hist=[]; lag_hist=[]
for f in range(NF):
    for s in range(sub):
        R,T,yaw,pitch,bob=head_pose(f+s/sub)
        sim.step(R,T,dt)
    rots,local=M.chain_rotations(sim,R,T)
    frames.append({"f":f,"yaw":yaw,"pitch":pitch,"bob":bob,
                   "particles_local":local.tolist(),
                   "seg_rots":[[r.tolist() for r in cl] for cl in rots]})
    tip_hist.append(local[:,3].copy())
    # lag: angle between rest tip dir and sim tip dir, mean over clumps
    angs=[]
    for c in range(M.N_CLUMP):
        a=sim.rest_p[c,3]-sim.rest_p[c,0]; b=local[c,3]-local[c,0]
        angs.append(math.acos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
    lag_hist.append(float(np.mean(angs)))
tip_hist=np.array(tip_hist); lag_hist=np.array(lag_hist)
json.dump({"fps":FPS,"frames":frames,"curves":curves.tolist(),"centers":centers.tolist()},
          open("work/sim_frames.json","w"))
# gates: segment stretch, ellipsoid penetration of particles, lag peak, settle
seg_len=np.linalg.norm(np.diff(tip_hist,axis=0),axis=2)  # tip speed proxy
stretch=[]
for fr in frames:
    p=np.array(fr["particles_local"])
    L=np.linalg.norm(np.diff(p,axis=1),axis=2)
    stretch.append(np.abs(L/sim.seg-1).max())
rel=(tip_hist-M.ELL_C)/M.ELL_R; pen=np.linalg.norm(rel,axis=2)
print(f"lag mean-angle peak {lag_hist.max():.3f} rad at f{lag_hist.argmax()} ; settle f239 {lag_hist[-1]:.4f}")
print(f"max segment stretch {max(stretch)*100:.2f}%")
print(f"tip ellipsoid norm min {pen.min():.3f} (particles gated >=1.02 by construction, tip is end particle)")
print(f"tip speed last 12f max {seg_len[-12:].max()*FPS:.4f} m/s ; peak {seg_len.max()*FPS:.3f} m/s")
json.dump({"lag_peak_rad":float(lag_hist.max()),"lag_peak_frame":int(lag_hist.argmax()),
           "lag_settle_rad":float(lag_hist[-1]),"max_stretch_pct":float(max(stretch)*100),
           "tip_speed_peak_m_s":float(seg_len.max()*FPS),
           "tip_speed_settle_m_s":float(seg_len[-12:].max()*FPS)},
          open("work/sim_gates.json","w"),indent=1)
