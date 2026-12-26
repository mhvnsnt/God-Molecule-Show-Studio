from PIL import Image, ImageDraw, ImageFont
import glob, os, subprocess
W="/home/hatch/workspace/god-molecule-brain-organs-dec23"
frames=sorted(glob.glob(f"{W}/proof/frames/f*.png"))
print("frames",len(frames))
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
os.makedirs(f"{W}/proof/labeled",exist_ok=True)
for i,fp in enumerate(frames):
    im=Image.open(fp).convert("RGB"); d=ImageDraw.Draw(im)
    d.rectangle([0,0,1280,54],fill=(10,12,20))
    d.text((16,12),"GOD MOLECULE - brain + skull + blood inside the head (cutaway, real BodyParts3D anatomy)",fill=(255,255,255),font=font(21))
    for x,label in [(90,"MARS (floating, blue thought-brain)"),(470,"PEANUT (floating)"),(920,"KEVIN (full body)")]:
        d.text((x,660),label,fill=(255,230,160),font=font(20))
    d.text((16,688),"red = arteries (135 real parts, circle of Willis)  orange = deep organs  cyan = CSF ventricles  yellow = cranial nerves  skull half-cut",fill=(200,215,255),font=font(17))
    im.save(f"{W}/proof/labeled/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-stream_loop","3","-framerate","24","-i",f"{W}/proof/labeled/f%03d.png",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20",
 f"{W}/proof/god-molecule-brain-organs-blood-dec23.mp4"],check=True)
# contact sheet: 6 frames
idx=[0,len(frames)//5,2*len(frames)//5,3*len(frames)//5,4*len(frames)//5,len(frames)-1]
sheet=Image.new("RGB",(1280,720),(10,12,20))
for j,i in enumerate(idx):
    im=Image.open(f"{W}/proof/labeled/f{i:03d}.png").resize((426,240))
    sheet.paste(im,((j%3)*427,(j//3)*360))
sheet=sheet.crop((0,0,1280,480))
sheet.save(f"{W}/proof/god-molecule-brain-organs-blood-dec23-contact.jpg",quality=88)
print("done")
