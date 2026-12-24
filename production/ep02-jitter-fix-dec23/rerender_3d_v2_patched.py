#!/usr/bin/env python3
"""Ep2 Dec22 v2 fix pass (owner verdict):
- NO square crop windows permanently: full-visible clean-alpha loops
  (anim-v2, alpha bbox margin gate >=20px, no TRIM, no edge touch).
- House + waiter official rigs, quality unchanged.
- Layering: props grounded on scene ground line with contact shadow,
  atmospheric haze by depth, plate foreground (Mars/Kevin) occludes
  props so characters walk IN FRONT, props sit IN scene not on top.
- Mars corner thought-head: circular faded gradient ombre, distant,
  translucent, soft radial falloff to zero (no rectangle anywhere).
Same edit/audio/subtitles/timing as PR #114 cut."""
import glob, importlib.util, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from PIL.ImageFilter import MaxFilter
W,H,FPS=854,480,24
HOME=os.path.expanduser("~")
BASE=f"{HOME}/workspace/god-molecule-ep02-3d-dec22"
OUT=f"{BASE}/out-v2"; os.makedirs(OUT,exist_ok=True)
Y=f"{HOME}/workspace/your_files"
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
bc=load("bc",f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/work/build_chunks.py")
cut=load("cut",f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/build_ep02.py")
ASS={1:f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/ep02-clean.ass",
 **{c:f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/pack/ep02-chunk{c}.ass" for c in range(2,7)}}
DEL={1:f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4",
 **{c:f"{Y}/god-molecule-ep02-chunk{c}-dec21.mp4" for c in range(2,7)}}

class Loop:
    """Clean-alpha loop. Source frames must pass no-square-crop gate:
    alpha bbox margin >=20px all sides (anim-v2) - content never cut."""
    def __init__(s,name,prefer_v2=True):
        d2=f"{BASE}/props/anim-v2/{name}-loop"
        d1=f"{BASE}/props/anim/{name}-loop"
        d=d2 if (prefer_v2 and glob.glob(d2+"/*.png")) else d1
        files=sorted(glob.glob(d+"/*.png")); assert files,name
        s.v2 = d==d2
        ims=[Image.open(f).convert("RGBA") for f in files]
        boxes=[im.getchannel("A").getbbox() for im in ims]
        if s.v2:
            for f,b in zip(files,boxes):
                assert b[0]>=20 and b[1]>=20 and b[2]<=W-20 and b[3]<=H-20, \
                    f"SQUARE-CROP GATE FAIL {f} bbox={b}"
        x0=max(0,min(b[0] for b in boxes)-6); y0=max(0,min(b[1] for b in boxes)-6)
        x1=min(W,max(b[2] for b in boxes)+6); y1=min(H,max(b[3] for b in boxes)+6)
        s.frames=[ImageEnhance.Color(im.crop((x0,y0,x1,y1))).enhance(1.3) for im in ims]
        s.cache={}
        print(name,"v2" if s.v2 else "v1",len(files),"sprite",x1-x0,y1-y0,flush=True)
    def get(s,i,h):
        idx=(i//2)%len(s.frames) if len(s.frames)==24 else i%len(s.frames)
        h=max(8,int(h)); key=(idx,h)
        if key not in s.cache:
            im=s.frames[idx]; w=max(8,int(im.width*h/im.height))
            s.cache[key]=im.resize((w,h),Image.LANCZOS)
        return s.cache[key]

LOOPS={n:Loop(n) for n in ["sandwich-mirage","living-restaurant","vulture-waiter",
 "kevin-farm","concept-of-food","service-bell","mars-head"]}

def haze(sp,amount,color=(196,178,205)):
    """Atmospheric depth: desaturate + blend toward horizon color."""
    if amount<=0: return sp
    rgb=sp.convert("RGB")
    rgb=ImageEnhance.Color(rgb).enhance(1-0.55*amount)
    rgb=Image.blend(rgb,Image.new("RGB",rgb.size,color),amount)
    out=rgb.convert("RGBA"); out.putalpha(sp.getchannel("A")); return out

_SHADOW_CACHE={}
def contact_shadow(im,cx,ground_y,w,alpha=110):
    key=int(w)
    if key not in _SHADOW_CACHE:
        sh=Image.new("RGBA",(key+40,44),(0,0,0,0)); d=ImageDraw.Draw(sh)
        d.ellipse([20,10,key+20,34],fill=(30,16,8,alpha))
        _SHADOW_CACHE[key]=sh.filter(ImageFilter.GaussianBlur(9))
    sp=_SHADOW_CACHE[key]
    im.alpha_composite(sp,(int(cx-sp.width/2),int(ground_y-22)))

_HAZE_CACHE={}
def paste_grounded(im,loop,i,height,cx,ground_y,haze_amt=0.0,alpha=1.0,shadow=True):
    hk=(id(loop),i%48,int(height),round(haze_amt,3))
    if hk not in _HAZE_CACHE: _HAZE_CACHE[hk]=haze(loop.get(i,height),haze_amt)
    sp=_HAZE_CACHE[hk]
    if alpha<1.0:
        sp=sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v:int(v*alpha)))
    px=int(cx-sp.width/2); py=int(ground_y-sp.height)
    if shadow: contact_shadow(im,cx,ground_y,sp.width)
    im.alpha_composite(sp,(px,py)); return sp

def fg_mask(plate):
    """Plate foreground characters: Mars cobalt blue + Kevin dark clothes/hair.
    Used to occlude props -> characters pass in front, props in scene."""
    f=plate.astype(np.int16); r,g,b=f[:,:,0],f[:,:,1],f[:,:,2]
    lum=(0.299*r+0.587*g+0.114*b)
    mars=(b>r+45)&(b>95)&(r<120)
    dark=(lum<58)&(np.abs(r-b)<45)
    m=(mars|dark)
    m[:70,:]=False  # sky never foreground
    mask=Image.fromarray((m*255).astype(np.uint8)).filter(MaxFilter(7))
    mask.paste(0,(0,0,W,64))
    return mask.filter(ImageFilter.GaussianBlur(2))

def occlude(im,plate,mask):
    """Re-composite plate foreground over props."""
    fg=Image.fromarray(plate).convert("RGBA"); fg.putalpha(mask)
    im.alpha_composite(fg)

# circular ombre falloff, precomputed radial smoothstep to zero
_OMBRE_CACHE={}
def ombre_mars(im,loop,i,cx=742,cy=108,width=168):
    key=(i//1)%48
    if key in _OMBRE_CACHE:
        glow,sp=_OMBRE_CACHE[key]; R=150
        im.alpha_composite(glow,(cx-R,cy-R)); im.alpha_composite(sp,(int(cx-sp.width/2),int(cy-sp.height/2))); return
    sp=loop.get(i,int(width*1.15))  # height param; mars sprite ~square
    sp=sp.resize((width,int(sp.height*width/sp.width)),Image.LANCZOS)
    sp=ImageEnhance.Color(sp).enhance(0.72)          # distant, muted
    sp=sp.filter(ImageFilter.GaussianBlur(1.1))      # distant softness
    h,w=sp.height,sp.width
    yy,xx=np.mgrid[0:h,0:w]
    dist=np.sqrt(((xx-w/2)/(w*0.58))**2+((yy-h/2)/(h*0.58))**2)
    fall=np.clip((1.0-dist)/0.45,0,1); fall=fall*fall*(3-2*fall)  # circular gradient
    a=np.asarray(sp.getchannel("A")).astype(np.float32)*fall*0.60
    sp.putalpha(Image.fromarray(a.astype(np.uint8)))
    # soft radial glow behind, alpha to zero at edge (no rectangle)
    R=150; gy,gx=np.mgrid[0:2*R,0:2*R]
    gd=np.sqrt((gx-R)**2+(gy-R)**2)/R
    ga=np.clip(1-gd,0,1)**2*52
    glow=np.zeros((2*R,2*R,4),np.uint8); glow[:,:,:3]=(96,116,255); glow[:,:,3]=ga.astype(np.uint8)
    glow_im=Image.fromarray(glow,"RGBA"); _OMBRE_CACHE[key]=(glow_im,sp)
    im.alpha_composite(glow_im,(cx-R,cy-R))
    im.alpha_composite(sp,(int(cx-w/2),int(cy-h/2)))

def paper(im,lt,nibble):
    px=int(455+min(1,lt/1.8)*95); py=398
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.polygon([(px+6,py+52),(px+150,py+44),(px+158,py+58),(px+14,py+66)],fill=(0,0,0,90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d=ImageDraw.Draw(im,"RGBA")
    d.polygon([(px,py),(px+142,py-8),(px+150,py+46),(px+8,py+54)],fill=(248,246,238,255),outline=(150,140,120,255))
    d.polygon([(px+142,py-8),(px+150,py+46),(px+142,py+40)],fill=(225,220,205,255))
    f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",14)
    d.text((px+14,py+8),"UNAUTHORIZED",font=f,fill=(90,40,40,255))
    d.text((px+14,py+28),"EXISTENCE",font=f,fill=(90,40,40,255))
    if nibble:
        d.ellipse([px+122,py+28,px+156,py+58],fill=(0,0,0,0))

# depth layout per framing: (height, cx, ground_y, haze)
LAYOUT={
 # wide/nextwide: house back-right grounded, waiter mid, sandwich mid
 "wide":     {"house":(305,668,402,0.13),"waiter":(252,562,424,0.05),
              "sandwich":(215,520,428,0.06),"concept":(330,560,440,0.05),
              "farm":(330,427,462,0.10),"bell":(120,742,428,0.0)},
 "nextwide": {"house":(305,668,402,0.13),"waiter":(252,562,424,0.05),
              "sandwich":(215,520,428,0.06),"concept":(330,560,440,0.05),
              "farm":(330,427,462,0.10),"bell":(120,742,428,0.0)},
 # close framings: props distant background, smaller, hazier, higher ground line
 "mars":     {"house":(205,672,318,0.22),"waiter":(185,600,340,0.14),
              "sandwich":(165,540,352,0.14),"concept":(265,590,360,0.12),
              "farm":(240,500,380,0.20),"bell":(100,742,400,0.0)},
 "kevin":    {"house":(205,672,318,0.22),"waiter":(205,618,356,0.12),
              "sandwich":(185,545,368,0.12),"concept":(275,595,372,0.10),
              "farm":(250,500,392,0.18),"bell":(100,742,400,0.0)},
}

def compose(frame,flags,lt,dur,framing,i):
    keep=dict(flags)
    for k in ["sandwich","restaurant","waiter","farm","concept","bell","paper","thought","window"]:
        keep.pop(k,None)
    base=bc.overlays(frame,keep,lt,dur,framing)
    plate=base.copy()
    im=Image.fromarray(base).convert("RGBA")
    L=LAYOUT.get(framing,LAYOUT["wide"])
    has_prop=any(flags.get(k) for k in ("farm","restaurant","sandwich","concept","waiter"))
    # back-to-front: farm, house, sandwich, concept, waiter
    if flags.get("farm"):
        rise=min(1,lt/3) if flags.get("rise") else 1
        h,cx,gy,hz=L["farm"]
        paste_grounded(im,LOOPS["kevin-farm"],i,h,cx,gy+(1-rise)*90,hz,alpha=0.35+0.65*rise)
        if flags.get("flag"):
            paste_grounded(im,LOOPS["sandwich-mirage"],i,105,300,438,0.05)
    if flags.get("restaurant"):
        shrink=max(0.08,1-lt/max(dur,.1)*0.92) if flags.get("eaten") else 1
        h,cx,gy,hz=L["house"]
        paste_grounded(im,LOOPS["living-restaurant"],i,h*shrink,cx,gy,hz)
    if flags.get("sandwich"):
        a=min(1,lt/2.2); h,cx,gy,hz=L["sandwich"]
        paste_grounded(im,LOOPS["sandwich-mirage"],i,h*(0.4+0.6*a),cx,gy+int(4*math.sin(lt*2)),hz)
    if flags.get("concept"):
        h,cx,gy,hz=L["concept"]
        paste_grounded(im,LOOPS["concept-of-food"],i,h,cx,gy,hz,shadow=False)
        if flags.get("eatfarm"):
            k=max(.05,1-lt/max(dur,.1))
            paste_grounded(im,LOOPS["sandwich-mirage"],i,150*k,int(200+330*(1-k)),int(430-140*(1-k)),0.05)
    if flags.get("paper"): paper(im,lt,flags.get("nibble"))
    if flags.get("waiter"):
        h,cx,gy,hz=L["waiter"]
        paste_grounded(im,LOOPS["vulture-waiter"],i,h,cx,gy,hz)
    # characters occlude props: walk in front, props in scene
    if has_prop and not flags.get("void"):
        occlude(im,plate,fg_mask(plate))
    if flags.get("window"):
        cx,cy=(365,175) if framing=="mars" else (150,128)
        R=110; gy,gx=np.mgrid[0:2*R,0:2*R]
        gd=np.sqrt((gx-R)**2+(gy-R)**2)/R
        ga=(np.clip(1-gd,0,1)**2*95).astype(np.uint8)
        glow=np.zeros((2*R,2*R,4),np.uint8); glow[:,:,:3]=(255,220,140); glow[:,:,3]=ga
        im.alpha_composite(Image.fromarray(glow,"RGBA"),(cx-R,cy-R))
        paste_grounded(im,LOOPS["service-bell"],i,78,cx+72,cy+88,0.0,shadow=False)
    if flags.get("bell"):
        if flags.get("void"):
            paste_grounded(im,LOOPS["service-bell"],i,150,427,392+int(6*math.sin(lt*1.6)),0.0,shadow=False)
        else:
            h,cx,gy,hz=L["bell"]; paste_grounded(im,LOOPS["service-bell"],i,h,cx,gy,hz)
    if flags.get("thought") and framing in ("wide","nextwide"):
        ombre_mars(im,LOOPS["mars-head"],i)
    return np.asarray(im.convert("RGB"))

def render(chunk):
    segs=list(cut.SEGS) if chunk==1 else list(bc.CHUNKS[chunk])
    total=sum(s[2] for s in segs)
    pic=f"{OUT}/chunk{chunk}-picture.mp4"
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
      "-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-crf","18","-preset","veryfast",
      "-pix_fmt","yuv420p",pic],stdin=subprocess.PIPE)
    written=0
    for si,(src,start,dur,framing,flags) in enumerate(segs):
        nf=int(round(dur*FPS)); vf=bc.CROPS[framing]
        # JITTER FIX Dec 23 (Muse Fringe): "wide" crop=None assumed the
        # plate was already 854x480, but world-v4 is 1280x720. Raw reads
        # of 854x480x3 then consumed 0.444 source frames each, scrambling
        # every w4/wide segment (Ep2 opening 0-2.6s + 5 later segments).
        # Always scale wide plates to frame size.
        if not vf: vf="scale=854:480:flags=lanczos"
        # Slow-mo must motion-interpolate, not fps-duplicate (hold-jump strobe).
        if flags.get("speed",1)!=1:
            chain=[f"setpts={1/flags['speed']}*PTS",vf,
                   "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"]
        else:
            chain=[vf,"fps=24"]
        dec=subprocess.Popen(["ffmpeg","-v","error","-stream_loop","-1","-ss",str(start),
          "-i",bc.SRC[src],"-vf",",".join(chain),"-frames:v",str(nf),
          "-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        for i in range(nf):
            raw=dec.stdout.read(W*H*3)
            assert len(raw)==W*H*3, f"FRAME SIZE FAIL seg{si} {len(raw)} != {W*H*3} (plate not scaled to {W}x{H}?)"
            frame=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
            if flags.get("grade"): frame=bc.desert(frame)
            if chunk==1:
                keep={k:v for k,v in flags.items() if k not in("bell","thought")}
                frame=cut.overlays(frame,keep,i/FPS,dur,written,framing)
                im=Image.fromarray(frame).convert("RGBA")
                if flags.get("thought") and framing in("wide","nextwide"):
                    ombre_mars(im,LOOPS["mars-head"],i)
                if flags.get("bell"):
                    paste_grounded(im,LOOPS["service-bell"],i,120,742,428,0.0)
                frame=np.asarray(im.convert("RGB"))
            else:
                frame=compose(frame,flags,i/FPS,dur,framing,i)
            ff.stdin.write(frame.tobytes()); written+=1
        dec.stdout.close(); dec.wait()
        print(f"chunk{chunk} seg{si} {framing} {sorted(flags)} frames={written}",flush=True)
    ff.stdin.close(); ff.wait()
    out=f"{Y}/god-molecule-ep02-chunk{chunk}-3d-v2-dec22.mp4"
    ass=ASS[chunk]; assert "—" not in open(ass).read()
    subprocess.run(["ffmpeg","-y","-v","error","-i",pic,"-i",DEL[chunk],
      "-filter_complex",f"[0:v]ass={ass}[v]","-map","[v]","-map","1:a",
      "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-r","24",
      "-c:a","copy","-movflags","+faststart","-t",str(total),out],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]))
    print("WROTE",out,os.path.getsize(out),"dur",d,flush=True); return out

if __name__=="__main__":
    chunks=[int(x) for x in sys.argv[1:]] or [1,2,3,4,5,6]
    outs=[render(c) for c in chunks]
    if chunks==[1,2,3,4,5,6]:
        lst=f"{OUT}/full-list.txt"; open(lst,"w").write("".join(f"file '{o}'\n" for o in outs))
        full=f"{Y}/god-molecule-ep02-full-3d-v2-dec22-clean.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
          "-c","copy","-movflags","+faststart",full],check=True)
        print("FULL",full,os.path.getsize(full),flush=True)
