import json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
tl=json.load(open(f"{D}/timeline.json")); starts=tl["starts"]; TOTAL=tl["total"]
MUSIC=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
kevin=[(7,"K2-01"),(9,"K2-02"),(11,"K2-03"),(13,"K2-04"),(16,"K2-05")]
bells=[starts[1]+0.5, starts[3]+6.9, starts[17]+5.8, starts[18]+3.8]
inputs=["-i",f"{D}/ep02-picture.mp4","-i",MUSIC]
fc=[f"[0:v]ass={D}/ep02-clean.ass[v]",
    f"[1:a]atrim=0:{TOTAL},aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st={TOTAL-2}:d=2[music]"]
labels=["[music]"]; idx=2
for seg,name in kevin:
    inputs+=["-i",f"{D}/voice/{name}.wav"]
    delay=int((starts[seg]+0.4)*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume=1.05[v{idx}]")
    labels.append(f"[v{idx}]"); idx+=1
for b in bells:
    inputs+=["-i",f"{D}/sfx/bell.wav"]
    delay=int(b*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume=0.5[s{idx}]")
    labels.append(f"[s{idx}]"); idx+=1
for seg,name,vol in [(5,"portal",0.55),(6,"growl",0.6)]:
    inputs+=["-i",f"{D}/sfx/{name}.wav"]
    delay=int((starts[seg]+ (0.2 if name=="portal" else 2.2))*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume={vol}[s{idx}]")
    labels.append(f"[s{idx}]"); idx+=1
inputs+=["-stream_loop","-1","-i",f"{D}/sfx/wind.wav"]
fc.append(f"[{idx}:a]atrim=0:{TOTAL},aresample=48000,volume=0.10,afade=t=in:st=0:d=1,afade=t=out:st={TOTAL-1.5}:d=1.5[wind]")
labels.append("[wind]")
fc.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:dropout_transition=0,alimiter=limit=0.95[a]")
clean=f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4"
cmd=["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(fc),
 "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19",
 "-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","160k","-movflags","+faststart",
 "-t",str(TOTAL),clean]
subprocess.run(cmd,check=True)
print("WROTE",clean,os.path.getsize(clean))

# discovery cards version: opening + closing card, same audio delayed
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def card(path,title,lines):
    im=Image.new("RGB",(854,480),(8,8,22)); dr=ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT,40); bb=dr.textbbox((0,0),title,font=f)
    dr.text(((854-(bb[2]-bb[0]))/2,120),title,font=f,fill=(255,255,255))
    f2=ImageFont.truetype(FONTR,21); y=210
    for ln in lines:
        bb=dr.textbbox((0,0),ln,font=f2)
        dr.text(((854-(bb[2]-bb[0]))/2,y),ln,font=f2,fill=(205,210,235)); y+=36
    im.save(path)
card(f"{D}/card-open.png","God Molecule",
 ["Episode 2 first chunk: Scenes 1 and 2",
  "The ritual open, the customer koan, Kevin through the forehead door",
  "Mars is silent with exact subtitle cards. Owner recordings pending.",
  "Kevin voice: locked Kokoro am_michael."])
card(f"{D}/card-close.png","God Molecule",
 ["Chunk ends: soup must come to you. That is the law of soup.",
  "Full Episode 2 waits on Mars owner recordings M2-01 to M2-30.",
  "Mars is never TTS. Kevin static_v6_approved only."])
cards=f"{Y}/god-molecule-ep02-cut-dec21-cards.mp4"
fc2=("[0:v]fps=24,format=yuv420p[v0];[1:v]fps=24,format=yuv420p[v1];[2:v]fps=24,format=yuv420p[v2];"
     "[v0][v1][v2]concat=n=3:v=1:a=0[v];"
     "[1:a]adelay=3000|3000,apad,atrim=0:78.9[a]")
subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-t","3","-i",f"{D}/card-open.png",
 "-i",clean,"-loop","1","-t","4","-i",f"{D}/card-close.png",
 "-filter_complex",fc2,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast",
 "-crf","19","-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","160k",
 "-movflags","+faststart",cards],check=True)
print("WROTE",cards,os.path.getsize(cards))

# contact sheet from stills with subtitles burned? use clean frames instead
times=[1.5,4.0,9.0,16.0,20.5,24.0,28.0,36.0,45.0,54.0,63.0,69.0]
labels_c=["ember desert bell","Mars ritual Oh hey","customer koan thought head",
 "waiting title","forehead door glow","Kevin steps out walk","Kevin food part",
 "no food part sand shy","hunger fix this","soup honest food","soup law customer",
 "settle bell end"]
sheet=Image.new("RGB",(854,268*6),(10,10,14)); dr=ImageDraw.Draw(sheet)
for n,(tt,lab) in enumerate(zip(times,labels_c)):
    p=f"{D}/contact-{n}.jpg"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",clean,"-frames:v","1",p],check=True)
    im=Image.open(p).resize((427,240))
    x0,y0=(n%2)*427,(n//2)*268
    sheet.paste(im,(x0,y0)); dr.text((x0+8,y0+246),f"EP02 {lab} {tt}s",fill=(255,255,255))
contact=f"{Y}/god-molecule-ep02-cut-dec21-contact.jpg"
sheet.save(contact,quality=90)
print("WROTE",contact,os.path.getsize(contact))
for f in (clean,cards):
    dur=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","csv=p=0",f]).decode().strip()
    print(f,"duration",dur)
