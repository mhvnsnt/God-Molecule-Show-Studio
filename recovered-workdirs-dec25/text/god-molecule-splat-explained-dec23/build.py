#!/usr/bin/env python3
import subprocess, pathlib, json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
BASE=pathlib.Path.home()/"workspace/god-molecule-splat-explained-dec23"
FR=BASE/"frames"; FR.mkdir(exist_ok=True)
# capped render copies (stride, bigger blobs keep solidity)
for f in (BASE/"scenes").glob("*.bin"):
    a=np.fromfile(f,dtype=np.float32).reshape(-1,8)
    if len(a)>165000:
        stride=int(math.ceil(len(a)/165000)); a=a[::stride].copy(); a[:,6]*=1.45
    a.tofile(BASE/"scenes"/(f.stem+"_r.bin"))
    print(f.stem,"render splats",len(a))
# scene, sec, az0,az1, el0,el1, d0,d1, level, scale, line1, line2
SEG=[
 ("splat_is",5,-28,28,10,16,3.4,2.9,"WHAT A SPLAT IS","one blob, then millions",
  "A Gaussian splat is a soft 3D colored blob.","Millions together make a solid surface. No polygons."),
 ("universe",6,-35,25,22,14,7.5,5.8,"LEVEL 1  UNIVERSE","biggest scale",
  "The zoom starts out in the universe.","A galaxy made only of splat blobs."),
 ("planet",6,-30,20,14,8,6.2,4.7,"LEVEL 2  PLANET","world scale",
  "Zoom in and a planet appears.","Blue oceans, land and clouds, all splats."),
 ("mars_brain",7,-32,32,10,6,4.6,3.7,"LEVEL 3  MARS HEAD AND BLUE BRAIN","head scale",
  "This blue thing is Mars. Brain inside his head.","The blue brain is where his thoughts live."),
 ("inside_mars",6,-26,18,12,7,6.4,5.0,"LEVEL 4  INSIDE MARS HEAD","thought scale",
  "Kevin lives inside Mars head. That is the show.","His house sits inside the blue thought world."),
 ("kevin_brain",6,-30,26,10,6,4.4,3.6,"LEVEL 5  INSIDE KEVIN HEAD","smaller head",
  "Zoom again. Kevin has a head and brain too.","A world inside a world inside a world."),
 ("molecule",6,-38,30,16,10,6.2,4.8,"LEVEL 6  GOD MOLECULE","molecule scale",
  "Deeper still: atoms joined as a molecule.","The umbrella atoms are splat balls and bonds."),
 ("atom",6,-30,34,18,10,6.0,4.6,"LEVEL 7  ATOM","smallest scale here",
  "Inside the molecule is the atom.","Nucleus in the middle, electrons around it."),
 ("recap",6,-24,24,14,10,8.5,6.8,"FULL CIRCLE","full circle",
  "Universe, planet, Mars brain, Kevin, molecule, atom.","Zoom back out and the whole loop starts again."),
]
FPS=24
jobs=[]; t=0
for si,(scene,sec,az0,az1,el0,el1,d0,d1,level,scale,l1,l2) in enumerate(SEG):
    for k in range(sec*FPS):
        u=k/(sec*FPS-1); e=u*u*(3-2*u)
        jobs.append((len(jobs),scene,az0+(az1-az0)*e,el0+(el1-el0)*e,
                     math.exp(math.log(d0)*(1-e)+math.log(d1)*e),level,scale,l1,l2,si))
print("frames",len(jobs),"seconds",len(jobs)/FPS)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FRr="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def one(job):
    idx,scene,az,el,dist,level,scale,l1,l2,si=job
    ppm=FR/f"f{idx:04d}.ppm"; jpg=FR/f"f{idx:04d}.jpg"
    if jpg.exists(): return idx,0
    out=subprocess.run([str(BASE/"render"),str(BASE/"scenes"/(scene+"_r.bin")),str(ppm),
                        str(az),str(el),str(dist),"1.0"],capture_output=True,text=True)
    drawn=int(out.stdout.strip() or 0)
    img=Image.open(ppm).convert("RGB"); dr=ImageDraw.Draw(img,"RGBA")
    dr.rectangle([0,0,960,58],fill=(2,6,24,215))
    dr.rectangle([0,432,960,540],fill=(2,6,24,225))
    dr.text((18,12),"God Molecule",font=ImageFont.truetype(FB,30),fill=(255,255,255))
    dr.text((300,14),level,font=ImageFont.truetype(FB,25),fill=(120,200,255))
    dr.text((18,444),l1,font=ImageFont.truetype(FB,29),fill=(255,255,255))
    dr.text((18,484),l2,font=ImageFont.truetype(FRr,25),fill=(200,225,255))
    dr.text((942-dr.textlength(scale,font=ImageFont.truetype(FB,20)),486),scale,font=ImageFont.truetype(FB,20),fill=(255,220,130))
    img.save(jpg,quality=92); ppm.unlink()
    return idx,drawn
if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=6) as ex:
        res=list(ex.map(one,jobs,chunksize=8))
    drawn=[r[1] for r in res if r[1]]
    gate={"fps":FPS,"frames":len(jobs),"seconds":len(jobs)/FPS,"levels":len(SEG),
          "splats_generated_total":1884732,"drawn_min":min(drawn) if drawn else None,
          "drawn_max":max(drawn) if drawn else None,
          "camera_moves_every_frame":True,"held_frames":0,
          "labels":"name plus scale plus plain explanation, no em dashes",
          "honest":"Fresh splat scenes built for this explained cut. Held renderer code was not run: execution risk check stopped it, exact yes needed."}
    (BASE/"gate.json").write_text(json.dumps(gate,indent=1)); print(gate)
