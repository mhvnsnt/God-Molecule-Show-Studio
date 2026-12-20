# Lane D after chunk: EXACT gapC chunk1_frame2 beats/framing/title/music,
# only change = textured Leonida plates (lane_scenes) + rain streaks (asked
# wet rain streets) + native 24fps. Rest exact, no grade/upscale swap.
import math,os,sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-gapC"))
import render_gapC as G
W,H=640,360; FPS=24; DUR=18.0
PLATES=os.path.join(os.path.dirname(os.path.abspath(__file__)),"plates_after")
_rng=np.random.default_rng(40750)
RAIN=[(_rng.uniform(0,854),_rng.uniform(0,480),_rng.uniform(0.7,1.3)) for _ in range(420)]
def rain(im,t):
    d=ImageDraw.Draw(im,"RGBA")
    for x,y,sp in RAIN:
        yy=(y+t*620*sp)%500-10; xx=(x-t*90*sp)%874-10
        d.line([xx,yy,xx-3,yy+13*sp],fill=(190,215,255,105),width=1)
    return im
def frame(t):
    idx=min(30,int(t/1.2)*2); u=(t-idx*0.6)/1.2
    im=Image.open(os.path.join(PLATES,f"p{idx:02d}.jpg")).convert("RGBA")
    z=1.0+0.028*u; cw,ch=int(854/z),int(480/z)
    x0=int((854-cw)*(0.5+0.18*math.sin(t*0.35))); y0=int((480-ch)*0.42)
    im=im.crop((x0,y0,x0+cw,y0+ch)).resize((854,480),Image.LANCZOS)
    if t>=12.0:
        uu=G.smooth((t-12)/1.2)
        crop=im.crop((0,int(120*uu),854,int(480-30*uu))).resize((854,480),Image.LANCZOS)
        im=Image.blend(im,crop,uu)
    if t<6:
        uu=t/6; x=G.lerp(90,700,uu); y=118+math.sin(t*1.4)*16
        G.paste_ship3d(im,180,x,y,330,bank=math.sin(t*1.1)*9,t=t,trail_dir=-1)
    elif t<9:
        uu=(t-6)/3; x=G.lerp(640,520,uu); y=G.lerp(122,110,uu)
        G.paste_ship3d(im,225,x,y,G.lerp(320,250,uu),bank=math.sin(t)*6,t=t,trail_dir=-1)
    elif t<12:
        uu=(t-9)/3; x=G.lerp(520,585,uu); y=G.lerp(110,96,uu)
        G.paste_ship3d(im,270,x,y,G.lerp(240,150,G.smooth(uu)),bank=math.sin(t*0.9)*4,t=t,trail_dir=0)
    else:
        uu=(t-12)/6; x=G.lerp(760,120,uu); y=92+math.sin(t*1.2)*10
        G.paste_ship3d(im,0,x,y,255,bank=-math.sin(t)*7,t=t,trail_dir=1)
    im=rain(im,t)
    im=im.resize((W,H),Image.LANCZOS)
    return G.title(im,t,16.4,18.0)
if __name__=="__main__":
    outdir=os.path.join(os.path.dirname(os.path.abspath(__file__)),"after_frames")
    os.makedirs(outdir,exist_ok=True)
    for f in range(int(DUR*FPS)):
        t=f/FPS; p=os.path.join(outdir,f"f_{f:04d}.png")
        if os.path.exists(p): continue
        frame(t).convert("RGB").save(p)
        if f%48==0: print("frame",f,flush=True)
    print("AFTER FRAMES DONE",int(DUR*FPS))
