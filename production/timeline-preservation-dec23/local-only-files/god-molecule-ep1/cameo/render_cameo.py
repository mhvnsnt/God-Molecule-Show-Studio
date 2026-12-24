import sys,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_lib_cameo as R
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
FPS=12; DUR=16.0; N=int(FPS*DUR)
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
def q(axis,deg):
 a=math.radians(deg)/2; v=np.zeros(3); v[axis]=math.sin(a); return np.array([*v,math.cos(a)])
# dance keyframes: t, Larm,Rarm,Lfore,Rfore,hipsZ,headZ,label,color
KEYS=[(0,-15,-15,0,0,0,0,"MOCHI CHAO DANCE - 3D",(255,255,255)),
(0.5,-15,-155,0,0,-4,6,"AKA - RED",(255,60,60)),
(1.0,-15,-155,0,0,4,-6,"AKA - RED",(255,60,60)),
(1.5,-155,-15,0,0,4,-6,"AO - BLUE",(70,140,255)),
(2.0,-155,-15,0,0,-4,6,"AO - BLUE",(70,140,255)),
(2.5,-95,-95,-55,55,0,0,"MAZETARA - MIX IT",(255,120,220)),
(3.0,-95,-95,55,-55,0,0,"MAZETARA - MIX IT",(255,120,220)),
(3.5,-165,-165,0,0,0,0,"MURASAKI - PURPLE",(190,90,255)),
(4.5,-165,-165,0,0,0,0,"MURASAKI - PURPLE",(190,90,255)),
(5.0,-90,-35,0,0,8,10,"MIDORI - GREEN",(70,230,120)),
(5.5,-35,-90,0,0,-8,-10,"MIDORI - GREEN",(70,230,120)),
(6.0,-120,-60,-40,0,-10,-12,"TWIST",(255,220,90)),
(6.5,-60,-120,0,-40,10,12,"TWIST",(255,220,90)),
(7.0,-165,-165,0,0,0,0,"MURASAKI - PURPLE",(190,90,255)),
(8.0,-15,-15,0,0,0,0,"HOLD",(255,255,255))]
def smooth(u): return u*u*(3-2*u)
def dance_pose(dt):
 for a,b in zip(KEYS,KEYS[1:]):
  if a[0]<=dt<=b[0]:
   u=smooth((dt-a[0])/(b[0]-a[0])); vals=[a[i]+(b[i]-a[i])*u for i in range(1,7)]
   return vals,(a[7] if u<0.5 else b[7]),(a[8] if u<0.5 else b[8])
 return list(KEYS[-1][1:7]),KEYS[-1][7],KEYS[-1][8]
def render(i):
 t=i/FPS; R.EXTRA_ROT={}; R.EXTRA_TRANS={}; R.MORPH_OVERRIDE={}; R.XOFF=0; R.SCALE=228
 # blink pulses every ~2.7s, talk viseme in talk segment
 blink=max(0,1-abs((t%2.7)-0.12)/0.12) if (t%2.7)<0.24 else 0
 R.MORPH_OVERRIDE[142]=[blink,blink]
 if t<2.5:
  R.set_clip("walk_default_masc"); ct=t%0.93; yaw=180; R.XOFF=-260+260*(t/2.5); label="CAPE JONES - NEW DEFAULT WALK (REAL 3D)"; col=(255,230,120)
 elif t<4.5:
  R.set_clip("talk_gesture"); ct=(t-2.5)%4.0; yaw=180; label="TALK + BLINK - JAW / VISEME / BLINK MORPHS"; col=(255,230,120)
  w=np.zeros(13); w[[0,3,1,4][int(t*4)%4]]=0.7; R.MORPH_OVERRIDE[140]=w
 elif t<12.5:
  R.set_clip("idle_default_masc"); ct=(t-4.5)%4.0; yaw=180+18*math.sin((t-4.5)*math.pi/2)
  (L,Rr,Lf,Rf,hips,head),label,col=dance_pose(t-4.5)
  R.EXTRA_ROT={111:q(2,L),133:q(2,Rr),110:q(2,Lf),132:q(2,Rf),139:q(2,hips),115:q(2,head)}
  R.EXTRA_TRANS={139:np.array([0,abs(math.sin((t-4.5)*math.pi*2))*0.045,0])}  # beat bounce
 elif t<14.5:
  R.set_clip("stance_jojo_point_r7"); ct=(t-12.5)%4.0; yaw=180-90*((t-12.5)/2); label="WESTERN HEART NEXT - PANTERA FIGHT CAMEO"; col=(255,150,80)
 else:
  R.set_clip("wave"); ct=(t-14.5)%4.0; yaw=180; label="MARS LEAVES THEM TO FIGHT - TRIPPEDD LINKED UNIVERSES"; col=(160,230,255)
 im,mask=R.frame(ct,0.35,yaw)
 d=ImageDraw.Draw(im,'RGBA')
 if 4.5<=t<12.5:  # color orbs, stage light wash
  d.ellipse([330,60,630,360],fill=col+(38,))
 d.rectangle([0,0,960,54],fill=(8,4,20,235)); d.text((16,10),label,fill=col,font=font if len(label)<46 else small)
 d.text((16,505),"God Molecule Ep1 cameo proof - real 3D Tripo rig, CPU raster, temp beat (song not held)",fill=(220,220,235),font=small)
 im.save(f"frames/f{i:04d}.png"); return i
if __name__=="__main__":
 os.makedirs("frames",exist_ok=True)
 with Pool(6) as p:
  for done in p.imap_unordered(render,range(N)):
   if done%24==0: print(done,flush=True)
 print("FRAMES DONE",N)
