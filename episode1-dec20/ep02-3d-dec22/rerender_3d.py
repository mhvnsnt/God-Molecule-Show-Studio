#!/usr/bin/env python3
"""Ep2 Dec22: flat props -> Blender 3D alpha loops, same edit/audio/subs.
Waiter+restaurant 3D every occurrence; farm = 21 instanced approved Kevins;
bell 3D; Mars corner = clean-alpha floating head, no square crop anywhere."""
import glob, importlib.util, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
W,H,FPS=854,480,24
HOME=os.path.expanduser("~")
OUT=f"{HOME}/workspace/god-molecule-ep02-3d-dec22/out"; os.makedirs(OUT,exist_ok=True)
Y=f"{HOME}/workspace/your_files"
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
bc=load("bc",f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/work/build_chunks.py")
cut=load("cut",f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/build_ep02.py")
ASS={1:f"{HOME}/workspace/god-molecule-ep02-cut-dec21/work/ep02-clean.ass",
 **{c:f"{HOME}/workspace/god-molecule-ep02-chunks-dec21/pack/ep02-chunk{c}.ass" for c in range(2,7)}}
DEL={1:f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4",
 **{c:f"{Y}/god-molecule-ep02-chunk{c}-dec21.mp4" for c in range(2,7)}}
TRIM={"mars-head":1.0,"vulture-waiter":0.90,"concept-of-food":0.88,"sandwich-mirage":0.94,"living-restaurant":0.96}
class Loop:
    def __init__(s,name):
        files=sorted(glob.glob(f"{HOME}/workspace/god-molecule-ep02-3d-dec22/props/anim/{name}-loop/*.png"))
        assert files,name
        ims=[Image.open(f).convert("RGBA") for f in files]
        boxes=[im.getchannel("A").getbbox() for im in ims]
        x0=min(b[0] for b in boxes); y0=min(b[1] for b in boxes)
        x1=max(b[2] for b in boxes); y1=max(b[3] for b in boxes)
        y1=y0+int((y1-y0)*TRIM.get(name,1.0))
        s.frames=[ImageEnhance.Color(im.crop((x0,y0,x1,y1))).enhance(1.35) for im in ims]; s.cache={}
        print(name,len(files),"crop",x1-x0,y1-y0,flush=True)
    def get(s,i,w):
        # 24-frame loops are step-2 renders: frame-double to 24fps
        idx=(i//2)%len(s.frames) if len(s.frames)==24 else i%len(s.frames)
        w=max(8,int(w)); key=(idx,w)
        if key not in s.cache:
            im=s.frames[idx]; h=max(8,int(im.height*w/im.width))
            s.cache[key]=im.resize((w,h),Image.LANCZOS)
        return s.cache[key]
LOOPS={n:Loop(n) for n in ["sandwich-mirage","living-restaurant","vulture-waiter",
 "kevin-farm","concept-of-food","service-bell","mars-head"]}
def paste(im,loop,i,w,cx=None,cy=None,x=None,y=None,alpha=1.0):
    sp=loop.get(i,w)
    if alpha<1.0:
        sp=sp.copy(); a=sp.getchannel("A").point(lambda v:int(v*alpha)); sp.putalpha(a)
    px=int(x if x is not None else cx-sp.width/2); py=int(y if y is not None else cy-sp.height/2)
    im.alpha_composite(sp,(px,py)); return sp
def paper(im,lt,nibble):
    # lawsuit paper as a perspective plane in 3D space, sliding in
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
def compose(frame,flags,lt,dur,framing,i):
    keep=dict(flags)
    for k in ["sandwich","restaurant","waiter","farm","concept","bell","paper","thought","window"]:
        keep.pop(k,None)
    base=bc.overlays(frame,keep,lt,dur,framing)  # void/glass/door/fades retained effects
    im=Image.fromarray(base).convert("RGBA")
    if flags.get("farm"):
        rise=min(1,lt/3) if flags.get("rise") else 1
        paste(im,LOOPS["kevin-farm"],i,854,x=0,y=int(128+(1-rise)*120),alpha=0.35+0.65*rise)
        if flags.get("flag"): paste(im,LOOPS["sandwich-mirage"],i,170,cx=300,cy=415)
    if flags.get("restaurant"):
        shrink=max(0.08,1-lt/max(dur,.1)*0.92) if flags.get("eaten") else 1
        paste(im,LOOPS["living-restaurant"],i,375*shrink,x=838-375*shrink,y=462-375*shrink*1.18)
    if flags.get("sandwich"):
        a=min(1,lt/2.2); w=410*(0.35+0.65*a)
        paste(im,LOOPS["sandwich-mirage"],i,w,cx=520,cy=345+int(5*math.sin(lt*2)))
    if flags.get("concept"):
        paste(im,LOOPS["concept-of-food"],i,440,cx=600 if framing in("mars","kevin") else 545,cy=245)
        if flags.get("eatfarm"):
            k=max(.05,1-lt/max(dur,.1))
            paste(im,LOOPS["sandwich-mirage"],i,260*k,cx=int(200+330*(1-k)),cy=int(400-150*(1-k)))
    if flags.get("paper"): paper(im,lt,flags.get("nibble"))
    if flags.get("waiter"):
        paste(im,LOOPS["vulture-waiter"],i,300,cx=575,cy=300)
    if flags.get("window"):
        cx,cy=(365,175) if framing=="mars" else (150,128)
        glow=Image.new("RGBA",(200,200),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([30,30,170,170],fill=(255,220,140,110))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)),(cx-100,cy-100))
        paste(im,LOOPS["service-bell"],i,95,cx=cx+72,cy=cy+52)
    if flags.get("bell"):
        if flags.get("void"): paste(im,LOOPS["service-bell"],i,175,cx=427,cy=300+int(6*math.sin(lt*1.6)))
        else: paste(im,LOOPS["service-bell"],i,155,cx=742,cy=378)
    if flags.get("thought") and framing in ("wide","nextwide"):
        glow=Image.new("RGBA",(260,260),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([20,20,240,240],fill=(90,110,255,70))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(35)),(612,0))
        paste(im,LOOPS["mars-head"],i,190,cx=748,cy=104,alpha=0.96)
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
        chain=([f"setpts={1/flags['speed']}*PTS"] if flags.get("speed",1)!=1 else [])+([vf] if vf else [])+["fps=24"]
        dec=subprocess.Popen(["ffmpeg","-v","error","-stream_loop","-1","-ss",str(start),
          "-i",bc.SRC[src],"-vf",",".join(chain),"-frames:v",str(nf),
          "-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        for i in range(nf):
            raw=dec.stdout.read(W*H*3); raw+=b"\0"*(W*H*3-len(raw))
            frame=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
            if flags.get("grade"): frame=bc.desert(frame)
            if chunk==1:
                # title/door/fade via original, bell+thought stripped -> 3D
                keep={k:v for k,v in flags.items() if k not in("bell","thought")}
                frame=cut.overlays(frame,keep,i/FPS,dur,written,framing)
                im=Image.fromarray(frame).convert("RGBA")
                if flags.get("thought") and framing in("wide","nextwide"):
                    glow=Image.new("RGBA",(260,260),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([20,20,240,240],fill=(90,110,255,70))
                    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(35)),(612,0))
                    paste(im,LOOPS["mars-head"],i,205,cx=742,cy=118,alpha=.96)
                if flags.get("bell"): paste(im,LOOPS["service-bell"],i,155,cx=742,cy=378)
                frame=np.asarray(im.convert("RGB"))
            else:
                frame=compose(frame,flags,i/FPS,dur,framing,i)
            ff.stdin.write(frame.tobytes()); written+=1
        dec.stdout.close(); dec.wait()
        print(f"chunk{chunk} seg{si} {framing} {sorted(flags)} frames={written}",flush=True)
    ff.stdin.close(); ff.wait()
    out=f"{Y}/god-molecule-ep02-chunk{chunk}-3d-dec22.mp4" if chunk>1 else f"{Y}/god-molecule-ep02-chunk1-3d-dec22.mp4"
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
        full=f"{Y}/god-molecule-ep02-full-3d-dec22-clean.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
          "-c","copy","-movflags","+faststart",full],check=True)
        print("FULL",full,os.path.getsize(full),flush=True)
