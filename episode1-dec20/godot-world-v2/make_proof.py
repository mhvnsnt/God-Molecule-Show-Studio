import os, glob
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.abspath(__file__))
names=["Luph-73","Simidr-19","Thokaor-23","Ylaeio-2","Lukaph-62","Ekmi-9"]
imgs=[]
for n in names:
    im=Image.open(os.path.join(ROOT,f"shot_{n}.png")).convert("RGB")
    d=ImageDraw.Draw(im); d.rectangle([0,im.height-34,240,im.height],fill=(0,0,0))
    d.text((10,im.height-26),n,fill=(255,255,0))
    imgs.append(im)
w,h=imgs[0].size
contact=Image.new("RGB",(w*2,h*3))
for i,im in enumerate(imgs): contact.paste(im,((i%2)*w,(i//2)*h))
contact.save(os.path.join(ROOT,"contact.jpg"),quality=88)
print("contact",contact.size)
prior=Image.open(os.path.join(ROOT,"prior_contact.jpg")).convert("RGB")
# sidebyside: prior top (labelled), new bottom, same width
pw=1280
prior_r=prior.resize((pw,int(prior.height*pw/prior.width)))
new_r=contact.resize((pw,int(contact.height*pw/contact.width)))
sb=Image.new("RGB",(pw,prior_r.height+new_r.height+56),(10,10,10))
d=ImageDraw.Draw(sb)
d.text((10,8),"BEFORE prior Godot world PR109: 120 trees, rock foreground",fill=(255,255,255))
sb.paste(prior_r,(0,28))
d.text((10,28+prior_r.height+6),"AFTER lane C v2: 544-tree LOD forest, storm/mist, water glint/foam, NONCANONICAL planet colors",fill=(255,255,0))
sb.paste(new_r,(0,56+prior_r.height))
sb.save(os.path.join(ROOT,"sidebyside.jpg"),quality=88)
print("sidebyside",sb.size)
