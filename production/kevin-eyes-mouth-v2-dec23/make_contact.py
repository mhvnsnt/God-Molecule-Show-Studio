from PIL import Image, ImageDraw
import os
W="/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23/proof"
panels=[("audit_approved_painted_eyes.png","AUDIT approved: painted eyes, no eye aperture"),
("v2_01_rest.png","V2 NOT APPROVED rest: GNM globes seated measured, iris exact"),
("v2_02_blink.png","V2 blink whole-eye"),
("v2_03_talk.png","V2 talk AA+jaw+whole-face, GNM teeth behind lips"),
("v2_04_eye_close.png","V2 eye close: almond fissure, lid margin rim"),
("v2_05_eye_side.png","V2 eye side: recessed, no protrusion"),
("v2_06_mouth_interior.png","V2 mouth: GNM teeth/gums/tongue + BP3D palate/pharynx muscles (sock hidden for view)"),
("v2_07_cutaway.png","V2 cutaway: BP3D skull bones + pink brain + eyeball in orbit"),
("v2_08_walk.png","V2 full body walk (approved legs/weights unchanged)")]
ims=[]
for f,label in panels:
    im=Image.open(f"{W}/{f}").convert("RGB"); im.thumbnail((640,500))
    canvas=Image.new("RGB",(640,im.height+28),(0,0,0)); canvas.paste(im,((640-im.width)//2,0))
    ImageDraw.Draw(canvas).text((8,im.height+6),label,fill=(255,255,0))
    ims.append(canvas)
cols=2; rows=(len(ims)+1)//2; rh=max(i.height for i in ims)
sheet=Image.new("RGB",(cols*640,rows*rh),(0,0,0))
for i,im in enumerate(ims): sheet.paste(im,((i%cols)*640,(i//cols)*rh))
sheet.save(f"{W}/contact_v2.jpg",quality=85)
print(sheet.size)
