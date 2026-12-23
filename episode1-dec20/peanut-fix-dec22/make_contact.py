from PIL import Image, ImageDraw
import os, glob
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22/proof'
names=['01_rest','02_blink','03_blink_close','04_eyes_close','05_wink','06_jaw_AA',
'07_mouth_close','08_OO','09_EE_smile','10_brow','11_side_mouth','12_side_eye',
'13_brows','14_nose_cheeks','15_cheek_puff','16_jawline_talk','17_talk_whole_face','18_jaw_side']
names=[n for n in names if os.path.exists(f'{OUT}/{n}.png')]
cols=6; rows=(len(names)+cols-1)//cols; W=320; H=340
sheet=Image.new('RGB',(cols*W,rows*H),(10,10,30)); d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    im=Image.open(f'{OUT}/{n}.png').convert('RGB'); im.thumbnail((W,H-20))
    x=(i%cols)*W; y=(i//cols)*H
    sheet.paste(im,(x,y+20)); d.text((x+6,y+4),n,fill=(255,255,255))
sheet.save(f'{OUT}/contact.jpg',quality=88)
print('contact',len(names),'poses',sheet.size)
