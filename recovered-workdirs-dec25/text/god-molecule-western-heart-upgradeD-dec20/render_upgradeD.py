"""God Molecule upgrade lane D Dec20: Western Heart + Cape cape-clipping fix.
D: XPBD cape surface-sample collision vs enlarged body+leg capsules (gate
body/leg/surface penetration every frame), rope catenary + tension wave
solver with turnbuckle end springs, mat spring, post flex, create-a-show
arena textures (canvas/apron/LED bitmap lettering, pads/straps/tape,
barricade pads, diamond steps, seat variety), crowd reaction + phone
lights, contact shadows, hit flash/shake. Beats/clips exact from C2.
"""  # lane C2 base doc follows
"""God Molecule upgrade lane C2 Dec20: Western Heart exact, lane B fixes kept.
C2: UNIQUE rigged crowd (6 held rigs), arena toward 2K26 (canvas pool/logo,
apron, pads, steps, barricade, seats, LED ribbon, truss), cloth stretch gate
improved (no clip resets, anchor rate limit, 8 substeps x 36 iters).
Cape newest default rig (frontfix GLB) FULL mesh, no decimation, facing Pantera,
arms-down default clips, authored shoulder-girdle/torso corrective (labelled),
XPBD cape cloth with body-capsule collision gate, Pantera classic_V6 full mesh,
rigged 3D crowd instances (skinned Pantera GLB poses in scene depth, not
billboards/sprites), spring rope physics in 3D, ring clamp/spacing gates.
Beats/clips/arena from gapC chunk02 + laneC facing yaws; no random changes."""
import sys, os, math, json, struct, subprocess, io, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def q(axis, deg):
    a=math.radians(deg)/2; v=np.zeros(3); v[axis]=math.sin(a)
    return np.array([*v, math.cos(a)])
# arena box/quad helpers, same geometry as gapC arena3d
def _box(tris,x0,x1,y0,y1,z0,z1,col):
    p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    for f in [(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)]:
        c=tuple(int(v*0.82) for v in col) if f in [(4,0,3,7),(1,5,6,2)] else col
        tris.append((p[f[0]],p[f[1]],p[f[2]],c)); tris.append((p[f[0]],p[f[2]],p[f[3]],c))
def _quad(tris,pts,col):
    tris.append((pts[0],pts[1],pts[2],col)); tris.append((pts[0],pts[2],pts[3],col))
class _G: pass
G=_G(); G._box=_box; G._quad=_quad
_ship=None
def paste_ship(im,x,y,width,u):
    global _ship
    if _ship is None:
        _ship=Image.open(os.path.expanduser("~/workspace/god-molecule-gapC/ship3d-yaw225.png")).convert("RGBA")
    spr=_ship.resize((width,int(width*_ship.size[1]/_ship.size[0])),Image.LANCZOS)
    spr=spr.rotate(14*u,expand=True,resample=Image.BICUBIC)
    if u>0.75: spr.putalpha(spr.split()[3].point(lambda v:int(v*(1-(u-0.75)/0.25))))
    im.alpha_composite(spr,(int(x-spr.size[0]/2),int(y-spr.size[1]/2)))

W, H, FPS, DUR = 640, 360, 24, 12.0
WORK = os.path.dirname(os.path.abspath(__file__))
RASTER = os.path.expanduser("~/workspace/spawn-quality-wave2/raster")
font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
def smooth(u): u = min(1, max(0, u)); return u*u*(3-2*u)
def lerp(a, b, u): return a+(b-a)*u
def qmul(a, b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def qpow(qu, f):
    qu = qu/np.linalg.norm(qu)
    if qu[3] < 0: qu = -qu
    ang = 2*math.acos(min(1, qu[3])); s = math.sin(ang/2)
    if s < 1e-6: return np.array([0,0,0,1.0])
    ax = qu[:3]/s; a2 = ang*f/2
    return np.array([*(ax*math.sin(a2)), math.cos(a2)])

class FullChar:
    """GLB loader, NO decimation (contrast gapC Char / render_lib_fix cluster)."""
    def __init__(self, path, keep_clips=None):
        d = open(os.path.expanduser(path), "rb").read()
        ln = struct.unpack("<I", d[12:16])[0]; self.g = json.loads(d[20:20+ln])
        off = 20+ln; bln = struct.unpack("<I", d[off:off+4])[0]; self.BIN = d[off+8:off+8+bln]
        g = self.g; self.meshes = []
        node_of = {}
        for ni, n in enumerate(g["nodes"]):
            if "mesh" in n: node_of.setdefault(n["mesh"], ni)
        for mi, m in enumerate(g["meshes"]):
            for pr in m["primitives"]:
                at = pr["attributes"]; mat = g["materials"][pr["material"]]
                pbr = mat.get("pbrMetallicRoughness", {})
                tex = self.tex_img(pbr["baseColorTexture"]["index"]) if "baseColorTexture" in pbr \
                    else np.array(pbr.get("baseColorFactor", [1,1,1,1])[:3], float)
                mesh = dict(name=m.get("name",""), node=node_of.get(mi,-1),
                    pos=self.acc(at["POSITION"]), nrm=self.acc(at["NORMAL"]),
                    uv=self.acc(at["TEXCOORD_0"]), joints=self.acc(at["JOINTS_0"]).astype(int),
                    wts=self.acc(at["WEIGHTS_0"]), idx=self.acc(pr["indices"]).astype(int).ravel(),
                    targets=[self.acc(t["POSITION"]) for t in pr.get("targets", [])], tex=tex)
                if isinstance(tex, np.ndarray) and tex.ndim == 3:
                    th, tw = tex.shape[:2]
                    u = (mesh["uv"][:,0]%1*(tw-1)).astype(int); v = (mesh["uv"][:,1]%1*(th-1)).astype(int)
                    mesh["alb"] = tex[v, u].astype(np.float32)/255
                else:
                    mesh["alb"] = np.tile(tex, (len(mesh["pos"]), 1)).astype(np.float32)
                self.meshes.append(mesh)
        self.ibm = self.acc(g["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
        self.joints = g["skins"][0]["joints"]
        self.parent = {}
        for i, n in enumerate(g["nodes"]):
            for c in n.get("children", []): self.parent[c] = i
        self.clips = {}
        for a in g.get("animations", []):
            if keep_clips and a["name"] not in keep_clips: continue
            chan = {}
            for c in a["channels"]:
                s = a["samplers"][c["sampler"]]
                chan[(c["target"]["node"], c["target"]["path"])] = (
                    self.acc(s["input"]).ravel(), self.acc(s["output"]), s.get("interpolation","LINEAR"))
            self.clips[a["name"]] = (chan, float(max((v[0][-1] for v in chan.values()), default=0)))
        self.tris = sum(len(m["idx"])//3 for m in self.meshes)
        self.verts = sum(len(m["pos"]) for m in self.meshes)
        self.BIN=b""
        print(path, "FULL verts", self.verts, "tris", self.tris, flush=True)
    def acc(self, i):
        g = self.g; a = g["accessors"][i]
        dt = {5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
        n = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
        if "bufferView" in a:
            bv = g["bufferViews"][a["bufferView"]]
            v = np.frombuffer(self.BIN, dtype=dt, count=a["count"]*n,
                offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(np.float32)
        else: v = np.zeros((a["count"],n), np.float32)
        if "sparse" in a:
            s = a["sparse"]; ibv = g["bufferViews"][s["indices"]["bufferView"]]
            idx = np.frombuffer(self.BIN, dtype={5123:"u2",5125:"u4",5121:"u1"}[s["indices"]["componentType"]],
                count=s["count"], offset=ibv.get("byteOffset",0)+s["indices"].get("byteOffset",0))
            vbv = g["bufferViews"][s["values"]["bufferView"]]
            val = np.frombuffer(self.BIN, dtype=dt, count=s["count"]*n,
                offset=vbv.get("byteOffset",0)+s["values"].get("byteOffset",0)).reshape(s["count"],n)
            v[idx] = val
        return v
    def tex_img(self, ti):
        g = self.g; im = g["images"][g["textures"][ti]["source"]]; bv = g["bufferViews"][im["bufferView"]]
        raw = self.BIN[bv.get("byteOffset",0):bv.get("byteOffset",0)+bv["byteLength"]]
        im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((1024,1024))
        return np.asarray(im)
    def sample(self, chan, node, path, t, default):
        if (node, path) not in chan: return np.array(default, float)
        times, vals, interp = chan[(node, path)]
        if path == "weights": vals = vals.reshape(len(times), -1)
        if len(times) == 1: return vals[0].astype(float)
        t = min(max(t, times[0]), times[-1])
        i = min(max(np.searchsorted(times, t), 1), len(times)-1)
        if interp == "STEP" or times[i] == times[i-1]: return vals[i-1].astype(float)
        u = (t-times[i-1])/(times[i]-times[i-1])
        if path == "rotation":
            a, b = vals[i-1].astype(float), vals[i].astype(float)
            if np.dot(a, b) < 0: b = -b
            qq = a*(1-u)+b*u; return qq/max(np.linalg.norm(qq), 1e-9)
        return (vals[i-1]*(1-u)+vals[i]*u).astype(float)
    @staticmethod
    def quat_m(qu):
        x,y,z,w = qu
        return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                         [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                         [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def world(self, clip, t, extra_rot=None, extra_trans=None, extra_scale=None):
        chan, dur = self.clips[clip]
        if dur > 0: t = t % dur
        local = []
        for i, n in enumerate(self.g["nodes"]):
            tr = self.sample(chan, i, "translation", t, n.get("translation",[0,0,0]))
            ro = self.sample(chan, i, "rotation", t, n.get("rotation",[0,0,0,1]))
            sc = self.sample(chan, i, "scale", t, n.get("scale",[1,1,1]))
            if extra_rot and i in extra_rot: ro = qmul(ro, extra_rot[i])
            if extra_trans and i in extra_trans: tr = tr + np.array(extra_trans[i], float)
            if extra_scale and i in extra_scale: sc = sc*np.array(extra_scale[i], float)
            M = np.eye(4); M[:3,:3] = self.quat_m(ro)*sc; M[:3,3] = tr; local.append(M)
        world = [None]*len(local)
        def Wd(i):
            if world[i] is None:
                world[i] = Wd(self.parent[i])@local[i] if i in self.parent else local[i]
            return world[i]
        return [Wd(i) for i in range(len(local))], chan, t
    def skin(self, clip, t, extra_rot=None, extra_trans=None, extra_scale=None, morph_ov=None):
        world, chan, tt = self.world(clip, t, extra_rot, extra_trans, extra_scale)
        skinm = np.stack([world[self.joints[j]]@self.ibm[j] for j in range(len(self.joints))]).astype(np.float32)
        out = []
        for m in self.meshes:
            pos = m["pos"]
            if m["targets"]:
                w = self.sample(chan, m["node"], "weights", tt, np.zeros(len(m["targets"])))
                if morph_ov and m["node"] in morph_ov: w = np.array(morph_ov[m["node"]], float)
                if len(w) == len(m["targets"]) and np.any(np.abs(w) > 1e-4):
                    nz = np.where(np.abs(w) > 1e-4)[0]
                    pos = pos.copy()
                    for j in nz: pos += np.float32(w[j])*m["targets"][j]
            sp = np.empty_like(pos); sn = np.empty_like(pos)
            for s0 in range(0, len(pos), 8192):
                sl = slice(s0, s0+8192); M = skinm[m["joints"][sl]]
                sp[sl] = np.einsum("vk,vkij,vj->vi", m["wts"][sl], M[:,:,:3,:3], pos[sl]) \
                       + np.einsum("vk,vki->vi", m["wts"][sl], M[:,:,:3,3])
                sn[sl] = np.einsum("vk,vkij,vj->vi", m["wts"][sl], M[:,:,:3,:3], m["nrm"][sl])
            sn /= np.maximum(np.linalg.norm(sn, axis=1, keepdims=True), 1e-9)
            out.append((sp, sn, m))
        return out, world

CAPE = FullChar("~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb",
    keep_clips={"idle_default_masc","walk_default_masc","stance_jojo_point_r7","wave_r7"})
PAN = FullChar("~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb",
    keep_clips={"intro_a","t3_dash_fwd","t3_light","t3_block","t3_medium","t3_sidestep_a",
                "t3_heavy","win_a","neutral","win_b","intro_b"})

# ---- XPBD cape cloth 11x8, same solver/capsules as cape-source-cloth-dec19 ----
NR,NC=11,8
CAPS=[(139,138,.19),(138,137,.19),(137,136,.20),(136,116,.15),(116,115,.13),
 (113,111,.11),(111,110,.095),(110,109,.075),(135,133,.11),(133,132,.095),(132,131,.075),
 (3,7,.17),(139,3,.16),(139,7,.16)]  # torso/arms + pelvis cross capsules
_name={n.get("name"):i for i,n in enumerate(CAPE.g["nodes"])}
LEG_CAPS=[]
for a,b,rad in [("LeftUpLeg","LeftLeg",.135),("LeftLeg","LeftFoot",.105),("LeftFoot","LeftToeBase",.07),
                ("RightUpLeg","RightLeg",.135),("RightLeg","RightFoot",.105),("RightFoot","RightToeBase",.07)]:
    LEG_CAPS.append((_name[a],_name[b],rad))
CAPS = CAPS + LEG_CAPS
N_BODY_CAPS = len(CAPS)-len(LEG_CAPS)
class Cloth:
    def __init__(self):
        self.P=None; self.V=None; self.t=0.0
        self.gate={"max_pen":0.0,"max_pen_leg":0.0,"max_pen_surface":0.0,
                   "max_pen_surface_leg":0.0,"max_stretch":0.0,"frames":0,
                   "surface_samples":0,"capsules_body":N_BODY_CAPS,"capsules_leg":len(LEG_CAPS)}
        # bilinear surface samples (3 subdivisions per cell) for surface collision
        sr=[(r0,fr) for r0 in range(NR-1) for fr in (0,1/3,2/3)]+[(NR-2,1.0)]
        sc=[(c0,fc) for c0 in range(NC-1) for fc in (0,1/3,2/3)]+[(NC-2,1.0)]
        self.SR=sr; self.SC=sc; self.gate["surface_samples"]=len(sr)*len(sc)
        ci=[]; cw=[]; cs=[]
        for si,(r0,fr) in enumerate(sr):
            for sj,(c0,fc) in enumerate(sc):
                if sj<3: continue
                for rr,wr in ((r0,1-fr),(r0+1,fr)):
                    for cc_,wc in ((c0,1-fc),(c0+1,fc)):
                        if cc_>0:
                            ci.append(rr*NC+cc_); cw.append(wr*wc*1.6); cs.append(si*len(sc)+sj)
        self.SCI=np.array(ci); self.SCW=np.array(cw); self.SCS=np.array(cs)
        self.ROT_OV={}; self.TRANS_OV={}
        w0,_,_=CAPE.world("idle_default_masc",0.5)
        P0=np.array([w0[8+r*8+c][:3,3] for r in range(NR) for c in range(NC)],float).reshape(NR,NC,3)
        cons=[]
        def add(a,b,k): cons.append((a,b,np.linalg.norm(P0[a]-P0[b]),k))
        for r in range(NR):
            for c in range(NC):
                if r+1<NR: add((r,c),(r+1,c),1.0)
                if c+1<NC: add((r,c),(r,c+1),1.0)
                if r+1<NR and c+1<NC: add((r,c),(r+1,c+1),0.5); add((r+1,c),(r,c+1),0.5)
                if r+2<NR: add((r,c),(r+2,c),0.15)
                if c+2<NC: add((r,c),(r,c+2),0.15)
        self.CA=np.array([a[0]*NC+a[1] for a,b,r,k in cons]); self.CB=np.array([b[0]*NC+b[1] for a,b,r,k in cons])
        self.CREST=np.array([r for a,b,r,k in cons]); self.CK=np.array([k for a,b,r,k in cons])
        self.CW=np.where(self.CA%NC==0,0.0,1.0); self.CW2=np.where(self.CB%NC==0,0.0,1.0)
    def samples(self,P):
        if not hasattr(self,"MR"):
            self.MR=np.zeros((len(self.SR),NR)); self.MC=np.zeros((len(self.SC),NC))
            for i,(r0,fr) in enumerate(self.SR): self.MR[i,r0]+=1-fr; self.MR[i,r0+1]+=fr
            for i,(c0,fc) in enumerate(self.SC): self.MC[i,c0]+=1-fc; self.MC[i,c0+1]+=fc
        return np.einsum("ir,rcd,jc->ijd",self.MR,P,self.MC)
    def reset(self,world):
        self.P=np.array([world[8+r*8+c][:3,3] for r in range(NR) for c in range(NC)],float).reshape(NR,NC,3)
        self.V=np.zeros_like(self.P)
    def step(self,anchors,world,dt):
        P,V=self.P,self.V; sub=6; h=dt/sub; self.t+=dt
        segs=[(world[a][:3,3],world[b][:3,3],rad) for a,b,rad in CAPS]
        for _ in range(sub):
            V[:,:,1]-=9.8*h; V*=0.992; V[:,:,2]+=(0.14+0.08*math.sin(self.t*1.7))*h  # arena air current, labelled
            Pn=P+V*h; Pn[:,0]=anchors
            for it in range(28):
                flat=Pn.reshape(-1,3); d=flat[self.CB]-flat[self.CA]
                L=np.linalg.norm(d,axis=1)+1e-9
                diff=((L-self.CREST)/L*self.CK)[:,None]*d
                tot=self.CW+self.CW2; tot=np.where(tot==0,1,tot)
                corr=np.zeros_like(flat)
                np.add.at(corr,self.CA,diff*(self.CW/tot)[:,None])
                np.add.at(corr,self.CB,-diff*(self.CW2/tot)[:,None])
                Pn=(flat+corr*0.42).reshape(NR,NC,3)
                for a,b,rad in segs:
                    ab=b-a; tt=np.clip(((Pn-a)@ab)/(ab@ab+1e-9),0,1)
                    closest=a+tt[...,None]*ab; d=Pn-closest
                    dist=np.linalg.norm(d,axis=2)+1e-9
                    pen=rad+0.030-dist; m=(pen>0); m[:,0]=False  # skin+cloth thickness margin
                    if m.any(): Pn[m]+=(d[m]/dist[m][:,None])*pen[m][:,None]
                if it%9==8:
                    flat=Pn.reshape(-1,3); D=flat[:,None,:]-flat[None,:,:]
                    dist=np.linalg.norm(D,axis=2)+1e-9
                    ri=np.arange(len(flat))//NC; ci=np.arange(len(flat))%NC
                    neigh=(np.abs(ri[:,None]-ri[None,:])<=1)&(np.abs(ci[:,None]-ci[None,:])<=1)
                    m=(dist<0.04)&~neigh; m[:,::NC]=False
                    push=np.where(m[...,None],D/dist[...,None]*(0.04-dist)[...,None]*0.5,0).sum(axis=1)
                    Pn=(flat+push).reshape(NR,NC,3)
                if it%7==6:  # surface-sample collision, correction distributed to cell corners
                    S=self.samples(Pn)
                    A=np.array([a for a,b,r in segs]); B=np.array([b for a,b,r in segs])
                    RAD=np.array([r for a,b,r in segs])
                    AB=B-A
                    tt=np.clip(np.einsum("sijd,sd->sij",S[None]-A[:,None,None],AB)/(np.sum(AB*AB,axis=1)[:,None,None]+1e-9),0,1)
                    closest=A[:,None,None]+tt[...,None]*AB[:,None,None]
                    d=S[None]-closest; dist=np.linalg.norm(d,axis=3)+1e-9
                    pen=np.maximum(RAD[:,None,None]+0.026-dist,0.0); pen[:,:,:3]=0.0
                    corr=np.sum((d/dist[...,None])*pen[...,None],axis=0)
                    flat=Pn.reshape(-1,3)
                    np.add.at(flat,self.SCI,corr.reshape(-1,3)[self.SCS]*self.SCW[:,None])
                    Pn=flat.reshape(NR,NC,3)
                Pn[:,0]=anchors; Pn[:,:,1]=np.maximum(Pn[:,:,1],0.02)
            V=(Pn-P)/h
            sp=np.linalg.norm(V,axis=2,keepdims=True); V*=np.minimum(1.0,6.0/np.maximum(sp,1e-9)); P=Pn
        self.P,self.V=P,V
        pen_max=0; pen_leg=0; S=self.samples(P); spen=0; spen_leg=0
        for k,(a,b,rad) in enumerate(segs):
            ab=b-a; tt=np.clip(((P-a)@ab)/(ab@ab+1e-9),0,1); closest=a+tt[...,None]*ab
            dist=np.linalg.norm(P-closest,axis=2)
            v=float(np.max(rad-dist[:,1:])); pen_max=max(pen_max,v)
            if k>=N_BODY_CAPS: pen_leg=max(pen_leg,v)
            tt=np.clip(((S-a)@ab)/(ab@ab+1e-9),0,1); closest=a+tt[...,None]*ab
            dist=np.linalg.norm(S-closest,axis=2)
            v=float(np.max(rad-dist[:,3:])); spen=max(spen,v)
            if k>=N_BODY_CAPS: spen_leg=max(spen_leg,v)
        self.gate["max_pen_leg"]=max(self.gate["max_pen_leg"],pen_leg)
        self.gate["max_pen_surface"]=max(self.gate["max_pen_surface"],spen)
        self.gate["max_pen_surface_leg"]=max(self.gate["max_pen_surface_leg"],spen_leg)
        flat=P.reshape(-1,3)
        stretch=float(np.max(np.abs(np.linalg.norm(flat[self.CB]-flat[self.CA],axis=1)-self.CREST)[self.CK==1.0]/self.CREST[self.CK==1.0]))
        self.gate["max_pen"]=max(self.gate["max_pen"],pen_max)
        self.gate["max_stretch"]=max(self.gate["max_stretch"],stretch)
        self.gate["frames"]+=1
    def apply(self,world):
        self.ROT_OV.clear(); self.TRANS_OV.clear()
        inv=np.linalg.inv(world[136])
        for r in range(NR):
            for c in range(NC):
                node=8+r*8+c
                self.TRANS_OV[node]=(inv@np.append(self.P[r,c],1))[:3]
                self.ROT_OV[node]=np.array(CAPE.g["nodes"][node].get("rotation",[0,0,0,1]),float)
C=Cloth()

# camera (gapC arena camera)
FOCAL, CAMY, DIST = 690.0, 1.58, 5.35  # scale-restore framing, world scale exact 1.0
def project(pts, camx):
    d = DIST - pts[:,2]
    return np.stack([320+(pts[:,0]-camx)/d*FOCAL, 180+(CAMY-pts[:,1])/d*FOCAL, d], axis=1)

KEY = np.array([-.42,.74,.62]); KEY /= np.linalg.norm(KEY)
FILL = np.array([.55,.35,.65]); FILL /= np.linalg.norm(FILL)
def tris_of(skinned, yaw_deg, offset, camx, tint=(1,1,1), scale=1.0, y_min=None, lean_deg=0.0, rim_on=True):
    yaw = math.radians(yaw_deg)
    Rm = np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]], np.float32)
    out = []
    for sp, sn, m in skinned:
        p = (sp@Rm.T)*scale; n = sn@Rm.T
        if lean_deg:
            la=math.radians(lean_deg); Lz=np.array([[math.cos(la),-math.sin(la),0],[math.sin(la),math.cos(la),0],[0,0,1]],np.float32)
            p=p@Lz.T; n=n@Lz.T
        p = p + np.array(offset, np.float32)
        light = .36+.62*np.clip(n@KEY,0,None)+.20*np.clip(n@FILL,0,None)+.06*n[:,1]
        edge = np.clip((np.abs(n[:,2])-.035)/.285,0,1); edge = 1-edge*edge*(3-2*edge)
        rim = edge*.30*(.35+.65*np.clip(n@np.array([.35,.45,-.82])/1.0,0,None)) if rim_on else edge*0.0
        col = np.clip(m["alb"]*light[:,None]*np.array(tint,np.float32)
                      + np.array([.75,.45,1.0],np.float32)*rim[:,None], 0, 1)
        if "Cape" in m.get("name","") and "Body" not in m["name"]:
            sheen=np.clip(n@KEY,0,None)**2
            col=np.clip(col+np.array([.16,.10,.30],np.float32)*sheen[:,None]
                        +np.array([.05,.03,.10],np.float32),0,1)
        pr = project(p, camx)
        tv = np.concatenate([pr, col*255], axis=1).astype(np.float32)
        idx = m["idx"]
        if y_min is not None:  # crowd upper body: tris fully above bind y_min
            keep = m.get("upper_keep")
            if keep is None:
                tri = idx.reshape(-1,3)
                keep = np.all(m["pos"][tri][:, :, 1] > y_min, axis=1)
                m["upper_keep"] = keep
            idx = idx.reshape(-1,3)[keep].ravel()
        out.append(tv[idx].reshape(-1,18))
    return out

# ---- UNIQUE rigged crowd: 6 distinct held rigs, skinned LOD instances ----
# Sources (held in workspace, exact paths in report): Pantera classic_V6,
# Adri-served, Pond bikini, Tobi/Mirko hero, Kiriko tattooed, Daree fixed.
# Each: vertex-cluster LOD of its own skinned mesh (upper body), 8 pose
# variants (held clips where the rig has them; authored arm/lean joint
# rotations, labelled, where it does not), normalised to 1.68 m. Instances
# varied: source, pose phase, tint, scale, yaw, lean, bob. Not billboards,
# not one mesh repeated.
CROWD_SOURCES=[
 ("Pantera","~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb",["neutral","t3_block","intro_b","intro_a"]),
 ("Adri","~/workspace/3d-show-ep1/models/Adri-served.glb",["AUTHORED_idle_60","AdriIdle"]),
 ("Pond","~/workspace/3d-show-casting/pond-bikini/work/pond-bikini.glb",[]),
 ("Tobi","~/workspace/3d-show-casting/tobi-fix/tobi-hero.glb",[]),
 ("Kiriko","~/workspace/3d-show-casting/ryusan-megami-fix/kiriko-tattooed.glb",["KirikoIdle"]),
 ("Daree","~/workspace/3d-show-casting/daree-fix/work/Daree-fixed.glb",[]),
]
class CrowdChar:
    """Tolerant GLB loader for crowd LOD: multi-skin, quantized, no-material,
    COLOR_0, stride. Cluster-reduces each primitive on load."""
    def __init__(self,path,keep_clips):
        d=open(os.path.expanduser(path),"rb").read()
        ln=struct.unpack("<I",d[12:16])[0]; self.g=json.loads(d[20:20+ln])
        off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]; self.BIN=d[off+8:off+8+bln]
        g=self.g; self.parent={}
        for i,n in enumerate(g["nodes"]):
            for c in n.get("children",[]): self.parent[c]=i
        node_of={}
        for ni,n in enumerate(g["nodes"]):
            if "mesh" in n: node_of.setdefault(n["mesh"],ni)
        self.tex_cache={}
        self.prims=[]  # (mesh_dict_lod, skin_index)
        for mi,m in enumerate(g["meshes"]):
            ni=node_of.get(mi,-1); skin_i=g["nodes"][ni].get("skin",0) if ni>=0 else 0
            for pr in m["primitives"]:
                at=pr["attributes"]
                if "JOINTS_0" not in at or "indices" not in pr: continue
                pos=self.acc(at["POSITION"])
                if len(pos)>30000: continue  # hair-card shells (Kiriko) skipped, body kept
                nrm=self.acc(at["NORMAL"]) if "NORMAL" in at else np.tile([0,0,1.0],(len(pos),1)).astype(np.float32)
                joints=self.acc(at["JOINTS_0"]).astype(int); wts=self.acc(at["WEIGHTS_0"])
                idx=self.acc(pr["indices"]).astype(int).ravel()
                alb=self.albedo(pr,at,len(pos))
                lod=self.cluster(pos,nrm,alb,joints,wts,idx)
                if lod is not None: self.prims.append((lod,skin_i))
        self.skins=[]
        for sk in g.get("skins",[]):
            ibm=self.acc(sk["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
            self.skins.append((sk["joints"],ibm))
        self.clips={}
        for a in g.get("animations",[]):
            if keep_clips and a["name"] not in keep_clips: continue
            chan={}
            for c in a["channels"]:
                s=a["samplers"][c["sampler"]]
                chan[(c["target"]["node"],c["target"]["path"])]=(self.acc(s["input"]).ravel(),self.acc(s["output"]))
            self.clips[a["name"]]=(chan,float(max((v[0][-1] for v in chan.values()),default=0)))
        self.BIN=b""
    def acc(self,i):
        g=self.g;a=g["accessors"][i]
        dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1",5120:"i1",5122:"i2"}[a["componentType"]]
        n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
        if "bufferView" in a:
            bv=g["bufferViews"][a["bufferView"]]; stride=bv.get("byteStride")
            if stride and stride!=np.dtype(dt).itemsize*n:
                raw=np.frombuffer(self.BIN,dtype=np.uint8,count=stride*a["count"],
                    offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],stride)
                v=raw[:,:np.dtype(dt).itemsize*n].copy().view(dt).reshape(a["count"],n).astype(np.float32)
            else:
                v=np.frombuffer(self.BIN,dtype=dt,count=a["count"]*n,
                    offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(np.float32)
        else: v=np.zeros((a["count"],n),np.float32)
        if a.get("normalized"):
            v=v/(127 if dt=="i1" else 32767 if dt=="i2" else 255 if dt=="u1" else 65535)
        if "sparse" in a:
            sp=a["sparse"];ibv=g["bufferViews"][sp["indices"]["bufferView"]]
            idx=np.frombuffer(self.BIN,dtype={5123:"u2",5125:"u4",5121:"u1"}[sp["indices"]["componentType"]],
                count=sp["count"],offset=ibv.get("byteOffset",0)+sp["indices"].get("byteOffset",0))
            vbv=g["bufferViews"][sp["values"]["bufferView"]]
            v[idx]=np.frombuffer(self.BIN,dtype=dt,count=sp["count"]*n,
                offset=vbv.get("byteOffset",0)+sp["values"].get("byteOffset",0)).reshape(sp["count"],n)
        return v
    def albedo(self,pr,at,nv):
        alb=np.ones((nv,3),np.float32)*0.75
        mi=pr.get("material")
        if mi is not None and mi < len(self.g.get("materials",[])):
            pbr=self.g["materials"][mi].get("pbrMetallicRoughness",{})
            if "baseColorTexture" in pbr and "TEXCOORD_0" in at:
                ti=pbr["baseColorTexture"]["index"]
                if ti not in self.tex_cache:
                    texdef=self.g["textures"][ti]; src=texdef.get("source")
                    if src is None:
                        for ext in texdef.get("extensions",{}).values(): src=ext.get("source",src)
                    im=self.g["images"][src] if src is not None else {}
                    if "bufferView" in im:
                        bv=self.g["bufferViews"][im["bufferView"]]
                        raw=self.BIN[bv.get("byteOffset",0):bv.get("byteOffset",0)+bv["byteLength"]]
                        img=Image.open(io.BytesIO(raw)).convert("RGB"); img.thumbnail((256,256))
                        self.tex_cache[ti]=np.asarray(img)
                    else: self.tex_cache[ti]=None
                tex=self.tex_cache[ti]
                if tex is not None:
                    uv=self.acc(at["TEXCOORD_0"]); th,tw=tex.shape[:2]
                    u=(uv[:,0]%1*(tw-1)).astype(int); v=(uv[:,1]%1*(th-1)).astype(int)
                    alb=tex[v,u].astype(np.float32)/255
            elif "baseColorFactor" in pbr:
                alb=np.tile(np.array(pbr["baseColorFactor"][:3],np.float32),(nv,1))
        if "COLOR_0" in at:
            col=self.acc(at["COLOR_0"])[:,:3]
            if col.max()>1.01: col=col/255
            alb=np.clip(alb*np.maximum(col,0.15),0,1)
        return alb
    @staticmethod
    def cluster(pos,nrm,alb,joints,wts,idx):
        diag=float(np.linalg.norm(pos.max(0)-pos.min(0))) or 1.0
        cell=diag/8.5  # crowd LOD coarser for render speed, same held rigs
        key=np.round(pos/cell).astype(np.int64)
        seen={}; rep=[]
        for i,k in enumerate(map(tuple,key)):
            if k not in seen: seen[k]=len(rep); rep.append(i)
        remap=np.array([seen[tuple(k)] for k in key]); rep=np.array(rep)
        tri=remap[idx].reshape(-1,3)
        keep=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])
        tri=tri[keep]
        if len(tri)==0: return None
        return dict(name="crowd_lod",node=-1,pos=pos[rep],nrm=nrm[rep],alb=alb[rep],
                    joints=joints[rep],wts=wts[rep],idx=tri.ravel(),targets=[],tex=None)
    def sample(self,chan,node,path,t,default):
        if (node,path) not in chan: return np.array(default,float)
        times,vals=chan[(node,path)]
        if len(times)==1: return vals[0].astype(float)
        t=min(max(t,times[0]),times[-1])
        i=min(max(np.searchsorted(times,t),1),len(times)-1)
        if times[i]==times[i-1]: return vals[i-1].astype(float)
        u=(t-times[i-1])/(times[i]-times[i-1])
        if path=="rotation":
            a,b=vals[i-1].astype(float),vals[i].astype(float)
            if np.dot(a,b)<0: b=-b
            qq=a*(1-u)+b*u; return qq/max(np.linalg.norm(qq),1e-9)
        return (vals[i-1]*(1-u)+vals[i]*u).astype(float)
    def world(self,clip=None,t=0.0,extra_rot=None):
        chan,dur=self.clips[clip] if clip in self.clips else ({},0)
        if dur>0: t=t%dur
        local=[]
        for i,n in enumerate(self.g["nodes"]):
            if "matrix" in n and (i,"translation") not in chan and not (extra_rot and i in extra_rot):
                local.append(np.array(n["matrix"],float).reshape(4,4).T); continue
            tr=self.sample(chan,i,"translation",t,n.get("translation",[0,0,0]))
            ro=self.sample(chan,i,"rotation",t,n.get("rotation",[0,0,0,1]))
            sc=self.sample(chan,i,"scale",t,n.get("scale",[1,1,1]))
            if extra_rot and i in extra_rot: ro=qmul(ro,extra_rot[i])
            M=np.eye(4); M[:3,:3]=FullChar.quat_m(ro)*sc; M[:3,3]=tr; local.append(M)
        world=[None]*len(local)
        def Wd(i):
            if world[i] is None:
                world[i]=Wd(self.parent[i])@local[i] if i in self.parent else local[i]
            return world[i]
        return [Wd(i) for i in range(len(local))]
    def skin_lod(self,world):
        out=[]
        skinm={}
        for m,si in self.prims:
            if si not in skinm:
                joints,ibm=self.skins[si]
                skinm[si]=np.stack([world[joints[j]]@ibm[j] for j in range(len(joints))]).astype(np.float32)
            sm=skinm[si]; pos=m["pos"]
            sp=np.einsum("vk,vkij,vj->vi",m["wts"],sm[m["joints"]][:,:,:3,:3],pos) \
              +np.einsum("vk,vki->vi",m["wts"],sm[m["joints"]][:,:,:3,3])
            sn=np.einsum("vk,vkij,vj->vi",m["wts"],sm[m["joints"]][:,:,:3,:3],m["nrm"])
            sn/=np.maximum(np.linalg.norm(sn,axis=1,keepdims=True),1e-9)
            out.append((sp,sn,m))
        return out
    def arm_nodes(self):
        names={ (n.get("name") or ""):i for i,n in enumerate(self.g["nodes"])}
        found=[]
        for cand in ("DEF-upper_arm.L","DEF-upper_arm.R","upper_arm.L","upper_arm.R",
                     "LeftArm","RightArm","shoulder.L","shoulder.R","DEF-shoulder.L","DEF-shoulder.R"):
            if cand in names: found.append((cand,names[cand]))
        return found

CROWD_POSES=[]; CROWD_INFO={}
def build_crowd():
    if CROWD_POSES: return
    for name,path,clips in CROWD_SOURCES:
        ch=CrowdChar(path,clips)
        bind=ch.skin_lod(ch.world())
        allp=np.concatenate([sp for sp,sn,m in bind])
        lo,hi=np.percentile(allp,0.5,axis=0),np.percentile(allp,99.5,axis=0)
        height=max(hi[1]-lo[1],1e-6); scale=1.68/height
        cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2
        y_cut=lo[1]+0.40*height
        poses=[]
        arms=ch.arm_nodes()
        for v in range(8):
            if ch.clips:
                clip=list(ch.clips)[v%len(ch.clips)]; dur=ch.clips[clip][1]
                world=ch.world(clip,dur*(0.12+0.76*((v//max(1,len(ch.clips)))%4)/3 if dur else 0))
            else:
                extra={}
                for cand,ni in arms:
                    side=1 if (cand.endswith(".L") or cand.startswith("Left")) else -1
                    raise_deg=[0,28,55,18,70,40,12,62][v] if side>0 else [24,0,48,66,16,58,38,8][v]
                    extra[ni]=qmul(q(2,side*raise_deg),q(0,-10-6*(v%3)))
                world=ch.world(extra_rot=extra)
            sk=ch.skin_lod(world); norm=[]
            for sp,sn,m in sk:
                p=(sp-np.array([cx,lo[1],cz],np.float32))*scale
                tri=m["idx"].reshape(-1,3)
                keep=np.all(sp[tri][:,:,1]>y_cut,axis=1)
                if keep.sum()==0: continue
                mm=dict(m); mm["idx"]=tri[keep].ravel(); mm.pop("upper_keep",None)
                norm.append((p,sn,mm))
            poses.append(norm)
        tris=sum(len(mm["idx"])//3 for sp,sn,mm in poses[0])
        CROWD_POSES.append(poses)
        CROWD_INFO[name]={"path":path,"lod_tris_upper":int(tris),"pose_variants":8,
            "clips_used":sorted(ch.clips) or "authored arm/lean joint rotations (labelled)",
            "arm_nodes":[a for a,_ in arms],"bind_height_m":round(float(height),3)}
        print("crowd source",name,"lod tris",tris,"clips",sorted(ch.clips),"arms",arms,flush=True)
CROWD_TINTS=[(1.05,0.9,0.8),(0.8,0.95,1.1),(0.9,1.05,0.85),(1.1,1.0,0.75),
             (0.95,0.85,1.1),(0.85,1.0,1.0),(1.1,0.85,0.9),(0.9,0.9,1.05)]
def crowd_placements():
    pl=[]
    for row in range(5):
        for i in range(15):
            pl.append(((i*7+row*3)%6,(i+row*2)%8,-6.3+i*0.9+((row%2)*0.45),
                       0.05+row*0.38,-4.4-row*0.55,0,row,i))
    for side in (-1,1):
        for row in range(3):
            for i in range(4):
                pl.append(((i*5+row*2+(0 if side<0 else 3))%6,(i*3+row)%8,
                           side*(4.9+row*0.75),-0.05+row*0.45,-2.6+i*1.05,side,row,i))
    return pl
def crowd_tris(t,camx):
    build_crowd(); out=[]; phase=int(t*4)
    for src,var,x,y,z,side,row,i in crowd_placements():
        surge=1.0+(1.9*math.exp(-(t-9.2)*1.1) if t>9.2 else 0.0)  # crowd reaction wave
        bob=abs(math.sin(t*4.2*surge+i*1.31+row*2.0+src-x*0.35))*0.055*surge
        sk=CROWD_POSES[src][(var+phase)%8]
        jitter=((i*37+row*17+src*11)%13)/12.0
        scale=0.54+0.09*jitter  # crowd smaller than fighters at restored framing
        bright=0.58+0.26*(((i*23+row*7+src*5)%11)/10.0)
        tint=tuple(v*bright for v in CROWD_TINTS[(i+row*3+src)%8])
        yaw=(10*math.sin(i*2.3+row+src)) if side==0 else -side*78+9*math.sin(i*1.7+row)
        lean=5*math.sin(t*2.1+i*1.9+row+src*0.7)
        out+=tris_of(sk,yaw,(x,y+bob+0.20,z),camx,tint=tint,scale=scale,lean_deg=lean,rim_on=False)
    return out,len(crowd_placements())

# ---- spring ropes in 3D (all 4 sides x 3 levels) ----
class RopeSide:
    """Real rope math: static catenary sag under self weight + transverse
    tension wave equation on 33 nodes/level, turnbuckle end springs.
    mu=0.55 kg/m, T=850 N, c=sqrt(T/mu)=39.3 m/s, CFL substeps,
    viscous damping gamma=1.8/s, end spring k=4200 N/m per turnbuckle."""
    MU=0.55; TENSION=850.0; GAMMA=1.8; K_TB=4200.0; N=33
    def __init__(self,length):
        self.L=length; self.dx=length/(self.N-1)
        self.c=math.sqrt(self.TENSION/self.MU)
        self.a_cat=self.TENSION/(self.MU*9.81)
        self.sag_max=self.a_cat*(math.cosh(length/(2*self.a_cat))-1)
        self.d=np.zeros((3,self.N)); self.v=np.zeros((3,self.N))
        self.dy=np.zeros((3,self.N)); self.vy=np.zeros((3,self.N))
    def catenary(self,u):  # exact catenary, 0 at posts, -sag_max centre
        x=(u-0.5)*self.L
        return self.a_cat*(math.cosh(x/self.a_cat)-math.cosh(self.L/(2*self.a_cat)))
    def impulse(self,amt,centre=0.5):
        x=np.linspace(0,1,self.N)
        g=np.exp(-((x-centre)/0.20)**2)[None,:]*np.array([0.45,0.75,1.0])[:,None]
        self.v+=amt*g; self.vy+=amt*0.35*g
    def _wave(self,d,v,h):
        lap=np.zeros_like(d)
        lap[:,1:-1]=(d[:,:-2]-2*d[:,1:-1]+d[:,2:])/self.dx**2
        lap[:,0]=(d[:,1]-d[:,0])/self.dx**2; lap[:,-1]=(d[:,-2]-d[:,-1])/self.dx**2
        acc=self.c**2*lap-self.GAMMA*v
        m_node=self.MU*self.dx  # turnbuckle spring on end nodes
        acc[:,0]-=(self.K_TB/m_node)*d[:,0]; acc[:,-1]-=(self.K_TB/m_node)*d[:,-1]
        v=v+acc*h; d=d+v*h
        return d,v
    def step(self,dt):
        sub=max(1,int(math.ceil(dt/(0.45*self.dx/self.c)))); h=dt/sub
        for _ in range(sub):
            self.d,self.v=self._wave(self.d,self.v,h)
            self.dy,self.vy=self._wave(self.dy,self.vy,h)
        return float(np.max(np.abs(self.d)))
ROPES = {"front":RopeSide(7.2),"back":RopeSide(7.2),"left":RopeSide(4.6),"right":RopeSide(4.6)}
ROPE_PARAMS={"mu_kg_m":0.55,"tension_N":850.0,"wave_speed_m_s":round(math.sqrt(850/0.55),2),"gamma_per_s":1.8,"turnbuckle_k_N_m":4200.0,"nodes_per_level":33,"sag_front_m":round(ROPES["front"].sag_max,4),"sag_side_m":round(ROPES["side"].sag_max,4) if "side" in ROPES else round(ROPES["left"].sag_max,4)}
ROPE_COLS = [(230,60,70),(240,240,245),(70,120,240)]
gate = {"min_spacing_m": 99.0, "max_rope_deflect_m": 0.0, "ring_clamp_events": 0,
        "min_facing_dot_cape": 99.0, "min_facing_dot_pantera": 99.0, "max_rope_vertical_m":0.0, "max_mat_depress_m":0.0, "rope_params":ROPE_PARAMS,
        "shoulder_travel_m_max": 0.0, "clavicle_travel_m_max": 0.0, "crowd_instances": 0, "frames": 0}

FONT5={"W":["10001","10001","10001","10101","11011","10001","10001"],
"E":["11111","10000","10000","11110","10000","10000","11111"],
"S":["01111","10000","10000","01110","00001","00001","11110"],
"T":["11111","00100","00100","00100","00100","00100","00100"],
"R":["11110","10001","10001","11110","10100","10010","10001"],
"N":["10001","11001","10101","10011","10001","10001","10001"],
"H":["10001","10001","10001","11111","10001","10001","10001"],
"A":["01110","10001","10001","11111","10001","10001","10001"],
"G":["01110","10001","10000","10111","10001","10001","01110"],
"O":["01110","10001","10001","10001","10001","10001","01110"],
"D":["11100","10010","10001","10001","10001","10010","11100"],
"M":["10001","11011","10101","10101","10001","10001","10001"],
"L":["10000","10000","10000","10000","10000","10000","11111"],
"C":["01110","10001","10000","10000","10000","10001","01110"],
" ":["00000"]*7,"*":["00000","10101","01110","10101","00000","00000","00000"]}
def text_mask(text):
    rows=[""]*7
    for ch in text:
        g=FONT5.get(ch,FONT5[" "])
        for r in range(7): rows[r]+=g[r]+"0"
    return rows
MAT={"cx":-1.0,"panx":1.0,"dc":0.012,"dp":0.012}  # mat spring depressions (m)
def arena_tris(t, camx):
    tris = []
    G._box(tris,-9,9,-1.4,-0.55,-4,5,(26,24,44))
    G._box(tris,-3.6,3.6,-0.55,0,-2.3,2.3,(52,46,84))
    # canvas create-a-show texture: woven cells, scuffs, spot pool, logo
    # ring/bar, WESTERN HEART lettering, mat spring depression under fighters
    mask=text_mask("WESTERN HEART"); mw=len(mask[0])
    for ix in range(48):
        for iz in range(32):
            x0=-3.6+ix*0.15; z0=-2.3+iz*0.14375; cxm,czm=x0+0.075,z0+0.072
            r=math.hypot(cxm/3.4,czm/2.1); pool=max(0.0,1.0-r*r)
            scuff=((ix*31+iz*17)%23==0)*14+((ix*13+iz*29)%31==0)*10
            base=112+int(58*pool)+((ix+iz)%2)*6-scuff
            col=(base,base-8,base+28)
            if abs(math.hypot(cxm,czm)-0.95)<0.055: col=(205,158,88)
            if abs(cxm)<0.045 and abs(czm)<0.62: col=(178,134,76)
            # lettering band front of centre (readable from camera)
            if -2.55<cxm<2.55 and 0.62<czm<1.18:
                tx=int((cxm+2.55)/5.1*mw); ty=int((czm-0.62)/0.56*7)
                if 0<=tx<mw and 0<=ty<7 and mask[6-ty][tx]=="1": col=(150,96,52)
            dep=MAT["dc"]*math.exp(-(((cxm-MAT["cx"])/0.55)**2+((czm-0.1)/0.55)**2))\
               +MAT["dp"]*math.exp(-(((cxm-MAT["panx"])/0.55)**2+((czm+0.15)/0.55)**2))
            y=0.01-dep
            G._quad(tris,[(x0,y,z0+0.14375),(x0+0.15,y,z0+0.14375),(x0+0.15,y,z0),(x0,y,z0)],col)
    # apron skirt create-a-show: WESTERN HEART gold lettering, stripe, base AO
    amask=text_mask("WESTERN HEART"); amw=len(amask[0])
    for seg in range(96):
        x0=-3.6+seg*0.075
        for row in range(8):
            y0=-0.52+row*0.0625
            col=(46,32,82) if (seg//8)%2 else (60,40,100)
            if row==0: col=tuple(int(v*0.55) for v in col)  # ground AO
            tx=int(seg/96*amw); ty=row-1
            if 0<=ty<7 and amask[6-ty][tx]=="1": col=(255,205,96)
            if row==7: col=(255,196,80)
            G._quad(tris,[(x0,y0,2.31),(x0+0.075,y0,2.31),(x0+0.075,y0+0.0625,2.31),(x0,y0+0.0625,2.31)],col)
    for side in (-1,1):
        for seg in range(8):
            z0=-2.3+seg*0.575; x=side*3.61
            col=(40,28,70) if seg%2 else (52,34,88)
            G._quad(tris,[(x,-0.52,z0),(x,-0.52,z0+0.575),(x,-0.02,z0+0.575),(x,-0.02,z0)],col)
    # steel steps at back-left corner + barricade with posts (front/sides)
    for st in range(3):
        G._box(tris,-4.5+st*0.28,-3.7+st*0.28,-0.55+st*0.18,-0.37+st*0.18,1.7,2.25,(96,100,118))
    for bx in range(-8,9):
        G._box(tris,bx*0.55-0.03,bx*0.55+0.03,-0.55,0.12,3.15,3.21,(70,74,96))
    G._box(tris,-4.6,4.6,0.08,0.16,3.14,3.22,(120,126,152))
    G._box(tris,-4.6,4.6,-0.28,-0.20,3.14,3.22,(96,100,128))
    for seg in range(16):  # barricade top pads, alternating show colours
        x0=-4.6+seg*0.575
        G._box(tris,x0,x0+0.575,0.16,0.30,3.10,3.26,(120,44,88) if seg%2 else (44,52,120))
    for seg in range(8):  # sponsor boards on barricade face
        x0=-4.4+seg*1.1
        G._quad(tris,[(x0,-0.42,3.23),(x0+1.0,-0.42,3.23),(x0+1.0,-0.05,3.23),(x0,-0.05,3.23)],
                (232,228,240) if seg%2 else (255,205,96))
        G._quad(tris,[(x0+0.08,-0.30,3.24),(x0+0.92,-0.30,3.24),(x0+0.92,-0.18,3.24),(x0+0.08,-0.18,3.24)],(40,30,80))
    for px in (-3.6,3.6):
        for pz in (-2.3,2.3):
            # post flex from adjacent rope end displacement (turnbuckle load)
            fx=(ROPES["left" if px<0 else "right"].d[2,0 if pz<0 else -1])*(1 if px>0 else -1)*0.35
            fz=(ROPES["front" if pz>0 else "back"].d[2,0 if px<0 else -1])*(1 if pz>0 else -1)*0.35
            G._box(tris,px-0.09+fx*0.3,px+0.09+fx*0.3,0,0.7,pz-0.09+fz*0.3,pz+0.09+fz*0.3,(40,38,62))
            G._box(tris,px-0.09+fx,px+0.09+fx,0.7,1.35,pz-0.09+fz,pz+0.09+fz,(48,46,72))
            G._box(tris,px-0.16+fx,px+0.16+fx,1.28,1.45,pz-0.16+fz,pz+0.16+fz,(255,196,80))
            for li,ry in enumerate((0.5,0.82,1.14)):  # turnbuckle pads + straps + buckle
                G._box(tris,px-0.15+fx,px+0.15+fx,ry-0.12,ry+0.12,pz-0.15+fz,pz+0.15+fz,ROPE_COLS[li])
                G._box(tris,px-0.17+fx,px+0.17+fx,ry-0.035,ry+0.035,pz-0.17+fz,pz+0.17+fz,(24,22,36))
                G._box(tris,px-0.05+fx,px+0.05+fx,ry-0.05,ry+0.05,pz+(0.16 if pz>0 else -0.20)+fz,pz+(0.20 if pz>0 else -0.16)+fz,(210,214,226))
    for row in range(8):
        z=-3.4-row*0.62; y=0.35+row*0.42
        G._box(tris,-8.5,8.5,y-0.42,y,z-0.62,z,(34+row*3,30+row*2,58+row*4))
        if row<6:  # individual seat backs in the crowd tiers
            for si_ in range(18):
                sx=-7.65+si_*0.9+((row%2)*0.45)
                G._box(tris,sx-0.30,sx+0.30,y-0.05,y+0.30,z-0.55,z-0.42,
                       [(58,34,56),(38,42,72),(66,48,34),(34,58,52)][(si_*7+row*3)%4])
    # LED ribbon: scrolling WESTERN HEART * GOD MOLECULE lettering
    lmask=text_mask("WESTERN HEART * GOD MOLECULE * "); lmw=len(lmask[0])
    scroll=int(t*14)
    for seg in range(128):
        x0=-5.76+seg*0.09
        for row in range(7):
            y0=3.28+row*0.046
            ph=0.5+0.5*math.sin(t*2.2+seg*0.22)
            col=(int(40+40*ph),int(26+26*ph),int(80+60*(1-ph)))
            tx=(seg+scroll)%lmw
            if lmask[6-row][tx]=="1": col=(255,224,150)
            G._quad(tris,[(x0,y0,-7.6),(x0+0.09,y0,-7.6),(x0+0.09,y0+0.046,-7.6),(x0,y0+0.046,-7.6)],col)
    # crowd phone lights twinkle + held sign boards (reaction surge after hit)
    surge=1.0+(1.8*math.exp(-(t-9.2)*1.1) if t>9.2 else 0.0)
    for k in range(44):
        px_=-7.4+((k*37)%100)/100*14.8; py_=0.75+((k*23)%5)*0.42; pz_=-4.1-((k*23)%5)*0.62
        tw=0.5+0.5*math.sin(t*3.1+k*2.39)
        if tw>0.55:
            c=int(150+105*tw)
            G._quad(tris,[(px_-0.035,py_,pz_),(px_+0.035,py_,pz_),(px_+0.035,py_+0.07,pz_),(px_-0.035,py_+0.07,pz_)],(c,c,int(c*0.92)))
    for k,(sx,sy,sz,sc_) in enumerate([(-4.6,1.55,-4.9,(240,220,120)),(3.9,1.9,-5.5,(150,210,255)),
                                       (-1.8,2.3,-6.1,(255,170,200)),(5.6,1.2,-4.3,(190,255,190))]):
        bob=abs(math.sin(t*4.2*surge+k*1.7))*0.07*surge
        G._quad(tris,[(sx-0.26,sy+bob,sz),(sx+0.26,sy+bob,sz),(sx+0.26,sy+0.22+bob,sz),(sx-0.26,sy+0.22+bob,sz)],sc_)
        G._quad(tris,[(sx-0.18,sy+0.08+bob,sz+0.01),(sx+0.18,sy+0.08+bob,sz+0.01),(sx+0.18,sy+0.14+bob,sz+0.01),(sx-0.18,sy+0.14+bob,sz+0.01)],(52,42,92))
    for side in (-1,1):
        for row in range(5):
            x=side*(4.6+row*0.7); y=0.2+row*0.45
            G._box(tris,min(x,x+side*0.7),max(x,x+side*0.7),y-0.45,y,-3.4,2.6,(36,32,60))
    G._box(tris,-9,9,3.6,6.2,-8.6,-8.2,(22,18,48))
    G._quad(tris,[(-3.4,4.15,-8.15),(3.4,4.15,-8.15),(3.4,5.35,-8.15),(-3.4,5.35,-8.15)],(58,34,92))
    G._box(tris,-4.6,4.6,3.85,4.0,-2.9,-2.75,(30,30,44))
    G._box(tris,-4.6,4.6,3.55,3.66,-2.9,-2.75,(26,26,40))
    for tx_ in range(9):  # truss diagonals
        x0=-4.4+tx_*1.1
        G._quad(tris,[(x0,3.58,-2.82),(x0+0.09,3.58,-2.82),(x0+1.0,3.97,-2.82),(x0+0.91,3.97,-2.82)],(52,54,76))
    for lx in (-3.6,-1.8,0,1.8,3.6):
        G._box(tris,lx-0.14,lx+0.14,3.62,3.86,-2.92,-2.72,(255,240,200))
    # ropes: 33 nodes, exact catenary sag + wave displacement, tape wraps at ends
    for li, ry in enumerate((0.5,0.82,1.14)):
        col = ROPE_COLS[li]
        for side, (a, b, nrm) in {
            "front": ((-3.6,ry,2.3),(3.6,ry,2.3),(0,0,1)),
            "back":  ((-3.6,ry,-2.3),(3.6,ry,-2.3),(0,0,-1)),
            "left":  ((-3.6,ry,-2.3),(-3.6,ry,2.3),(-1,0,0)),
            "right": ((3.6,ry,-2.3),(3.6,ry,2.3),(1,0,0))}.items():
            d = ROPES[side].d[li]; dy = ROPES[side].dy[li]; pts = []
            for i in range(33):
                u = i/32
                sag = ROPES[side].catenary(u)
                pts.append(tuple(lerp(a[k],b[k],u) + nrm[k]*d[i] + ((sag+dy[i]) if k==1 else 0)
                                 for k in range(3)))
            for i in range(32):
                p0, p1 = pts[i], pts[i+1]; th = 0.015
                tape = i<2 or i>29
                cc_ = (238,238,242) if tape else tuple(int(v*(0.66 if side=="front" else 0.95)) for v in col)
                G._box(tris, min(p0[0],p1[0])-th, max(p0[0],p1[0])+th,
                       min(p0[1],p1[1])-th, max(p0[1],p1[1])+th,
                       min(p0[2],p1[2])-th, max(p0[2],p1[2])+th, cc_)
    arr = []
    for a,b,c,col in tris:
        vs = []
        for (x,y,z) in (a,b,c):
            dd = DIST-z; vs += [320+(x-camx)/dd*FOCAL, 180+(CAMY-y)/dd*FOCAL, dd, col[0],col[1],col[2]]
        arr.append(vs)
    return [np.array(arr, np.float32)]

def choreo(t):
    # gapC chunk02 beats compressed 18s to 12s; arms-down substitutions labelled in report
    if t<2:    return ("idle_default_masc",t,-1.25,212,"intro_a",t,1.25,332)
    if t<3.5:  u=smooth((t-2)/1.5); return ("stance_jojo_point_r7",t-2,-1.25,222,"t3_dash_fwd",(t-2)*0.5,lerp(1.25,0.72,u),308)
    if t<4.5:  u=smooth((t-3.5)/1.0); return ("idle_default_masc",t-3.5,lerp(-1.25,-1.45,u),215,"t3_light",t-3.5,0.72,312)
    if t<6:    u=smooth((t-4.5)/1.5); return ("walk_default_masc",t-4.5,lerp(-1.45,-0.85,u),242,"t3_block",t-4.5,0.72,318)
    if t<7:    u=smooth((t-6)/1.0); return ("idle_default_masc",t-6,lerp(-0.85,-1.15,u),218,"t3_medium",t-6,0.72,312)
    if t<8.5:  u=smooth((t-7)/1.5); return ("walk_default_masc",t-7,lerp(-1.15,-0.55,u),240,"t3_sidestep_a",t-7,lerp(0.72,1.05,u),322)
    if t<10:   u=smooth((t-8.5)/1.5); kb=smooth(max(0,(t-9.2)/0.6))
    if t<10:   return ("stance_jojo_point_r7",t-8.5,lerp(-0.55,-1.05,kb),222,"t3_heavy",(t-8.5)*0.55,lerp(1.05,0.78,u),308)
    if t<11:   return ("wave_r7",t-10,-1.05,180,"win_a",t-10,1.05,0)
    return ("idle_default_masc",t,-1.05,212,"neutral",t,1.05,332)

def girdle_extra(clip, t):
    """Authored corrective (labelled): clavicle/helper follow a fraction of the
    arm local rotation delta from rest; spine lean + neck counter from arm
    elevation asymmetry. Returns extra_rot, extra_scale, travel probe nodes."""
    chan, dur = CAPE.clips[clip]; tt = t % dur if dur else t
    extra, escale, elev = {}, {}, {}
    for side, (sh, hp, arm) in {"L":(113,112,111), "R":(135,134,133)}.items():
        rest = np.array(CAPE.g["nodes"][arm].get("rotation",[0,0,0,1]), float)
        cur = CAPE.sample(chan, arm, "rotation", tt, rest)
        delta = qmul(cur, np.array([-rest[0],-rest[1],-rest[2],rest[3]]))
        extra[sh] = qpow(delta, 0.18); extra[hp] = qpow(delta, 0.12)
        ang = 2*math.acos(min(1, abs(delta[3])))
        elev[side] = math.degrees(ang)
        lift = min(1.0, ang/2.6)
        escale[hp] = [1+0.08*lift, 1+0.05*lift, 1+0.08*lift]
    lean = max(-4.0, min(4.0, (elev["R"]-elev["L"])*0.03))
    extra[136] = q(2, lean); extra[116] = q(2, -lean*0.7)
    return extra, escale

_hits = set(); _last_clip = [None]; _mat_v=[0.0,0.0]
_yy,_xx=np.mgrid[0:360,0:640]; VIG=(1-0.34*np.clip(((_xx-320)/380)**2+((_yy-180)/260)**2-0.55,0,1))[...,None]
STATES=None
def frame(t, girdle=True, fi=None, use_state=False, render=True):
    cc, ct, cx, cy, pc, pt, panx, py = choreo(t)
    # ring physics: clamp inside ropes, spacing gate (world metres)
    for v in (cx, panx):
        if abs(v) > 2.9: gate["ring_clamp_events"] += 1
    cx = min(2.9, max(-2.9, cx)); panx = min(2.9, max(-2.9, panx))
    if panx-cx < 1.05:
        mid = (panx+cx)/2; cx, panx = mid-0.525, mid+0.525
    gate["min_spacing_m"] = min(gate["min_spacing_m"], panx-cx)
    if t < 10:  # fight beats only; wave/win face crowd by canon
        fc = np.array([-math.sin(math.radians(cy)), -math.cos(math.radians(cy))])
        fp = np.array([math.sin(math.radians(py)), math.cos(math.radians(py))])
        gate["min_facing_dot_cape"] = min(gate["min_facing_dot_cape"], float(fc[0]))
        gate["min_facing_dot_pantera"] = min(gate["min_facing_dot_pantera"], float(-fp[0]))
    MAT["cx"],MAT["panx"]=cx,panx
    if use_state:
        for k in ROPES:
            ROPES[k].d = STATES["rope_"+k][fi].copy(); ROPES[k].dy = STATES["rope_dy_"+k][fi].copy()
        MAT["dc"],MAT["dp"]=float(STATES["mat"][fi][0]),float(STATES["mat"][fi][1])
    else:
        for ht,amps in ((4.0,{"front":0.7}),(6.5,{"front":0.55,"right":0.5}),
                        (9.2,{"front":2.4,"back":1.2,"left":1.5})):
            if t>=ht and ht not in _hits:
                _hits.add(ht)
                for k,a in amps.items(): ROPES[k].impulse(a,0.38)
        for r in ROPES.values():
            gate["max_rope_deflect_m"] = max(gate["max_rope_deflect_m"], r.step(1/FPS))
            gate["max_rope_vertical_m"] = max(gate["max_rope_vertical_m"], float(np.max(np.abs(r.dy))))
        # mat spring (k=180/s^2, damping 9/s) under each fighter, hit spike on Pantera side
        for idx,key,tgt in ((0,"dc",0.014),(1,"dp",0.014+(0.05 if 9.2<=t<9.45 else 0.0))):
            acc=180*(tgt-MAT[key])-9*_mat_v[idx]; _mat_v[idx]+=acc/FPS; MAT[key]+=_mat_v[idx]/FPS
        gate["max_mat_depress_m"]=max(gate["max_mat_depress_m"],MAT["dc"],MAT["dp"])
    # cloth state (sequential; precomputed by simulate mode for parallel render)
    extra, escale = girdle_extra(cc, ct) if girdle else ({}, {})
    world0, _, _ = CAPE.world(cc, ct, extra_rot=extra, extra_scale=escale)
    if use_state:
        C.P = STATES["cloth_P"][fi].copy(); C.V = np.zeros_like(C.P)
    else:
        _last_clip[0] = cc
        anchors = np.array([world0[8+r*8][:3,3] for r in range(11)])
        if C.P is None: C.reset(world0)
        # anchor rate limit: clip-change anchor jumps spread over frames
        # instead of resetting the cloth (lane B reset caused stretch spikes)
        cur = C.P[:,0].copy(); delta = anchors-cur
        dl = np.linalg.norm(delta,axis=1,keepdims=True)
        anchors = cur + delta*np.minimum(1.0, 0.10/np.maximum(dl,1e-9))
        C.step(anchors, world0, 1/FPS)
    C.apply(world0)
    if not render:
        gate["frames"] += 1
        return None
    camx = 0.38*math.sin(t*0.55)+(0.03*math.exp(-(t-9.2)*6)*math.sin((t-9.2)*70) if t>9.2 else 0.0)
    all_tris = arena_tris(t, camx)
    ctris, ncr = crowd_tris(t, camx); gate["crowd_instances"] = ncr
    all_tris += ctris
    # Pantera full mesh
    psk, _ = PAN.skin(pc, pt)
    all_tris += tris_of(psk, py, (panx, 0, -0.15), camx, tint=(1.02,0.98,1.05))
    # Cape full mesh + girdle corrective + XPBD cloth collision (state above)
    blink = max(0, 1-abs((t % 2.7)-0.12)/0.12) if (t % 2.7) < 0.24 else 0
    csk, world = CAPE.skin(cc, ct, extra_rot={**extra, **C.ROT_OV},
                           extra_trans=dict(C.TRANS_OV), extra_scale=escale,
                           morph_ov={142: [blink, blink]})
    if girdle:
        w_plain, _, _ = CAPE.world(cc, ct)
        for node in (112, 134):
            gate["shoulder_travel_m_max"] = max(gate["shoulder_travel_m_max"],
                float(np.linalg.norm(world[node][:3,3]-w_plain[node][:3,3])))
        for node in (113, 135):
            gate["clavicle_travel_m_max"] = max(gate["clavicle_travel_m_max"],
                float(np.linalg.norm(world[node][:3,3]-w_plain[node][:3,3])))
    all_tris += tris_of(csk, cy, (cx, 0, 0.1), camx, tint=(1.0,1.0,1.0))
    T = np.concatenate(all_tris).astype(np.float32)
    hdr = np.array([W, H, len(T)], dtype=np.int32)
    out = subprocess.run([RASTER], input=hdr.tobytes()+T.tobytes(), capture_output=True).stdout
    fig = np.frombuffer(out, np.uint8).reshape(H, W, 3)
    bg = np.zeros((H, W, 3), np.uint8)
    for yy in range(H):
        u = yy/H; bg[yy, :] = [int(10+16*u), int(7+9*u), int(28+26*u)]
    mask = fig.sum(2) > 0; bg[mask] = fig[mask]; bg=(bg*VIG).astype(np.uint8)
    im = Image.fromarray(bg).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    txt = "WESTERN HEART"; f = font(25); bb = d.textbbox((0,0), txt, font=f)
    d.rectangle([((W-(bb[2]-bb[0]))/2-8,12),((W+(bb[2]-bb[0]))/2+8,48)],fill=(12,10,34,190))
    d.text(((W-(bb[2]-bb[0]))/2, 16), txt, font=f, fill=(255,214,140,255))
    ov = Image.new("RGBA", (W,H), (0,0,0,0)); od = ImageDraw.Draw(ov, "RGBA")
    for fx_,fz_,fw in ((cx,0.1,86),(panx,-0.15,74)):  # contact shadows
        pr=project(np.array([[fx_,0.0,fz_]],float),camx)[0]
        od.ellipse([pr[0]-fw/2,pr[1]-9,pr[0]+fw/2,pr[1]+11],fill=(8,6,20,105))
    if 9.2<=t<9.55:  # hit flash at contact
        a=int(120*(1-(t-9.2)/0.35)); pr=project(np.array([[panx-0.35,1.05,-0.1]],float),camx)[0]
        od.ellipse([pr[0]-46,pr[1]-46,pr[0]+46,pr[1]+46],fill=(255,236,190,a))
    for sx, ph in [(110,0),(320,2.1),(530,4.2)]:
        tx = 320+math.sin(t*0.7+ph)*170
        od.polygon([(sx,52),(tx-58,318),(tx+58,318)], fill=(255,226,160,26))
    im.alpha_composite(ov)
    if t < 3.0:  # Mars leaves them to fight: ship departure, exact gapC beat
        u = smooth(t/3.0)
        paste_ship(im, lerp(90,260,u), lerp(72,-40,u), 105, u)
    if 11.0 <= t <= 12.0:
        a = smooth((t-11)/0.5)
        ov = Image.new("RGBA", (W,H), (0,0,0,0)); od = ImageDraw.Draw(ov)
        f = font(40); bb = od.textbbox((0,0), "God Molecule", font=f)
        od.text(((W-(bb[2]-bb[0]))/2, H-66), "God Molecule", font=f, fill=(255,240,214,int(255*a)))
        im.alpha_composite(ov)
    gate["frames"] += 1
    return im

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        t0 = time.time()
        for i in range(24): frame(i/FPS)
        print("warm 24f", round(time.time()-t0,1), "s", flush=True)
        ims = []
        for t in (1.0, 3.0, 5.2, 9.6, 10.5, 11.5):
            s = time.time(); im = frame(t)
            im.convert("RGB").save(os.path.join(WORK, f"after-{t}.jpg"), quality=92)
            ims.append(im); print("still", t, round(time.time()-s,1), "s", flush=True)
        sheet = Image.new("RGB", (W*2, H*3))
        for i, im in enumerate(ims): sheet.paste(im.convert("RGB"), ((i%2)*W, (i//2)*H))
        sheet.save(os.path.join(WORK, "after-sheet.jpg"), quality=90)
        print("GATE cloth", C.gate, "scene", gate)
        json.dump({"cloth": C.gate, "scene": gate, "cape_tris": CAPE.tris,
                   "pantera_tris": PAN.tris}, open(os.path.join(WORK,"gate-stills.json"),"w"), indent=1)
    elif mode == "simulate":
        nf = int(DUR*FPS); Ps = []; t0=time.time(); ropes = {k: [] for k in ROPES}; ropes_dy={k: [] for k in ROPES}; mats=[]
        for i in range(nf):
            frame(i/FPS, fi=i, render=False)
            if i%48==0: print("sim",i,round(time.time()-t0,1),"stretch",round(C.gate["max_stretch"],3),"pen",round(C.gate["max_pen"],4),flush=True)
            Ps.append(C.P.copy()); mats.append([MAT["dc"],MAT["dp"]])
            for k in ROPES: ropes[k].append(ROPES[k].d.copy()); ropes_dy[k].append(ROPES[k].dy.copy())
        np.savez_compressed(os.path.join(WORK, "states.npz"), cloth_P=np.array(Ps), mat=np.array(mats),
                            **{"rope_"+k: np.array(v) for k, v in ropes.items()},
                            **{"rope_dy_"+k: np.array(v) for k, v in ropes_dy.items()})
        build_crowd()
        from collections import Counter
        counts=Counter(CROWD_SOURCES[p_[0]][0] for p_ in crowd_placements())
        json.dump({"cloth": C.gate, "scene": gate, "cape_tris": CAPE.tris,
                   "pantera_tris": PAN.tris, "crowd_sources": CROWD_INFO,
                   "crowd_instances_by_source": dict(counts)},
                  open(os.path.join(WORK, "gate.json"), "w"), indent=1)
        print("SIMULATE DONE cloth", C.gate, "scene", gate, flush=True)
    elif mode == "crowdtest":
        build_crowd(); print("CROWD_INFO",json.dumps(CROWD_INFO,indent=1),flush=True)
        STATES=np.load(os.path.join(WORK,"states.npz")); globals()["STATES"]=STATES
        for t in (1.0,5.2,9.6):
            im=frame(t,fi=int(t*FPS),use_state=True); im.convert("RGB").save(os.path.join(WORK,f"after-{t}.jpg"),quality=92)
            print("still",t,flush=True)
        print("GATE scene",gate,flush=True)
    elif mode == "gate":
        STATES=np.load(os.path.join(WORK,"states.npz")); globals()["STATES"]=STATES
        max_pen=0.0; max_stretch=0.0; max_pen_leg=0.0; max_pen_surf=0.0; max_pen_surf_leg=0.0
        for i in range(int(DUR*FPS)):
            t=i/FPS; cc,ct,cx,cy,pc,pt,panx,py=choreo(t)
            extra,escale=girdle_extra(cc,ct)
            world0,_,_=CAPE.world(cc,ct,extra_rot=extra,extra_scale=escale)
            P=STATES["cloth_P"][i]
            S=C.samples(P)
            for k,(a,b,rad) in enumerate(CAPS):
                av,bv=world0[a][:3,3],world0[b][:3,3]; ab=bv-av
                tt=np.clip(((P-av)@ab)/(ab@ab+1e-9),0,1); closest=av+tt[...,None]*ab
                dist=np.linalg.norm(P-closest,axis=2)
                v=float(np.max(rad-dist[:,1:])); max_pen=max(max_pen,v)
                if k>=N_BODY_CAPS: max_pen_leg=max(max_pen_leg,v)
                tt=np.clip(((S-av)@ab)/(ab@ab+1e-9),0,1); closest=av+tt[...,None]*ab
                dist=np.linalg.norm(S-closest,axis=2)
                v=float(np.max(rad-dist[:,3:])); max_pen_surf=max(max_pen_surf,v)
                if k>=N_BODY_CAPS: max_pen_surf_leg=max(max_pen_surf_leg,v)
            flat=P.reshape(-1,3)
            st=np.abs(np.linalg.norm(flat[C.CB]-flat[C.CA],axis=1)-C.CREST)[C.CK==1.0]/C.CREST[C.CK==1.0]
            max_stretch=max(max_stretch,float(np.max(st)))
            gate["max_rope_deflect_m"]=max(gate["max_rope_deflect_m"],
                max(float(np.max(np.abs(STATES["rope_"+k][i]))) for k in ROPES))
            gate["max_rope_vertical_m"]=max(gate["max_rope_vertical_m"],
                max(float(np.max(np.abs(STATES["rope_dy_"+k][i]))) for k in ROPES))
            gate["max_mat_depress_m"]=max(gate["max_mat_depress_m"],float(np.max(STATES["mat"][i])))
            w_plain,_,_=CAPE.world(cc,ct)
            for node in (112,134):
                gate["shoulder_travel_m_max"]=max(gate["shoulder_travel_m_max"],float(np.linalg.norm(world0[node][:3,3]-w_plain[node][:3,3])))
            for node in (113,135):
                gate["clavicle_travel_m_max"]=max(gate["clavicle_travel_m_max"],float(np.linalg.norm(world0[node][:3,3]-w_plain[node][:3,3])))
            frame(t,fi=i,use_state=True,render=False)
        build_crowd()
        from collections import Counter
        counts=Counter(CROWD_SOURCES[p_[0]][0] for p_ in crowd_placements())
        gate["crowd_instances"]=len(crowd_placements())
        out={"cloth":{"max_pen":max_pen,"max_pen_leg":max_pen_leg,"max_pen_surface":max_pen_surf,"max_pen_surface_leg":max_pen_surf_leg,"surface_samples":C.gate["surface_samples"],"capsules_body":N_BODY_CAPS,"capsules_leg":len(LEG_CAPS),"max_stretch":max_stretch,"frames":int(DUR*FPS)},
             "scene":gate,"cape_tris":CAPE.tris,"pantera_tris":PAN.tris,
             "crowd_sources":CROWD_INFO,"crowd_instances_by_source":dict(counts)}
        json.dump(out,open(os.path.join(WORK,"gate.json"),"w"),indent=1)
        print("GATE",json.dumps(out,indent=1),flush=True)
    elif mode == "frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        STATES = np.load(os.path.join(WORK, "states.npz"))
        globals()["STATES"] = STATES
        step=int(sys.argv[4]) if len(sys.argv)>4 else 1
        for i in range(a, b, step):
            p = os.path.join(WORK, "frames", f"f{i:04d}.png")
            if os.path.exists(p): continue
            im = frame(i/FPS, fi=i, use_state=True); im.convert("RGB").save(p)
            if i % 24 == 0: print("frame", i, flush=True)
        print("DONE", a, b, flush=True)
