import json,math,os,struct,subprocess,sys,time,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=640,360,15
RASTER=os.path.expanduser("~/workspace/spawn-quality-wave2/raster")
MUSIC=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
OUT=os.path.expanduser("~/workspace/your_files")
WORK=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-quality2"))
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FONT,s)
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u


def decimate_mesh(m,cell=0.022):
    pos=m["pos"].astype(np.float64)
    key=np.floor(pos/cell).astype(np.int64)
    # hash key to single int64 via unique rows
    uniq,inv=np.unique(key,axis=0,return_inverse=True)
    n=len(uniq); cnt=np.bincount(inv).astype(np.float64)
    def mean(a):
        out=np.zeros((n,a.shape[1]),np.float64)
        np.add.at(out,inv,a.astype(np.float64))
        return (out/cnt[:,None]).astype(np.float32)
    first=np.full(n,len(pos),np.int64)
    np.minimum.at(first,inv,np.arange(len(pos)))
    idx=inv[m["idx"]].reshape(-1,3)
    keep=(idx[:,0]!=idx[:,1])&(idx[:,1]!=idx[:,2])&(idx[:,0]!=idx[:,2])
    idx=idx[keep].ravel()
    out=dict(m)
    out["pos"]=mean(pos); out["nrm"]=mean(m["nrm"])
    nn=np.linalg.norm(out["nrm"],axis=1,keepdims=True); out["nrm"]=out["nrm"]/np.maximum(nn,1e-9)
    out["uv"]=m["uv"][first]; out["joints"]=m["joints"][first]; out["wts"]=m["wts"][first]
    out["idx"]=idx.astype(np.int64)
    out["targets"]=[mean(t) for t in m["targets"]]
    out.pop("alb",None); out.pop("tstack",None)
    print("decimate",len(pos),"->",n,"verts tris",len(m["idx"])//3,"->",len(idx)//3,flush=True)
    return out

class Char:
    def __init__(self,path):
        d=open(os.path.expanduser(path),"rb").read()
        ln=struct.unpack("<I",d[12:16])[0]; self.g=json.loads(d[20:20+ln])
        off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]; self.BIN=d[off+8:off+8+bln]
        g=self.g; self.meshes=[]
        node_of={}
        for ni,n in enumerate(g["nodes"]):
            if "mesh" in n: node_of.setdefault(n["mesh"],ni)
        for mi,m in enumerate(g["meshes"]):
            for pr in m["primitives"]:
                at=pr["attributes"]; mat=g["materials"][pr["material"]]
                pbr=mat.get("pbrMetallicRoughness",{})
                tex=None
                if "baseColorTexture" in pbr: tex=self.tex_img(pbr["baseColorTexture"]["index"])
                else: tex=np.array(pbr.get("baseColorFactor",[1,1,1,1])[:3],float)
                self.meshes.append(dict(node=node_of.get(mi,-1),pos=self.acc(at["POSITION"]),
                    nrm=self.acc(at["NORMAL"]),uv=self.acc(at["TEXCOORD_0"]),
                    joints=self.acc(at["JOINTS_0"]).astype(int),wts=self.acc(at["WEIGHTS_0"]),
                    idx=self.acc(pr["indices"]).astype(int).ravel(),
                    targets=[self.acc(t["POSITION"]) for t in pr.get("targets",[])],tex=tex))
        self.meshes=[decimate_mesh(m) if len(m["pos"])>15000 else m for m in self.meshes]
        self.ibm=self.acc(g["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
        self.joints=g["skins"][0]["joints"]
        allpos=np.concatenate([m["pos"] for m in self.meshes])
        self.miny=float(np.percentile(allpos[:,1],0.1)); self.maxy=float(np.percentile(allpos[:,1],99.9))
        self.height=max(0.1,self.maxy-self.miny)
        self.clips={}
        for a in g.get("animations",[]):
            chan={}
            for c in a["channels"]:
                s=a["samplers"][c["sampler"]]
                chan[(c["target"]["node"],c["target"]["path"])]=(self.acc(s["input"]).ravel(),self.acc(s["output"]),s.get("interpolation","LINEAR"))
            dur=max((v[0][-1] for v in chan.values()),default=0)
            self.clips[a["name"]]=(chan,float(dur))
        self.BIN=b""
        print(path,"meshes",len(self.meshes),"height",round(self.height,3),"miny",round(self.miny,3),flush=True)
    def acc(self,i):
        g=self.g; a=g["accessors"][i]
        dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
        n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
        if "bufferView" in a:
            bv=g["bufferViews"][a["bufferView"]]
            v=np.frombuffer(self.BIN,dtype=dt,count=a["count"]*n,
                offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(np.float32)
        else: v=np.zeros((a["count"],n))
        if "sparse" in a:
            s=a["sparse"]; ibv=g["bufferViews"][s["indices"]["bufferView"]]
            idx=np.frombuffer(self.BIN,dtype={5123:"u2",5125:"u4",5121:"u1"}[s["indices"]["componentType"]],
                count=s["count"],offset=ibv.get("byteOffset",0)+s["indices"].get("byteOffset",0))
            vbv=g["bufferViews"][s["values"]["bufferView"]]
            val=np.frombuffer(self.BIN,dtype=dt,count=s["count"]*n,
                offset=vbv.get("byteOffset",0)+s["values"].get("byteOffset",0)).reshape(s["count"],n)
            v[idx]=val
        return v
    def tex_img(self,ti):
        g=self.g; im=g["images"][g["textures"][ti]["source"]]; bv=g["bufferViews"][im["bufferView"]]
        raw=self.BIN[bv.get("byteOffset",0):bv.get("byteOffset",0)+bv["byteLength"]]
        im=Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((512,512)); return np.asarray(im)
    def dur(self,name): return self.clips[name][1]
    def sample(self,chan,node,path,t,default):
        if (node,path) not in chan: return default
        times,vals,interp=chan[(node,path)]
        if path=="weights": vals=vals.reshape(len(times),-1)
        if len(times)==1: return vals[0]
        t=min(max(t,times[0]),times[-1])
        i=np.searchsorted(times,t); i=min(max(i,1),len(times)-1)
        if interp=="STEP" or times[i]==times[i-1]: return vals[i-1]
        u=(t-times[i-1])/(times[i]-times[i-1])
        if path=="rotation":
            a,b=vals[i-1],vals[i]
            if np.dot(a,b)<0: b=-b
            q=a*(1-u)+b*u; return q/max(np.linalg.norm(q),1e-9)
        return vals[i-1]*(1-u)+vals[i]*u
    @staticmethod
    def qmul(a,b):
        x1,y1,z1,w1=a; x2,y2,z2,w2=b
        return np.array([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,
                         w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2])
    @staticmethod
    def quat_m(q):
        x,y,z,w=q
        return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                         [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                         [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def sprite(self,clip,t,yaw_deg,cx,floor_y,px_h,extra_rot=None,extra_trans=None,tint=(1,1,1)):
        chan,dur=self.clips[clip]
        if dur>0: t=t%dur
        g=self.g; local=[]
        for i,n in enumerate(g["nodes"]):
            tr=self.sample(chan,i,"translation",t,np.array(n.get("translation",[0,0,0]),float)).astype(float)
            ro=self.sample(chan,i,"rotation",t,np.array(n.get("rotation",[0,0,0,1]),float)).astype(float)
            sc=self.sample(chan,i,"scale",t,np.array(n.get("scale",[1,1,1]),float)).astype(float)
            if extra_rot and i in extra_rot: ro=self.qmul(ro,extra_rot[i])
            if extra_trans and i in extra_trans: tr=tr+extra_trans[i]
            M=np.eye(4); M[:3,:3]=self.quat_m(ro)*sc; M[:3,3]=tr; local.append(M)
        parent={}
        for i,n in enumerate(g["nodes"]):
            for c in n.get("children",[]): parent[c]=i
        world=[None]*len(local)
        def Wd(i):
            if world[i] is None: world[i]=Wd(parent[i])@local[i] if i in parent else local[i]
            return world[i]
        world=[Wd(i) for i in range(len(local))]
        skin=np.stack([world[self.joints[j]]@self.ibm[j] for j in range(len(self.joints))]).astype(np.float32)
        yaw=math.radians(yaw_deg)
        R=np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]])
        key=np.array([-.42,.74,.62]); key/=np.linalg.norm(key)
        fill=np.array([.55,.35,.65]); fill/=np.linalg.norm(fill)
        rimd=np.array([.35,.45,-.82]); rimd/=np.linalg.norm(rimd)
        scale=px_h/self.height; tris=[]
        for m in self.meshes:
            pos=m["pos"].copy()
            if m["targets"]:
                w=self.sample(chan,m["node"],"weights",t,np.zeros(len(m["targets"])))
                if len(w)==len(m["targets"]) and np.any(w):
                    m.setdefault("tstack",np.stack(m["targets"]).astype(np.float32))
                    nz=np.where(np.abs(w)>1e-4)[0]
                    if len(nz): pos=pos+np.tensordot(w[nz].astype(np.float32),m["tstack"][nz],axes=1)
            sp=np.empty_like(pos); sn=np.empty_like(pos)
            for s0 in range(0,len(pos),3000):
                sl=slice(s0,s0+3000); M=skin[m["joints"][sl]]
                sp[sl]=np.einsum("vk,vkij,vj->vi",m["wts"][sl],M[:,:,:3,:3],pos[sl])+np.einsum("vk,vki->vi",m["wts"][sl],M[:,:,:3,3])
                sn[sl]=np.einsum("vk,vkij,vj->vi",m["wts"][sl],M[:,:,:3,:3],m["nrm"][sl])
            sn/=np.maximum(np.linalg.norm(sn,axis=1,keepdims=True),1e-9)
            sp=sp@R.T; sn=sn@R.T
            if "alb" not in m:
                if isinstance(m["tex"],np.ndarray) and m["tex"].ndim==3:
                    th,tw=m["tex"].shape[:2]
                    u=(m["uv"][:,0]%1*(tw-1)).astype(int); v=(m["uv"][:,1]%1*(th-1)).astype(int)
                    m["alb"]=m["tex"][v,u].astype(np.float32)/255
                else: m["alb"]=np.tile(m["tex"],(len(pos),1)).astype(np.float32)
            alb=m["alb"]
            light=.34+.62*np.clip(sn@key,0,None)+.20*np.clip(sn@fill,0,None)+.06*sn[:,1]
            edge=np.clip((np.abs(sn[:,2])-.035)/.285,0,1); edge=1-edge*edge*(3-2*edge)
            rim=edge*.34*(.35+.65*np.clip(sn@rimd,0,None))
            col=alb*light[:,None]*np.array(tint)+np.array([.75,.45,1.0])*rim[:,None]
            col=np.clip(col,0,1)
            sx=cx+sp[:,0]*scale; sy=floor_y-(sp[:,1]-self.miny)*scale; dep=-sp[:,2]
            tv=np.stack([sx,sy,dep,col[:,0]*255,col[:,1]*255,col[:,2]*255],axis=1).astype(np.float32)
            tris.append(tv[m["idx"]].reshape(-1,18))
        T=np.concatenate(tris).astype(np.float32)
        hdr=np.array([W,H,len(T)],dtype=np.int32)
        out=subprocess.run([RASTER],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
        fig=np.frombuffer(out,np.uint8).reshape(H,W,3)
        mask=fig.sum(2)>0
        rgba=np.zeros((H,W,4),np.uint8); rgba[:,:,:3]=fig; rgba[:,:,3]=mask*255
        return Image.fromarray(rgba,"RGBA")

CAPE=None; PAN=None
def load_chars():
    global CAPE,PAN
    if CAPE is None:
        CAPE=Char("~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb")
        PAN=Char("~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb")
        for n in ["idle_r6_clothsim","walk_clean_r6_clothsim","stance_jojo_point_r7","stance_jojo_leanback_armsfolded_r7","stance_hunchforward_armsfolded_r7","campy walk_r7","wave_r7","idle_default_masc","react_laugh_r7"]:
            print("cape",n,round(CAPE.dur(n),2),flush=True)
    return CAPE,PAN

def title(im,t,start,end):
    if start<=t<=end:
        a=smooth((t-start)/0.6)*(1-smooth((t-(end-0.5))/0.5) if t>end-0.5 else 1)
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        txt="God Molecule"; f=font(44); bb=d.textbbox((0,0),txt,font=f)
        x=(W-(bb[2]-bb[0]))/2; y=H-74
        d.text((x+2,y+2),txt,font=f,fill=(0,0,0,int(220*a)))
        d.text((x,y),txt,font=f,fill=(255,240,214,int(255*a)))
        im.alpha_composite(ov)
    return im

# ---------- chunk 1 Leonida ----------
_city=None
def chunk1_frame(t):
    global _city
    import scenes,planetgen as pg
    if _city is None: _city=scenes.LeonidaCity()
    # new camera segment: later portion of the held-layout flyover path
    img=_city.frame(3.0+t*0.62,18.0)
    im=Image.fromarray(pg.to_uint8(scenes.post_grade(img,sun_xy=(0.80,0.40),rays=0.5,bloom=0.32))).convert("RGBA")
    if t>=12.0:  # low crop: crowd + traffic bigger
        u=smooth((t-12)/1.2)
        crop=im.crop((0,int(150*u),854,int(480-40*u))).resize((854,480),Image.LANCZOS)
        im=Image.blend(im,crop,u)
    # ship angles
    if t<6:  # side angle, left to right, banking
        u=t/6; x=lerp(90,700,u); y=118+math.sin(t*1.4)*16
        scenes.paste_ship(im,x,y,300,bank=math.sin(t*1.1)*10,t=t)
    elif t<12:  # back angle: compressed stern, receding, twin engines toward camera
        u=(t-6)/6; size=int(lerp(330,150,smooth(u))); x=lerp(430,560,u); y=lerp(150,104,u)
        spr=pg.hero_ship_sprite(size,bank=math.sin(t*0.9)*5,t=t)
        spr=spr.resize((max(30,int(spr.size[0]*0.42)),spr.size[1]),Image.LANCZOS)
        d=ImageDraw.Draw(im,"RGBA")
        for fx in (0.30,0.70):
            ex=x+(fx-0.5)*spr.size[0]; ey=y+6
            for r,a in [(34,60),(22,110),(12,200)]:
                rr=r*(1-u*0.45)*(0.9+0.1*math.sin(t*17+fx*9))
                d.ellipse([ex-rr,ey-rr*0.62,ex+rr,ey+rr*0.62],fill=(130,215,255,a))
        im.alpha_composite(spr,(int(x-spr.size[0]/2),int(y-spr.size[1]/2)))
    else:  # side angle opposite direction, flipped, smaller over traffic
        u=(t-12)/6; x=lerp(760,120,u); y=86+math.sin(t*1.2)*10
        spr=pg.hero_ship_sprite(210,bank=-math.sin(t)*8,t=t).transpose(Image.FLIP_LEFT_RIGHT)
        d=ImageDraw.Draw(im,"RGBA")
        for i in range(10,0,-1):
            tx=x+92+i*9; ty=y+4+math.sin(t*3-i*0.55)*3; r=3+i*0.9
            d.ellipse([tx-r,ty-r*0.5,tx+r,ty+r*0.5],fill=(120,210,255,int(60*(1-i/11))))
        im.alpha_composite(spr,(int(x-spr.size[0]/2),int(y-spr.size[1]/2)))
    im=im.resize((W,H),Image.LANCZOS)
    return title(im,t,16.4,18.0)

# ---------- chunk 2 Western Heart arena ----------
def arena_bg(t):
    im=Image.new("RGBA",(W,H),(10,8,26,255)); d=ImageDraw.Draw(im,"RGBA")
    for y in range(190):
        u=y/190; d.line([(0,y),(W,y)],fill=(int(16+30*u),int(10+14*u),int(38+30*u),255))
    # crowd tiers
    rng=np.random.default_rng(77)
    cols=[(232,90,80),(80,160,232),(240,220,120),(120,220,160),(240,240,245),(180,110,220),(245,160,90)]
    for row in range(7):
        y=58+row*17
        for i in range(64):
            x=8+i*10+((row%2)*5); bob=math.sin(t*4+i*1.3+row)*1.6
            c=cols[(i+row*3)%len(cols)]
            d.ellipse([x-2.4,y-4+bob,x+2.4,y+1+bob],fill=c+(235,))
            d.rectangle([x-2.8,y+1+bob,x+2.8,y+8+bob],fill=tuple(int(v*0.65) for v in c)+(235,))
    d.rectangle([0,44,W,54],fill=(24,16,48,255))
    txt="WESTERN HEART"; f=font(26); bb=d.textbbox((0,0),txt,font=f)
    d.text(((W-(bb[2]-bb[0]))/2,8),txt,font=f,fill=(255,214,140,255))
    # spotlights
    for sx,ph in [(90,0),(320,2.1),(550,4.2)]:
        tx=320+math.sin(t*0.7+ph)*190
        d.polygon([(sx,46),(tx-62,318),(tx+62,318)],fill=(255,226,160,13))
        d.ellipse([sx-7,40,sx+7,52],fill=(255,240,200,255))
    # ring platform + ropes
    d.polygon([(52,318),(588,318),(640,360),(0,360)],fill=(38,34,58,255))
    d.polygon([(52,318),(588,318),(606,332),(34,332)],fill=(86,78,118,255))
    for yy,col in [(238,(230,60,70)),(258,(240,240,245)),(278,(70,120,240))]:
        d.line([(58,yy),(582,yy)],fill=col+(210,),width=3)
    for px in (58,582):
        d.rectangle([px-4,228,px+4,322],fill=(52,48,72,255))
        d.ellipse([px-8,220,px+8,234],fill=(255,196,80,255))
    return im

def shadow(im,cx,floor_y,w=92):
    ov=Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(ov).ellipse([cx-w/2,floor_y-9,cx+w/2,floor_y+7],fill=(0,0,0,130))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(5)))

def chunk2_frame(t):
    cape,pan=load_chars()
    im=arena3d(t)
    # Mars leaves: ship rises out of the arena top-left in first seconds
    if t<4.5:
        import scenes
        u=smooth(t/4.5); x=lerp(120,300,u); y=lerp(96,-40,u)
        tmp=Image.new("RGBA",(W,H),(0,0,0,0))
        paste_ship3d(tmp,225,x,y,150,bank=-14*u,t=t,trail_dir=-1)
        if u>0.75:
            a=tmp.split()[3].point(lambda v:int(v*(1-(u-0.75)/0.25))); tmp.putalpha(a)
        im.alpha_composite(tmp)
    floor=322; px=238
    # choreography: (cape clip, cape t, cape x, cape yaw, pan clip, pan t, pan x, pan yaw)
    if t<3:
        cc,ct,cx,cy="idle_r6_clothsim",t,205,150
        pc,pt,panx,py="intro_a",t,445,210
    elif t<5:
        u=smooth((t-3)/2); cc,ct,cx,cy="stance_jojo_point_r7",t-3,205,140
        pc,pt,panx,py="t3_dash_fwd",(t-3)*0.5,lerp(445,392,u),235
    elif t<6.2:
        u=smooth((t-5)/1.2); cc,ct,cx,cy="stance_jojo_leanback_armsfolded_r7",t-5,lerp(205,178,u),150
        pc,pt,panx,py="t3_light",t-5,392,240
    elif t<8.2:
        u=smooth((t-6.2)/2); cc,ct,cx,cy="walk_clean_r6_clothsim",t-6.2,lerp(178,232,u),125
        pc,pt,panx,py="t3_block",t-6.2,392,235
    elif t<9.6:
        u=smooth((t-8.2)/1.4); cc,ct,cx,cy="stance_hunchforward_armsfolded_r7",t-8.2,lerp(232,204,u),150
        pc,pt,panx,py="t3_medium",t-8.2,392,240
    elif t<11.2:
        u=smooth((t-9.6)/1.6); cc,ct,cx,cy="campy walk_r7",t-9.6,lerp(204,248,u),125
        pc,pt,panx,py="t3_sidestep_a",t-9.6,lerp(392,420,u),225
    elif t<13.2:
        u=smooth((t-11.2)/2); cc,ct,cx,cy="stance_jojo_point_r7",t-11.2,248,140
        pc,pt,panx,py="t3_heavy",(t-11.2)*0.55,lerp(420,398,u),240
    elif t<15.2:
        cc,ct,cx,cy="wave_r7",t-13.2,225,180
        pc,pt,panx,py="win_a",t-13.2,425,180
    else:
        cc,ct,cx,cy="idle_r6_clothsim",t,225,180
        pc,pt,panx,py="neutral",t,425,180
    # spacing gate: bodies never overlap (min centre gap 118px at this scale)
    if panx-cx<118:
        mid=(panx+cx)/2; cx=mid-59; panx=mid+59
    par=-0.38*math.sin(t*0.55)*26  # camera parallax: fighters shift against stands
    cx+=par; panx+=par
    shadow(im,cx,floor); shadow(im,panx,floor)
    im.alpha_composite(pan.sprite(pc,pt,py,panx,floor,px,tint=(1.02,0.98,1.05)))
    im.alpha_composite(cape.sprite(cc,ct,cy,cx,floor,px))
    # foreground ropes in front of the fighters (fg/bg interaction)
    d=ImageDraw.Draw(im,"RGBA")
    for ry,col in [(0.5,(230,60,70)),(0.82,(240,240,245)),(1.14,(70,120,240))]:
        yy=180+(1.73-ry)/(6.3-2.3)*520
        d.line([(28+par*1.7,yy),(612+par*1.7,yy)],fill=tuple(int(v*0.62) for v in col)+(235,),width=3)
    return title(im,t,16.6,18.0)

# ---------- chunk 3 Cape dance new angle ----------
KEYS=[(0,-15,-15,0,0,0,0,(255,255,255)),(0.5,-15,-155,0,0,-4,6,(255,60,60)),
(1.0,-15,-155,0,0,4,-6,(255,60,60)),(1.5,-155,-15,0,0,4,-6,(70,140,255)),
(2.0,-155,-15,0,0,-4,6,(70,140,255)),(2.5,-95,-95,-55,55,0,0,(255,120,220)),
(3.0,-95,-95,55,-55,0,0,(255,120,220)),(3.5,-165,-165,0,0,0,0,(190,90,255)),
(4.5,-165,-165,0,0,0,0,(190,90,255)),(5.0,-90,-35,0,0,8,10,(70,230,120)),
(5.5,-35,-90,0,0,-8,-10,(70,230,120)),(6.0,-120,-60,-40,0,-10,-12,(255,220,90)),
(6.5,-60,-120,0,-40,10,12,(255,220,90)),(7.0,-165,-165,0,0,0,0,(190,90,255)),
(8.0,-15,-15,0,0,0,0,(255,255,255))]
def q(axis,deg):
    a=math.radians(deg)/2; v=np.zeros(3); v[axis]=math.sin(a); return np.array([*v,math.cos(a)])
def dance_pose(dt):
    dt=dt%8.0
    for a,b in zip(KEYS,KEYS[1:]):
        if a[0]<=dt<=b[0]:
            u=smooth((dt-a[0])/(b[0]-a[0]))
            return [a[i]+(b[i]-a[i])*u for i in range(1,7)],(a[7] if u<0.5 else b[7])
    return list(KEYS[-1][1:7]),KEYS[-1][7]

def chunk3_frame(t):
    cape,pan=load_chars()
    im=dance_bg(t); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov,"RGBA")
    (L,Rr,Lf,Rf,hips,head),col=dance_pose(t)
    # stage light wash + moving orbs
    for i in range(5):
        x=90+i*115+math.sin(t*1.7+i*2.2)*26; y=86+math.cos(t*2.1+i*1.4)*30
        d.ellipse([x-40,y-40,x+40,y+40],fill=col+(34,))
        d.ellipse([x-7,y-7,x+7,y+7],fill=col+(220,))
    for sx,ph in [(70,0),(570,3.0)]:
        tx=320+math.sin(t*0.9+ph)*150
        d.polygon([(sx,20),(tx-80,322),(tx+80,322)],fill=col+(22,))
    d.ellipse([200,308,440,338],fill=col+(52,))
    im.alpha_composite(ov)
    # new angle: orbit from back three-quarter to side to front three-quarter
    yaw=245-115*smooth(t/16.0)+10*math.sin(t*0.8)
    extra={111:q(2,L),133:q(2,Rr),110:q(2,Lf),132:q(2,Rf),139:q(2,hips),115:q(2,head)}
    etrans={139:np.array([0,abs(math.sin(t*math.pi*2))*0.045,0])}
    spr=cape.sprite("idle_default_masc",t,yaw,320+34*math.sin(t*0.55),326,272+10*math.sin(t*0.4),extra_rot=extra,extra_trans=etrans)
    shadow(im,320+34*math.sin(t*0.55),326,120)
    im.alpha_composite(spr)
    return title(im,t,14.6,16.0)



_ship_cache={}
def ship3d_sprite(yaw,width,bank=0):
    if yaw not in _ship_cache:
        _ship_cache[yaw]=Image.open(os.path.join(WORK,f"ship3d-yaw{yaw}.png")).convert("RGBA")
    spr=_ship_cache[yaw]
    h=max(8,int(width*spr.size[1]/spr.size[0]))
    spr=spr.resize((int(width),h),Image.LANCZOS)
    if bank: spr=spr.rotate(bank,resample=Image.BICUBIC,expand=True)
    return spr
def paste_ship3d(im,yaw,x,y,width,bank,t,trail_dir=-1):
    d=ImageDraw.Draw(im,"RGBA")
    for i in range(12,0,-1):
        tx=x+trail_dir*(width*0.42+i*width*0.045)
        ty=y+math.sin(t*3.0-i*0.55)*width*0.014
        r=width*(0.014+0.030*i/12)
        d.ellipse([tx-r,ty-r*0.5,tx+r,ty+r*0.5],fill=(120,210,255,int(66*(1-i/13))))
    spr=ship3d_sprite(yaw,width,bank)
    im.alpha_composite(spr,(int(x-spr.size[0]/2),int(y-spr.size[1]/2)))

# chunk1 plate route: city plates every 0.6s, ship + foreground crowd/traffic at full fps
PLATES=os.path.join(WORK,"plates1")
def render_plates1():
    import scenes,planetgen as pg
    os.makedirs(PLATES,exist_ok=True)
    city=scenes.LeonidaCity()
    for i in range(31):
        t=i*0.6
        out=os.path.join(PLATES,f"p{i:02d}.jpg")
        if os.path.exists(out): print("plate exists",i,flush=True); continue
        img=city.frame(3.0+t*0.62,18.0)
        im=Image.fromarray(pg.to_uint8(scenes.post_grade(img,sun_xy=(0.80,0.40),rays=0.5,bloom=0.32)))
        im.save(out,quality=88)
        print("plate",i,"cars",city.last_cars,"peds",city.last_peds,flush=True)
def foreground_street(im,t):
    # visible crowd + traffic crossing the lower street, lane separated, no overlap in lane
    d=ImageDraw.Draw(im,"RGBA")
    if t<10: return im
    a=smooth((t-10)/1.5)
    d.rectangle([0,404,854,480],fill=(18,16,30,int(150*a)))
    d.line([(0,442),(854,442)],fill=(255,220,140,int(160*a)),width=3)
    car_cols=[(196,52,48),(52,92,168),(225,228,232),(240,178,60),(70,160,140)]
    for lane,(y,dirn,sp) in enumerate([(420,1,95),(458,-1,120)]):
        for k in range(4):
            x=((k*260+t*sp*dirn)%1120)-130
            if dirn<0: x=854-x
            col=car_cols[(k+lane*2)%len(car_cols)]
            d.ellipse([x-44,y+12,x+44,y+22],fill=(0,0,0,int(120*a)))
            d.rounded_rectangle([x-42,y-12,x+42,y+12],radius=8,fill=col+(int(255*a),))
            d.rounded_rectangle([x-24,y-24,x+22,y-8],radius=7,fill=(30,44,62,int(255*a)))
            for wx in (-26,26): d.ellipse([x+wx-8,y+4,x+wx+8,y+20],fill=(14,14,18,int(255*a)))
            lc=(255,244,214) if dirn>0 else (255,64,52)
            lx=x+42*dirn
            d.ellipse([lx-4,y-4,lx+4,y+4],fill=lc+(int(255*a),))
    shirt=[(232,90,80),(80,160,232),(240,220,120),(120,220,160),(245,160,90),(180,110,220)]
    for k in range(14):
        dirn=1 if k%2 else -1
        x=((k*73+t*(26+k%5*4)*dirn)%940)-40
        if dirn<0: x=854-x
        y=398+(k%3)*7; hp=34+(k%4)*3; ph=t*6+k*1.7; sw=math.sin(ph)*6
        c=shirt[k%len(shirt)]+(int(255*a),)
        d.ellipse([x-9,y+hp-3,x+9,y+hp+3],fill=(0,0,0,int(110*a)))
        d.line([x,y+hp*0.45,x+sw,y+hp],fill=(40,42,58,int(255*a)),width=5)
        d.line([x,y+hp*0.45,x-sw,y+hp],fill=(40,42,58,int(255*a)),width=5)
        d.line([x,y+hp*0.45,x,y+8],fill=c,width=8)
        d.line([x,y+12,x-sw*0.8,y+hp*0.55],fill=c,width=4)
        d.line([x,y+12,x+sw*0.8,y+hp*0.55],fill=c,width=4)
        d.ellipse([x-6,y-4,x+6,y+9],fill=(232,190,150,int(255*a)))
    return im
def chunk1_frame2(t):
    import scenes,planetgen as pg
    idx=min(30,int(t/0.6)); u=(t-idx*0.6)/0.6
    im=Image.open(os.path.join(PLATES,f"p{idx:02d}.jpg")).convert("RGBA")
    # slow push-in between plates so the city never sits frozen
    z=1.0+0.028*u; cw,ch=int(854/z),int(480/z)
    x0=int((854-cw)*(0.5+0.18*math.sin(t*0.35))); y0=int((480-ch)*0.42)
    im=im.crop((x0,y0,x0+cw,y0+ch)).resize((854,480),Image.LANCZOS)
    if t>=12.0:
        uu=smooth((t-12)/1.2)
        crop=im.crop((0,int(120*uu),854,int(480-30*uu))).resize((854,480),Image.LANCZOS)
        im=Image.blend(im,crop,uu)
    if t<6:  # side angle, real 3D ship yaw180, nose right
        uu=t/6; x=lerp(90,700,uu); y=118+math.sin(t*1.4)*16
        paste_ship3d(im,180,x,y,330,bank=math.sin(t*1.1)*9,t=t,trail_dir=-1)
    elif t<9:  # back three-quarter yaw225
        uu=(t-6)/3; x=lerp(640,520,uu); y=lerp(122,110,uu)
        paste_ship3d(im,225,x,y,lerp(320,250,uu),bank=math.sin(t)*6,t=t,trail_dir=-1)
    elif t<12:  # straight back yaw270, engines to camera, receding into city
        uu=(t-9)/3; x=lerp(520,585,uu); y=lerp(110,96,uu)
        paste_ship3d(im,270,x,y,lerp(240,150,smooth(uu)),bank=math.sin(t*0.9)*4,t=t,trail_dir=0)
    else:  # side angle opposite, yaw0 nose left, over traffic crop
        uu=(t-12)/6; x=lerp(760,120,uu); y=92+math.sin(t*1.2)*10
        paste_ship3d(im,0,x,y,255,bank=-math.sin(t)*7,t=t,trail_dir=1)
    # crowd/traffic are inside the LeonidaCity system plates (cars/peds per plate)
    im=im.resize((W,H),Image.LANCZOS)
    return title(im,t,16.4,18.0)


# ---------- real 3D arena geometry (rasterised tris, not a flat plate) ----------
def _box(tris,x0,x1,y0,y1,z0,z1,col):
    faces=[([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],1.15),
           ([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],0.92),
           ([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],0.72),
           ([(x0,y0,z1),(x0,y0,z0),(x0,y1,z0),(x0,y1,z1)],0.80),
           ([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],0.55)]
    for pts,sh in faces:
        c=tuple(min(255,int(v*sh)) for v in col)
        tris.append((pts[0],pts[1],pts[2],c)); tris.append((pts[0],pts[2],pts[3],c))
def _quad(tris,pts,col):
    tris.append((pts[0],pts[1],pts[2],col)); tris.append((pts[0],pts[2],pts[3],col))
def arena3d(t):
    tris=[]
    # arena floor + ring platform/apron/canvas checker
    _box(tris,-9,9,-1.4,-0.55,-4,5,(26,24,44))
    _box(tris,-3.6,3.6,-0.55,0,-2.3,2.3,(52,46,84))
    for ix in range(12):
        for iz in range(8):
            col=(96,90,128) if (ix+iz)%2 else (84,78,116)
            x0=-3.6+ix*0.6; z0=-2.3+iz*0.575
            _quad(tris,[(x0,0.01,z0+0.575),(x0+0.6,0.01,z0+0.575),(x0+0.6,0.01,z0),(x0,0.01,z0)],col)
    # posts + ropes (front ropes low alpha look via darkening, drawn in 3D)
    for px in (-3.6,3.6):
        for pz in (-2.3,2.3):
            _box(tris,px-0.09,px+0.09,0,1.35,pz-0.09,pz+0.09,(40,38,62))
            _box(tris,px-0.16,px+0.16,1.28,1.45,pz-0.16,pz+0.16,(255,196,80))
    rope_cols=[(230,60,70),(240,240,245),(70,120,240)]
    for i,ry in enumerate((0.5,0.82,1.14)):
        c=rope_cols[i]
        _box(tris,-3.6,3.6,ry,ry+0.045,2.28,2.33,tuple(int(v*0.55) for v in c))
        _box(tris,-3.6,3.6,ry,ry+0.045,-2.33,-2.28,c)
        _box(tris,-3.63,-3.58,ry,ry+0.045,-2.3,2.3,tuple(int(v*0.8) for v in c))
        _box(tris,3.58,3.63,ry,ry+0.045,-2.3,2.3,tuple(int(v*0.8) for v in c))
    # crowd tiers: stepped 3D stands + bobbing crowd billboards with heads
    cols=[(232,90,80),(80,160,232),(240,220,120),(120,220,160),(240,240,245),(180,110,220),(245,160,90)]
    skin=[(238,196,160),(198,150,110),(150,104,72),(110,74,50)]
    for row in range(8):
        z=-3.4-row*0.62; y=0.35+row*0.42
        _box(tris,-8.5,8.5,y-0.42,y,z-0.62,z,(34+row*3,30+row*2,58+row*4))
        for i in range(52):
            x=-8.2+i*0.322+((row%2)*0.16)
            bob=abs(math.sin(t*4.2+i*1.31+row*2.0))*0.07
            c=cols[(i+row*3)%len(cols)]; sk=skin[(i+row)%len(skin)]
            _quad(tris,[(x-0.11,y+bob,z+0.05),(x+0.11,y+bob,z+0.05),(x+0.11,y+0.34+bob,z+0.05),(x-0.11,y+0.34+bob,z+0.05)],c)
            _quad(tris,[(x-0.075,y+0.34+bob,z+0.05),(x+0.075,y+0.34+bob,z+0.05),(x+0.075,y+0.52+bob,z+0.05),(x-0.075,y+0.52+bob,z+0.05)],sk)
    # side stands angled in depth
    for side in (-1,1):
        for row in range(5):
            x=side*(4.6+row*0.7); y=0.2+row*0.45
            _box(tris,min(x,x+side*0.7),max(x,x+side*0.7),y-0.45,y,-3.4,2.6,(36,32,60))
            for i in range(16):
                z=-3.1+i*0.36; bob=abs(math.sin(t*4+i+row))*0.06
                c=cols[(i+row)%len(cols)]
                _quad(tris,[(x,y+bob,z-0.11),(x,y+bob,z+0.11),(x,y+0.34+bob,z+0.11),(x,y+0.34+bob,z-0.11)],c)
    # backdrop wall + banner + light truss
    _box(tris,-9,9,3.6,6.2,-8.6,-8.2,(22,18,48))
    _quad(tris,[(-3.4,4.15,-8.15),(3.4,4.15,-8.15),(3.4,5.35,-8.15),(-3.4,5.35,-8.15)],(58,34,92))
    _box(tris,-4.6,4.6,3.55,3.75,-1.2,-1.0,(30,30,44))
    for lx in (-3.6,-1.8,0,1.8,3.6):
        _box(tris,lx-0.16,lx+0.16,3.3,3.58,-1.25,-0.95,(255,240,200))
    # project: camera y1.73 z=+6.3 looking -z, focal 520
    focal=520.0; camy=1.73; dist=6.3; camx=0.38*math.sin(t*0.55)
    arr=[]
    for a,b,c,col in tris:
        vs=[]
        for (x,y,z) in (a,b,c):
            d=dist-z; vs += [320+(x-camx)/d*focal, 180+(camy-y)/d*focal, d, col[0],col[1],col[2]]
        arr.append(vs)
    T=np.array(arr,np.float32)
    hdr=np.array([W,H,len(T)],dtype=np.int32)
    out=subprocess.run([RASTER],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
    fig=np.frombuffer(out,np.uint8).reshape(H,W,3)
    # sky void behind stands
    bg=np.zeros((H,W,3),np.uint8)
    for yy in range(H):
        u=yy/H; bg[yy,:]=[int(10+16*u),int(7+9*u),int(28+26*u)]
    mask=fig.sum(2)>0; bg[mask]=fig[mask]
    im=Image.fromarray(bg).convert("RGBA")
    d=ImageDraw.Draw(im,"RGBA")
    txt="WESTERN HEART"; f=font(25); bb=d.textbbox((0,0),txt,font=f)
    d.text(((W-(bb[2]-bb[0]))/2,16),txt,font=f,fill=(255,214,140,255))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov,"RGBA")
    for sx,ph in [(110,0),(320,2.1),(530,4.2)]:
        tx=320+math.sin(t*0.7+ph)*170
        od.polygon([(sx,52),(tx-58,318),(tx+58,318)],fill=(255,226,160,26))
    im.alpha_composite(ov)
    return im

# ---------- dance environment: quality2 seeded Surface plates ----------
PLATES3=os.path.join(WORK,"plates3")
def render_plates3():
    import planetgen as pg, scenes
    os.makedirs(PLATES3,exist_ok=True)
    spec=pg.planet_spec(7331,"violet_ocean")
    surf=pg.Surface(spec,horizon=0.46,speed=0.035,sun_x=0.30)
    for i in range(21):
        t=i*0.8; out=os.path.join(PLATES3,f"p{i:02d}.jpg")
        if os.path.exists(out): print("plate3 exists",i,flush=True); continue
        img=surf.frame(t)
        im=Image.fromarray(pg.to_uint8(scenes.post_grade(img,sun_xy=(0.30,0.30),rays=0.45,bloom=0.34)))
        im.save(out,quality=88); print("plate3",i,flush=True)
def dance_bg(t):
    idx=min(20,int(t/0.8)); u=(t-idx*0.8)/0.8
    im=Image.open(os.path.join(PLATES3,f"p{idx:02d}.jpg")).convert("RGBA")
    z=1.0+0.03*u; cw,ch=int(854/z),int(480/z)
    x0=int((854-cw)*0.5); y0=int((480-ch)*0.45)
    im=im.crop((x0,y0,x0+cw,y0+ch)).resize((854,480),Image.LANCZOS).resize((W,H),Image.LANCZOS)
    return im

CHUNKS={1:(chunk1_frame2,18.0,62),2:(chunk2_frame,18.0,96),3:(chunk3_frame,16.0,130)}
def render_chunk(n):
    fn,dur,music_ss=CHUNKS[n]
    raw=os.path.join(WORK,f"gapC-chunk0{n}-silent.mp4")
    final=os.path.join(OUT,f"god-molecule-gapC-chunk0{n}-dec19.mp4")
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","20",
        "-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
    nf=int(dur*FPS); t0=time.time()
    for i in range(nf):
        im=fn(i/FPS).convert("RGB")
        p.stdin.write(np.ascontiguousarray(np.asarray(im)).tobytes())
        if i%45==0: print(f"chunk{n} frame {i}/{nf} {time.time()-t0:.0f}s",flush=True)
    p.stdin.close(); p.wait()
    cmd=["ffmpeg","-y","-v","error","-i",raw,"-ss",str(music_ss),"-i",MUSIC,
        "-filter_complex",f"[1:a]aresample=48000,atrim=0:{dur},asetpts=PTS-STARTPTS,volume=0.32,"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={dur-2}:d=2,alimiter=limit=0.9[aout]",
        "-map","0:v","-map","[aout]","-c:v","copy","-c:a","aac","-b:a","96k",
        "-t",str(dur),"-movflags","+faststart",final]
    subprocess.run(cmd,check=True)
    print("FINAL",final,flush=True)

if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "stills"
    if mode=="plates1": render_plates1(); sys.exit(0)
    if mode=="plates3": render_plates3(); sys.exit(0)
    if mode=="stills":
        cape,pan=load_chars()
        ims=[]
        for yaw in (0,90,180,270):
            bg=arena_bg(1); bg.alpha_composite(pan.sprite("t3_heavy",0.4,yaw,320,322,238))
            ImageDraw.Draw(bg).text((12,10),f"pantera yaw {yaw}",fill=(255,255,0),font=font(22)); ims.append(bg)
        for yaw in (90,180,245):
            bg=arena_bg(1); bg.alpha_composite(cape.sprite("idle_r6_clothsim",0.5,yaw,320,322,238))
            ImageDraw.Draw(bg).text((12,10),f"cape yaw {yaw}",fill=(255,255,0),font=font(22)); ims.append(bg)
        sheet=Image.new("RGB",(W*2,H*4))
        for i,im in enumerate(ims): sheet.paste(im.convert("RGB"),((i%2)*W,(i//2)*H))
        sheet.save(os.path.join(WORK,"stills-yaw.png")); print("stills done")
        for n,t in [(1,3),(1,9),(1,15),(2,6),(2,12),(3,4),(3,10)]:
            CHUNKS[n][0](t).convert("RGB").save(os.path.join(WORK,f"still-chunk{n}-{t}.jpg"),quality=88)
            print("still",n,t,flush=True)
    else:
        render_chunk(int(mode))
