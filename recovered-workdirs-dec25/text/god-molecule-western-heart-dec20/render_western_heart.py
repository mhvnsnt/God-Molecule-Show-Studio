import sys,os,math,subprocess,json,time
sys.path.insert(0,os.path.expanduser("~/workspace/cape-source-cloth-dec19"))
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-gapC"))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import render_gapC as G
import render_lib_fix as R
import cloth_retarget as C
from pose_fix import q

W,H,FPS,DUR=640,360,24,12.0
WORK=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.expanduser("~/workspace/your_files/god-molecule-western-heart-facing-fix-dec20.mp4")
font=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u

PAN=G.Char("~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb")
R.W_,R.H_=W,H; R.SCALE=140.0; R.XOFF=0.0

# ---- rigged crowd sprites: pre-rendered from held rigged Pantera GLB, tinted variants, upper body ----
CROWD=[]
def build_crowd():
    if CROWD: return
    tints=[(0.55,0.5,0.75),(0.75,0.55,0.45),(0.45,0.65,0.55),(0.8,0.75,0.55),(0.6,0.45,0.8),(0.5,0.6,0.85)]
    clips=[("intro_a",0.8),("win_a",1.2),("neutral",0.4),("t3_block",0.5),("win_b",1.0),("intro_b",0.9)]
    for i,(clip,ct) in enumerate(clips):
        spr=PAN.sprite(clip,ct,0,320,330,150,tint=tints[i])
        # crop around centre upper body
        crop=spr.crop((255,185,385,300))
        CROWD.append(crop)
    print("crowd sprites",len(CROWD),flush=True)

def arena(t):
    # gapC arena3d geometry, crowd quads removed (rigged sprites pasted after)
    tris=[]
    G._box(tris,-9,9,-1.4,-0.55,-4,5,(26,24,44))
    G._box(tris,-3.6,3.6,-0.55,0,-2.3,2.3,(52,46,84))
    for ix in range(12):
        for iz in range(8):
            col=(96,90,128) if (ix+iz)%2 else (84,78,116)
            x0=-3.6+ix*0.6; z0=-2.3+iz*0.575
            G._quad(tris,[(x0,0.01,z0+0.575),(x0+0.6,0.01,z0+0.575),(x0+0.6,0.01,z0),(x0,0.01,z0)],col)
    for px in (-3.6,3.6):
        for pz in (-2.3,2.3):
            G._box(tris,px-0.09,px+0.09,0,1.35,pz-0.09,pz+0.09,(40,38,62))
            G._box(tris,px-0.16,px+0.16,1.28,1.45,pz-0.16,pz+0.16,(255,196,80))
    rope_cols=[(230,60,70),(240,240,245),(70,120,240)]
    for i,ry in enumerate((0.5,0.82,1.14)):
        c=rope_cols[i]
        G._box(tris,-3.6,3.6,ry,ry+0.045,-2.33,-2.28,c)
        G._box(tris,-3.63,-3.58,ry,ry+0.045,-2.3,2.3,tuple(int(v*0.8) for v in c))
        G._box(tris,3.58,3.63,ry,ry+0.045,-2.3,2.3,tuple(int(v*0.8) for v in c))
    for row in range(8):
        z=-3.4-row*0.62; y=0.35+row*0.42
        G._box(tris,-8.5,8.5,y-0.42,y,z-0.62,z,(34+row*3,30+row*2,58+row*4))
    for side in (-1,1):
        for row in range(5):
            x=side*(4.6+row*0.7); y=0.2+row*0.45
            G._box(tris,min(x,x+side*0.7),max(x,x+side*0.7),y-0.45,y,-3.4,2.6,(36,32,60))
    G._box(tris,-9,9,3.6,6.2,-8.6,-8.2,(22,18,48))
    G._quad(tris,[(-3.4,4.15,-8.15),(3.4,4.15,-8.15),(3.4,5.35,-8.15),(-3.4,5.35,-8.15)],(58,34,92))
    G._box(tris,-4.6,4.6,3.55,3.75,-1.2,-1.0,(30,30,44))
    for lx in (-3.6,-1.8,0,1.8,3.6):
        G._box(tris,lx-0.16,lx+0.16,3.3,3.58,-1.25,-0.95,(255,240,200))
    focal=520.0; camy=1.73; dist=6.3; camx=0.38*math.sin(t*0.55)
    arr=[]
    for a,b,c,col in tris:
        vs=[]
        for (x,y,z) in (a,b,c):
            d=dist-z; vs+=[320+(x-camx)/d*focal,180+(camy-y)/d*focal,d,col[0],col[1],col[2]]
        arr.append(vs)
    T=np.array(arr,np.float32)
    hdr=np.array([W,H,len(T)],dtype=np.int32)
    out=subprocess.run([G.RASTER],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
    fig=np.frombuffer(out,np.uint8).reshape(H,W,3)
    bg=np.zeros((H,W,3),np.uint8)
    for yy in range(H):
        u=yy/H; bg[yy,:]=[int(10+16*u),int(7+9*u),int(28+26*u)]
    mask=fig.sum(2)>0; bg[mask]=fig[mask]
    im=Image.fromarray(bg).convert("RGBA")
    # rigged crowd on tiers, projected, bobbing on beat
    build_crowd()
    for row in range(7):
        z=-3.4-row*0.62; y=0.35+row*0.42; d=dist-z
        scale=520.0/d
        for i in range(30):
            x=-7.6+i*0.53+((row%2)*0.26)
            sx=320+(x-camx)*scale; sy=180+(camy-y)*scale
            bob=abs(math.sin(t*4.2+i*1.31+row*2.0))*3.0*scale/60
            spr=CROWD[(i+row*2)%len(CROWD)]
            wpx=max(10,int(0.52*scale)); hpx=int(wpx*spr.size[1]/spr.size[0])
            im.alpha_composite(spr.resize((wpx,hpx),Image.LANCZOS),(int(sx-wpx/2),int(sy-hpx-bob)))
    d_ = ImageDraw.Draw(im,"RGBA")
    txt="WESTERN HEART"; f=font(25); bb=d_.textbbox((0,0),txt,font=f)
    d_.text(((W-(bb[2]-bb[0]))/2,16),txt,font=f,fill=(255,214,140,255))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov,"RGBA")
    for sx,ph in [(110,0),(320,2.1),(530,4.2)]:
        tx=320+math.sin(t*0.7+ph)*170
        od.polygon([(sx,52),(tx-58,318),(tx+58,318)],fill=(255,226,160,26))
    im.alpha_composite(ov)
    return im

# ---- rope spring physics (foreground ropes) ----
class Rope:
    def __init__(self,y): self.y=y; self.x=np.linspace(28,612,25); self.d=np.zeros(25); self.v=np.zeros(25)
    def impulse(self,cx,amt):
        self.v+=amt*np.exp(-((self.x-cx)/90.0)**2)
    def step(self,dt):
        acc=-90*self.d-4.5*self.v
        acc[1:-1]+=55*(self.d[:-2]-2*self.d[1:-1]+self.d[2:])
        self.v+=acc*dt; self.d+=self.v*dt; self.d[0]=self.d[-1]=0
        return float(np.max(np.abs(self.d)))
ROPES=[Rope(196),Rope(232),Rope(268)]
ROPE_COLS=[(230,60,70),(240,240,245),(70,120,240)]
gate={"min_spacing_px":999,"max_rope_deflect_px":0.0,"ring_clamp_events":0}

def choreo(t):
    # same beats/clips as gapC chunk02, compressed 18s->12s; ONLY facing corrected:
    # Cape front=yaw180, right=yaw270 => facing Pantera (right, 3/4 cam) yaw 210-245
    # Pantera front=yaw0, left=yaw270 => facing Cape (left, 3/4 cam) yaw 300-335
    if t<2:   return ("idle_default_masc",t,205,212,"intro_a",t,445,332)
    if t<3.5: u=smooth((t-2)/1.5); return ("stance_jojo_point_r7",t-2,205,222,"t3_dash_fwd",(t-2)*0.5,lerp(445,392,u),308)
    if t<4.5: u=smooth((t-3.5)/1.0); return ("stance_jojo_leanback_armsfolded_r7",t-3.5,lerp(205,182,u),215,"t3_light",t-3.5,392,312)
    if t<6:   u=smooth((t-4.5)/1.5); return ("walk_clean_r6_clothsim",t-4.5,lerp(182,232,u),242,"t3_block",t-4.5,392,318)
    if t<7:   u=smooth((t-6)/1.0); return ("stance_hunchforward_armsfolded_r7",t-6,lerp(232,208,u),218,"t3_medium",t-6,392,312)
    if t<8.5: u=smooth((t-7)/1.5); return ("walk_default_masc",t-7,lerp(208,248,u),240,"t3_sidestep_a",t-7,lerp(392,420,u),322)
    if t<10:  u=smooth((t-8.5)/1.5); return ("stance_jojo_point_r7",t-8.5,lerp(248,224,smooth(max(0,(t-9.2)/0.6))),222,"t3_heavy",(t-8.5)*0.55,lerp(420,398,u),308)
    if t<11:  return ("wave_r7",t-10,225,180,"win_a",t-10,425,0)
    return ("idle_default_masc",t,225,212,"neutral",t,425,332)

_hit_done=False
_last_clip=[None]
def frame(t):
    global _hit_done
    cc,ct,cx,cy,pc,pt,panx,py=choreo(t)
    # ring collision: fighters stay inside ropes, spacing gate
    for name in ("cx","panx"):
        v=locals()[name]
        if v<95 or v>545: gate["ring_clamp_events"]+=1
    cx=min(545,max(95,cx)); panx=min(545,max(95,panx))
    if panx-cx<118:
        mid=(panx+cx)/2; cx=mid-59; panx=mid+59
    gate["min_spacing_px"]=min(gate["min_spacing_px"],panx-cx)
    par=-0.38*math.sin(t*0.55)*26; cx+=par; panx+=par
    if t>=9.2 and not _hit_done:
        _hit_done=True
        for r in ROPES: r.impulse(cx+40,90.0)
    for r in ROPES: gate["max_rope_deflect_px"]=max(gate["max_rope_deflect_px"],r.step(1/FPS))
    im=arena(t); floor=322
    if t<3.0:
        u=smooth(t/3.0); tmp=Image.new("RGBA",(W,H),(0,0,0,0))
        G.paste_ship3d(tmp,225,lerp(90,260,u),lerp(72,-40,u),105,bank=-14*u,t=t,trail_dir=-1)
        if u>0.75: tmp.putalpha(tmp.split()[3].point(lambda v:int(v*(1-(u-0.75)/0.25))))
        im.alpha_composite(tmp)
    G.shadow(im,cx,floor); G.shadow(im,panx,floor)
    im.alpha_composite(PAN.sprite(pc,pt,py,panx,floor,238,tint=(1.02,0.98,1.05)))
    # Cape: newest default rig GLB + XPBD cloth collision gate
    R.set_clip(cc); ct=ct%R.T_END; C.ROT_OV.clear(); C.TRANS_OV.clear(); R.EXTRA_ROT={}; R.EXTRA_SCALE={}; R.EXTRA_TRANS={}
    blink=max(0,1-abs((t%2.7)-0.12)/0.12) if (t%2.7)<0.24 else 0
    R.MORPH_OVERRIDE={142:[blink,blink]}
    world=R.node_world(ct)
    if _last_clip[0]!=cc:
        _last_clip[0]=cc
        C.P=np.array([world[8+r*8+c][:3,3] for r in range(11) for c in range(8)],float).reshape(11,8,3)
        C.V=np.zeros_like(C.P)
    anchors=np.array([world[8+r*8][:3,3] for r in range(11)])
    pen,stretch=C.cloth_step(anchors,world,1/FPS)
    C.apply_cape(world)
    cimg,mask=R.frame(ct,0.5,cy)
    rgba=ImageEnhance.Brightness(ImageEnhance.Color(cimg.convert("RGBA")).enhance(0.55)).enhance(1.06); rgba.putalpha(Image.fromarray((mask*255).astype(np.uint8)))
    im.alpha_composite(rgba,(int(cx-320),int(floor-290)))
    # foreground ropes with spring deflection + sag
    d=ImageDraw.Draw(im,"RGBA")
    for r,col in zip(ROPES,ROPE_COLS):
        pts=[(float(x+par*1.7),float(r.y+6*math.sin(math.pi*(x-28)/584)+r.d[i])) for i,x in enumerate(r.x)]
        d.line(pts,fill=tuple(int(v*0.62) for v in col)+(235,),width=3,joint="curve")
    if 11.0<=t<=12.0:
        a=smooth((t-11)/0.5)
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        f=font(40); bb=od.textbbox((0,0),"God Molecule",font=f)
        od.text(((W-(bb[2]-bb[0]))/2,H-66),"God Molecule",font=f,fill=(255,240,214,int(255*a)))
        im.alpha_composite(ov)
    return im

if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "stills"
    if mode=="stills":
        # warm cloth
        for i in range(24): frame(i/FPS)
        ims=[]
        for t in (1.0,3.0,5.2,9.6,10.5,11.5):
            im=frame(t); im.convert("RGB").save(os.path.join(WORK,f"still-{t}.jpg"),quality=90); ims.append(im)
            print("still",t,flush=True)
        sheet=Image.new("RGB",(W*2,H*3))
        for i,im in enumerate(ims): sheet.paste(im.convert("RGB"),((i%2)*W,(i//2)*H))
        sheet.save(os.path.join(WORK,"stills-sheet.jpg"))
        print("GATE cloth",C.gate,"scene",gate)
    else:
        raw=os.path.join(WORK,"western-heart-silent.mp4")
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
            "-r",str(FPS),"-i","-","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p",raw],stdin=subprocess.PIPE)
        nf=int(DUR*FPS); t0=time.time()
        for i in range(nf):
            im=frame(i/FPS).convert("RGB")
            p.stdin.write(np.ascontiguousarray(np.asarray(im)).tobytes())
            if i%48==0: print(f"frame {i}/{nf} {time.time()-t0:.0f}s cloth_pen={C.gate['max_pen']}",flush=True)
        p.stdin.close(); p.wait()
        music=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
        subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-ss","96","-i",music,
            "-filter_complex","[1:a]aresample=48000,atrim=0:12,asetpts=PTS-STARTPTS,volume=0.32,afade=t=in:st=0:d=1,afade=t=out:st=10:d=2,alimiter=limit=0.9[aout]",
            "-map","0:v","-map","[aout]","-c:v","copy","-c:a","aac","-b:a","96k","-t","12","-movflags","+faststart",OUT],check=True)
        json.dump({"cloth":C.gate,"scene":gate},open(os.path.join(WORK,"gate.json"),"w"),indent=1)
        print("FINAL",OUT,"cloth",C.gate,"scene",gate,flush=True)
