"""God Molecule Ep2 chunks 2-6 (Scenes 3-8), Dec 21.
Approved material first: STATIC/HAIR/nextcut native24 raw (Kevin
static_v6_approved only, Mars floating head), world-v4 ember plate.
New: desert grade, scene props (sandwich/restaurant/waiter/farm/
manager window/concept/void), exact subtitles, Kevin Kokoro am_michael
0.95 K2-06..21+chant. Mars + waiter silent exact subtitle cards,
owner recording slots M2-10..30 / W2-01..04, never TTS.
Nosferatu bed held, ducked. Chunk1 (Sc1-2, 72s) already delivered.
Chunks 2-5 = 72s each, chunk6 = 50s. Full = 410s = 6:50.
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W,H,FPS=854,480,24
D=os.path.expanduser("~/workspace/god-molecule-ep02-chunks-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
SRC={
 "static":os.path.expanduser("~/workspace/god-molecule-static-hair-dec20/out/static-raw.mp4"),
 "hair":os.path.expanduser("~/workspace/god-molecule-static-hair-dec20/out/hair-raw.mp4"),
 "next":os.path.expanduser("~/workspace/god-molecule-nextcut-native24-dec20/out/nextcut-raw.mp4"),
 "w4":os.path.join(Y,"god-molecule-world-v4-clean-dec21.mp4"),
}
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CROPS={"wide":None,"mars":"crop=320:180:0:35,scale=854:480",
       "kevin":"crop=320:180:280:35,scale=854:480","nextwide":"crop=640:360:0:0,scale=854:480"}

def desert(frame):
    f=frame.astype(np.float32); r,g,b=f[:,:,0],f[:,:,1],f[:,:,2]
    lum=0.299*r+0.587*g+0.114*b
    green=np.clip((g-np.maximum(r,b)+6)/34.0,0,1)
    yg=np.clip(((g-r)+18)/40.0,0,1)*np.clip((r-b)/60.0,0,1)
    green=np.maximum(green,yg*0.9); green=green*green*(3-2*green)
    sand=np.stack([np.clip(lum*1.38+26,0,255),np.clip(lum*0.94+4,0,255),
                   np.clip(lum*0.50-6,0,255)],axis=2)
    m=(green*0.97)[:,:,None]; out=f*(1-m)+sand*m
    pink=np.clip((np.minimum(r,b)-g-18)/60.0,0,1)
    brown=np.stack([lum*0.95+22,lum*0.66+8,lum*0.38],axis=2)
    m2=(pink*0.85)[:,:,None]; out=out*(1-m2)+brown*m2
    warm=np.array([1.06,1.0,0.92],np.float32)
    blueness=np.clip((b-r)/90.0,0,1)[:,:,None]
    out=out*(warm*(1-blueness)+blueness)
    return np.clip(out,0,255).astype(np.uint8)

mask=Image.new("L",(200,200),0)
ImageDraw.Draw(mask).ellipse([14,14,186,186],fill=215)
mask=mask.filter(ImageFilter.GaussianBlur(22))
yy,xx=np.mgrid[0:260,0:260]
glow=np.clip(1-np.sqrt((xx-130)**2+(yy-130)**2)/130.0,0,1)**2
glow_rgb=(glow[:,:,None]*np.array([255,214,120],np.float32)).astype(np.uint8)

def add_glow(im,cx,cy,a,scale=1.0):
    arr=np.asarray(im).astype(np.float32); R=int(130*scale)
    g=np.asarray(Image.fromarray(glow_rgb).resize((2*R,2*R))).astype(np.float32)
    x0,y0=max(0,cx-R),max(0,cy-R); x1,y1=min(W,cx+R),min(H,cy+R)
    arr[y0:y1,x0:x1]=np.clip(arr[y0:y1,x0:x1]+g[y0-cy+R:y1-cy+R,x0-cx+R:x1-cx+R]*a,0,255)
    return Image.fromarray(arr.astype(np.uint8))

def bell(dr,bx,by,s=1.0,ring=0.0):
    dr.ellipse([bx-52*s,by+26*s,bx+52*s,by+40*s],fill=(0,0,0,90))
    dr.ellipse([bx-46*s,by-8*s,bx+46*s,by+34*s],fill=(212,164,52,255),outline=(120,84,20,255),width=2)
    dr.ellipse([bx-30*s,by-4*s,bx+2*s,by+16*s],fill=(246,214,120,160))
    dr.rectangle([bx-52*s,by+28*s,bx+52*s,by+36*s],fill=(150,108,30,255))
    dr.ellipse([bx-7*s,by-20*s,bx+7*s,by-6*s],fill=(232,190,80,255),outline=(120,84,20,255),width=2)
    if ring>0:
        for rr in (58,74):
            dr.arc([bx-rr*s,by-rr*s+8,bx+rr*s,by+rr*s+8],200,340,fill=(255,240,190,int(200*ring)),width=3)

def sandwich(dr,cx,cy,s,assemble=1.0,bite=0.0):
    # layered sand sandwich, ceremony scale-in
    s=s*(0.3+0.7*assemble)
    layers=[((222,184,110),26),((150,190,90),12),((235,120,90),14),
            ((245,220,150),16),((190,140,80),12),((222,184,110),30)]
    y=cy
    for col,th in layers:
        th=max(3,int(th*s)); wdt=int(190*s)
        dr.rounded_rectangle([cx-wdt//2,y-th,cx+wdt//2,y],radius=int(14*s),fill=col+(255,),
                             outline=(120,84,40,255),width=2)
        y-=th
    if bite>0:
        dr.ellipse([cx+int(52*s),cy-int(96*s),cx+int(128*s),cy-int(30*s)],fill=(0,0,0,0))
    # toothpick + flag
    fx=cx; fy=y-int(6*s)
    dr.line([fx,fy+int(40*s),fx,fy-int(34*s)],fill=(90,60,30,255),width=3)
    dr.polygon([(fx,fy-int(34*s)),(fx+int(118*s),fy-int(22*s)),(fx,fy-int(8*s))],
               fill=(250,246,230,255),outline=(120,84,40,255))
    f=ImageFont.truetype(FONT,max(9,int(15*s)))
    dr.text((fx+int(8*s),fy-int(30*s)),"DESERT",font=f,fill=(90,50,20,255))
    dr.text((fx+int(8*s),fy-int(14*s)),"SANDWICH",font=f,fill=(90,50,20,255))
    # sand grains falling
    rng=np.random.default_rng(7)
    for _ in range(40):
        gx=cx+rng.integers(-90,90)*s; gy=cy+rng.integers(0,26)*s
        dr.ellipse([gx,gy,gx+3,gy+3],fill=(235,200,130,200))

def restaurant(dr,lt,s=1.0,blink=0.0,shrink=1.0):
    breathe=1.0+0.012*math.sin(lt*1.4)
    bw,bh=int(330*s*breathe*shrink),int(270*s*shrink)
    x1,y1=820,452; x0,y0=x1-bw,y1-bh
    dr.rounded_rectangle([x0,y0,x1,y1],radius=18,fill=(196,150,110,255),outline=(90,60,40,255),width=3)
    dr.polygon([(x0-14,y0+6),(x0+bw//2,y0-int(64*s*shrink)),(x1+14,y0+6)],
               fill=(140,80,60,255),outline=(90,60,40,255))
    # mouth sign, no words
    mx,my=x0+bw//2,y0+int(52*s*shrink)
    dr.ellipse([mx-int(62*s),my-int(30*s),mx+int(62*s),my+int(30*s)],fill=(120,30,40,255),outline=(250,240,220,255),width=3)
    dr.ellipse([mx-int(40*s),my-int(12*s),mx+int(40*s),my+int(16*s)],fill=(70,10,20,255))
    for i in range(-2,3):
        dr.rectangle([mx+i*int(16*s)-6,my-int(26*s),mx+i*int(16*s)+6,my-int(10*s)],fill=(255,255,255,255))
    # blinking window eyes
    for wx in (x0+int(58*s),x1-int(58*s)):
        wy=y0+int(118*s*shrink); open_h=int(30*s*(1-blink*0.92))
        dr.rounded_rectangle([wx-int(34*s),wy-open_h,wx+int(34*s),wy+open_h],radius=10,
                             fill=(250,240,200,255),outline=(90,60,40,255),width=3)
        if blink<0.7:
            dr.ellipse([wx-9,wy-9,wx+9,wy+9],fill=(40,30,60,255))
    # door
    dx=x0+bw//2
    dr.rounded_rectangle([dx-int(42*s),y1-int(128*s*shrink),dx+int(42*s),y1],radius=14,
                         fill=(110,70,50,255),outline=(70,45,30,255),width=3)
    dr.ellipse([dx+int(24*s),y1-int(64*s),dx+int(34*s),y1-int(54*s)],fill=(230,190,90,255))
    return (x0,y0,x1,y1)

def waiter(dr,cx,cy,s=1.0):
    # vulture waiter: hunched body, bald head, hooked beak, bow tie, duty text
    dr.ellipse([cx-int(58*s),cy-int(30*s),cx+int(58*s),cy+int(120*s)],fill=(70,62,78,255),outline=(30,26,40,255),width=3)
    dr.polygon([(cx-int(58*s),cy),(cx-int(118*s),cy+int(96*s)),(cx-int(40*s),cy+int(110*s))],fill=(56,50,66,255))
    dr.polygon([(cx+int(58*s),cy),(cx+int(118*s),cy+int(96*s)),(cx+int(40*s),cy+int(110*s))],fill=(56,50,66,255))
    # neck ruff + head
    dr.ellipse([cx-int(34*s),cy-int(74*s),cx+int(34*s),cy-int(26*s)],fill=(240,235,225,255))
    dr.ellipse([cx-int(26*s),cy-int(126*s),cx+int(26*s),cy-int(66*s)],fill=(226,170,150,255),outline=(150,100,90,255),width=2)
    dr.polygon([(cx+int(18*s),cy-int(102*s)),(cx+int(58*s),cy-int(88*s)),(cx+int(20*s),cy-int(76*s))],
               fill=(240,200,120,255),outline=(150,110,60,255))
    dr.ellipse([cx+int(2*s),cy-int(108*s),cx+int(14*s),cy-int(96*s)],fill=(20,16,30,255))
    # bow tie
    dr.polygon([(cx,cy-int(34*s)),(cx-int(34*s),cy-int(48*s)),(cx-int(34*s),cy-int(18*s))],fill=(180,30,50,255))
    dr.polygon([(cx,cy-int(34*s)),(cx+int(34*s),cy-int(48*s)),(cx+int(34*s),cy-int(18*s))],fill=(180,30,50,255))
    dr.ellipse([cx-7,cy-int(40*s),cx+7,cy-int(26*s)],fill=(140,20,40,255))
    # duty printed plain
    f=ImageFont.truetype(FONT,max(10,int(17*s)))
    txt="I SERVE WHO WAITS"; bb=dr.textbbox((0,0),txt,font=f)
    dr.rounded_rectangle([cx-(bb[2]-bb[0])//2-8,cy+int(52*s),cx+(bb[2]-bb[0])//2+8,cy+int(52*s)+26],
                         radius=6,fill=(245,242,232,235))
    dr.text((cx-(bb[2]-bb[0])//2,cy+int(55*s)),txt,font=f,fill=(40,34,50,255))
    # legs
    for lx in (-24,24):
        dr.line([cx+int(lx*s),cy+int(118*s),cx+int(lx*s),cy+int(152*s)],fill=(200,160,110,255),width=4)

def farm(im,dr,lt,rise=1.0):
    # fence rows + barn with forehead symbol brand
    for row in range(3):
        y=372+row*34
        dr.line([30,y,824,y-14],fill=(120,84,50,255),width=3)
        for i in range(12):
            x=44+i*68; dr.line([x,y-20,x,y+8],fill=(140,100,60,255),width=5)
    dr.rectangle([688,196,812,318],fill=(160,70,60,255),outline=(90,40,36,255),width=3)
    dr.polygon([(678,198),(750,142),(822,198)],fill=(110,50,46,255),outline=(90,40,36,255))
    dr.ellipse([728,214,772,258],outline=(255,230,160,255),width=4)
    dr.line([750,214,750,258],fill=(255,230,160,255),width=3)
    # multiplied Kevins: approved Kevin sprite (static_v6_approved frame),
    # desert-graded, feathered rounded mask, tile rising rows
    kev=Image.open(os.path.join(D,"kevin-sprite.png"))
    rng=np.random.default_rng(11)
    for row,(yy0,hh,n) in enumerate([(300,150,5),(338,118,7),(372,88,9)]):
        for i in range(n):
            x=int(28+i*(790/max(n-1,1))+rng.integers(-8,9))
            bob=int(4*math.sin(lt*3.2+i*1.3+row))
            up=int((1-rise)*hh)
            k=kev.resize((int(hh*0.55),hh))
            im.paste(k,(x-int(hh*0.275),yy0+bob+up),k)
    return im

def concept(dr,lt,eat=0.0,cx=520):
    cy=238
    pulse=1+0.06*math.sin(lt*2.4)
    mw,mh=int(190*pulse),int(86*pulse)
    dr.ellipse([cx-mw,cy-mh,cx+mw,cy+mh],fill=(255,214,150,90))
    dr.ellipse([cx-mw,cy-mh,cx+mw,cy+mh],outline=(255,236,190,255),width=6)
    dr.ellipse([cx-int(mw*0.72),cy-int(mh*0.62),cx+int(mw*0.72),cy+int(mh*0.62)],
               fill=(90,40,90,235),outline=(255,180,200,255),width=4)
    for i in range(-3,4):
        dr.rectangle([cx+i*34-13,cy-int(mh*0.58),cx+i*34+13,cy-int(mh*0.58)+26],fill=(255,255,255,255))
    # steam from nothing
    for i in range(5):
        sx=cx-120+i*60; ph=(lt*0.7+i*0.37)%1.0
        sy=cy-mh-14-ph*90
        dr.arc([sx-16,sy-22,sx+16,sy+22],90,300,fill=(255,255,255,int(170*(1-ph))),width=4)
    # atoms bond, molecule umbrella opens above (atoms first)
    ax,ay=cx,cy-mh-118
    atoms=[(-90,26),(0,-16),(90,26),(-46,52),(46,52)]
    for (dx,dy) in atoms:
        dr.line([ax,ay,ax+dx,ay+dy],fill=(190,220,255,220),width=3)
    dr.ellipse([ax-20,ay-20,ax+20,ay+20],fill=(120,190,255,255),outline=(255,255,255,255),width=2)
    for (dx,dy) in atoms:
        dr.ellipse([ax+dx-13,ay+dy-13,ax+dx+13,ay+dy+13],fill=(255,170,120,255),outline=(255,255,255,255),width=2)
    dr.arc([ax-150,ay-66,ax+150,ay+96],180,360,fill=(170,230,255,200),width=5)
    return cx,cy

def overlays(frame,flags,lt,dur,framing):
    im=Image.fromarray(frame)
    if flags.get("void"):
        arr=np.asarray(im).astype(np.float32)
        arr=arr*0.16+np.array([4,4,16],np.float32)
        im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
        dr=ImageDraw.Draw(im,"RGBA"); rng=np.random.default_rng(3)
        for _ in range(130):
            x,y=rng.integers(0,W),rng.integers(0,H)
            dr.ellipse([x,y,x+2,y+2],fill=(255,255,255,int(rng.integers(90,230))))
    if flags.get("thought") and framing in ("wide","nextwide"):
        region=im.crop((62,68,242,248)).resize((180,180))
        region=Image.blend(region,Image.new("RGB",(180,180),(80,90,180)),0.18)
        im.paste(region,(640,14),mask.resize((180,180)))
    if flags.get("door") or flags.get("window"):
        cx,cy=(365,175) if framing=="mars" else (150,128)
        a=0.55+0.3*math.sin(lt*5)
        im=add_glow(im,cx,cy,a)
        dr=ImageDraw.Draw(im,"RGBA")
        r=30+8*math.sin(lt*5)
        dr.rounded_rectangle([cx-r,cy-r*1.3,cx+r,cy+r*1.3],radius=12,
                             outline=(255,230,160,235),width=4)
        if flags.get("window"):
            bell(dr,cx+r+34,cy+r*1.3-6,0.42,ring=max(0.0,1-abs(lt-0.6)/0.6))
    dr=ImageDraw.Draw(im,"RGBA")
    if flags.get("sandwich"):
        assemble=min(1.0,lt/2.2)
        bob=int(5*math.sin(lt*2.0))
        sandwich(dr,520,352+bob,1.0,assemble,bite=1.0 if flags.get("bite") else 0.0)
        if flags.get("glass"):
            for i,col in enumerate([(255,90,90),(255,190,90),(120,255,150),(110,190,255)]):
                dr.arc([430-i*14,300-i*14,640+i*14,470+i*10],200,330,fill=col+(170,),width=5)
            for sx,sy in [(500,300),(560,286),(610,322)]:
                dr.line([sx-12,sy,sx+12,sy],fill=(255,255,255,230),width=3)
                dr.line([sx,sy-12,sx,sy+12],fill=(255,255,255,230),width=3)
    if flags.get("restaurant"):
        blink=max(0.0,math.sin(lt*1.1))**24
        shrink=1.0
        if flags.get("eaten"):
            shrink=max(0.08,1.0-lt/max(dur,0.1)*0.92)
        restaurant(dr,lt,1.0,blink,shrink)
    if flags.get("paper"):
        px=int(470+min(1.0,lt/1.8)*90); py=404
        dr.rounded_rectangle([px,py,px+128,py+52],radius=5,fill=(248,246,238,255),outline=(150,140,120,255),width=2)
        f=ImageFont.truetype(FONT,13)
        dr.text((px+10,py+8),"UNAUTHORIZED",font=f,fill=(90,40,40,255))
        dr.text((px+10,py+26),"EXISTENCE",font=f,fill=(90,40,40,255))
        if flags.get("nibble"):
            dr.ellipse([px+104,py+30,px+140,py+62],fill=(0,0,0,0))
            dr.arc([px+104,py+30,px+140,py+62],0,360,fill=(90,40,40,255),width=2)
    if flags.get("waiter"):
        waiter(dr,610,238,0.92)
    if flags.get("farm"):
        rise=min(1.0,lt/3.0) if flags.get("rise") else 1.0
        im=farm(im,dr,lt,rise); dr=ImageDraw.Draw(im,"RGBA")
        if flags.get("flag"):
            sandwich(dr,300,430,0.45,1.0)
    if flags.get("concept"):
        concept(dr,lt,cx=600 if framing in ("mars","kevin") else 520)
        if flags.get("eatfarm"):
            # farm/restaurant/sandwich icons shrink toward mouth
            k=max(0.05,1.0-lt/max(dur,0.1))
            sandwich(dr,int(180+300*(1-k)),int(400-140*(1-k)),0.7*k,1.0)
    if flags.get("bell"):
        bx,by=(427,300) if flags.get("void") else (742,368)
        if flags.get("void"): by=300+int(6*math.sin(lt*1.6))
        ring=max(0.0,1-abs(lt-0.5)/0.5) if lt<1.2 else max(0.0,1-abs(lt-(dur-0.6))/0.5)
        bell(dr,bx,by,0.8 if flags.get("void") else 1.0,ring)
    if flags.get("fadeout") and lt>dur-0.9:
        im=Image.blend(Image.new("RGB",(W,H),(0,0,0)),im,max(0.0,(dur-lt)/0.9))
    if flags.get("fadein") and lt<0.9:
        im=Image.blend(Image.new("RGB",(W,H),(0,0,0)),im,min(1.0,lt/0.9))
    return np.asarray(im)

# segment: (src,start,dur,framing,flags)
def S(src,start,dur,framing="wide",**flags):
    flags.setdefault("grade",1)
    return (src,start,dur,framing,flags)

CHUNKS={}
# ---- CHUNK 2: Scene3 sandwich + Scene4a restaurant arrival (72s)
CHUNKS[2]=[
 S("hair",4.5,4.0,"mars",door=1),                       # 0 Mars concentrates
 S("static",6.0,5.0,"wide",thought=1,sandwich=1),      # 1 assemble, M2-10
 S("next",5.0,5.4,"kevin",sandwich=1,bite=1),          # 2 bite K2-06 crunch
 S("static",3.2,3.4,"kevin",glass=1),                  # 3 glass teeth
 S("hair",2.6,4.6,"mars"),                             # 4 M2-11 transparent
 S("next",4.0,3.6,"kevin",glass=1),                    # 5 K2-07 windows
 S("static",4.5,4.4,"mars"),                           # 6 M2-12 look through
 S("hair",3.4,5.0,"kevin",glass=1),                    # 7 K2-08 tongue
 S("next",2.2,4.6,"nextwide",thought=1),               # 8 M2-13 escalate
 S("w4",8.0,4.0,"wide",restaurant=1,grade=0),          # 9 restaurant arrives
 S("static",7.9,5.0,"wide",thought=1,restaurant=1,paper=1), #10 paper K2-09
 S("hair",5.0,3.4,"mars",restaurant=1),                # 11 M2-14 cannot sue
 S("next",5.0,5.6,"kevin",paper=1),                    # 12 K2-10 whole case
 S("static",5.5,3.6,"mars",restaurant=1),              # 13 M2-15 strong case
 S("hair",6.0,5.4,"wide",thought=1,restaurant=1,waiter=1), #14 waiter W2-01
 S("next",9.6,5.0,"nextwide",thought=1,restaurant=1,waiter=1), #15 M2-16/W2-02
]
# ---- CHUNK 3: Scene4b wait + Scene5a farm (72s)
CHUNKS[3]=[
 S("next",5.0,3.2,"kevin",waiter=1),                   # 0 K2-11 how long
 S("static",6.0,5.4,"wide",thought=1,restaurant=1,waiter=1), #1 W2-03 enjoy wait
 S("hair",2.6,4.2,"mars",restaurant=1),                # 2 M2-17 manager
 S("next",2.2,6.0,"nextwide",thought=1,restaurant=1,waiter=1), #3 W2-04 menu
 S("static",7.9,7.0,"wide",thought=1,restaurant=1,waiter=1), #4 held wait beat
 S("hair",3.4,5.2,"kevin",restaurant=1),               # 5 K2-12 building shape
 S("next",4.0,5.6,"nextwide",thought=1),               # 6 M2-18 go to farm
 S("w4",8.0,4.4,"wide",grade=0,farm=1,rise=1),         # 7 datamosh farm rise chant
 S("static",6.0,6.0,"wide",thought=1,farm=1),          # 8 chant MUNCH
 S("next",5.0,3.6,"kevin",farm=1),                     # 9 K2-13 in season
 S("hair",4.5,4.6,"mars",farm=1),                      # 10 M2-19 diversified
 S("static",3.2,6.2,"kevin",farm=1),                   # 11 K2-14 more problem
 S("next",2.2,7.6,"nextwide",thought=1,farm=1),        # 12 M2-20 more customer
 S("hair",6.0,3.0,"wide",thought=1,farm=1,flag=1),     # 13 flag trophy beat
]
# ---- CHUNK 4: Scene5b farm rest + Scene6 manager window (72s)
CHUNKS[4]=[
 S("next",5.0,3.8,"kevin",farm=1,flag=1),              # 0 K2-15 finders keepers
 S("static",4.5,6.4,"mars",farm=1),                    # 1 M2-21 oldest law
 S("hair",3.4,3.6,"kevin",farm=1),                     # 2 K2-16 do not encourage
 S("next",2.2,6.2,"nextwide",thought=1,farm=1),        # 3 chant fence eating
 S("static",5.5,6.0,"mars",farm=1),                    # 4 M2-22 question overalls
 S("hair",4.5,5.0,"mars",window=1),                    # 5 rise window opens
 S("static",6.0,9.0,"wide",thought=1,window=1,paper=1,nibble=1), #6 M2-23 complaint
 S("next",9.6,6.0,"nextwide",thought=1,window=1),      # 7 silence growl echo
 S("next",5.0,5.4,"kevin",paper=1,nibble=1),           # 8 K2-17 stomach important
 S("hair",2.6,5.6,"mars",window=1),                    # 9 M2-24 headquarters
 S("static",7.9,7.0,"wide",thought=1,window=1,bell=1), # 10 M2-25 order concept
 S("next",4.0,8.0,"nextwide",thought=1,fadeout=1),     # 11 held close window
]
# ---- CHUNK 5: Scene7 concept of food (72s)
CHUNKS[5]=[
 S("w4",8.0,4.6,"wide",grade=0,concept=1),             # 0 concept arrives
 S("next",5.0,4.6,"kevin",concept=1),                  # 1 K2-18 we are menu
 S("hair",4.5,7.0,"mars",concept=1),                   # 2 M2-26 terrible macros
 S("static",6.0,8.0,"wide",thought=1,concept=1,eatfarm=1,farm=1), #3 eats farm
 S("next",2.2,7.0,"nextwide",thought=1,concept=1,restaurant=1,eaten=1), #4 eats restaurant
 S("static",7.9,6.0,"wide",thought=1,concept=1,sandwich=1), #5 eats sandwich dunes
 S("hair",3.4,5.4,"kevin",paper=1),                    # 6 paper dessert beat
 S("next",5.0,5.4,"kevin"),                            # 7 K2-19 still here winning
 S("static",4.5,6.0,"mars",concept=1),                 # 8 M2-27 cannot eat customer
 S("hair",3.4,3.6,"kevin"),                            # 9 K2-20 safe because right
 S("next",4.0,7.4,"nextwide",thought=1,concept=1,bell=1), #10 M2-28 receipt
 S("w4",8.0,7.0,"wide",grade=0,bell=1,fadeout=1),     # 11 folds to nothing
]
# ---- CHUNK 6: Scene8 void anti-ending (50s)
CHUNKS[6]=[
 S("static",6.0,8.0,"wide",thought=1,void=1,bell=1,fadein=1), #0 void bell
 S("next",5.0,4.0,"kevin",void=1,glass=1),             # 1 K2-21 still hungry
 S("hair",2.6,6.0,"mars",void=1),                      # 2 M2-29 episode over
 S("static",7.9,8.0,"wide",thought=1,void=1,bell=1),  # 3 look left right camera
 S("hair",1.7,4.0,"mars",void=1),                      # 4 M2-30 Oh, hey.
 S("next",9.6,10.0,"nextwide",thought=1,void=1,bell=1,fadeout=1), #5 silence held
 S("w4",8.0,10.0,"wide",grade=0,void=1,fadeout=1),    # 6 black button growl bell
]

# subtitles per chunk: (seg, offset, dur, text) exact script
SUBS={
2:[(1,0.6,3.4,"Desert sandwich. Very on-theme."),
   (2,0.6,3.9,"Munch. Munch. ...It is crunchy in a way that feels permanent."),
   (4,0.5,3.6,"You see? You are becoming transparent. That is growth."),
   (5,0.5,2.1,"My teeth are windows now."),
   (6,0.5,3.4,"Then look through them and tell me what you see."),
   (7,0.5,3.9,"I see... my own tongue. From the front. I do not like it."),
   (8,0.5,3.6,"Noted. The customer has spoken. We escalate."),
   (10,0.6,3.1,"Unauthorized existence. It is suing you."),
   (11,0.5,2.6,"It cannot sue me. I made it."),
   (12,0.6,4.4,"It says you made it without asking it. It says that is the whole case."),
   (13,0.5,2.6,"...That is a strong case."),
   (14,0.8,3.4,"I serve who waits."),
   (15,0.5,1.9,"We are waiting."),
   (15,2.7,2.1,"Then you are being served.")],
3:[(0,0.5,1.6,"How long is the wait?"),
   (1,0.6,4.2,"You are in it. This is the wait. Enjoy the wait."),
   (2,0.5,3.2,"I would like to speak to the manager."),
   (3,0.6,5.0,"The manager is also waiting. Everyone here is waiting. That is the menu."),
   (5,0.5,4.0,"I am still hungry, but now I am hungry in a building shape."),
   (6,0.5,4.6,"The customer has spoken again. We escalate further.\\NWe go to the source. We go to the farm."),
   (8,0.6,4.4,"Munch. Munch. Munch. Munch."),
   (9,0.5,1.9,"Oh no. I am in season."),
   (10,0.5,3.6,"You see? The problem has been diversified."),
   (11,0.5,5.0,"Now there are hundreds of me and we are all still hungry.\\NYou made more problem."),
   (12,0.5,6.6,"I made more customer. The customer is always right. Now we are\\Nright hundreds of times. Reality has to listen now. It is outnumbered.")],
4:[(0,0.5,2.6,"Finders keepers is the oldest law."),
   (1,0.5,5.4,"That is... actually the oldest law. Older than gravity.\\NGravity had to find something first."),
   (2,0.5,2.4,"Do not encourage me. Them. Us."),
   (4,0.5,5.0,"The farm is not the answer. The farm is a question with\\Noveralls. We go higher. We go to the idea itself."),
   (6,0.6,8.0,"Manager of reality. This is the customer. I have a complaint\\Nabout hunger. It is everywhere. It is in my Kevin. It is in hundreds\\Nof my Kevin. It is in the paper now."),
   (8,0.5,4.2,"That was my stomach. In your head. It sounds important in there."),
   (9,0.5,4.6,"Everything sounds important in there. That is the problem with headquarters."),
   (10,0.6,6.0,"The manager is not answering. So the customer will handle it.\\NThe customer will order the concept itself.")],
5:[(1,0.5,3.4,"Oh. Oh, it is looking at us like we are the menu."),
   (2,0.5,6.0,"Concepts are high in fiber and low in meaning. Terrible macros.\\NBut this one is honest. Watch."),
   (7,0.5,4.1,"It ate everything and I am still here. That feels like winning."),
   (8,0.5,5.0,"You are the customer. The concept could not eat the customer.\\NThat would be bad business."),
   (9,0.5,2.3,"So I am safe because I am right?"),
   (10,0.6,6.4,"You are safe because you are the one who is hungry. Hunger is\\Nthe receipt. Nobody eats the receipt.")],
6:[(1,0.5,1.6,"I am still hungry."),
   (2,0.5,4.6,"Hunger is the body way of saying the episode is over."),
   (4,0.6,1.9,"Oh, hey.")],
}
# kevin audio: chunk -> [(seg,offset,name,vol)]
KEVIN={
2:[(2,0.6,"K2-06",1.15),(5,0.5,"K2-07",1.15),(7,0.5,"K2-08",1.15),
   (10,0.6,"K2-09",1.15),(12,0.6,"K2-10",1.15)],
3:[(0,0.5,"K2-11",1.15),(5,0.5,"K2-12",1.15),(7,0.4,"K2-CHANT",0.9),
   (8,0.6,"K2-CHANT",1.0),(8,2.7,"K2-CHANT",1.05),(9,0.5,"K2-13",1.15),
   (11,0.5,"K2-14",1.15)],
4:[(0,0.5,"K2-15",1.15),(2,0.5,"K2-16",1.15),(3,0.6,"K2-CHANT",0.95),
   (3,2.8,"K2-CHANT",1.0),(8,0.5,"K2-17",1.15)],
5:[(1,0.5,"K2-18",1.15),(7,0.5,"K2-19",1.15),(9,0.5,"K2-20",1.15)],
6:[(1,0.5,"K2-21",1.15)],
}
# sfx events: chunk -> [(seg,offset,name,vol)]
SFX={
2:[(0,0.3,"portal",0.5),(1,0.4,"chime",0.55),(2,0.7,"crunch",0.9),
   (3,0.5,"glass",0.6),(9,0.4,"building",0.7),(10,0.4,"paper",0.7),
   (14,0.4,"vulture",0.65)],
3:[(4,0.5,"bell",0.35),(7,0.3,"growth",0.7),(8,0.5,"growl",0.35)],
4:[(3,0.5,"growth",0.5),(5,0.4,"portal",0.5),(6,0.4,"phone",0.45),
   (7,1.2,"growl",0.85),(10,0.6,"bell",0.5)],
5:[(0,0.3,"portal",0.6),(3,0.5,"eating",0.8),(4,0.5,"eating",0.75),
   (5,0.5,"crunch",0.7),(6,0.5,"paper",0.6),(11,0.6,"bell",0.5)],
6:[(0,0.6,"bell",0.65),(5,4.0,"bell",0.5),(6,2.0,"growl",0.8),(6,4.2,"bell",0.65)],
}

def make_sfx():
    sr=48000; os.makedirs(os.path.join(D,"sfx"),exist_ok=True)
    def save(name,x):
        x=np.clip(x,-1,1)
        with wave.open(os.path.join(D,"sfx",name),"wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((x*32767).astype(np.int16).tobytes())
    rng=np.random.default_rng(9)
    t=np.arange(int(sr*2.6))/sr
    crunch=np.convolve(rng.standard_normal(len(t)),np.ones(24)/24,mode="same")
    crunch*= (np.sin(np.pi*np.minimum(t/2.6,1))**0.6)*(0.6+0.4*np.sin(2*np.pi*7*t))
    save("crunch.wav",crunch/np.max(np.abs(crunch))*0.9)
    t=np.arange(sr*2)/sr
    chime=sum(np.sin(2*np.pi*f*t)*np.exp(-t*2.2)*0.28 for f in (880,1174,1568,2093))
    save("chime.wav",chime)
    t=np.arange(int(sr*1.6))/sr
    glass=sum(np.sin(2*np.pi*f*t)*np.exp(-t*4.5)*0.22 for f in (2637,3520,4698,6271))
    save("glass.wav",glass)
    t=np.arange(int(sr*1.4))/sr
    paper=np.convolve(rng.standard_normal(len(t)),np.ones(90)/90,mode="same")
    paper*=np.sin(np.pi*t/1.4)**2
    save("paper.wav",paper/np.max(np.abs(paper))*0.7)
    t=np.arange(int(sr*1.8))/sr
    f=420-260*(t/1.8); ph=2*np.pi*np.cumsum(f)/sr
    vult=(np.sin(ph)+0.4*np.sin(2*ph))*np.sin(np.pi*t/1.8)**1.5
    save("vulture.wav",vult*0.55)
    t=np.arange(int(sr*3.4))/sr
    build=np.sin(2*np.pi*(46+10*np.sin(2*np.pi*0.4*t))*t)*np.sin(np.pi*t/3.4)**1.2
    save("building.wav",build*0.85)
    t=np.arange(int(sr*3.2))/sr
    growth=sum(np.sin(2*np.pi*f*(1+t*0.35)*t)*0.16 for f in (196,262,330,392))
    growth*=np.sin(np.pi*t/3.2)
    save("growth.wav",growth)
    t=np.arange(int(sr*3.0))/sr
    ring=(np.sin(2*np.pi*1046*t)+np.sin(2*np.pi*1568*t))*0.16
    ring*=((t%1.0)<0.45)*np.exp(-t*0.35)
    save("phone.wav",ring)
    t=np.arange(int(sr*4.2))/sr
    eat=np.convolve(rng.standard_normal(len(t)),np.ones(160)/160,mode="same")
    eat*=0.55+0.45*np.sin(2*np.pi*0.9*t)
    eat*=np.sin(np.pi*t/4.2)**0.8
    save("eating.wav",eat/np.max(np.abs(eat))*0.85)

def starts_of(segs):
    st=[]; t=0.0
    for s in segs: st.append(t); t+=s[2]
    return st,t

def ts(x): return f"0:{int(x//60):02d}:{x%60:05.2f}"
def write_ass(path,chunk,starts):
    lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
    "Style: Sub,DejaVu Sans,23,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,36,36,24","",
    "[Events]","Format: Layer, Start, End, Style, Text"]
    for seg,off,dur,text in SUBS[chunk]:
        a=starts[seg]+off
        lines.append(f"Dialogue: 0,{ts(a)},{ts(a+dur)},Sub,{text}")
    open(path,"w").write("\n".join(lines)+"\n")

def render_chunk(chunk):
    segs=CHUNKS[chunk]; starts,total=starts_of(segs)
    print(f"CHUNK{chunk} total {total:.1f} segs {len(segs)}",flush=True)
    pic=os.path.join(D,f"ep02-chunk{chunk}-picture.mp4")
    if os.environ.get("MIX_ONLY") and os.path.exists(pic):
        ass=os.path.join(D,f"ep02-chunk{chunk}.ass"); write_ass(ass,chunk,starts)
        return mix_chunk(chunk,segs,starts,total,pic,ass)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18",
        "-preset","veryfast","-pix_fmt","yuv420p",pic],stdin=subprocess.PIPE)
    gi=0
    for si,(src,start,dur,framing,flags) in enumerate(segs):
        nf=int(round(dur*FPS)); vf=CROPS[framing]
        chain=([vf] if vf else [])+["fps=24"]
        cmd=["ffmpeg","-v","error","-stream_loop","-1","-ss",str(start),"-i",SRC[src],
             "-vf",",".join(chain),"-frames:v",str(nf),"-f","rawvideo","-pix_fmt","rgb24","-"]
        dec=subprocess.Popen(cmd,stdout=subprocess.PIPE)
        for i in range(nf):
            raw=dec.stdout.read(W*H*3)
            if len(raw)<W*H*3: raw=raw+b"\x00"*(W*H*3-len(raw))
            frame=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy()
            if flags.get("grade"): frame=desert(frame)
            frame=overlays(frame,flags,i/FPS,dur,framing)
            ff.stdin.write(frame.tobytes()); gi+=1
        dec.stdout.close(); dec.wait()
        print(f" chunk{chunk} seg{si} {src} {framing} frames {gi}",flush=True)
    ff.stdin.close(); ff.wait()
    ass=os.path.join(D,f"ep02-chunk{chunk}.ass"); write_ass(ass,chunk,starts)
    return mix_chunk(chunk,segs,starts,total,pic,ass)

def mix_chunk(chunk,segs,starts,total,pic,ass):
    # audio mix
    MUSIC=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
    music_off=(sum(starts_of(CHUNKS[c])[1] for c in range(2,chunk))+72.0)%150.0
    inputs=["-i",pic,"-stream_loop","-1","-ss",str(music_off),"-i",MUSIC]
    vol=0.055 if chunk==6 else 0.10
    fc=[f"[0:v]ass={ass}[v]",
        f"[1:a]atrim=0:{total},aresample=48000,volume={vol},afade=t=in:st=0:d=1.2,afade=t=out:st={total-2}:d=2[music]"]
    labels=["[music]"]; idx=2
    for seg,off,name,v in KEVIN[chunk]:
        inputs+=["-i",os.path.join(D,"voice",name+".wav")]
        delay=int((starts[seg]+off)*1000)
        fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume={v}[v{idx}]")
        labels.append(f"[v{idx}]"); idx+=1
    for seg,off,name,v in SFX[chunk]:
        inputs+=["-i",os.path.join(D,"sfx",name+".wav")]
        delay=int((starts[seg]+off)*1000)
        fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume={v}[s{idx}]")
        labels.append(f"[s{idx}]"); idx+=1
    inputs+=["-stream_loop","-1","-i",os.path.join(D,"sfx","wind.wav")]
    fc.append(f"[{idx}:a]atrim=0:{total},aresample=48000,volume=0.08,afade=t=in:st=0:d=1,afade=t=out:st={total-1.5}:d=1.5[wind]")
    labels.append("[wind]")
    fc.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95[a]")
    out=os.path.join(Y,f"god-molecule-ep02-chunk{chunk}-dec21.mp4")
    subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(fc),
        "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19",
        "-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","160k",
        "-movflags","+faststart","-t",str(total),out],check=True)
    print("WROTE",out,os.path.getsize(out),flush=True)
    # contact sheet 8 panels
    times=[total*(i+0.5)/8 for i in range(8)]
    sheet=Image.new("RGB",(854,268*4),(10,10,14)); dr=ImageDraw.Draw(sheet)
    for n,tt in enumerate(times):
        p=os.path.join(D,f"c{chunk}-contact-{n}.jpg")
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",out,"-frames:v","1",p],check=True)
        im=Image.open(p).resize((427,240)); x0,y0=(n%2)*427,(n//2)*268
        sheet.paste(im,(x0,y0))
        dr.text((x0+8,y0+246),f"EP02 CHUNK{chunk} {tt:.1f}s",fill=(255,255,255))
    contact=os.path.join(Y,f"god-molecule-ep02-chunk{chunk}-contact-dec21.jpg")
    sheet.save(contact,quality=90)
    print("WROTE",contact,flush=True)
    return total

def make_sprite():
    p=os.path.join(D,"kevin-sprite.png")
    if os.path.exists(p): return
    raw=os.path.join(D,"sprite-frame.png")
    subprocess.run(["ffmpeg","-y","-v","error","-ss","6","-i",SRC["static"],
                    "-frames:v","1",raw],check=True)
    im=Image.open(raw).convert("RGB").crop((295,70,480,410))
    im=Image.fromarray(desert(np.asarray(im)))
    m=Image.new("L",im.size,0)
    ImageDraw.Draw(m).rounded_rectangle([6,4,im.size[0]-6,im.size[1]-4],radius=46,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(7))
    im.putalpha(m); im.save(p)

if __name__=="__main__":
    make_sprite()
    if not os.environ.get("SKIP_SFX"): make_sfx()
    chunks=[int(x) for x in sys.argv[1:]] or [2,3,4,5,6]
    totals={}
    for c in chunks: totals[c]=render_chunk(c)
    json.dump(totals,open(os.path.join(D,"chunk_totals.json"),"w"),indent=1)
    print("TOTALS",totals,"full with chunk1 72 =",72+sum(totals.values()))
