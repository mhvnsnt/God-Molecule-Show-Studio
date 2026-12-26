import numpy as np, sys
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
r=Rig("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz")
for ti,spec in enumerate(r.meta["tests"]):
    rots=dict(spec.get("bones",{}))
    jaw=spec.get("jaw_open",0.0)
    rots["jaw"]=(jaw*0.261799,0,0)
    pose=r.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
    tgt=r.d[f"test{ti}_pose"]
    print("test",ti,"pose matrix max err",float(np.abs(pose-tgt).max()))
    kv=spec.get("keys",{})
    pos,nrm=r.skin(pose,kv)
    off=0
    for pi,part in enumerate(r.meta["parts"]):
        nv=part["nv"]; t=r.d[f"test{ti}_p{pi}_world"]
        print("  ",part["name"],"max vert err mm",round(float(np.abs(pos[off:off+nv]-t).max())*1000,3))
        off+=nv
import time
pose=r.pose_matrices({"head":(0.1,0.05,0.3),"jaw":(0.15,0,0)},{"jaw":(0,0,-0.027)})
t0=time.time()
for i in range(20): pos,nrm=r.skin(pose,{"AA":0.8,"blink_L":1,"blink_R":1})
print("skin ms/frame",(time.time()-t0)/20*1000,pos.shape)
