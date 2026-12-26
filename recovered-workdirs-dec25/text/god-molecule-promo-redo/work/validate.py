import numpy as np, json, sys
d=np.load(sys.argv[1]); meta=json.loads(str(d["meta"]))
print(meta["arm"],meta["bones"],meta["bone_parent"]); print("constraints",meta["constraints"],"drivers",meta["drivers"])
for p in meta["parts"]: print(p)
rest=d["bone_rest"]; 
for ti,spec in enumerate(meta["tests"]):
    pose=d[f"test{ti}_pose"]
    # skin matrices candidates
    skin=np.array([pose[i]@np.linalg.inv(rest[i]) for i in range(len(rest))])  # armature space
    for pi,part in enumerate(meta["parts"]):
        basis=d[f"p{pi}_basis"].astype(np.float64).copy()
        for ki,kname in enumerate(part["keys"]):
            v=spec.get("keys",{}).get(kname,0.0)
            if v: basis[d[f"p{pi}_key{ki}_idx"]]+=v*d[f"p{pi}_key{ki}_delta"]
        W=d[f"p{pi}_weights"].astype(np.float64); mw=d[f"p{pi}_mw"]; mw_t=d[f"test{ti}_p{pi}_mw"]
        target=d[f"test{ti}_p{pi}_world"].astype(np.float64)
        def apply(Mlist,weights,pts):
            out=np.zeros_like(pts)
            for bi in range(len(Mlist)):
                w=weights[:,bi]
                if w.max()<=0: continue
                out+=w[:,None]*(pts@Mlist[bi][:3,:3].T+Mlist[bi][:3,3])
            return out
        cands={}
        # A: world = mw_t @ skin_local(basis)   (armature deform in local, then object mw)
        cands["A mw_t@skin"]=apply(skin,W,basis)@mw_t[:3,:3].T+mw_t[:3,3] if W.sum() else basis@mw_t[:3,:3].T+mw_t[:3,3]
        # B: world = skin_world(basis_world_rest) where basis_world_rest=mw@basis, skin as armature-space (arm mw=I assumed check)
        bw=basis@mw[:3,:3].T+mw[:3,3]
        cands["B skin@mw@basis"]=apply(skin,W,bw) if W.sum() else bw
        # C: world = mw_t @ basis (rigid parent only)
        cands["C mw_t@basis"]=basis@mw_t[:3,:3].T+mw_t[:3,3]
        # D: skin with mw conjugation: mw_t @ inv(mw) @ skin @ mw @ basis? 
        conj=np.array([mw_t@np.linalg.inv(mw)@skin[i] for i in range(len(rest))])
        cands["D conj"]=apply(conj,W,bw) if W.sum() else bw
        print(f"test{ti}",part["name"],{k:round(float(np.abs(v-target).max()),6) for k,v in cands.items()})
