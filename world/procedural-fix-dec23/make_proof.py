#!/usr/bin/env python3
import json,pathlib,subprocess,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path.home()/"workspace/god-molecule-procedural-fix-dec23"
FR=ROOT/"proof/movie"; YF=pathlib.Path.home()/"workspace/your_files"
labels=[
 (0,24,"1 HUD OFF  2 NO SUNBEAM STRIPES  11 SOFT MIST PUFFS"),
 (24,45,"4 DOOR TENDER - modelled door, eye + knob facing camera"),
 (45,66,"6 BELL COUSIN - modelled bell, clapper + rope"),
 (66,87,"5 RAIN CARRIER - vessel, umbrella, rain drops, bucket"),
 (87,108,"5 LANTERN KEEPER - cage, glass, flame, real light"),
 (108,135,"12 HIPPO + ELEPHANT + TAPIR - legs swinging, colour fixed"),
 (135,156,"7+12 FOX RIG WALK + HORSE + MANTIS (pink-green, not white)"),
 (156,177,"8+10 PLANT KINDS SWAYING + TREE SPECIES SET"),
 (177,198,"9 BUTTERFLIES / DRAGONFLIES / LEAVES - real shapes"),
 (198,222,"3 MOVING WATER - wavy foam shore, horizon haze (Gerstner, not FFT)"),
 (222,243,"6 PLANETS - DEFAULT regular colours, Mars double-head feature"),
]
frames=sorted(FR.glob("frame_*.png"))
print("frames",len(frames))
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",21)
lab_dir=ROOT/"proof/labeled"; lab_dir.mkdir(exist_ok=True)
for i,f in enumerate(frames):
    im=Image.open(f).convert("RGB"); d=ImageDraw.Draw(im)
    txt=next((t for a,b,t in labels if a<=i<b),"God Molecule procedural fix - NOT APPROVED")
    d.rectangle([0,im.height-38,im.width,im.height],fill=(8,8,14))
    d.text((12,im.height-31),txt,font=font,fill=(255,240,200))
    im.save(lab_dir/f.name)
out=YF/"god-molecule-procedural-fix-dec23.mp4"
subprocess.run(["ffmpeg","-y","-framerate","8","-i",str(lab_dir/"frame_%03d.png"),
 "-vf","scale=960:540:flags=lanczos","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-movflags","+faststart",str(out)],check=True,capture_output=True)
# contact sheet: middle frame of each segment
picks=[12,34,55,76,97,121,145,166,187,210,232]
cell_w,cell_h=480,270
sheet=Image.new("RGB",(cell_w*3,(cell_h+26)*4),(10,10,14)); d=ImageDraw.Draw(sheet)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",15)
for i,p in enumerate(picks):
    if p>=len(frames): continue
    im=Image.open(lab_dir/frames[p].name).resize((cell_w,cell_h))
    x,y=(i%3)*cell_w,(i//3)*(cell_h+26)
    sheet.paste(im,(x,y+26)); d.text((x+8,y+5),labels[i][2][:46],font=small,fill=(255,240,200))
sheet.save(YF/"god-molecule-procedural-fix-dec23-contact.jpg",quality=88)
# before/after: audit zooms exist; side-by-side wide before (laneE after) vs new wide
before=pathlib.Path.home()/"workspace/god-molecule-flora-fauna-dec23/proof/shots/after_Luph-73.png"
if before.exists() and frames:
    b=Image.open(before).convert("RGB").resize((640,360)); a=Image.open(frames[12]).convert("RGB").resize((640,360))
    sbs=Image.new("RGB",(1280,392),(10,10,14)); d=ImageDraw.Draw(sbs)
    sbs.paste(b,(0,32)); sbs.paste(a,(640,32))
    d.text((10,8),"BEFORE (audit: HUD, stripes, flat water, ball animals)",font=small,fill=(255,200,200))
    d.text((650,8),"AFTER (this pack, HUD off, real models) NOT APPROVED",font=small,fill=(200,255,200))
    sbs.save(YF/"god-molecule-procedural-fix-dec23-sidebyside.jpg",quality=88)
print("video",out,out.stat().st_size)
