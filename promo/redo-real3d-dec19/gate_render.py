"""Render oral-gate frames: head yaw/pitch extremes, jaw open, front+profile."""
import numpy as np, os, sys, subprocess, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import Rig, Rz
W=os.path.dirname(os.path.abspath(__file__))
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
dive=np.load(os.path.join(W,"dive.npy"),mmap_mode="r")
C=np.array([0.0,-0.05,0.40])
CASES=[ # label, head(pitch,yaw,roll), jaw, AA, cam_az_deg, dist
 ("yaw-0.80", (0.0,-0.80,0.0),0.5,0.8,0,2.0),
 ("yaw-0.55", (0.0,-0.55,0.0),0.5,0.8,0,2.0),
 ("yaw0",     (0.0,0.0,0.0),  0.5,0.8,0,2.0),
 ("yaw+0.55", (0.0,0.55,0.0), 0.5,0.8,0,2.0),
 ("yaw+0.80", (0.0,0.80,0.0), 0.5,0.8,0,2.0),
 ("pitch-0.30 yaw-0.55",(-0.30,-0.55,0.0),0.5,0.8,0,2.0),
 ("pitch+0.40 yaw+0.55",(0.40,0.55,0.0),0.5,0.8,0,2.0),
 ("profile yaw-0.80", (0.0,-0.80,0.0),0.5,0.8,-55,2.0),
 ("profile yaw+0.80", (0.0,0.80,0.0), 0.5,0.8,55,2.0),
 ("jaw1 yaw-0.80", (0.1,-0.80,0.1),1.0,0.8,0,2.0),
 ("blink yaw+0.60",(0.0,0.60,0.0),0.2,0.3,0,2.0),
 ("MM yaw-0.60",   (0.0,-0.60,0.0),0.0,0.0,0,2.0),
]
outdir=os.path.join(W,"gate_v2"); os.makedirs(outdir,exist_ok=True)
raster=subprocess.Popen([os.path.join(W,"raster3"),os.path.join(W,"static")],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
from PIL import Image, ImageDraw
imgs=[]
for label,head,jaw,aa,az,dist in CASES:
    head=np.array(head,float)
    rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0),
          "eye.L":(0,head[1]*0.5,0),"eye.R":(0,head[1]*0.5,0)}
    pose=mars.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
    kpose=np.array([np.eye(4)]*len(kev.bones))
    azr=math.radians(az); cam=C+np.array([math.sin(azr)*dist,-math.cos(azr)*dist,0.06]); tgt=C+np.array([0,0,0.02])
    hdr=np.zeros(20,np.float32)
    hdr[:3]=cam; hdr[3:6]=tgt; hdr[6]=50; hdr[7:10]=[1,1,1]
    hdr[10:13]=[0.85,0.9,1.1]; hdr[13:16]=[0,0,0.004]; hdr[16]=1.05; hdr[17]=0.55; hdr[18]=0.62; hdr[19]=0
    keyvals=np.zeros(25,np.float32)
    KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
    kv={"AA":aa,"tongue_up":0.4*jaw}
    if "blink" in label: kv["blink_L"]=kv["blink_R"]=1.0
    if label.startswith("MM"): kv["MM"]=0.8
    for j,k in enumerate(KEYS): keyvals[j]=kv.get(k,0.0)
    allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
    raster.stdin.write(hdr.tobytes()); raster.stdin.write(np.ascontiguousarray(dive[24]).tobytes())
    raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
    raster.stdin.write(np.eye(4,dtype=np.float32).tobytes()); raster.stdin.flush()
    raw=raster.stdout.read(854*480*3)
    im=Image.frombytes("RGB",(854,480),raw)
    fn=os.path.join(outdir,label.replace(" ","_").replace("+","p")+".png"); im.save(fn)
    crop=im.crop((180,40,674,440)).resize((494,400))
    d=ImageDraw.Draw(crop); d.rectangle([0,0,300,22],fill=(0,0,0)); d.text((6,5),label,fill=(255,255,0))
    imgs.append(crop); print(label,"ok")
raster.stdin.close(); raster.wait()
sheet=Image.new("RGB",(494*4,400*3),(20,20,20))
for i,im in enumerate(imgs): sheet.paste(im,((i%4)*494,(i//4)*400))
sheet.save(os.path.join(outdir,"gate_sheet_v2.jpg"),quality=88)
print("sheet",os.path.join(outdir,"gate_sheet_v2.jpg"))
