from PIL import Image, ImageDraw
import os
W=os.path.expanduser("~/workspace/god-molecule-kevin-face-dec23/proof")
items=[("01_rest.png","rest donor eyeballs seated"),("02_blink.png","blink whole-eye corrective"),("03_talk.png","talk AA+jaw+whole-face"),("04_eye_close.png","eye closeup color kept"),("05_mouth_interior.png","mouth interior palate/uvula/throat"),("06_cutaway.png","cutaway skull+pink brain"),("07_walk.png","walk approved legs")]
ims=[]
for f,label in items:
    im=Image.open(f"{W}/{f}").convert("RGB"); im.thumbnail((640,480))
    canvas=Image.new("RGB",(640,500),(0,0,0)); canvas.paste(im,((640-im.width)//2,0))
    ImageDraw.Draw(canvas).text((8,484),f"KEVIN CANDIDATE NOT APPROVED - {label}",fill=(255,255,0))
    ims.append(canvas)
sheet=Image.new("RGB",(1280,2000),(0,0,0))
for i,im in enumerate(ims): sheet.paste(im,((i%2)*640,(i//2)*500))
sheet.save(f"{W}/contact.jpg",quality=88); print("contact ok")
