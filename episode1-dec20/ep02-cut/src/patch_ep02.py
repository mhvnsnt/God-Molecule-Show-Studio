import os, subprocess, sys
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work"))
import numpy as np
from build_ep02 import desert, overlays, SRC, W,H,FPS
D=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work")
def clip(out,src,start,dur,vf,flags,framing):
    nf=int(round(dur*FPS))
    dec=subprocess.Popen(["ffmpeg","-v","error","-ss",str(start),"-i",SRC[src],
      "-vf",vf+",fps=24","-frames:v",str(nf),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
      "-r","24","-i","-","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for i in range(nf):
        raw=dec.stdout.read(W*H*3); raw=raw+b"\x00"*(W*H*3-len(raw))
        fr=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
        fr=desert(fr); fr=overlays(fr,flags,i/FPS,dur,i,framing)
        ff.stdin.write(fr.tobytes())
    dec.stdout.close(); dec.wait(); ff.stdin.close(); ff.wait(); print(out)
clip(f"{D}/patch-head.mp4","hair",2.0,2.6,"crop=320:180:0:35,scale=854:480",{"bell":1},"mars")
clip(f"{D}/patch-tail.mp4","next",9.6,4.4,"crop=560:315:0:0,scale=854:480",{"thought":1,"bell":1,"fadeout":1},"nextwide")
