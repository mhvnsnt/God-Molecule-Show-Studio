"""God Molecule Ep2 first finished chunk (Scenes 1-2), Dec 21.
Assembled from approved live-terrain/native24 material (STATIC/HAIR raw,
nextcut raw, world-v4 ember) with new desert grade, thought-head composite,
service bell, forehead-door glow, title, exact subtitles. Kevin Kokoro
am_michael 0.95 new lines K2-01..05. Mars silent: exact subtitle cards
only, owner recordings M2-01..09 pending, never TTS. Nosferatu bed held.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W,H,FPS=854,480,24
D=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
SRC={
 "static":os.path.expanduser("~/workspace/god-molecule-static-hair-dec20/out/static-raw.mp4"),
 "hair":os.path.expanduser("~/workspace/god-molecule-static-hair-dec20/out/hair-raw.mp4"),
 "next":os.path.expanduser("~/workspace/god-molecule-nextcut-native24-dec20/out/nextcut-raw.mp4"),
 "w4":os.path.join(Y,"god-molecule-world-v4-clean-dec21.mp4"),
}
# (src,start,dur,framing,flags) flags: grade,thought,bell,door,title,speed
SEGS=[
 ("w4",8.02,0.9,"wide",{"speed":0.53}),
 ("w4",8.00,1.7,"wide",{"bell":1,"speed":0.53}),
 ("hair",1.7,2.6,"mars",{"grade":1}),
 ("static",2.0,7.5,"mars",{"grade":1,"thought":1,"bell":1}),
 ("hair",2.6,6.5,"mars",{"grade":1,"title":1}),
 ("hair",4.5,3.0,"mars",{"grade":1,"door":1}),
 ("static",7.9,3.2,"wide",{"grade":1,"thought":1}),
 ("next",2.2,5.4,"nextwide",{"grade":1,"thought":1}),
 ("hair",5.0,2.2,"mars",{"grade":1}),
 ("static",3.2,2.6,"kevin",{"grade":1}),
 ("hair",6.0,5.8,"wide",{"grade":1,"thought":1}),
 ("next",4.0,3.4,"nextwide",{"grade":1,"thought":1}),
 ("static",4.5,4.6,"mars",{"grade":1}),
 ("hair",3.4,2.0,"kevin",{"grade":1}),
 ("static",5.5,2.6,"mars",{"grade":1}),
 ("hair",5.2,4.8,"wide",{"grade":1,"thought":1}),
 ("next",5.0,2.4,"kevin",{"grade":1}),
 ("static",6.0,6.4,"wide",{"grade":1,"thought":1,"bell":1}),
 ("next",9.6,4.4,"nextwide",{"grade":1,"thought":1,"bell":1,"fadeout":1}),
]
starts=[]; t=0.0
for s in SEGS: starts.append(t); t+=s[2]
TOTAL=t
print("TOTAL",round(TOTAL,2),"segs",len(SEGS),flush=True)

def desert(frame):
    f=frame.astype(np.float32)
    r,g,b=f[:,:,0],f[:,:,1],f[:,:,2]
    lum=0.299*r+0.587*g+0.114*b
    green=np.clip((g-np.maximum(r,b)+6)/34.0,0,1)
    yg=np.clip(((g-r)+18)/40.0,0,1)*np.clip((r-b)/60.0,0,1)
    green=np.maximum(green,yg*0.9)
    green=green*green*(3-2*green)
    sand=np.stack([np.clip(lum*1.38+26,0,255),np.clip(lum*0.94+4,0,255),
                   np.clip(lum*0.50-6,0,255)],axis=2)
    m=(green*0.97)[:,:,None]
    out=f*(1-m)+sand*m
    # pink/magenta scrub spikes -> dry brown
    pink=np.clip((np.minimum(r,b)-g-18)/60.0,0,1)
    brown=np.stack([lum*0.95+22,lum*0.66+8,lum*0.38],axis=2)
    m2=(pink*0.85)[:,:,None]
    out=out*(1-m2)+brown*m2
    # warm the whole plate slightly, keep Mars blue (blue-dominant pixels less)
    warm=np.array([1.06,1.0,0.92],np.float32)
    blueness=np.clip((b-r)/90.0,0,1)[:,:,None]
    out=out*(warm*(1-blueness)+blueness)
    return np.clip(out,0,255).astype(np.uint8)

# thought-head mask + glow sprite precomputed
mask=Image.new("L",(200,200),0)
ImageDraw.Draw(mask).ellipse([14,14,186,186],fill=215)
mask=mask.filter(ImageFilter.GaussianBlur(22))
yy,xx=np.mgrid[0:260,0:260]
glow=np.clip(1-np.sqrt((xx-130)**2+(yy-130)**2)/130.0,0,1)**2
glow_rgb=(glow[:,:,None]*np.array([255,214,120],np.float32)).astype(np.uint8)

FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def overlays(frame,flags,lt,dur,gi,framing="wide"):
    im=Image.fromarray(frame)
    if flags.get("thought") and framing in ("wide","nextwide"):
        # Mars region in wide framing approx; in mars framing head is larger
        # wide: Mars bbox left; mars framing: big head left-center
        region=im.crop((62,68,242,248)).resize((180,180))
        tint=Image.new("RGB",(180,180),(80,90,180))
        region=Image.blend(region,tint,0.18)
        im.paste(region,(640,14),mask.resize((180,180)))
    if flags.get("door"):
        a=min(1.0,lt/1.6)*(0.75+0.25*math.sin(lt*7))
        arr=np.asarray(im).astype(np.float32)
        cx,cy=400,173
        x0,y0=max(0,cx-130),max(0,cy-130); x1,y1=min(W,cx+130),min(H,cy+130)
        arr[y0:y1,x0:x1]=np.clip(arr[y0:y1,x0:x1]+glow_rgb[y0-cy+130:y1-cy+130,x0-cx+130:x1-cx+130].astype(np.float32)*a,0,255)
        im=Image.fromarray(arr.astype(np.uint8))
        dr=ImageDraw.Draw(im,"RGBA")
        r=16+26*min(1.0,lt/1.6)
        dr.ellipse([cx-r,cy-r*1.25,cx+r,cy+r*1.25],outline=(255,230,160,int(220*a)),width=3)
    if flags.get("bell"):
        dr=ImageDraw.Draw(im,"RGBA")
        bx,by=742,368
        dr.ellipse([bx-52,by+26,bx+52,by+40],fill=(0,0,0,90))
        dr.ellipse([bx-46,by-8,bx+46,by+34],fill=(212,164,52,255),outline=(120,84,20,255),width=2)
        dr.ellipse([bx-30,by-4,bx+2,by+16],fill=(246,214,120,160))
        dr.rectangle([bx-52,by+28,bx+52,by+36],fill=(150,108,30,255))
        dr.ellipse([bx-7,by-20,bx+7,by-6],fill=(232,190,80,255),outline=(120,84,20,255),width=2)
        ring=max(0.0,1-abs(lt-0.5)/0.5) if lt<1.2 else max(0.0,1-abs(lt-(dur-0.6))/0.5)
        if ring>0:
            for rr in (58,74):
                dr.arc([bx-rr,by-rr+8,bx+rr,by+rr+8],200,340,fill=(255,240,190,int(200*ring)),width=3)
    if flags.get("title"):
        a=min(1.0,max(0.0,(lt-(dur-3.6))/0.6))*min(1.0,max(0.0,(dur-lt)/0.5+0.4))
        if a>0:
            dr=ImageDraw.Draw(im,"RGBA")
            f=ImageFont.truetype(FONT,54); txt="God Molecule"
            bb=dr.textbbox((0,0),txt,font=f)
            dr.text(((W-(bb[2]-bb[0]))/2,332),txt,font=f,fill=(255,255,255,int(255*a)),
                    stroke_width=2,stroke_fill=(0,0,0,int(200*a)))
    if flags.get("fadeout") and lt>dur-0.9:
        a=max(0.0,(dur-lt)/0.9)
        im=Image.blend(Image.new("RGB",(W,H),(0,0,0)),im,a)
    return np.asarray(im)

CROPS={"wide":None,"mars":"crop=320:180:0:35,scale=854:480","kevin":"crop=320:180:280:35,scale=854:480","nextwide":"crop=640:360:0:0,scale=854:480"}
def render_picture(out):
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18",
        "-preset","veryfast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    stills={}
    want={int(x*FPS):x for x in (1.5,4.0,9.0,16.0,20.5,24.0,28.0,36.0,45.0,54.0,63.0,69.0)}
    gi=0
    for si,(src,start,dur,framing,flags) in enumerate(SEGS):
        nf=int(round(dur*FPS))
        vf=CROPS[framing]
        speed=flags.get("speed",1)
        chain=[]
        if speed!=1: chain.append(f"setpts={1/speed}*PTS")
        if vf: chain.append(vf)
        chain.append("fps=24")
        cmd=["ffmpeg","-v","error","-ss",str(start),"-i",SRC[src],
             "-vf",",".join(chain),"-frames:v",str(nf),"-f","rawvideo","-pix_fmt","rgb24","-"]
        dec=subprocess.Popen(cmd,stdout=subprocess.PIPE)
        for i in range(nf):
            raw=dec.stdout.read(W*H*3)
            if len(raw)<W*H*3:
                raw=raw+b"\x00"*(W*H*3-len(raw))
            frame=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
            if flags.get("grade"): frame=desert(frame)
            frame=overlays(frame,flags,i/FPS,dur,gi,framing)
            if gi in want: stills[gi]=frame.copy()
            ff.stdin.write(frame.tobytes()); gi+=1
        dec.stdout.close(); dec.wait()
        print("SEG",si,src,framing,"done frames",gi,flush=True)
    ff.stdin.close(); ff.wait()
    np.savez(os.path.join(D,"stills.npz"),stills=np.array(stills,dtype=object),
             starts=np.array(starts),total=TOTAL)
    print("PICTURE",out,gi,"frames",flush=True)

# subtitles: (seg_index, offset, dur, text) exact script lines
SUBS=[
 (2,0.4,1.9,"Oh, hey."),
 (3,0.4,6.7,"They say the customer is always right. But who is the customer\\Nof existence? I am. And I would like to speak to the manager of reality."),
 (4,0.4,4.2,"...I will wait. I am very good at waiting. I invented waiting.\\NBefore me, everything just happened immediately and nobody appreciated it."),
 (7,0.4,4.67,"Okay. New place. Quick question. Where is the food part of this place?"),
 (8,0.3,1.6,"This is a desert, Kevin."),
 (9,0.4,1.94,"Right. And the food part is..."),
 (10,0.4,5.0,"There is no food part. There is sand, and the idea of sand, and\\Nunder that, more sand that is shy."),
 (11,0.4,2.65,"I am so hungry I could eat a concept."),
 (12,0.4,3.8,"Hunger is the body remembering it was once empty. I will fix this."),
 (13,0.4,1.34,"What about soup?"),
 (14,0.3,1.9,"Soup is the only honest food."),
 (15,0.4,4.0,"I do not know what that means either. I just felt it was true\\Nwhen I said it."),
 (16,0.4,1.58,"Then fix it with soup."),
 (17,0.4,5.6,"No. Soup must come to you. That is the law of soup. We will do\\Nthis properly. We will do this like a customer."),
]
def ts(x):
    return f"0:{int(x//60):02d}:{x%60:05.2f}"
def write_ass(path):
    lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
    "Style: Sub,DejaVu Sans,23,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,36,36,24","",
    "[Events]","Format: Layer, Start, End, Style, Text"]
    for seg,off,dur,text in SUBS:
        a=starts[seg]+off
        lines.append(f"Dialogue: 0,{ts(a)},{ts(a+dur)},Sub,{text}")
    open(path,"w").write("\n".join(lines)+"\n")

def make_sfx():
    sr=48000; os.makedirs(os.path.join(D,"sfx"),exist_ok=True)
    def save(name,x):
        import wave
        x=np.clip(x,-1,1)
        with wave.open(os.path.join(D,"sfx",name),"wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((x*32767).astype(np.int16).tobytes())
    t=np.arange(sr*2)/sr
    bell=(np.sin(2*np.pi*1568*t)*0.5+np.sin(2*np.pi*2093*t)*0.3+np.sin(2*np.pi*2637*t)*0.15)*np.exp(-t*3.2)
    save("bell.wav",bell*0.8)
    t=np.arange(int(sr*3))/sr
    f=180+340*(t/3)**2
    ph=2*np.pi*np.cumsum(f)/sr
    portal=(np.sin(ph)*0.4+np.sin(2*ph)*0.15)*np.sin(np.pi*t/3)**1.5
    save("portal.wav",portal*0.8)
    t=np.arange(int(sr*1.6))/sr
    growl=np.sin(2*np.pi*(68+18*np.sin(2*np.pi*2.2*t))*t)*(0.55+0.45*np.sin(2*np.pi*11*t))*np.sin(np.pi*t/1.6)**2
    save("growl.wav",growl*0.9)
    rng=np.random.default_rng(4)
    wind=np.convolve(rng.standard_normal(sr*8),np.ones(240)/240,mode="same")
    wind=wind/np.max(np.abs(wind))*(0.7+0.3*np.sin(2*np.pi*np.arange(sr*8)/sr/5))
    save("wind.wav",wind*0.5)

if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "all"
    if mode in ("all","picture"):
        render_picture(os.path.join(D,"ep02-picture.mp4"))
    write_ass(os.path.join(D,"ep02-clean.ass"))
    make_sfx()
    json.dump({"starts":starts,"total":TOTAL,"segs":[list(s[:4]) for s in SEGS]},
              open(os.path.join(D,"timeline.json"),"w"),indent=1)
    print("ASS+SFX done total",TOTAL)
