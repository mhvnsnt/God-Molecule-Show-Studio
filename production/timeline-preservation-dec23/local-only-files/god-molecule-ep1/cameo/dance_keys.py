import sys,math; sys.path.insert(0,'.')
import numpy as np, render_lib_cameo as R
from PIL import Image,ImageDraw
def q(axis,deg):
 a=math.radians(deg)/2; v=np.zeros(3); v[axis]=math.sin(a); return np.array([*v,math.cos(a)])
def pose(L,Rr,Lf=0,Rf=0,hips=0,head=0):
 return {111:q(2,L),133:q(2,Rr),110:q(2,Lf),132:q(2,Rf),139:q(2,hips),115:q(2,head)}
R.set_clip("idle_default_masc")
tests=[("AKA red R up",pose(-15,-155)),("AO blue L up",pose(-155,-15)),("MAZETARA mix",pose(-95,-95,-50,50)),("MURASAKI purple both up",pose(-165,-165)),("MIDORI green sway",pose(-90,-35,0,0,8,10)),("twist hold",pose(-120,-60,-40,0,-10,-12))]
ims=[]
for name,ex in tests:
 R.EXTRA_ROT=ex; im,_=R.frame(0.5,0.35,180); im=im.resize((480,270)); ImageDraw.Draw(im).text((10,10),name,fill=(255,255,0)); ims.append(im); print(name,flush=True)
sheet=Image.new('RGB',(960,810))
for i,im in enumerate(ims): sheet.paste(im,((i%2)*480,(i//2)*270))
sheet.save("dance_keys.png")
