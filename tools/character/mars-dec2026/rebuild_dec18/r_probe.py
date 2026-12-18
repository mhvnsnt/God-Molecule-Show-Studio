import sys; sys.path.insert(0,'scripts'); from render_lib import *
sc=open_face()
c=cam(sc,(0,-2.6,0.45),(-0.01,-0.2,0.40),50)
keys(); render(sc,"out/probe_rest.png")
keys(blink_L=1,blink_R=1); render(sc,"out/probe_blink.png")
keys(facs_jawOpen=1); render(sc,"out/probe_jaw.png")
cam(sc,(-0.03,-1.3,0.40),(-0.03,-0.3,0.40),50); keys(); render(sc,"out/probe_eyes_close.png")
keys(blink_L=1,blink_R=1); render(sc,"out/probe_eyes_blink_close.png")
