import os, subprocess, json, hashlib
from PIL import Image, ImageDraw
D=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
clean=f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4"
times=[1.5,4.0,9.0,16.0,20.5,24.0,28.0,36.0,45.0,54.0,63.0,69.0]
labels=["desert bell ritual","Mars ritual Oh hey","customer koan","waiting title",
 "forehead door glow","Kevin steps out walk","Kevin food part","no food part sand shy",
 "hunger fix this","soup honest food","soup law customer","settle bell end"]
sheet=Image.new("RGB",(854,268*6),(10,10,14)); dr=ImageDraw.Draw(sheet)
for n,(tt,lab) in enumerate(zip(times,labels)):
    p=f"{D}/contact-{n}.jpg"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",clean,"-frames:v","1",p],check=True)
    im=Image.open(p).resize((427,240)); x0,y0=(n%2)*427,(n//2)*268
    sheet.paste(im,(x0,y0)); dr.text((x0+8,y0+246),f"EP02 {lab} {tt}s",fill=(255,255,255))
sheet.save(f"{Y}/god-molecule-ep02-cut-dec21-contact.jpg",quality=90)
print("contact done")
