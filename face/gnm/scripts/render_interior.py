#!/usr/bin/env python3
"""Interior head proof: GNM skin + BodyParts3D skull bones + brain (via
brainlocation derived meshes, CC BY-SA 2.1 JP) + Kevin-SCALE figure.
The small figure is a labelled scale mannequin, NOT the Kevin rig/model.
"""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/god-molecule-wave5-gnm")
def load_bp3d(name):
    meta=json.load(open(f"{ROOT}/data/{name}.json")); raw=open(f"{ROOT}/data/{name}.bin","rb").read()
    scale=meta['quant']['scale']; meshes=[]
    for m in meta['meshes']:
        po,pn=m['pos']; io,icn=m['idx']
        pos=np.frombuffer(raw,dtype='<i2',count=pn*3,offset=po).reshape(-1,3).astype(np.float64)*scale/1000.0
        idx=np.frombuffer(raw,dtype='<u2',count=icn,offset=io).reshape(-1,3).astype(int)
        meshes.append((m['id'],m['name'],pos,idx))
    return meta,meshes
# align BP3D mm frame into GNM metre frame: skull top ~ GNM cranial top
OFF=np.array([0.0,0.312,0.008])
brain_meta,brain=load_bp3d('brain'); skull_meta,skull=load_bp3d('skull')
print("brain meshes",len(brain),"verts",sum(len(m[2]) for m in brain))
print("skull meshes",[(m[0],m[1],len(m[2])) for m in skull])
z=np.load(f"{ROOT}/data/gnm_openxr_head.npz",allow_pickle=False)
GV=z['template_vertex_positions'].astype(np.float64); GT=z['triangles']
GN=list(z['vertex_group_names'].astype(str)); G=z['vertex_groups']
skin_mask=G[GN.index('skin_exterior')]>0.5
skin_tris=GT[skin_mask[GT].sum(1)>=2]
# Kevin-scale mannequin: capsules approximated by sphere/cylinder triangle meshes
def sphere(c,r,n=14,m=10):
    vs=[];ts=[]
    for i in range(m+1):
        th=np.pi*i/m
        for j in range(n):
            ph=2*np.pi*j/n; vs.append(c+r*np.array([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)]))
    for i in range(m):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;cc=(i+1)*n+j;d=(i+1)*n+(j+1)%n;ts+=[[a,cc,b],[b,cc,d]]
    return np.array(vs),np.array(ts)
def capsule(a,b,r,n=10):
    a,b=np.array(a,float),np.array(b,float); axis=b-a; axis/=np.linalg.norm(axis)
    u=np.cross(axis,[0,0,1]);
    if np.linalg.norm(u)<1e-6: u=np.array([1.,0,0])
    u/=np.linalg.norm(u); w=np.cross(axis,u); vs=[];ts=[]
    for c in [a,b]:
        for j in range(n):
            ph=2*np.pi*j/n; vs.append(c+r*(np.cos(ph)*u+np.sin(ph)*w))
    for j in range(n):
        ts+=[[j,(j+1)%n,n+j],[(j+1)%n,n+(j+1)%n,n+j]]
    v1,t1=sphere(a,r,n,6); v2,t2=sphere(b,r,n,6)
    V=np.vstack([vs,v1,v2]); T=np.vstack([ts,t1+2*n,t2+2*n+len(v1)]); return V,T
# standing inside cranial cavity, offset left of brain centre, feet ~sphenoid level
base=np.array([-0.034,0.268,0.062]); H=0.085  # 85mm tall in a ~190mm head: Kevin-inside-Mars scale
parts=[]
def add(v,t): parts.append((v,t))
add(*sphere(base+[0,H*0.92,0],H*0.11))                                  # head
add(*capsule(base+[0,H*0.82,0],base+[0,H*0.45,0],H*0.10))               # torso
add(*capsule(base+[-H*0.10,H*0.78,0],base+[-H*0.26,H*0.48,0.004],H*0.045)) # arm L
add(*capsule(base+[H*0.10,H*0.78,0],base+[H*0.24,H*0.55,0.006],H*0.045))   # arm R raised-ish
add(*capsule(base+[-H*0.06,H*0.45,0],base+[-H*0.10,0,0],H*0.055))       # leg L
add(*capsule(base+[H*0.06,H*0.45,0],base+[H*0.11,0,0.004],H*0.055))     # leg R
KV=np.vstack([p[0] for p in parts]); KT=[];off=0
for v,t in parts: KT.append(t+off);off+=len(v)
KT=np.vstack(KT)
# scene list: (verts,tris,rgb,alpha)
def scene(skin_alpha=255,skull_alpha=255,brain_alpha=255,clip=False):
    s=[]  # (verts,tris,rgb,alpha,clip_in_object_space)
    for _id,_n,v,t in brain:
        if _id in brain_meta.get('context',[]): continue
        s.append((v+OFF,t,(205,125,135),brain_alpha,clip))
    for _id,_n,v,t in skull: s.append((v+OFF,t,(222,210,185),skull_alpha,clip))
    s.append((KV,KT,(40,210,230),254,False))
    s.append((GV,skin_tris,(196,150,124),skin_alpha,clip))
    return s
def render(items,size=720,yaw=0.0,crop=(-0.11,0.11,-0.02,0.20)):
    # crop in centred coords (centre y .265)
    tris=[];cols=[];alphas=[]
    cy,sy=np.cos(yaw),np.sin(yaw); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    for v,t,rgb,a,clip in items:
        if a==0: continue
        if clip:  # keep x<0 half in OBJECT space (true sagittal cutaway)
            t=t[v[t][:,:,0].mean(1)<0.002]
        vv=(v-np.array([0,0.265,0.02]))@Ry.T
        tri=vv[t]
        if len(tri)==0: continue
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        light=np.array([-0.35,0.55,0.76]);light/=np.linalg.norm(light)
        shade=np.clip(0.34+0.76*np.abs(n@light),0,1)
        tris.append(tri); cols.append((np.array(rgb)*shade[:,None]).clip(0,255)); alphas.append(np.full(len(tri),a))
    tri=np.vstack(tris); col=np.vstack(cols).astype(int); al=np.concatenate(alphas)
    x0,x1,y0,y1=crop
    px=(tri[:,:,0]-x0)/(x1-x0)*size; py=size-(tri[:,:,1]-y0)/(y1-y0)*size
    order=np.argsort(tri[:,:,2].mean(1))
    img=Image.new('RGBA',(size,size),(22,22,28,255))
    # opaque pass then alpha pass (skin) in depth order within each
    for mode in ['opaque','alpha','xray']:
        layer=Image.new('RGBA',(size,size),(0,0,0,0)); dr=ImageDraw.Draw(layer)
        for i in order:
            m='xray' if al[i]==254 else ('alpha' if al[i]<255 else 'opaque')
            if m!=mode: continue
            dr.polygon([(px[i,0],py[i,0]),(px[i,1],py[i,1]),(px[i,2],py[i,2])],
                       fill=(int(col[i,0]),int(col[i,1]),int(col[i,2]),255 if mode=='xray' else int(al[i])))
        img=Image.alpha_composite(img,layer)
    return img.convert('RGB')
def font(s=20):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
S=640
panels=[("GHOST SKIN+SKULL: brain + Kevin-scale figure (x-ray cyan)",render(scene(skin_alpha=46,skull_alpha=70),size=S)),
        ("SAGITTAL CUTAWAY: skull/brain half removed, figure x-ray",render(scene(skin_alpha=0,clip=True),size=S,yaw=1.35)),
        ("BRAIN + GHOST SKULL 3/4, figure x-ray in cranial cavity",render(scene(skin_alpha=0,skull_alpha=60),size=S,yaw=0.55))]
img=Image.new('RGB',(S*3,S+70),(16,16,20)); dr=ImageDraw.Draw(img)
for i,(label,im) in enumerate(panels):
    img.paste(im,(i*S,0)); dr.text((i*S+10,S+8),label,fill=(240,240,240),font=font(17))
    dr.text((i*S+10,S+36),"BodyParts3D (c) DBCLS CC BY-SA 2.1 JP via brainlocation; GNM Apache-2.0",fill=(170,170,170),font=font(13))
img.save(f"{ROOT}/proof/interior_head_kevin_scale.png"); print("saved",img.size)
# export combined interior OBJ (skull+brain, GNM frame, metres) for parent integration
with open(f"{ROOT}/data/interior_skull_brain.obj","w") as f:
    f.write("# BodyParts3D 4.0 (c) The Database Center for Life Science, CC BY-SA 2.1 Japan\n")
    f.write("# via brainlocation.com derived meshes; aligned into GNM metre frame, offset "+str(OFF.tolist())+"\n")
    off=1
    for tag,meshes in [('brain',brain),('skull',skull)]:
        for _id,name,v,t in meshes:
            if tag=='brain' and _id in brain_meta.get('context',[]): continue
            f.write(f"o {tag}_{_id}_{name.replace(' ','_')}\n")
            for p in v+OFF: f.write(f"v {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
            for tri in t: f.write(f"f {tri[0]+off} {tri[1]+off} {tri[2]+off}\n")
            off+=len(v)
print("obj written")
