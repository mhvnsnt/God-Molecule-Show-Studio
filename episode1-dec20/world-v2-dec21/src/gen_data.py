#!/usr/bin/env python3
"""Generate seeded planet data for world upgrade renderer. Own code.
Palettes/seeds = held registry (20261-20266). CC0 detail = Poly Haven (manifest in assets/).
No GTA/NMS assets or code."""
import json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"out/data"; OUT.mkdir(parents=True,exist_ok=True)
def hx(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
FAM={
 "lush":dict(deep="#0b3d5c",shallow="#1b7f8e",beach="#d9c08a",low="#3f7d3a",mid="#6a9a44",high="#8a7a52",rock="#6b6259",snow="#eef4f2",veg="#2e6b34",atmo="#7fd4ff",sky_top="#1a3a6b",sky_hor="#bfe3e0",flora="#ff7fb0",tex="leafy_grass"),
 "savanna":dict(deep="#14425e",shallow="#2b8a8a",beach="#e3c184",low="#b08a44",mid="#c49a4e",high="#9a6b3c",rock="#7a4f30",snow="#f2e6cc",veg="#7d8a3a",atmo="#ffd9a0",sky_top="#3a4a7a",sky_hor="#f6cf96",flora="#d95f43",tex="cracked_red_ground"),
 "violet_ocean":dict(deep="#1c1e5e",shallow="#3a5fb0",beach="#cbb8d9",low="#4a6b8a",mid="#5e7fa0",high="#7a6b9a",rock="#554a6b",snow="#e8e4f4",veg="#3a8a7a",atmo="#b79aff",sky_top="#241a4e",sky_hor="#d9b8e8",flora="#5ff2d0",tex="coral_ground_02"),
 "crystal":dict(deep="#0e2a4a",shallow="#1f6f9a",beach="#b8d4d9",low="#3a7a6b",mid="#4a9a8a",high="#6bb0a0",rock="#4a5e6b",snow="#f4fbff",veg="#2b8a6b",atmo="#9affd9",sky_top="#123a5e",sky_hor="#c8f0e0",flora="#7fe8ff",tex="rock_face"),
 "ember":dict(deep="#3a1410",shallow="#8a3a1c",beach="#d9a06b",low="#8a5a34",mid="#a06b3c",high="#6b4030",rock="#4a2e26",snow="#e8d9c8",veg="#5e6b2e",atmo="#ffab6b",sky_top="#2e1a2e",sky_hor="#f0a868",flora="#ffb03a",tex="red_dirt_mud_01"),
 "frost":dict(deep="#123a5e",shallow="#3a7ab0",beach="#d9e4ea",low="#7a9a9a",mid="#9ab8b0",high="#b8ccd4",rock="#6b7d8a",snow="#ffffff",veg="#3a6b5e",atmo="#c8e8ff",sky_top="#1c2e5e",sky_hor="#d4ecf6",flora="#ff9ad9",tex="snow_02")}
# sea/cloud/temp exact from held registry world_registry.json
PLANETS=[(20261,"lush","Luph-73","mushroom",False,.431,.436),(20262,"savanna","Simidr-19","coral",False,.549,.531),
(20263,"violet_ocean","Thokaor-23","crystal",False,.555,.269),(20264,"crystal","Ylaeio-2","crystal",False,.497,.273),
(20265,"ember","Lukaph-62","coral",True,.467,.485),(20266,"frost","Ekmi-9","coral",True,.449,.596)]
def up(grid,w,h,px=False,py=False):
 # fast bilinear via PIL; periodic axes by wrapping grid edge before resize
 g=grid.astype(np.float32)
 if px: g=np.concatenate([g,g[:,:1]],axis=1)
 if py: g=np.concatenate([g,g[:1,:]],axis=0)
 im=Image.fromarray(g,mode="F").resize((w+ (1 if px else 0),h+(1 if py else 0)),Image.BILINEAR)
 a=np.asarray(im,dtype=np.float32)
 return a[:h,:w].copy()
def fbm(w,h,seed,oct=7,base=4,px=False,py=False,ridged=False):
 rng=np.random.default_rng(seed);out=np.zeros((h,w),np.float32);amp=1;tot=0
 for o in range(oct):
  gw=base*(2**o)+1;gh=max(2,int(gw*h/w))+1
  n=up(rng.random((gh,gw),dtype=np.float32),w,h,px,py)
  if ridged: n=(1-np.abs(2*n-1));n=n*n
  out+=amp*n;tot+=amp;amp*=0.52
 out/=tot;lo,hi=np.percentile(out,1),np.percentile(out,99)
 return np.clip((out-lo)/max(hi-lo,1e-6),0,1)
def warp(f,seed,s=0.05,px=False,py=False):
 h,w=f.shape;dx=(fbm(w,h,seed+101,4,3,px,py)-.5)*2*s*w;dy=(fbm(w,h,seed+202,4,3,px,py)-.5)*2*s*h
 yy,xx=np.mgrid[0:h,0:w].astype(np.float32);sx=xx+dx;sy=yy+dy
 sx=np.mod(sx,w) if px else np.clip(sx,0,w-1); sy=np.mod(sy,h) if py else np.clip(sy,0,h-1)
 x0=np.floor(sx).astype(int);y0=np.floor(sy).astype(int);x1=(x0+1)%w;y1=(y0+1)%h
 fx=sx-x0;fy=sy-y0
 return (f[y0,x0]*(1-fx)+f[y0,x1]*fx)*(1-fy)+(f[y1,x0]*(1-fx)+f[y1,x1]*fx)*fy
def ramp(stops,x):
 out=np.zeros(x.shape+(3,),np.float32)
 for (p0,c0),(p1,c1) in zip(stops[:-1],stops[1:]):
  m=(x>=p0)&(x<=p1);u=np.clip((x-p0)/max(p1-p0,1e-6),0,1)[...,None]
  out=np.where(m[...,None],c0*(1-u)+c1*u,out)
 return np.where((x<stops[0][0])[...,None],stops[0][1],np.where((x>stops[-1][0])[...,None],stops[-1][1],out))
def sprite(kind,pal,seed,size=256):
 im=Image.new("RGBA",(size,size),(0,0,0,0));d=ImageDraw.Draw(im);rng=np.random.default_rng(seed)
 trunk=tuple(int(v*255) for v in pal["rock"]*.65)+(255,);leaf=tuple(int(v*255) for v in pal["veg"])+(255,)
 leaf2=tuple(int(v*255) for v in np.clip(pal["veg"]*1.4+.1,0,1))+(255,);acc=tuple(int(v*255) for v in pal["flora"])+(255,);cx=size//2
 if kind=="mushroom":
  d.polygon([(cx-18,size),(cx+18,size),(cx+11,size*.5),(cx-11,size*.5)],fill=(232,220,202,255))
  d.pieslice([cx-size*.44,size*.05,cx+size*.44,size*.74],180,360,fill=acc)
  for _ in range(18):
   x=cx+rng.normal(0,size*.23);y=size*.3+rng.normal(0,size*.09);r=rng.uniform(4,12)
   d.ellipse([x-r,y-r,x+r,y+r],fill=(255,250,240,235))
 elif kind=="crystal":
  for i,(dx,hh,ww) in enumerate([(-.22,.62,.14),(0,.95,.18),(.22,.56,.13),(-.38,.4,.1),(.38,.44,.1)]):
   x=cx+dx*size;top=size*(1-hh);c=acc if i==1 else leaf2
   d.polygon([(x-ww*size/2,size),(x,top),(x+ww*size/2,size)],fill=c)
   d.polygon([(x,top),(x+ww*size/2,size),(x,size)],fill=tuple(int(v*.5) for v in c[:3])+(255,))
 elif kind=="coral":
  for _ in range(11):
   x=cx+rng.normal(0,size*.2);hh=rng.uniform(.35,.85)*size
   d.line([x,size,x+rng.normal(0,28),size-hh],fill=acc,width=int(rng.uniform(10,24)))
   d.ellipse([x-13,size-hh-13,x+13,size-hh+13],fill=leaf2)
 else:
  d.polygon([(cx-10,size),(cx+10,size),(cx+4,size*.45),(cx-4,size*.45)],fill=trunk)
  for i in range(30):
   x=cx+rng.normal(0,size*.17);y=size*.34+rng.normal(0,size*.15);r=rng.uniform(size*.07,size*.16)
   d.ellipse([x-r,y-r,x+r,y+r],fill=leaf if i%3 else leaf2)
  for _ in range(12):
   x=cx+rng.normal(0,size*.2);y=size*.34+rng.normal(0,size*.17);d.ellipse([x-5,y-5,x+5,y+5],fill=acc)
 arr=np.asarray(im.filter(ImageFilter.GaussianBlur(.7))).astype(np.float32)
 yy,xx=np.mgrid[0:size,0:size].astype(np.float32)
 v=yy/size; u=(xx-cx)/size
 noise=np.asarray(Image.fromarray((rng.random((32,32))*255).astype(np.uint8)).resize((size,size),Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
 shade=(0.52+0.62*(1-v))*(0.82+0.36*np.clip(u+0.5,0,1))*(0.80+0.40*noise)  # sun upper-right, AO base
 arr[...,:3]*=shade[...,None]
 alpha=arr[...,3]
 edge=np.clip(alpha-np.asarray(Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32),0,255)/255
 rim=edge*np.clip(u+0.35,0,1)*(1-v)
 arr[...,:3]+=rim[...,None]*np.array([70,58,34],np.float32)  # warm rim light
 arr[...,3]=np.clip((alpha-16)*1.28,0,255)  # alpha erosion: no hard cartoon edge
 return np.clip(arr,0,255).astype(np.uint8)
import sys
ONLY=int(sys.argv[1]) if len(sys.argv)>1 else None
meta=[]
for seed,fam,name,flora,ring,sea,cloud in PLANETS:
 if ONLY and seed!=ONLY: continue
 pal={k:hx(v) for k,v in FAM[fam].items() if k!="tex"}; rng=np.random.default_rng(seed)
 temp=0.0
 # NOTE rng sequence differs from planetgen (name/flora draws) - sea etc are own; registry names/seeds kept
 # equirect 2048x1024
 tw,th=1024,512
 cont=warp(fbm(tw,th,seed*7+1,8,3,px=True),seed*7+2,.05,px=True)
 ridge=fbm(tw,th,seed*7+3,7,5,px=True,ridged=True)
 height=np.clip(.78*cont+.42*ridge-.1,0,1);moist=fbm(tw,th,seed*7+4,6,4,px=True)
 lat=np.abs(np.linspace(-1,1,th))[:,None]*np.ones((1,tw),np.float32)
 e=np.clip((height-sea)/max(1-sea,1e-6),0,1)
 alb=ramp([(0,pal["deep"]),(.55,pal["deep"]),(.86,pal["shallow"]),(1,pal["beach"])],np.clip(height/sea,0,1))
 land=ramp([(0,pal["beach"]),(.06,pal["low"]),(.35,pal["mid"]),(.62,pal["high"]),(.82,pal["rock"]),(1,pal["snow"])],e)
 veg=np.clip((moist-.4)*2.2,0,1)*((e>.03)&(e<.55))
 land=land*(1-veg[...,None]*.55)+pal["veg"]*(veg[...,None]*.55)
 alb=np.where((height>=sea)[...,None],land,alb)
 ice=np.clip((lat-.76+(moist-.5)*.1)*6,0,1)
 icecol=pal["snow"]*(0.82+0.3*moist[...,None])+pal["atmo"]*(0.22*(1-moist[...,None]))
 alb=alb*(1-ice[...,None]*.85)+icecol*(ice[...,None]*.85)
 grain=fbm(tw,th,seed*7+5,5,64,px=True);alb*=(.86+.28*grain[...,None])
 tint=fbm(tw,th,seed*7+6,6,4,px=True)
 tmix=np.clip((tint-.52)*1.7,0,.42)*(height>=sea)
 alb=alb*(1-tmix[...,None])+(pal["veg"]*.55+pal["flora"]*.45)*tmix[...,None]
 tmix2=np.clip((.48-tint)*1.7,0,.35)*(height<sea)
 alb=alb*(1-tmix2[...,None])+(pal["shallow"]*.6+pal["atmo"]*.4)*tmix2[...,None]
 cl=warp(fbm(tw,th,seed*13+9,7,4,px=True),seed*13+10,.08,px=True)
 wisp=fbm(tw,th,seed*13+11,5,3,px=True)
 cloud_a=np.clip((cl-(1-cloud*0.92))*2.05,0,1)**1.35*np.clip(1.15-lat*.5,.3,1)*(0.72+0.5*wisp)
 cloud_a=np.asarray(Image.fromarray((np.clip(cloud_a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)/255
 cloud_a=np.clip(cloud_a*1.3,0,1)
 # surface tile 512 periodic both axes, height in world units via C scale
 N=512
 sc=warp(fbm(N,N,seed*19+1,8,3,px=True,py=True),seed*19+2,.06,px=True,py=True)
 sr=fbm(N,N,seed*19+3,7,5,px=True,py=True,ridged=True)
 sh=np.clip(.72*sc+.45*sr-.12,0,1)  # 0..1, sea level in C = SEA_H
 sm=fbm(N,N,seed*19+4,6,4,px=True,py=True)
 sea_h=0.42
 ee=np.clip((sh-sea_h)/max(1-sea_h,1e-6),0,1)
 salb=ramp([(0,pal["beach"]*.9),(.05,pal["low"]),(.35,pal["mid"]),(.62,pal["high"]),(.82,pal["rock"]),(1,pal["snow"])],ee)
 sveg=np.clip((sm-.38)*2.4,0,1)*((ee>.02)&(ee<.6))
 salb=salb*(1-sveg[...,None]*.6)+pal["veg"]*(sveg[...,None]*.6)
 stint=fbm(N,N,seed*19+5,6,4,px=True,py=True)
 smix=np.clip((stint-.5)*1.8,0,.4)*(ee>.02)
 salb=salb*(1-smix[...,None])+(pal["veg"]*.5+pal["flora"]*.5)*smix[...,None]
 wet=np.clip((sea_h+.03-sh)*8,0,1);salb*= (1-wet[...,None]*.35)
 # sun shadow map: march toward sun dir (sun azimuth from +x/+z quadrant, elevation)
 sun=np.array([.55,.62,.45]);sun/=np.linalg.norm(sun)
 shadow=np.ones((N,N),np.float32);H=sh*26.0
 for step in range(1,24):
  d=step*1.5;ox=int(round(sun[0]/sun[1]*d/240*N));oz=int(round(sun[2]/sun[1]*d/240*N))
  shifted=np.roll(np.roll(H,oz,axis=0),ox,axis=1)
  shadow=np.minimum(shadow,np.clip(1-(shifted-(H+d))/6.0,0,1))
 shadow=np.clip(shadow,0.15,1)
 # AO from local height vs blurred
 blur=np.asarray(Image.fromarray((sh*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255
 ao=np.clip(1-(blur-sh)*1.6,.45,1)
 # flora instances on land
 frng=np.random.default_rng(seed*23+4);inst=[]
 tries=0
 while len(inst)<9000 and tries<60000:
  tries+=1;x,z=frng.uniform(0,240,2);ix,iz=int(x/240*N)%N,int(z/240*N)%N
  if sh[iz,ix]<sea_h+.015 or sh[iz,ix]>sea_h+.42: continue
  if sm[iz,ix]<.32 and frng.random()<.7: continue
  inst.append([x,sh[iz,ix]*26.0,z,frng.uniform(1.6,4.6),frng.random()])
 inst=np.array(inst,np.float32)
 rocks=[]
 while len(rocks)<900:
  x,z=frng.uniform(0,240,2);ix,iz=int(x/240*N)%N,int(z/240*N)%N
  if sh[iz,ix]<sea_h-.02: continue
  rocks.append([x,sh[iz,ix]*26.0,z,frng.uniform(.5,2.4),frng.random()])
 rocks=np.array(rocks,np.float32)
 # CC0 detail 512 raw
 tex=FAM[fam]["tex"];det={}
 for kind in ["Diffuse","nor_gl","Rough"]:
  im=Image.open(ROOT/f"assets/{tex}_{kind}_1k.jpg").convert("RGB").resize((512,512),Image.LANCZOS)
  det[kind]=np.asarray(im).astype(np.float32)/255
 np.savez(OUT/f"planet_{seed}.npz",alb=alb.astype(np.float32),height=height,water=(height<sea).astype(np.float32),
   cloud=cloud_a.astype(np.float32),sh=sh,salb=salb.astype(np.float32),shadow=shadow,ao=ao,inst=inst,rocks=rocks,
   sprite=sprite(flora,pal,seed),sprite2=sprite("tree",pal,seed+1),
   det_diff=det["Diffuse"],det_nor=det["nor_gl"],det_rough=det["Rough"],
   pal=np.array([pal[k] for k in ["deep","shallow","beach","low","mid","high","rock","snow","veg","atmo","sky_top","sky_hor","flora"]],np.float32),
   sea=sea,sea_h=sea_h,ring=ring)
 meta.append(dict(seed=seed,family=fam,name=name,flora=flora,ring=ring,cc0_tex=tex,sea=round(sea,3),
   water_fraction=round(float((height<sea).mean()),3),flora_instances=int(len(inst)),rocks=int(len(rocks)),
   equirect_sha256=hashlib.sha256(alb.tobytes()).hexdigest()))
 print(meta[-1])
if ONLY: raise SystemExit
# splats binary
z=np.load(Path.home()/"workspace/god-molecule-dec19/work/god_molecule_world.npz")
np.savez(OUT/"splats.npz",pos=z["pos"],col=z["col"],scale=z["scale"],quat=z["quat"],opa=z["opa"],level=z["level"])
print("splats",len(z["pos"]),{int(k):int((z["level"]==k).sum()) for k in np.unique(z["level"])})
json.dump(meta,open(OUT/"planets_meta.json","w"),indent=2)
