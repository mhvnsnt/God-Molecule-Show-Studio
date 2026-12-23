from PIL import Image, ImageDraw
import os
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/proof'
names=['01_rest_front','02_rest_mouth_close','03_talk_front','04_talk_mouth_close','05_talk_corner_R',
'06_talk_corner_L','07_OO_close','08_EE_smile','09_MM','10_OH','11_FV','12_blink','13_jaw_side',
'14_rest_corner_R','15_weightviz_talk','16_weightviz_rest_front','17_weightviz_corner_R']
cols=6; cell=360; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGB',(cols*cell,rows*(cell+22)),(10,10,25)); dr=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    im=Image.open(f'{OUT}/{n}.png').convert('RGB').resize((cell,cell))
    x,y=(i%cols)*cell,(i//cols)*(cell+22); sheet.paste(im,(x,y+22)); dr.text((x+6,y+5),n,fill=(255,240,180))
sheet.save(f'{OUT}/contact_sheet.png'); print('contact',sheet.size)
