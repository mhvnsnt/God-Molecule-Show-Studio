from PIL import Image, ImageDraw
BEFORE='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/proof'
AFTER='/home/hatch/workspace/god-molecule-peanut-topology-dec23/proof'
pairs=[('REST front','01_rest_front','after_01_rest_front'),
('TALK mouth','04_talk_mouth_close','after_04_talk_mouth'),
('TALK corner R','05_talk_corner_R','after_05_talk_cornerR'),
('TALK corner L','06_talk_corner_L','after_06_talk_cornerL'),
('OO','07_OO_close','after_07_OO'),
('EE smile','08_EE_smile','after_10_EE'),
('MM','09_MM','after_11_MM'),
('OH','10_OH','after_12_OH'),
('FV','11_FV','after_13_FV'),
('BLINK','12_blink','after_14_blink')]
cols=5; cell=380; rows=4
sheet=Image.new('RGB',(cols*cell,rows*(cell+24)),(10,10,25)); dr=ImageDraw.Draw(sheet)
for i,(label,b,a) in enumerate(pairs):
    col=i%cols; rowpair=i//cols
    for j,(path,tag) in enumerate([(f'{BEFORE}/{b}.png','BEFORE mouthclamp'),(f'{AFTER}/{a}.png','AFTER topology')]):
        im=Image.open(path).convert('RGB').resize((cell,cell))
        x=col*cell; y=(rowpair*2+j)*(cell+24)
        sheet.paste(im,(x,y+24)); dr.text((x+6,y+6),f'{label} - {tag}',fill=(255,240,180))
sheet.save(f'{AFTER}/contact_before_after.png')
sheet.convert('RGB').save('/home/hatch/workspace/your_files/god-molecule-peanut-topology-dec23-contact.jpg',quality=88)
print('contact',sheet.size)
