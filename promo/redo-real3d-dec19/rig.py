import numpy as np, json
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def euler_xyz(e):  # Blender 'XYZ': R = Rz @ Ry @ Rx  (verified vs pose matrices)
    return Rz(e[2])@Ry(e[1])@Rx(e[0])
class Rig:
    def __init__(self,path):
        d=np.load(path); self.d=d; self.meta=json.loads(str(d["meta"]))
        self.bones=self.meta["bones"]; self.bidx={b:i for i,b in enumerate(self.bones)}
        self.parent=[self.bidx[p] if p else -1 for p in self.meta["bone_parent"]]
        self.rest=d["bone_rest"].astype(np.float64)
        self.rest_inv=np.array([np.linalg.inv(m) for m in self.rest])
        # channel rest offset: parent_pose_inv... pose = parent_pose @ chan_rest @ T(loc)Rot
        self.chan=[]
        for i in range(len(self.bones)):
            p=self.parent[i]
            self.chan.append((self.rest_inv[p]@self.rest[i]) if p>=0 else self.rest[i])
        self.parts=[]
        for pi,part in enumerate(self.meta["parts"]):
            W=d[f"p{pi}_weights"]
            bone_idx=[bi for bi in range(len(self.bones)) if W[:,bi].max()>0]
            self.parts.append(dict(meta=part,basis=d[f"p{pi}_basis"].astype(np.float32),
                tri=d[f"p{pi}_tri"],lv=d[f"p{pi}_lv"],cols=d[f"p{pi}_cols"],vn=d[f"p{pi}_vn"],
                mw=d[f"p{pi}_mw"],mpi=d[f"p{pi}_mpi"],W=W,bone_idx=bone_idx,
                keys={k:(d[f"p{pi}_key{ki}_idx"],d[f"p{pi}_key{ki}_delta"]) for ki,k in enumerate(part["keys"])},
                bone_sel=[(bi,np.where(W[:,bi]>0)[0],W[W[:,bi]>0,bi]) for bi in bone_idx]))
        self.nv=sum(len(p["basis"]) for p in self.parts)
        self.nloop=sum(len(p["lv"]) for p in self.parts)
    def pose_matrices(self,rots,locs=None):
        """rots: dict bone->euler xyz; locs: dict bone->vec3 (channel location). Returns pose bone matrices (armature space)."""
        pose=[None]*len(self.bones)
        for i,b in enumerate(self.bones):
            M=np.eye(4)
            if locs and b in locs: M[:3,3]=locs[b]
            if b in rots: M[:3,:3]=euler_xyz(np.array(rots[b],float))
            local=self.chan[i]@M
            p=self.parent[i]
            pose[i]=(pose[p]@local) if p>=0 else local
        return np.array(pose)
    def skin(self,pose,keyvals,model=None):
        """Returns (pos,nrm) unique-vert world arrays concatenated over parts.
        keyvals: dict keyname->value (applied to any part having it). model: optional 4x4 applied last."""
        skin=np.array([pose[i]@self.rest_inv[i] for i in range(len(self.bones))])
        poss=[]; nrms=[]
        for part in self.parts:
            pts=part["basis"].copy()
            for k,v in keyvals.items():
                if v and k in part["keys"]:
                    idx,delta=part["keys"][k]; pts[idx]+= (v*delta).astype(np.float32)
            pm=part["meta"]
            if part["bone_idx"]:
                out=np.zeros_like(pts)
                nout=np.zeros_like(pts)
                for bi,sel,w in part["bone_sel"]:
                    R=skin[bi][:3,:3].astype(np.float32); t=skin[bi][:3,3].astype(np.float32)
                    out[sel]+=w[:,None]*(pts[sel]@R.T+t)
                    nout[sel]+=w[:,None]*(part["vn"][sel]@R.T)
                pts=out; nrm=nout
            else:
                nrm=part["vn"].copy()
            # SINGLE DEFORM PATH (oral-rig fix 2026-12-19): a part with armature
            # weights is already moved by skinning (upper oral=head rigid,
            # lower oral/tongue=jaw rigid, jaw FK already composes head).
            # Bone-parenting such a part too (Mars teeth/gums/tongue in the
            # wave4A blend) double-applies the head/jaw transform and the
            # mouth floats out of the face on head turns. Only unweighted
            # bone-parented parts (eyes) follow the parent bone matrix.
            if pm["parent_type"]=="BONE" and pm["parent_bone"] in self.bidx and not part["bone_idx"]:
                mw=(pose[self.bidx[pm["parent_bone"]]]@self.rest_inv[self.bidx[pm["parent_bone"]]])@part["mw"]
            else:
                mw=part["mw"]
            R=mw[:3,:3].astype(np.float32); t=mw[:3,3].astype(np.float32)
            pts=pts@R.T+t; nrm=nrm@R.T
            if model is not None:
                Rm=model[:3,:3].astype(np.float32); tm=model[:3,3].astype(np.float32)
                pts=pts@Rm.T+tm; nrm=nrm@Rm.T
            ln=np.linalg.norm(nrm,axis=1,keepdims=True); nrm/=np.maximum(ln,1e-9)
            poss.append(pts); nrms.append(nrm.astype(np.float32))
        return np.vstack(poss),np.vstack(nrms)
    def static_arrays(self,voff=0,loff=0):
        """tri (loop indices), lv (vert indices), cols concatenated with offsets."""
        tris=[];lvs=[];cols=[];v=voff;l=loff
        for part in self.parts:
            tris.append(part["tri"]+l); lvs.append(part["lv"]+v); cols.append(part["cols"])
            v+=len(part["basis"]); l+=len(part["lv"])
        return np.vstack(tris).astype(np.int32),np.concatenate(lvs).astype(np.int32),np.vstack(cols).astype(np.float32)
