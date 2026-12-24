import json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-clean-turn-dec20")
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance
from rig import Rz
from PIL import Image, ImageDraw
FPS,DUR=12,16.0
D="/home/hatch/workspace/god-molecule-kevin-fullanim-dec20"
bg=np.load(f"{CH}/bg_surface_lush_15.2.npy",mmap_mode="r")
cues=json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))["mouthCues"]
POSE={"A":{"MM":.8,"jaw":.05},"B":{"EE":.45,"jaw":.08},"C":{"EE":.35,"AA":.3,"jaw":.25},"D":{"AA":.8,"jaw":.5},"E":{"OH":.7,"jaw":.25},"F":{"OH":1.,"jaw":.08},"G":{"MM":.35,"EE":.3,"jaw":.05},"H":{"EE":.3,"AA":.25,"jaw":.2},"X":{"jaw":0}}
def sm(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def vis(t):
 for q in cues:
  if 3.2+q["start"]<=t<3.2+q["end"]: return POSE.get(q["value"],POSE["X"])
 return {"jaw":.02}
def blink(t):
 ph=(t+.4)%3.1; return max(0,1-abs(ph-.12)/.09) if ph<.25 else 0
# timeline: 0-3 breathe idle, 3-8 talk gesture, 8-12 walk +x facing +x, 12-16 turn+walk -x facing -x
def state(t):
 yaw=0.; x=0.; face=-math.pi/2; walk=0.
 if t>=8 and t<12:
  u=sm((t-8)/.6); face=-math.pi/2+u*math.pi/2; x=-1.1+2.2*sm((t-8.3)/3.4); walk=sm((t-8.3)/.5)*(1-sm((t-11.3)/.5))
 elif t>=12:
  u=sm((t-12)/.8); face=0-u*math.pi; x=1.1-2.2*sm((t-12.6)/3.1); walk=sm((t-12.6)/.5)*(1-sm((t-15.3)/.5))
 return x,face,walk
def pose_at(t):
 x,face,walk=state(t)
 breathe=math.sin(t*2*math.pi/3.6)
 p=dict(clean_pose(0,.30,.30))
 def add(b,i,v):
  e=list(p.get(b,(0,0,0))); e[i]+=v; p[b]=tuple(e)
 # breathing: chest/spine/shoulder rise, head micro
 add("Spine1",0,.018*breathe); add("Spine2",0,.022*breathe)
 add("LeftShoulder",0,-.02*breathe); add("RightShoulder",0,-.02*breathe)
 add("Head",0,.012*breathe); add("Head",1,.05*math.sin(t*.7))
 # talk gesture 3-8 right forearm/hand, left counter
 g=sm((t-3)/.5)*(1-sm((t-7.6)/.5))
 if g>0:
  add("RightForeArm",1,-.22*g*(0.6+0.4*math.sin(t*5))); add("RightForeArm",2,-.25*g)
  add("RightHand",2,-.3*g*math.sin(t*5+1)); add("LeftForeArm",1,.12*g*math.sin(t*3))
  for f in ("Index","Middle","Ring","Pinky"):
   for j in (1,2,3): add(f"RightHand{f}{j}",2,-.12*g)
 # walk cycle legs/arms opposite, hips bob/sway, knees bend swing phase
 if walk>0:
  ph=(t-8.3)*2*math.pi*1.55
  s,c=math.sin(ph),math.cos(ph)
  add("LeftUpLeg",2,.55*s*walk); add("RightUpLeg",2,-.55*s*walk)
  add("LeftLeg",2,-.7*max(0,-c)*walk); add("RightLeg",2,-.7*max(0,c)*walk)
  add("LeftFoot",2,.25*c*walk); add("RightFoot",2,-.25*c*walk)
  add("LeftArm",2,.18*s*walk); add("RightArm",2,.18*s*walk)
  add("Hips",2,.05*s*walk); add("Spine2",1,.08*s*walk)
 return p,x,face,walk
# gate: clearance sampled + facing dot velocity walk segments
gate={"clearance_mm":{},"facing_dot_velocity":[]}
for t in np.arange(0,16,.5):
 p,_,_,_=pose_at(float(t)); gate["clearance_mm"][str(round(float(t),1))]=round(float(min(clearance(p,"Left").min(),clearance(p,"Right").min()))*1000,1)
for t in (9,10,11,13.5,14.5,15):
 x1,f1,_=state(t); x2,_,_=state(t+.1); vel=np.array([x2-x1,0.]); vel/= (np.linalg.norm(vel)+1e-9)
 # facing vector: base -y rotated by (face+pi/2) about z
 a=f1+math.pi/2; fv=np.array([math.sin(a),-math.cos(a)])
 gate["facing_dot_velocity"].append(round(float(fv@vel),3))
json.dump(gate,open(f"{D}/gate.json","w"),indent=1); print(gate,flush=True)
raw=f"{D}/fullanim-raw.mp4"; stills={}
raster=subprocess.Popen([f"{CH}/raster_omp",STATIC],env={**os.environ,"OMP_NUM_THREADS":"3"},stdin=subprocess.PIPE,stdout=subprocess.PIPE)
ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","854x480","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
 t=i/FPS; C=np.array([0.,0.,.74]); cam=C+np.array([0.,-5.4,.10])
 hdr=np.array([*cam,*C,50,.95,1.02,1.05,.9,1,1.05,0,.002,.004,1.1,.55,.92,2.],np.float32)
 rots={"head":(0,0,0),"neck":(0,0,0),"jaw":(0,0,0),"eye.L":(0,.38,0),"eye.R":(0,.38,0)}
 pose=mars.pose_matrices(rots).copy(); pose[:,:3,3]+=np.array([0.,6.,6.])
 kp,x,face,walk=pose_at(t); v=vis(t); kp["Jaw"]=(v.get("jaw",.02)*.20,0,0)
 kpose=kev.pose_matrices(kp)
 bob=.035*abs(math.sin((t-8.3)*2*math.pi*1.55))*walk if walk>0 else .008*math.sin(t*2*math.pi/3.6)
 model=np.eye(4); model[:3,:3]=Rz(face)*.85; model[:3,3]=np.array([x,0.,.78+bob])
 kv=np.zeros(25,np.float32); kv[24]=.3
 for j,kk in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]):
  kv[17+j]=blink(t) if "blink" in kk else (.3 if kk=="smile" else v.get(kk,0))
 raster.stdin.write(hdr.tobytes()); raster.stdin.write(np.ascontiguousarray(bg[min(int(t*4),len(bg)-1)]).tobytes())
 raster.stdin.write(np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32).tobytes())
 raster.stdin.write(kv.tobytes()); raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
 frame=raster.stdout.read(854*480*3)
 if len(frame)<854*480*3: raise RuntimeError(f"died {i}")
 if i in (18,60,108,132,168): stills[i]=np.frombuffer(frame,np.uint8).reshape(480,854,3).copy()
 ff.stdin.write(frame)
raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
sheet=Image.new("RGB",(854,480*len(stills)//2+240),(0,0,0))
for n,(i,im) in enumerate(sorted(stills.items())):
 sheet.paste(Image.fromarray(im).resize((427,240)),((n%2)*427,(n//2)*240))
sheet.save(f"{D}/contact.jpg"); print("WROTE",raw)
