#!/usr/bin/env python3
"""Fresh Gaussian splat scene generator for God Molecule explained cut.
Each splat: x y z r g b scale opacity (float32). Soft 3D colored blobs.
Scenes are new splat art built for explanation, not held renderer output."""
import numpy as np, json, pathlib
rng=np.random.default_rng(20261223)
OUT=pathlib.Path.home()/"workspace/god-molecule-splat-explained-dec23/scenes"
OUT.mkdir(parents=True,exist_ok=True)
def pack(pos,col,scale,opa):
    return np.column_stack([pos,col,np.full(len(pos),scale) if np.isscalar(scale) else scale,
                            np.full(len(pos),opa) if np.isscalar(opa) else opa]).astype(np.float32)
def sphere(n,r=1.0,c=(0,0,0),shell=0.0):
    v=rng.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1,keepdims=True)
    rad=r*(1-shell*rng.random(n)) if shell else np.full(n,r)
    return np.array(c)+v*rad[:,None],v
def tube(a,b,n,rad,col,scale=0.012,opa=0.85):
    a,b=np.array(a,float),np.array(b,float); t=rng.random(n)[:,None]
    p=a+(b-a)*t+rng.normal(scale=rad,size=(n,3))
    c=np.tile(np.array(col,float),(n,1))*(0.8+0.4*rng.random((n,1)))
    return pack(p,np.clip(c,0,1),scale,opa)
def ball(c,r,n,col,scale=None,opa=0.9,shell=0.25):
    p,v=sphere(n,r,c,shell)
    cc=np.tile(np.array(col,float),(n,1))*(0.65+0.55*rng.random((n,1)))
    return pack(p,np.clip(cc,0,1),scale or r*0.045,opa)
def stars(n=9000,r=9):
    p,v=sphere(n,r); c=np.tile([0.8,0.88,1.0],(n,1))*(0.4+0.6*rng.random((n,1)))
    return pack(p,c,0.02,0.8)
def brain(n=170000,base=(0.05,0.25,1.0),accent=(0.18,0.52,1.0),scale_mul=1.0):
    p,v=sphere(n,1.0)
    # two hemispheres, wrinkled folds
    fold=np.sin(9*v[:,0]+4*np.sin(7*v[:,1]))*np.sin(8*v[:,2]+3*v[:,0])
    rad=1.0+0.055*fold
    p=v*rad[:,None]; p[:,0]*=0.88; p[:,1]*=0.72; p[:,2]*=1.02
    p[:,0]+=np.sign(p[:,0])*0.045  # centre gap
    # flatten underside a little
    p[:,1]=np.where(p[:,1]<-0.45,-0.45+(p[:,1]+0.45)*0.45,p[:,1])
    mix=(0.5+0.5*fold)[:,None]
    c=np.array(base)*(1-mix)+np.array(accent)*mix
    c*= (0.55+0.65*rng.random((n,1)))
    # bright thought sparks inside folds
    sp=rng.random(n)>0.985; c[sp]=[0.9,0.97,1.0]
    return pack(p*scale_mul,np.clip(c,0,1),0.016*scale_mul,0.92)
def dreads(n_per=7000):
    parts=[]
    for i in range(16):
        ang=np.pi*(i/15)  # around top/sides in x-y, front z offset varied
        x0=np.cos(ang)*0.92; y0=0.45+np.sin(ang)*0.45; z0=rng.uniform(-0.25,0.45)
        length=rng.uniform(0.9,1.35)
        t=rng.random(n_per)
        p=np.column_stack([x0+np.sign(x0)*0.12*t+0.05*np.sin(6*t+i),
                           y0-length*t, z0+0.08*np.cos(5*t+i)])
        p+=rng.normal(scale=0.045,size=p.shape)
        c=np.tile([0.02,0.10,0.55],(n_per,1))*(0.6+0.8*rng.random((n_per,1)))
        parts.append(pack(p,np.clip(c,0,1),0.02,0.9))
    return np.vstack(parts)
scenes={}
# 1 explainer sphere: big visible blobs
p,v=sphere(26000,1.0,shell=0.12)
c=np.column_stack([0.25+0.5*(v[:,0]*.5+.5),0.45+0.4*(v[:,1]*.5+.5),np.full(len(p),1.0)])
scenes['splat_is']=np.vstack([pack(p,c,0.032,0.8),stars(4000)])
# 2 galaxy
n=190000; arm=rng.integers(0,3,n); t=rng.random(n)**0.65
ang=arm*2.094+t*4.6+rng.normal(scale=0.16+0.25*t)
rad=0.12+2.5*t
p=np.column_stack([rad*np.cos(ang),rng.normal(scale=0.05+0.10*(1-t)),rad*np.sin(ang)])
core=np.exp(-rad*1.4)[:,None]
c=np.array([0.35,0.55,1.0])*(1-core)+np.array([1.0,0.92,0.75])*core
pink=rng.random(n)>0.93; c[pink]=[1.0,0.45,0.75]
c*=0.5+0.7*rng.random((n,1))
scenes['universe']=np.vstack([pack(p,np.clip(c,0,1),0.022,0.85),stars(12000,10)])
# 3 planet
n=180000; p,v=sphere(n,1.35,shell=0.03)
noise=np.sin(5*v[:,0]+3*v[:,1])*np.sin(4*v[:,2]-2*v[:,0])+0.6*np.sin(11*v[:,1]+v[:,2])
land=noise>0.55; ice=np.abs(v[:,1])>0.86; cloud=(np.sin(9*v[:,0]-6*v[:,2])+np.sin(7*v[:,1]))>1.25
c=np.tile([0.02,0.28,0.85],(n,1)); c[land]=[0.05,0.55,0.30]; c[ice]=[0.9,0.96,1.0]; c[cloud]=[0.95,0.98,1.0]
c*=0.6+0.55*rng.random((n,1))
atmo_p,atmo_v=sphere(22000,1.46,shell=0.05)
scenes['planet']=np.vstack([pack(p,np.clip(c,0,1),0.02,0.95),
    pack(atmo_p,np.tile([0.3,0.65,1.0],(len(atmo_p),1)),0.03,0.28),stars(9000)])
# 4 Mars blue brain/head
head_shell_p,hv=sphere(45000,1.0,shell=0.02)
head_shell_p[:,0]*=0.95; head_shell_p[:,1]*=1.18; head_shell_p[:,2]*=1.02; head_shell_p[:,1]-=0.12
eyes=np.vstack([ball((-0.34,-0.28,0.92),0.10,9000,(1,1,1),0.018,1.0,0.15),
                ball((0.34,-0.28,0.92),0.10,9000,(1,1,1),0.018,1.0,0.15)])
mouth=tube((-0.28,-0.78,0.88),(0.28,-0.78,0.88),7000,0.025,(0.75,0.85,1.0),0.018,0.9)
scenes['mars_brain']=np.vstack([brain(175000),dreads(),
    pack(head_shell_p,np.tile([0.25,0.55,1.0],(len(head_shell_p),1)),0.02,0.035),eyes,mouth,stars(7000)])
# 5 inside Mars head: cavern + house + Kevin figure
cav_p,cv=sphere(70000,3.2,shell=0.08)
keep=cav_p[:,2]<0.4; cav_p=cav_p[keep]
cav=pack(cav_p,np.tile([0.03,0.16,0.65],(len(cav_p),1))*(0.5+0.8*rng.random((len(cav_p),1))),0.05,0.5)
floor_p=np.column_stack([rng.uniform(-2.4,2.4,35000),np.full(35000,-1.05)+rng.normal(scale=0.02,size=35000),rng.uniform(-1.6,1.6,35000)])
floor=pack(floor_p,np.tile([0.08,0.35,0.28],(35000,1))*(0.6+0.6*rng.random((35000,1))),0.035,0.9)
house=[]
# walls as splat slabs
for (cx,cy,cz,sx,sy,sz,col) in [(0,-0.35,-0.5,1.7,1.3,0.08,(0.95,0.75,0.45)),
 (-0.85,-0.35,0,0.08,1.3,1.0,(0.85,0.6,0.35)),(0.85,-0.35,0,0.08,1.3,1.0,(0.85,0.6,0.35)),
 (0,0.55,-0.25,1.95,0.12,1.25,(0.75,0.18,0.22))]:
    m=16000; pp=np.column_stack([cx+rng.uniform(-sx/2,sx/2,m),cy+rng.uniform(-sy/2,sy/2,m),cz+rng.uniform(-sz/2,sz/2,m)])
    house.append(pack(pp,np.tile(col,(m,1))*(0.65+0.5*rng.random((m,1))),0.03,0.95))
door=tube((0,-1.0,0.52),(0,-0.15,0.52),6000,0.09,(0.25,0.12,0.05),0.03,0.95)
# Kevin figure in front of house
fig=[ball((1.35,0.05,0.75),0.24,12000,(0.85,0.62,0.45),0.02,0.95,0.2),
     tube((1.35,-0.15,0.75),(1.35,-0.85,0.75),12000,0.17,(0.08,0.08,0.12),0.03,0.95),
     tube((1.2,-0.85,0.75),(1.15,-1.35,0.75),6000,0.07,(0.35,0.1,0.12),0.025,0.95),
     tube((1.5,-0.85,0.75),(1.55,-1.35,0.75),6000,0.07,(0.35,0.1,0.12),0.025,0.95)]
scenes['inside_mars']=np.vstack([cav,floor,door]+house+fig)
# 6 inside Kevin head: smaller brain, warmer
scenes['kevin_brain']=np.vstack([brain(150000,(0.45,0.15,0.85),(0.95,0.45,0.85)),
    pack(head_shell_p*0.92,np.tile([0.8,0.55,0.45],(len(head_shell_p),1)),0.02,0.03),stars(6000)])
# 7 molecule umbrella atoms
parts=[ball((0,0.25,0),0.42,42000,(0.15,0.75,1.0),0.025,0.95,0.3)]
for i in range(7):
    a=i/7*2*np.pi; c=(1.35*np.cos(a),-0.35+0.18*np.sin(2*a),1.35*np.sin(a))
    parts.append(tube((0,0.25,0),c,9000,0.045,(0.75,0.85,1.0),0.022,0.9))
    parts.append(ball(c,0.34,24000,[(1,0.35,0.3),(0.3,1,0.55),(1,0.8,0.25)][i%3],0.022,0.95,0.3))
parts.append(ball((0,1.25,0),0.30,24000,(1,0.95,0.9),0.022,0.95,0.3))
parts.append(tube((0,0.25,0),(0,1.25,0),9000,0.045,(0.75,0.85,1.0),0.022,0.9))
scenes['molecule']=np.vstack(parts+[stars(6000)])
# 8 atom
parts=[]
for i in range(26):
    a=rng.normal(size=3); a/=np.linalg.norm(a); c=tuple(a*rng.uniform(0,0.42))
    parts.append(ball(c,0.20,5000,(1,0.25,0.25) if i%2 else (0.2,0.45,1),0.02,0.95,0.25))
for ring,tilt in enumerate([0.0,1.05,2.1]):
    m=26000; th=rng.random(m)*2*np.pi; R=1.55
    pp=np.column_stack([R*np.cos(th),R*np.sin(th)*np.cos(tilt),R*np.sin(th)*np.sin(tilt)])
    pp+=rng.normal(scale=0.035,size=pp.shape)
    parts.append(pack(pp,np.tile([0.25,0.9,1.0],(m,1))*(0.6+0.6*rng.random((m,1))),0.025,0.9))
    ea=ring*2.1; ec=(R*np.cos(ea),R*np.sin(ea)*np.cos(tilt),R*np.sin(ea)*np.sin(tilt))
    parts.append(ball(ec,0.17,9000,(0.7,1,1),0.02,1.0,0.2))
scenes['atom']=np.vstack(parts+[stars(7000)])
# 9 recap nested rings/spheres
parts=[]
for r,col,n in [(2.6,(0.5,0.65,1),26000),(2.05,(0.1,0.5,0.9),24000),(1.5,(0.05,0.3,1),26000),
                (1.0,(0.65,0.35,0.95),22000),(0.55,(0.2,0.9,0.8),20000),(0.22,(1,0.6,0.3),16000)]:
    pp,vv=sphere(n,r,shell=0.04)
    parts.append(pack(pp,np.tile(col,(n,1))*(0.55+0.65*rng.random((n,1))),0.028,0.75))
scenes['recap']=np.vstack(parts+[stars(8000)])
meta={}
for k,v in scenes.items():
    v.tofile(OUT/(k+".bin")); meta[k]=int(len(v)); print(k,len(v))
meta['total_generated']=int(sum(meta.values()))
(OUT/"meta.json").write_text(json.dumps(meta,indent=1))
print("TOTAL",meta['total_generated'])
