import sys,os
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-gapC"))
import render_gapC as G
from PIL import Image,ImageDraw
cape,pan=G.load_chars()
print("CAPE clips",sorted(cape.clips.keys()))
print("PAN clips",sorted(pan.clips.keys()))
ims=[]
for yaw in (0,90,180,270):
    bg=Image.new("RGBA",(640,360),(30,26,60,255))
    bg.alpha_composite(cape.sprite("idle_default_masc",0.5,yaw,200,330,260))
    bg.alpha_composite(pan.sprite("neutral",0.5,yaw,440,330,260))
    ImageDraw.Draw(bg).text((12,10),f"yaw {yaw} cape idle_default_masc | pantera neutral",fill=(255,255,0))
    ims.append(bg)
sheet=Image.new("RGB",(1280,720))
for i,im in enumerate(ims): sheet.paste(im.convert("RGB"),((i%2)*640,(i//2)*360))
sheet.save(os.path.expanduser("~/workspace/god-molecule-western-heart-dec20/yaw-sweep.png"))
print("saved")
