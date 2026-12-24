"""Wave-2 proof: graded Jones (Spawn variant GLB, walk_clean_r6_clothsim)
walking lounge->lot. Shading mirrors spawn/game/jones.js + light.js
constants read from grade.json (dumped from the shipped light.js).
Background: night() sky gradient + floor, amber->purple by lotMix.
Not a procedural stand-in: real round-8 Tripo Jones, skinned, textured,
cape basis morphs applied."""
import json, math, os, struct, subprocess, io
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

BASE = os.path.expanduser("~/workspace/spawn-quality-wave2")
G = json.load(open(f"{BASE}/grade.json")); GRADE, RIG = G["GRADE"], G["RIG"]
d = open(os.path.expanduser("~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb"), "rb").read()
ln = struct.unpack("<I", d[12:16])[0]; g = json.loads(d[20:20+ln])
off = 20+ln; bln = struct.unpack("<I", d[off:off+4])[0]; BIN = d[off+8:off+8+bln]

def acc(i):
    a = g["accessors"][i]
    dt = {5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
    n = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
    if "bufferView" in a:
        bv = g["bufferViews"][a["bufferView"]]
        v = np.frombuffer(BIN, dtype=dt, count=a["count"]*n,
            offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(np.float64)
    else:
        v = np.zeros((a["count"],n))
    if "sparse" in a:
        s = a["sparse"]; ibv = g["bufferViews"][s["indices"]["bufferView"]]
        idx = np.frombuffer(BIN, dtype={5123:"u2",5125:"u4",5121:"u1"}[s["indices"]["componentType"]],
            count=s["count"], offset=ibv.get("byteOffset",0)+s["indices"].get("byteOffset",0))
        vbv = g["bufferViews"][s["values"]["bufferView"]]
        val = np.frombuffer(BIN, dtype=dt, count=s["count"]*n,
            offset=vbv.get("byteOffset",0)+s["values"].get("byteOffset",0)).reshape(s["count"],n)
        v[idx] = val
    return v

def tex_img(ti):
    im = g["images"][g["textures"][ti]["source"]]; bv = g["bufferViews"][im["bufferView"]]
    raw = BIN[bv.get("byteOffset",0):bv.get("byteOffset",0)+bv["byteLength"]]
    return np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")).astype(np.float64)/255

MESHES = []
for mi, m in enumerate(g["meshes"]):
    pr = m["primitives"][0]; at = pr["attributes"]
    mat = g["materials"][pr["material"]]; pbr = mat.get("pbrMetallicRoughness", {})
    MESHES.append(dict(name=m["name"], pos=acc(at["POSITION"]), nrm=acc(at["NORMAL"]),
        uv=acc(at["TEXCOORD_0"]), joints=acc(at["JOINTS_0"]).astype(int),
        wts=acc(at["WEIGHTS_0"]), idx=acc(pr["indices"]).astype(int).ravel(),
        targets=[acc(t["POSITION"]) for t in pr.get("targets", [])],
        tex=tex_img(pbr["baseColorTexture"]["index"]) if "baseColorTexture" in pbr
            else np.array(pbr.get("baseColorFactor",[1,1,1,1])[:3])))
IBM = acc(g["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
JOINTS = g["skins"][0]["joints"]
CLIP=None
EXTRA_ROT={}; EXTRA_TRANS={}; MORPH_OVERRIDE={}; XOFF=0.0; SCALE=250.0
def qmul(a,b):
 x1,y1,z1,w1=a; x2,y2,z2,w2=b
 return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def set_clip(name):
    global CLIP,CHAN,T_END
    CLIP=[a for a in g["animations"] if a["name"]==name][0]
    CHAN={}
    for c in CLIP["channels"]:
        s=CLIP["samplers"][c["sampler"]]
        CHAN[(c["target"]["node"],c["target"]["path"])]=(acc(s["input"]).ravel(),acc(s["output"]),s.get("interpolation","LINEAR"))
    T_END=max(v[0][-1] for v in CHAN.values())
    return T_END

def sample(node, path, t, default):
    if (node,path) not in CHAN: return default
    times, vals, interp = CHAN[(node,path)]
    if path == "weights": vals = vals.reshape(len(times), -1)
    i = np.searchsorted(times, t); i = min(max(i,1), len(times)-1)
    if interp == "STEP" or times[i]==times[i-1]: return vals[i-1]
    u = (t-times[i-1])/(times[i]-times[i-1])
    if path == "rotation":
        a,b = vals[i-1], vals[i]
        if np.dot(a,b) < 0: b = -b
        q = a*(1-u)+b*u; return q/np.linalg.norm(q)
    return vals[i-1]*(1-u)+vals[i]*u

def quat_m(q):
    x,y,z,w = q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])

def node_world(t):
    local = []
    for i,n in enumerate(g["nodes"]):
        tr = sample(i,"translation",t,np.array(n.get("translation",[0,0,0]),float))
        ro = sample(i,"rotation",t,np.array(n.get("rotation",[0,0,0,1]),float))
        sc = sample(i,"scale",t,np.array(n.get("scale",[1,1,1]),float))
        if i in EXTRA_ROT: ro=qmul(ro,EXTRA_ROT[i])
        if i in EXTRA_TRANS: tr=tr+EXTRA_TRANS[i]
        M = np.eye(4); M[:3,:3] = quat_m(ro)*sc; M[:3,3] = tr; local.append(M)
    parent = {}
    for i,n in enumerate(g["nodes"]):
        for c in n.get("children",[]): parent[c] = i
    world = [None]*len(local)
    def W(i):
        if world[i] is None:
            world[i] = W(parent[i])@local[i] if i in parent else local[i]
        return world[i]
    return [W(i) for i in range(len(local))]

W_, H_ = 960, 540
def frame(t, lot, yaw_deg):
    world = node_world(t)
    skin = np.stack([world[JOINTS[j]]@IBM[j] for j in range(len(JOINTS))])
    yaw = math.radians(yaw_deg)
    R = np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]])
    key = np.array([-.42,.74,.62]); key/=np.linalg.norm(key)
    fill = np.array([.55,.35,.65]); fill/=np.linalg.norm(fill)
    rimd = np.array([.35,.45,-.82]); rimd/=np.linalg.norm(rimd)
    ks = RIG["key"][0]*(1-lot)+RIG["key"][1]*lot
    rs = RIG["rim"][0]*(1-lot)+RIG["rim"][1]*lot
    key_tint = np.array(GRADE["keyAmber"]["color"])*.55+.45
    rim_col = np.array([1,.46,.085])*(1-lot*.65)+np.array(GRADE["rimPurple"]["color"])*(lot*.65)
    tint = np.array(GRADE["amberTint"])*(1-lot)+np.array(GRADE["purpleTint"])*lot
    tris = []
    for mi, m in enumerate(MESHES):
        pos = m["pos"].copy()
        node = 140+mi
        if m["targets"]:
            w = sample(node,"weights",t,np.zeros(len(m["targets"])))
            if node in MORPH_OVERRIDE: w=np.array(MORPH_OVERRIDE[node],float)
            if "tstack" not in m: m["tstack"] = np.stack(m["targets"])
            pos = pos + np.tensordot(w, m["tstack"], axes=1)
        M = skin[m["joints"]]                      # V x 4 x 4 x 4
        sp = np.einsum("vk,vkij,vj->vi", m["wts"], M[:,:,:3,:3], pos) + \
             np.einsum("vk,vki->vi", m["wts"], M[:,:,:3,3])
        sn = np.einsum("vk,vkij,vj->vi", m["wts"], M[:,:,:3,:3], m["nrm"])
        sn /= np.maximum(np.linalg.norm(sn,axis=1,keepdims=True),1e-9)
        sp = sp@R.T; sn = sn@R.T
        if isinstance(m["tex"], np.ndarray) and m["tex"].ndim == 3:
            th, tw = m["tex"].shape[:2]
            u = (m["uv"][:,0]%1*(tw-1)).astype(int); v = (m["uv"][:,1]%1*(th-1)).astype(int)
            alb = m["tex"][v,u]
        else:
            alb = np.tile(m["tex"], (len(pos),1))
        light = .30+.55*ks*np.clip(sn@key,0,None)+.18*np.clip(sn@fill,0,None)+.08*sn[:,1]
        # scene lamps follow.js spawns (lamplight in game): amber lounge
        # lamp front-left, purple streetlight front-right in the lot
        lamp_dir = np.array([-.5,.6,.8]); lamp_dir/=np.linalg.norm(lamp_dir)
        lamp_col = np.array(GRADE["keyAmber"]["color"])*(1-lot)+np.array(GRADE["rimPurple"]["color"])*lot
        lamp = .75*np.clip(sn@lamp_dir,0,None)
        edge = 1-np.clip((np.abs(sn[:,2])-.035)/.285,0,1); edge = edge*edge*(3-2*edge); edge = 1-edge
        # smoothstep(.035,.32,|nz|) inverted, as jones.js
        s01 = np.clip((np.abs(sn[:,2])-.035)/.285,0,1); edge = 1-s01*s01*(3-2*s01)
        rim_amt = edge*(.20+.30*rs)*(.35+.65*np.clip(sn@rimd,0,None))
        col = alb*(light[:,None]*key_tint + lamp[:,None]*lamp_col) + rim_col*rim_amt[:,None]
        col = col*tint*GRADE["exposure"]
        col = np.where(col<=.8, col, col*((1+.6*np.exp((.8-np.maximum(col.max(1,keepdims=True),1e-6))/.1))/
                        (np.maximum(col.max(1,keepdims=True),1e-6)+np.maximum(col.max(1,keepdims=True),1e-6)*np.exp((.8-np.maximum(col.max(1,keepdims=True),1e-6))/.1))))
        sx = W_/2+XOFF + sp[:,0]*SCALE; sy = H_-70 - sp[:,1]*SCALE; dep = -sp[:,2]
        tv = np.stack([sx,sy,dep,col[:,0]*255,col[:,1]*255,col[:,2]*255],axis=1).astype(np.float32)
        tris.append(tv[m["idx"]].reshape(-1,18))
    T = np.concatenate(tris).astype(np.float32)
    # background: night() gradient, lot color amber->purple pick
    lot_col = np.array([1,.46,.085])*(1-lot)+np.array([.49,.055,1])*lot
    ys = np.linspace(0,1,H_)[:,None]
    top = np.array([.003,.005,.022]); hor = .145*lot_col+np.array([.012,.009,.04])
    bg = (hor*(1-ys)+top*ys)
    bg = np.repeat(bg[:,None,:],W_,axis=1)
    floor = np.array([.05,.03,.02])*(1-lot)+np.array([.03,.02,.06])*lot
    bg[H_-70:] = floor*(1-np.linspace(0,.5,70)[:,None,None])
    img = Image.fromarray(np.clip(bg*tint*GRADE["exposure"]*255,0,255).astype(np.uint8))
    sh = Image.new("RGBA",(W_,H_),(0,0,0,0))
    ImageDraw.Draw(sh).ellipse([W_/2-150,H_-92,W_/2+150,H_-48],fill=(0,0,0,120))
    img = Image.alpha_composite(img.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(14)))
    hdr = np.array([W_,H_,len(T)],dtype=np.int32)
    out = subprocess.run([f"{BASE}/raster"],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
    fig = np.frombuffer(out,np.uint8).reshape(H_,W_,3)
    mask = fig.sum(2) > 0
    base = np.asarray(img.convert("RGB")).copy(); base[mask] = fig[mask]
    return Image.fromarray(base), mask

