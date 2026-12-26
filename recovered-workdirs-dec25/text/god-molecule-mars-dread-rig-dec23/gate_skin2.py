import numpy as np, json
import mars_dread_rig as M
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=True)
pos=z["p0_basis"].astype(np.float64)
r=np.load("work/rig_weights.npz"); W=r["W"].astype(np.float64); hair=r["hair"]; curves=r["curves"]; t=r["t"]
sim=json.load(open("work/sim_frames.json"))
p0=np.load("work/p0.npz"); e=p0["edges"]; he=e[hair[e[:,0]]&hair[e[:,1]]]
rest_el=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
ok=rest_el>0.002; he2,rest_el2=he[ok],rest_el[ok]
rest_norm=np.linalg.norm((pos-M.ELL_C)/M.ELL_R,axis=1)
tip=hair&(t>0.8)
def skin(fr):
    P=np.array(fr["particles_local"]); rots=np.array(fr["seg_rots"])
    out=W[:,:6].sum(1)[:,None]*pos
    for c in range(18):
        for s in range(3):
            b=6+c*3+s
            out+=W[:,b,None]*((pos-curves[c,s])@rots[c,s].T+P[c,s])
    return out
base=skin(sim["frames"][0]); base_el=np.linalg.norm(base[he2[:,0]]-base[he2[:,1]],axis=1)
rows=[]
for fr in sim["frames"][::12]:
    out=skin(fr)
    ratio=np.linalg.norm(out[he2[:,0]]-out[he2[:,1]],axis=1)/base_el
    norm=np.linalg.norm((out-M.ELL_C)/M.ELL_R,axis=1)
    d=np.linalg.norm(out-pos,axis=1)
    rows.append({"f":fr["f"],"edge_vs_equil_p01":float(np.quantile(ratio,0.001)),
      "edge_vs_equil_p99":float(np.quantile(ratio,0.999)),
      "tip_norm_delta_p001":float(np.quantile(norm[tip]-rest_norm[tip],0.001)),
      "tip_disp_p99_m":float(np.quantile(d[tip],0.99)),"tip_disp_mean_m":float(d[tip].mean())})
    print(rows[-1],flush=True)
# worst disp vert at f0
d=np.linalg.norm(base-pos,axis=1); i=np.argmax(np.where(tip,d,0))
print("worst tip vert",i,"pos",pos[i],"t",t[i],"top weights",np.argsort(-W[i])[:4],W[i][np.argsort(-W[i])[:4]])
json.dump(rows,open("work/skin_gates.json","w"),indent=1)
