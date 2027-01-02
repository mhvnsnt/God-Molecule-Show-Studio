from PIL import Image, ImageDraw
import os
rows=[('rest full','rest_full'),('talk full','talk_full'),('talk mouth','talk_mouth'),
('talk cornerR','talk_cornerR'),('talk cornerL','talk_cornerL'),('OO mouth','OO_mouth'),
('OO cornerR','OO_cornerR'),('OO cornerL','OO_cornerL'),('EE mouth','EE_mouth'),('blink full','blink_full')]
W=384; label=110
img=Image.new('RGB',(label+W*2,W*len(rows)),(10,10,20))
dr=ImageDraw.Draw(img)
for i,(lab,name) in enumerate(rows):
    dr.text((5,i*W+10),lab,fill=(255,255,0))
    for j,tag in enumerate(['before','after']):
        p=f'proof/{tag}_{name}.png'
        if os.path.exists(p):
            im=Image.open(p).convert('RGB').resize((W,W))
            img.paste(im,(label+j*W,i*W))
        dr.text((label+j*W+5,i*W+5),tag.upper(),fill=(255,255,255))
img.save('proof/contact_labeled.jpg',quality=88)
print('contact',img.size)
