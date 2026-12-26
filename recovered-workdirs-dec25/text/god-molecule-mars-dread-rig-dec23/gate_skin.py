import numpy as np, json, math
import mars_dread_rig as M
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=True)
pos=z["p0_basis"].astype(np.float64)
r=np.load("work/rig_weights.npz"); W=r["W"].astype(np.float64); hair=r["hair"]; curves=r["curves"]; t=r["t"]
sim=json.load(open("work/sim_frames.json"))
p0=np.load("work/p0.npz"); e=p0["edges"]; he=e[hair[e[:,0]]&hair[e[:,1]]]
rest_el=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
rest_norm=np.linalg.norm((pos-M.ELL_C)/M.ELL_R,axis=1)
tip=hair&(t>0.8)
rows=[]
for fr in sim["frames"][::8]:
    P=np.array(fr["particles_local"]); rots=np.array(fr["seg_rots"])
    out=np.zeros_like(pos)
    # head/jaw/eyes identity in head space
    base_w=W[:,:6].sum(1)
    out+=base_w[:,None]*pos
    for c in range(18):
        for s in range(3):
            b=6+c*3+s; Rb=rots[c,s]; anchor=curves[c,s]; p=P[c,s]
            # x' = p + Rb@(x-anchor)
            out+=W[:,b,None]*((pos-anchor)@Rb.T+p)
    el=np.linalg.norm(out[he[:,0]]-out[he[:,1]],axis=1)
    ratio=el/np.maximum(rest_el,1e-9)
    norm=np.linalg.norm((out-M.ELL_C)/M.ELL_R,axis=1)
    rows.append({"f":fr["f"],"edge_ratio_p1":float(np.quantile(ratio,0.01)),
      "edge_ratio_p99":float(np.quantile(ratio,0.99)),"edge_ratio_max":float(ratio.max()),
      "tip_norm_min":float(norm[tip].min()),"tip_norm_delta_min":float((norm[tip]-rest_norm[tip]).min()),
      "tip_disp_max_m":float(np.linalg.norm(out[tip]-pos[tip],axis=1).max()),
      "tip_disp_mean_m":float(np.linalg.norm(out[tip]-pos[tip],axis=1).mean())})
    print(rows[-1])
json.dump(rows,open("work/skin_gates.json","w"),indent=1)
print("worst edge p99",max(r["edge_ratio_p99"] for r in rows),"worst crush p1",min(r["edge_ratio_p1"] for r in rows))
print("tip norm delta worst",min(r["tip_norm_delta_min"] for r in rows))
