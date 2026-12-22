import os, subprocess
from PIL import Image, ImageDraw, ImageFont
D=os.path.expanduser("~/workspace/god-molecule-ep02-chunks-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
parts=[f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4"]+[f"{Y}/god-molecule-ep02-chunk{c}-dec21.mp4" for c in range(2,7)]
for p in parts:
    d=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).decode().strip()
    print(p,d,os.path.getsize(p),flush=True)
lst=os.path.join(D,"full-list.txt")
open(lst,"w").write("".join(f"file '{p}'\n" for p in parts))
full=f"{Y}/god-molecule-ep02-full-dec21-clean.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
 "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-r","24",
 "-c:a","aac","-b:a","160k","-movflags","+faststart",full],check=True)
print("WROTE",full,os.path.getsize(full),flush=True)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def card(path,title,lines):
    im=Image.new("RGB",(854,480),(8,8,22)); dr=ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT,40); bb=dr.textbbox((0,0),title,font=f)
    dr.text(((854-(bb[2]-bb[0]))/2,110),title,font=f,fill=(255,255,255))
    f2=ImageFont.truetype(FONTR,20); y=200
    for ln in lines:
        bb=dr.textbbox((0,0),ln,font=f2)
        dr.text(((854-(bb[2]-bb[0]))/2,y),ln,font=f2,fill=(205,210,235)); y+=34
    im.save(path)
card(f"{D}/full-card-open.png","God Molecule",
 ["Episode 2: THE CUSTOMER IS ALWAYS RIGHT",
  "Full 6:50 chunk assembly, Scenes 1 to 8",
  "Mars and waiter silent with exact subtitle cards.",
  "Owner recordings M2-01 to M2-30 and W2-01 to W2-04 pending.",
  "Kevin voice: locked Kokoro am_michael."])
card(f"{D}/full-card-close.png","God Molecule",
 ["Hunger is the receipt. Nobody eats the receipt.",
  "Record Mars lines per chunk and each chunk becomes voiced",
  "without re-editing. Mars is never TTS.",
  "Kevin static_v6_approved only."])
cards=f"{Y}/god-molecule-ep02-full-dec21-cards.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-t","3","-i",f"{D}/full-card-open.png",
 "-i",full,"-loop","1","-t","4","-i",f"{D}/full-card-close.png",
 "-filter_complex","[0:v]fps=24,format=yuv420p[v0];[1:v]fps=24,format=yuv420p[v1];[2:v]fps=24,format=yuv420p[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v];[1:a]adelay=3000|3000,apad,atrim=0:417[a]",
 "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19",
 "-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","160k","-movflags","+faststart",cards],check=True)
print("WROTE",cards,os.path.getsize(cards),flush=True)
for f in (full,cards):
    d=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode().strip()
    print(f,"duration",d,flush=True)
# full contact: one panel per chunk midpoint + scene beats
times=[36,108,180,252,324,385]
labels=["chunk1 sc1-2 desert soup law","chunk2 sc3-4 sandwich restaurant",
 "chunk3 sc4-5 wait farm","chunk4 sc5-6 farm manager window",
 "chunk5 sc7 concept of food","chunk6 sc8 void anti-ending"]
sheet=Image.new("RGB",(854,268*3),(10,10,14)); dr=ImageDraw.Draw(sheet)
for n,(tt,lab) in enumerate(zip(times,labels)):
    p=f"{D}/full-contact-{n}.jpg"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",full,"-frames:v","1",p],check=True)
    im=Image.open(p).resize((427,240)); x0,y0=(n%2)*427,(n//2)*268
    sheet.paste(im,(x0,y0)); dr.text((x0+8,y0+246),f"EP02 FULL {lab} {tt}s",fill=(255,255,255))
contact=f"{Y}/god-molecule-ep02-full-contact-dec21.jpg"
sheet.save(contact,quality=90)
print("WROTE",contact,os.path.getsize(contact))
