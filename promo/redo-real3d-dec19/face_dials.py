"""Add DAZ/GNM-style facial dials as real shape keys on Mars head mesh (p0).
Regions measured from Mars geometry: face front y<0, eyes z~0.44 x -0.145/+0.091,
mouth z~0.23, nose/nostrils z~0.29-0.36 x centre -0.022. Gaussian falloff deltas.
Dials: nostrilFlare_L/R, browLift_L/R, browFurrow, noseWrinkle, cheekRaise_L/R, chinRaise.
"""
import numpy as np, json, os
W=os.path.dirname(__file__)
d=dict(np.load(os.path.join(W,"mars_rig.npz"),allow_pickle=True))
meta=json.loads(str(d["meta"])); b=d["p0_basis"].astype(np.float64)
def dial(center,sigma,vec,ymax=-0.25):
    c=np.array(center,float); dist=np.linalg.norm((b-c)/np.array(sigma,float),axis=1)
    w=np.exp(-0.5*dist**2); w[b[:,1]>ymax]=0; w[w<0.02]=0
    idx=np.where(w>0)[0].astype(np.int32)
    delta=(w[idx,None]*np.array(vec,float)).astype(np.float32)
    return idx,delta
DIALS={
 "nostrilFlare_L":((-0.075,-0.43,0.295),(0.05,0.09,0.045),(-0.016,-0.007,0.005)),
 "nostrilFlare_R":(( 0.031,-0.43,0.295),(0.05,0.09,0.045),( 0.016,-0.007,0.005)),
 "browLift_L":((-0.145,-0.34,0.50),(0.09,0.12,0.05),(0,-0.004,0.020)),
 "browLift_R":(( 0.091,-0.34,0.50),(0.09,0.12,0.05),(0,-0.004,0.020)),
 "browFurrow":((-0.027,-0.40,0.485),(0.07,0.10,0.045),(0,-0.006,-0.014)),
 "noseWrinkle":((-0.022,-0.45,0.36),(0.06,0.08,0.04),(0,-0.004,0.010)),
 "cheekRaise_L":((-0.16,-0.38,0.30),(0.08,0.10,0.06),(0,-0.005,0.012)),
 "cheekRaise_R":(( 0.11,-0.38,0.30),(0.08,0.10,0.06),(0,-0.005,0.012)),
 "chinRaise":((-0.027,-0.43,0.155),(0.07,0.09,0.045),(0,-0.004,0.012)),
}
keys=meta["parts"][0]["keys"]
for name,(c,s,v) in DIALS.items():
    if name in keys: continue
    idx,delta=dial(c,s,v); ki=len(keys); keys.append(name)
    d[f"p0_key{ki}_idx"]=idx; d[f"p0_key{ki}_delta"]=delta
    print(name,"verts",len(idx),"maxdisp_mm",round(float(np.linalg.norm(delta,axis=1).max())*1000,1))
d["meta"]=np.array(json.dumps(meta))
np.savez_compressed(os.path.join(W,"mars_rig.npz"),**d)
print("mars keys now",keys)
