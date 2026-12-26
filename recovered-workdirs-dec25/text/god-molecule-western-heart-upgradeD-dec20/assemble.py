import subprocess,os,hashlib
W=os.path.expanduser("~/workspace/god-molecule-western-heart-upgradeD-dec20")
YF=os.path.expanduser("~/workspace/your_files")
before=os.path.expanduser("~/workspace/god-molecule-upgradeC2-dec20/western-heart-clean.mp4")
clean=os.path.join(W,"western-heart-clean.mp4")
sbs=os.path.join(YF,"god-molecule-western-heart-upgradeD-dec20.mp4")
clean_out=os.path.join(YF,"god-molecule-western-heart-upgradeD-clean-dec20.mp4")
music=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
def run(c): print("+"," ".join(c),flush=True); subprocess.run(c,check=True)
run(["ffmpeg","-y","-framerate","12","-pattern_type","glob","-i",os.path.join(W,"frames","f*.png"),
     "-ss","96","-i",music,"-t","12","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",
     "-c:a","aac","-shortest","-movflags","+faststart",clean])
run(["cp",clean,clean_out])
run(["ffmpeg","-y","-i",before,"-i",clean,"-ss","96","-i",music,"-filter_complex",
 "[0:v]fps=12,drawtext=text='BEFORE lane C2':x=10:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55[l];"
 "[1:v]drawtext=text='AFTER lane D scale restored':x=10:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55[r];"
 "[l][r]hstack=inputs=2[v]","-map","[v]","-map","2:a","-t","12",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","-movflags","+faststart",sbs])
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
rows=(1.0,5.2,9.6,11.5)
for t in rows:
    for src,tag in ((before,"b"),(clean,"a")):
        run(["ffmpeg","-y","-ss",str(t),"-i",src,"-frames:v","1",os.path.join(W,f"sheet-{tag}-{t}.jpg")])
sheet=Image.new("RGB",(1280,360*4+40),(16,14,30)); d=ImageDraw.Draw(sheet)
d.text((10,8),"Western Heart  BEFORE lane C2 (left)  |  AFTER lane D scale restored + arena + rope math + cape fix (right)",font=font,fill=(255,220,150))
for i,t in enumerate(rows):
    sheet.paste(Image.open(os.path.join(W,f"sheet-b-{t}.jpg")),(0,40+i*360))
    sheet.paste(Image.open(os.path.join(W,f"sheet-a-{t}.jpg")),(640,40+i*360))
    d.text((10,48+i*360),f"{t}s",font=font,fill=(255,255,255))
out=os.path.join(YF,"god-molecule-western-heart-upgradeD-sheet-dec20.jpg"); sheet.save(out,quality=90)
for p in (sbs,clean_out,out):
    print(p,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest())
