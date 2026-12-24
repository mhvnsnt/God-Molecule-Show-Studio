import json, os, subprocess
F=os.path.dirname(__file__); Y=os.path.expanduser("~/workspace/your_files"); U=os.path.expanduser("~/workspace/user/files")
tl=json.load(open(os.path.join(F,"timeline.json"))); DUR=tl["dur"]
src={"lines":os.path.join(U,"God_molecule_mats_lines_16_improv_lines_12_38r7.wav"),
"back":os.path.join(U,"oh_God_my_back_mars_line_1_11_i5cx.wav"),
"kevin":os.path.join(Y,"god-molecule-duet-kevin-line01-talk.mp4")}
os.makedirs(os.path.join(F,"chunks"),exist_ok=True)
parts=[]
# title silence
subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","3",os.path.join(F,"chunks/title.wav")],check=True)
parts.append("chunks/title.wav")
for i,c in enumerate(tl["chunks"]):
    out=os.path.join(F,f"chunks/c{i:02d}.wav")
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(c["a"]),"-to",str(c["b"]),"-i",src[c["src"]],"-ar","48000","-ac","2",out],check=True)
    parts.append(f"chunks/c{i:02d}.wav")
    gap=os.path.join(F,f"chunks/g{i:02d}.wav")
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t",str(tl["gap"]),gap],check=True)
    parts.append(f"chunks/g{i:02d}.wav")
open(os.path.join(F,"concat.txt"),"w").write("\n".join(f"file '{p}'" for p in parts)+"\n")
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",os.path.join(F,"concat.txt"),"-c","copy",os.path.join(F,"voice_raw.wav")],check=True)
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
def write_ass(path,cards):
    L=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
    "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26",
    "Style: Title,DejaVu Sans,64,&H00FFE6BE,&H00000000,&H00000000,-1,1,3,2,5,20,20,0",
    "Style: Card,DejaVu Sans,26,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,7,36,20,36",
    "","[Events]","Format: Layer, Start, End, Style, Text",
    f"Dialogue: 0,{ts(0.3)},{ts(2.9)},Title,{{\\pos(427,220)}}God Molecule"]
    for c in tl["chunks"]:
        L.append(f"Dialogue: 0,{ts(c['start'])},{ts(c['end'])},Sub,{c['sub']}")
    if cards:
        for c in tl["chunks"]:
            if "Kevin" in c["sub"] and "swallowed" in c["sub"]:
                L.append(f"Dialogue: 0,{ts(c['start'])},{ts(c['start']+4)},Card,Kevin's District")
    open(path,"w").write("\n".join(L)+"\n")
VOX=("[1:a]aresample=48000,highpass=f=70,lowpass=f=12000,equalizer=f=250:width_type=o:width=1:g=-2,equalizer=f=3500:width_type=o:width=1:g=2,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,asplit=5[dry][oct][form][del][rev];"
"[oct]asetrate=24000,aresample=48000,lowpass=f=900,volume=0.16[octo];"
"[form]asetrate=38000,aresample=48000,lowpass=f=2500,volume=0.10[formo];"
"[del]aecho=0.8:0.5:140|420:0.22|0.14,volume=0.5[delo];"
"[rev]aecho=0.8:0.6:90|210|480|900:0.28|0.20|0.13|0.07,lowpass=f=4500,volume=0.55[revo];"
"[dry][octo][formo][delo][revo]amix=inputs=5:normalize=0,alimiter=limit=0.89[vox];"
f"[2:a]aresample=48000,volume=0.07,atrim=0:{DUR},afade=t=in:st=0:d=2,afade=t=out:st={DUR-4}:d=4[mus];"
"[vox][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
# concat segments first
open(os.path.join(F,"segconcat.txt"),"w").write("\n".join(f"file 'seg{x}.mp4'" for x in ["A","B1","B2","C1","C2","D1","D2"])+"\n")
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",os.path.join(F,"segconcat.txt"),"-c","copy",os.path.join(F,"video_trim.mp4")],check=True)
def build(cards,out):
    ass=os.path.join(F,"cards2.ass" if cards else "clean2.ass"); write_ass(ass,cards)
    cmd=["ffmpeg","-y","-v","error","-i",os.path.join(F,"video_trim.mp4"),"-i",os.path.join(F,"voice_raw.wav"),
    "-stream_loop","-1","-i",os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"),
    "-filter_complex",f"[0:v]ass={ass},fps=24[vout];"+VOX,
    "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","21","-c:a","aac","-b:a","160k","-movflags","+faststart","-t",str(DUR),out]
    print(out,flush=True); subprocess.run(cmd,check=True)
build(False,f"{Y}/god-molecule-ep1-fixed-clean-dec19.mp4")
build(True,f"{Y}/god-molecule-ep1-fixed-cards-dec19.mp4")
# small playable
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{Y}/god-molecule-ep1-fixed-clean-dec19.mp4","-vf","scale=640:360","-c:v","libx264","-preset","veryfast","-crf","26","-c:a","aac","-b:a","128k","-movflags","+faststart",f"{Y}/god-molecule-ep1-fixed-small-dec19.mp4"],check=True)
print("DONE",DUR)
