import subprocess,os,hashlib,json
W=os.path.expanduser("~/workspace/god-molecule-upgradeC2-dec20")
YF=os.path.expanduser("~/workspace/your_files")
before=os.path.join(YF,"god-molecule-upgradeB-western-heart-dec20.mp4")  # lane B clean 12s
clean=os.path.join(W,"western-heart-clean.mp4")
sbs=os.path.join(YF,"god-molecule-upgradeC2-western-heart-dec20.mp4")
music=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
def run(c): print("+"," ".join(c),flush=True); subprocess.run(c,check=True)
# clean after from frames + Nosferatu bed offset 96s (same as lane B/gapC)
run(["ffmpeg","-y","-framerate","24","-i",os.path.join(W,"frames","f%04d.png"),
     "-ss","96","-i",music,"-t","12","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",
     "-c:a","aac","-shortest","-movflags","+faststart",clean])
# side-by-side: BEFORE lane B | AFTER lane C2, labels, Nosferatu bed
run(["ffmpeg","-y","-i",before,"-i",clean,"-ss","96","-i",music,"-filter_complex",
 "[0:v]drawtext=text='BEFORE lane B':x=10:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55[l];"
 "[1:v]drawtext=text='AFTER lane C2 unique crowd':x=10:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55[r];"
 "[l][r]hstack=inputs=2[v]","-map","[v]","-map","2:a","-t","12",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","-movflags","+faststart",sbs])
# sheet: matched beats before/after + crowd crop
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
rows=[]
for t in (1.0,5.2,9.6,11.5):
    for src,tag in ((before,"b"),(clean,"a")):
        p=os.path.join(W,f"sheet-{tag}-{t}.jpg")
        run(["ffmpeg","-y","-ss",str(t),"-i",src,"-frames:v","1",p])
    rows.append(t)
sheet=Image.new("RGB",(1280,360*4+40),(16,14,30)); d=ImageDraw.Draw(sheet)
d.text((10,8),"Western Heart  BEFORE lane B (left)  |  AFTER lane C2 unique rigged crowd + arena + cloth (right)",font=font,fill=(255,220,150))
for i,t in enumerate(rows):
    sheet.paste(Image.open(os.path.join(W,f"sheet-b-{t}.jpg")),(0,40+i*360))
    sheet.paste(Image.open(os.path.join(W,f"sheet-a-{t}.jpg")),(640,40+i*360))
    d.text((10,48+i*360),f"{t}s",font=font,fill=(255,255,255))
out=os.path.join(YF,"god-molecule-upgradeC2-sheet-dec20.jpg"); sheet.save(out,quality=90)
for p in (sbs,clean,out):
    print(p,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest())
