from PIL import Image, ImageDraw
rows=[('rest full','before_rest_full.png','after_rest_full.png'),
('talk full','before_talk_full.png','after_talk_full.png'),
('talk cornerR','before_talk_cornerR.png','after_talk_cornerR.png'),
('talk cornerL','before_talk_cornerL.png','after_talk_cornerL.png'),
('OO cornerR','before_OO_cornerR.png','after_OO_cornerR.png'),
('EE cornerR',None,'after_EE_cornerR.png'),
('blink full',None,'after_blink_full.png')]
W=384; H=384; lab=28
sheet=Image.new('RGB',(W*2+90,(H+lab)*len(rows)),(10,10,20))
dr=ImageDraw.Draw(sheet)
for i,(name,b,a) in enumerate(rows):
    y=i*(H+lab)
    dr.text((4,y+6),name,fill=(255,255,0))
    if b: sheet.paste(Image.open('proof/'+b).convert('RGB'),(90,y+lab))
    dr.text((94,y+6),'BEFORE',fill=(255,255,255))
    sheet.paste(Image.open('proof/'+a).convert('RGB'),(90+W,y+lab))
    dr.text((94+W,y+6),'AFTER flapweld',fill=(255,255,255))
sheet.save('proof/contact.jpg',quality=88)
print(sheet.size)
