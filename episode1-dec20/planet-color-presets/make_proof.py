from PIL import Image, ImageDraw
import pathlib, json
base=pathlib.Path.home()/"workspace/god-molecule-godot-world-v2-dec21"
names=["Luph-73","Simidr-19","Thokaor-23","Ylaeio-2","Lukaph-62","Ekmi-9"]
rows=[]
gate={}
for mode,label in [("shots_regular","DEFAULT regular"),("shots_noncanonical","NONCANONICAL opt-in (key C)")]:
    imgs=[]
    for n in names:
        im=Image.open(base/mode/f"shot_{n}.png").convert("RGB").resize((640,360))
        d=ImageDraw.Draw(im); d.rectangle([0,326,300,360],fill=(0,0,0)); d.text((8,336),f"{n} {label}",fill=(255,255,0))
        imgs.append(im)
    row=Image.new("RGB",(640*3,360*2))
    for i,im in enumerate(imgs): row.paste(im,((i%3)*640,(i//3)*360))
    rows.append(row)
out=Image.new("RGB",(1920,720*2+64),(10,10,10)); d=ImageDraw.Draw(out)
d.text((10,8),"DEFAULT regular colors (startup default, owner Dec 21)",fill=(255,255,255))
out.paste(rows[0],(0,32)); d.text((10,32+720+8),"NONCANONICAL intentional colors (only when key C toggled on)",fill=(255,255,0))
out.paste(rows[1],(0,64+720))
dest=pathlib.Path.home()/"workspace/your_files/god-molecule-planet-color-presets-dec21-contact.jpg"
out.save(dest,quality=88)
# gate: per-planet mean abs diff regular vs noncanonical must be > threshold (toggle visibly changes)
import numpy as np
for n in names:
    a=np.asarray(Image.open(base/"shots_regular"/f"shot_{n}.png").convert("RGB"),dtype=float)
    b=np.asarray(Image.open(base/"shots_noncanonical"/f"shot_{n}.png").convert("RGB"),dtype=float)
    gate[n]=round(float(abs(a-b).mean()),2)
reg=json.load(open(pathlib.Path.home()/"workspace/god-molecule-planet-color-presets-dec21/planet_color_presets.json"))
checks={"default_mode_regular":reg["default_mode"]=="regular","six_planets":len(reg["planets"])==6,
 "both_palettes_each":all("regular" in p and "noncanonical" in p for p in reg["planets"]),
 "toggle_visibly_changes_all":all(v>5 for v in gate.values())}
print(dest, out.size); print("diffs",gate); print("checks",checks, "PASS" if all(checks.values()) else "FAIL")
json.dump({"diffs":gate,"checks":checks},open(pathlib.Path.home()/"workspace/god-molecule-planet-color-presets-dec21/gate.json","w"),indent=2)
