#!/usr/bin/env python3
import json, subprocess, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"out"; YF=Path.home()/"workspace/your_files"
PLANETS=[(20261,"Luph-73","lush"),(20262,"Simidr-19","savanna"),(20263,"Thokaor-23","violet ocean"),
(20264,"Ylaeio-2","crystal"),(20265,"Lukaph-62","ember"),(20266,"Ekmi-9","frost")]
def run(cmd): print(" ".join(map(str,cmd))); subprocess.run(cmd,check=True)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
# title card: name only
for name,txt,sub in [("title","GOD MOLECULE",None),("end","GOD MOLECULE",None)]:
 im=Image.new("RGB",(1280,720),(4,6,18));d=ImageDraw.Draw(im)
 rng=np.random.default_rng(7)
 for _ in range(500):
  x,y=rng.uniform(0,1280),rng.uniform(0,720);b=int(rng.uniform(60,255));d.point((x,y),fill=(b,b,255))
 f=ImageFont.truetype(FB,84);bb=d.textbbox((0,0),txt,font=f)
 d.text(((1280-(bb[2]-bb[0]))/2,(720-(bb[3]-bb[1]))/2-10),txt,font=f,fill=(240,246,255))
 im.save(OUT/f"{name}.png")
# discovery cards (transparent)
cards=[]
import sys as _sys; _sys.path.insert(0,str(Path(__file__).resolve().parent))
try:
 from planet_physics import physics_for as _pf, full_registry as _reg
except Exception:
 _pf=None; _reg=None
def phys_line(seed):
 if not _pf: return ""
 try:
  d=_pf(seed); r=_reg()[str(seed)] if _reg else {}
  atmo=r.get("atmosphere_label") or r.get("atmosphere") or ""
  if isinstance(atmo,dict): atmo="/".join(list(atmo)[:3])
  wx=(r.get("precip_type") or "").replace("_"," ")
  return f"{d.get('g_rel',1):.2f}g ... wind {d.get('wind_ms',0):.0f} m/s ... {atmo} ... {wx}"
 except Exception as e:
  print("phys_line",seed,e); return ""
for seed,name,fam in PLANETS:
 im=Image.new("RGBA",(1280,720),(0,0,0,0));d=ImageDraw.Draw(im)
 d.rounded_rectangle([48,520,880,664],18,fill=(6,10,24,205),outline=(140,200,255,220),width=2)
 d.text((76,536),name,font=ImageFont.truetype(FB,44),fill=(255,255,255,255))
 d.text((76,592),f"{fam} ... seed {seed}",font=ImageFont.truetype(F,26),fill=(190,220,255,255))
 _pl=phys_line(seed)
 if _pl: d.text((76,626),_pl,font=ImageFont.truetype(F,24),fill=(160,255,220,255))
 p=OUT/f"card_{seed}.png";im.save(p);cards.append(p)
im=Image.new("RGBA",(1280,720),(0,0,0,0));d=ImageDraw.Draw(im)
d.rounded_rectangle([48,548,640,664],18,fill=(6,10,24,205),outline=(140,200,255,220),width=2)
d.text((76,568),"The Nested World",font=ImageFont.truetype(FB,44),fill=(255,255,255,255))
d.text((76,622),"1,113,883 splats ... 5 levels",font=ImageFont.truetype(F,26),fill=(190,220,255,255))
im.save(OUT/"card_splat.png");cards.append(OUT/"card_splat.png")
segs=[OUT/f"seg_{s}.mp4" for s,_,_ in PLANETS]+[OUT/"seg_splat.mp4"]
# clean: title 1.5 + segs + end 1.0, fades via xfade would complicate; concat with fade filters per part
parts=[]
run(["ffmpeg","-y","-v","error","-loop","1","-t","1.5","-i",str(OUT/"title.png"),"-r","24",
 "-vf","fade=t=in:st=0:d=0.4,fade=t=out:st=1.1:d=0.4,format=yuv420p","-c:v","libx264","-preset","ultrafast","-crf","22",str(OUT/"part_title.mp4")])
parts.append(OUT/"part_title.mp4");parts+=segs
run(["ffmpeg","-y","-v","error","-loop","1","-t","1.0","-i",str(OUT/"end.png"),"-r","24",
 "-vf","fade=t=in:st=0:d=0.3,fade=t=out:st=0.7:d=0.3,format=yuv420p","-c:v","libx264","-preset","ultrafast","-crf","22",str(OUT/"part_end.mp4")])
parts.append(OUT/"part_end.mp4")
lst=OUT/"concat.txt";lst.write_text("".join(f"file '{p}'\n" for p in parts))
clean=YF/"god-molecule-world-v4-clean-dec21.mp4"
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(clean)])
# cards version: overlay each card for first 2s of its segment (title 1.5, planet seg 3s each, splat 4s)
inputs=["-i",str(clean)]
for c in cards: inputs+=["-loop","1","-i",str(c)]
fc="";cur="[0:v]"
starts=[1.5+i*1.5 for i in range(6)]+[1.5+9]
for i,st in enumerate(starts):
 fc+=f"{cur}[{i+1}:v]overlay=0:0:enable='between(t,{st+0.15},{st+1.45})'[v{i}];";cur=f"[v{i}]"
cards_out=YF/"god-molecule-world-v4-cards-dec21.mp4"
run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",fc.rstrip(";"),"-map",cur,"-c:v","libx264","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p","-r","24","-t","13.2",str(cards_out)])
# side-by-side v2 vs v3 (both moving, same segment timing)
V2=YF/"god-molecule-world-v3-clean-dec21.mp4"
sbs_parts=[]
for idx,(seed,name,fam) in enumerate(PLANETS):
 st=1.5+idx*1.5
 for lab,tt in [("orbital",st+0.4),("surface",st+1.1)]:
  run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",str(V2),"-frames:v","1","-q:v","3",str(OUT/f"v3_{seed}_{lab}.jpg")])
 run(["ffmpeg","-y","-v","error","-ss",str(st),"-t","1.5","-i",str(V2),
      "-i",str(OUT/f"seg_{seed}.mp4"),"-filter_complex",
      "[0:v]scale=640:360[before];[1:v]scale=640:360[after];[before][after]hstack=inputs=2,"
      "drawtext=fontfile="+FB+":text='V3 BEFORE':x=16:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
      "drawtext=fontfile="+FB+":text='V4 PHYSICS ... "+name+"':x=656:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
      "pad=1280:720:0:180:black[v]",
      "-map","[v]","-r","24","-c:v","libx264","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p",str(OUT/f"sbs_{seed}.mp4")])
 sbs_parts.append(OUT/f"sbs_{seed}.mp4")
run(["ffmpeg","-y","-v","error","-ss","10.5","-t","1.5","-i",str(V2),
     "-i",str(OUT/"seg_splat.mp4"),"-filter_complex",
     "[0:v]scale=640:360[before];[1:v]scale=640:360[after];[before][after]hstack=inputs=2,"
     "drawtext=fontfile="+FB+":text='V3 BEFORE':x=16:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
     "drawtext=fontfile="+FB+":text='V4 PHYSICS ... nested splat dive':x=656:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6,"
     "pad=1280:720:0:180:black[v]",
     "-map","[v]","-r","24","-c:v","libx264","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p",str(OUT/"sbs_splat.mp4")])
sbs_parts.append(OUT/"sbs_splat.mp4")
for lab,tt in [("dive_start",10.8),("dive_close",11.7)]:
 run(["ffmpeg","-y","-v","error","-ss",str(tt),"-i",str(V2),"-frames:v","1","-q:v","3",str(OUT/f"v3_splat_{lab}.jpg")])
lst2=OUT/"concat_sbs.txt";lst2.write_text("".join(f"file '{p}'\n" for p in sbs_parts))
sbs=YF/"god-molecule-world-v4-sidebyside-dec21.mp4"
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst2),"-c","copy",str(sbs)])
# contact sheet: orbital+surface per planet + splat start/end
tiles=[]
for seed,name,fam in PLANETS:
 for t,lab in [(0.4,"orbital"),(1.1,"surface")]:
  p=OUT/f"frame_{seed}_{lab}.jpg"
  run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(OUT/f"seg_{seed}.mp4"),"-frames:v","1","-q:v","3",str(p)])
  im=Image.open(p).resize((640,360));d=ImageDraw.Draw(im)
  d.rectangle([0,326,640,360],fill=(0,0,0));d.text((10,332),f"{name} seed {seed} {fam} {lab}",font=ImageFont.truetype(FB,20),fill=(255,255,255))
  tiles.append(im)
for t,lab in [(0.3,"dive start"),(1.2,"dive close")]:
 p=OUT/f"frame_splat_{lab.replace(' ','_')}.jpg"
 run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(OUT/"seg_splat.mp4"),"-frames:v","1","-q:v","3",str(p)])
 im=Image.open(p).resize((640,360));d=ImageDraw.Draw(im)
 d.rectangle([0,326,640,360],fill=(0,0,0));d.text((10,332),f"nested splat world {lab}",font=ImageFont.truetype(FB,20),fill=(255,255,255))
 tiles.append(im)
sheet=Image.new("RGB",(1280,360*7),(0,0,0))
for i,t in enumerate(tiles): sheet.paste(t,((i%2)*640,(i//2)*360))
sheet.save(YF/"god-molecule-world-v4-contact-dec21.jpg",quality=90)
# gate metrics: colourfulness (Hasler-Susstrunk), saturation, luminance, edge density
def metrics(path):
 a=np.asarray(Image.open(path).convert("RGB")).astype(np.float32)/255
 r,g,b=a[...,0],a[...,1],a[...,2];rg=r-g;yb=0.5*(r+g)-b
 col=np.sqrt(rg.std()**2+yb.std()**2)+0.3*np.sqrt(rg.mean()**2+yb.mean()**2)
 mx=a.max(-1);mn=a.min(-1);sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0).mean()
 lum=(0.2126*r+0.7152*g+0.0722*b)
 edge=np.abs(np.diff(lum,axis=1)).mean()+np.abs(np.diff(lum,axis=0)).mean()
 return dict(colourfulness=round(float(col),4),saturation=round(float(sat),4),
             luminance=round(float(lum.mean()),4),edge_density=round(float(edge),4))
gate={}
for seed,name,fam in PLANETS:
 for lab in ["orbital","surface"]:
  gate[f"{seed}_{lab}"]=dict(before=metrics(OUT/f"v3_{seed}_{lab}.jpg"),after=metrics(OUT/f"frame_{seed}_{lab}.jpg"))
gate["splat"]=dict(before=metrics(OUT/"v3_splat_dive_start.jpg"),after=metrics(OUT/"frame_splat_dive_start.jpg"))
# no-flatten verdict: after colourfulness+saturation >= before*0.9 on majority, report exact
verdict={}
for k,v in gate.items():
 verdict[k]=bool(v["after"]["colourfulness"]>=v["before"]["colourfulness"]*0.9 and
                 v["after"]["saturation"]>=v["before"]["saturation"]*0.85)
json.dump(dict(gate=gate,no_flatten_pass=verdict,
  pass_count=f"{sum(verdict.values())}/{len(verdict)}"),open(OUT/"gate_metrics.json","w"),indent=2)
print(json.dumps(verdict));print("DONE",clean,cards_out,sbs)
