from PIL import Image, ImageDraw
W = "/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23/proof"
panels = [("v3_01_rest.png", "V3 NOT APPROVED rest: eyes reseated wider+lower IPD71.3"),
          ("v3_02_blink.png", "V3 blink whole-eye both sides closed"),
          ("v3_03_talk.png", "V3 talk AA+jaw+squint, no googly, teeth behind lips"),
          ("v3_04_expr.png", "V3 brow raise + smile + cheek"),
          ("v3_05_furrow.png", "V3 brow furrow + squint + nose wrinkle"),
          ("v3_06_eye_close.png", "V3 eye close: almond fissure, brown iris exact"),
          ("v3_07_side.png", "V3 side: recessed globe, eye line vs nose/mouth"),
          ("v3_08_mouth_close.png", "V3 mouth AA: aperture, teeth, tongue"),
          ("v3_09_mouth_seal.png", "V3 mouth MM+seal: mouth line closed"),
          ("v3_10_mouth_interior.png", "V3 GNM teeth/gums/tongue + BP3D palate/uvula/pharynx"),
          ("v3_11_cutaway.png", "V3 cutaway BP3D skull + pink brain + globe in orbit"),
          ("v3_12_walk.png", "V3 full body walk/breathe/gesture approved legs unchanged")]
ims = []
for f, label in panels:
    im = Image.open(f"{W}/{f}").convert("RGB"); im.thumbnail((640, 500))
    canvas = Image.new("RGB", (640, im.height + 28), (0, 0, 0))
    canvas.paste(im, ((640 - im.width) // 2, 0))
    ImageDraw.Draw(canvas).text((8, im.height + 6), label, fill=(255, 255, 0))
    ims.append(canvas)
cols = 2; rows = (len(ims) + 1) // 2; rh = max(i.height for i in ims)
sheet = Image.new("RGB", (cols * 640, rows * rh), (0, 0, 0))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * 640, (i // cols) * rh))
sheet.save(f"{W}/contact_v3.jpg", quality=85)
print(sheet.size)
