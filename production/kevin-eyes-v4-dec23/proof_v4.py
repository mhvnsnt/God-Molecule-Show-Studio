import sys, numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23")
import render_v4 as R
import render_v3 as R3orig
from PIL import Image, ImageDraw
W="/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/proof"
CAM=[0.55,-0.004,0.785]; CTR=[0.05,-0.004,0.77]
def shot(name,objs,cam=CAM,ctr=CTR,size=(900,620),fov=26):
    img,_=R.render_z(objs,cam,ctr,size,fov); img.save(f"{W}/{name}"); print(name,flush=True); return img
# original painted (no cut/globes, original colors)
orig_vc=R3orig.vc.copy()
# note R3orig.vc was mutated by render_v4 import (same module) -> reload colors from npz
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
lv=d["p1_lv"]; cols=d["p1_cols"].astype(float)
vc0=np.zeros((len(R.head),3));cnt=np.zeros(len(R.head));np.add.at(vc0,lv,cols);np.add.at(cnt,lv,1);vc0/=cnt[:,None]
panels=[]
panels.append(("1 ORIGINAL painted eyes zoom (measured)",shot("v4_01_orig_zoom.png",[(R.head,R.V,vc0)])))
panels.append(("2 V4 seated ON painted fissure rest",shot("v4_02_rest_zoom.png",R.face_objects(R.head_pose(seal=0.4)))))
panels.append(("3 V4 blink whole-eye",shot("v4_03_blink_zoom.png",R.face_objects(R.head_pose(blink=1,seal=0.4),blink=1))))
panels.append(("4 V4 talk",shot("v4_04_talk_zoom.png",R.face_objects(R.head_pose(aa=0.85,jaw=0.22,squint=0.35,cheek=0.5,nostril=0.5,jawline=0.5),jaw=0.22,tongue_key="tongue_up"),[0.55,-0.004,0.765],[0.05,-0.004,0.75])))
panels.append(("5 V4 face rest",shot("v4_05_face.png",R.face_objects(R.head_pose(seal=0.4)),[0.62,-0.004,0.78],[0.02,-0.004,0.75],(760,620),36)))
panels.append(("6 V4 side",shot("v4_06_side.png",R.face_objects(R.head_pose(seal=0.4)),[0.30,0.52,0.81],[0.03,-0.01,0.76],(760,620),34)))
# contact 2 rows
cols_n=3; rows=[panels[:3],panels[3:]]
Wd=max(sum(p[1].width for p in r) for r in rows); Ht=sum(max(p[1].height for p in r)+30 for r in rows)
contact=Image.new("RGB",(Wd,Ht),(10,12,20)); dr=ImageDraw.Draw(contact); y=0
for r in rows:
    x=0
    for name,img in r:
        dr.text((x+8,y+8),name+"  NOT APPROVED",fill=(255,230,120)); contact.paste(img,(x,y+30)); x+=img.width
    y+=max(p[1].height for p in r)+30
contact.save("/home/hatch/workspace/your_files/god-molecule-kevin-eyes-v4-dec23-contact.jpg",quality=90)
print("contact",contact.size)
