import subprocess,os
Y=os.path.expanduser("~/workspace/your_files");U=os.path.expanduser("~/workspace/user/files")
def run(c): subprocess.run(c,check=True)
# Part A new-lines scene: world visuals looped, exact subtitles, God Voice 2 chain
subs=[(0,18,"Okay, before anyone panics... this is still my face. I used to think"),(18,27,"consciousness was a room, turns out the room has different rooms"),(27,43,"and the rooms have weather systems. Oh, there's a climate in here."),(43,61,"When I open my mouth, I'm not expressing myself. I'm doing construction."),(61,76,"Do you see this? It's called infrastructure. Systems. Architecture."),(80,88,"Also, I might have swallowed a guy named Kevin in 2019."),(89,94,"We're still mapping that district. He's the mayor of that area."),(99,108,"Yeah, that happens sometimes. This used to be a thought."),(111,115,"We're over occupancy."),(118,146,"If I'm the dreamer, the rent is still due. Stop looking at me like that... you're furniture. Kevin, chill out. This is God Molecule.")]
def esc(t): return t.replace("\\","").replace("'","\\'").replace(":","\\:").replace(",","\\,")
def ass(path,items):
    def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    with open(path,"w") as f:
        f.write("[Script Info]\nPlayResX: 854\nPlayResY: 480\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BorderStyle,Outline,Alignment,MarginV\nStyle: Default,DejaVu Sans,24,&HFFFFFF,&H000000,1,2,2,28\n[Events]\nFormat: Start,End,Style,Text\n")
        for a,b,t in items: f.write(f"Dialogue: {ts(a)},{ts(b)},Default,{t}\n")
ass("/tmp/ep1_subs.ass",subs)
vf="scale=854:480,fps=24,eq=saturation=1.12:contrast=1.05,subtitles=/tmp/ep1_subs.ass"
run(["ffmpeg","-y","-v","error","-stream_loop","-1","-i",f"{Y}/god-molecule-planets-fly-ps5gate-clean-dec19.mp4",
"-i",f"{U}/God_molecule_mats_lines_16_improv_lines_12_38r7.wav","-stream_loop","-1","-i",os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"),
"-filter_complex",f"[0:v]{vf},format=yuv420p[v];[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,asplit=3[d][w1][w2];[w1]asetrate=48000*0.5,aresample=48000,atempo=2.0,volume=0.18[oct];[w2]aecho=0.8:0.4:190|380:0.3|0.18,volume=0.4[echo];[d][oct][echo]amix=inputs=3:normalize=0[vox];[2:a]volume=0.09[mus];[vox][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]",
"-map","[v]","-map","[a]","-t","148","-c:v","libx264","-preset","ultrafast","-crf","23","-c:a","aac","-b:a","192k","/tmp/ep1_newlines.mp4"])
# Part B back scene
bsubs=[(2,8,"Oh... oh shit. Oh God."),(11,16,"Hold up. I don't have a back."),(16,35,"I am God, why does it feel like I have a back? God damn it, it sucks.")]
ass("/tmp/ep1_back.ass",bsubs)
vf2="scale=854:480,fps=24,subtitles=/tmp/ep1_back.ass"
run(["ffmpeg","-y","-v","error","-stream_loop","-1","-i",f"{Y}/god-molecule-duet-dive-cycles.mp4","-ss","12","-to","48","-i",f"{U}/oh_God_my_back_mars_line_1_11_i5cx.wav",
"-filter_complex",f"[0:v]{vf2},format=yuv420p[v];[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,aecho=0.8:0.3:190:0.25,loudnorm=I=-15:TP=-1.5[a]",
"-map","[v]","-map","[a]","-t","36","-c:v","libx264","-preset","ultrafast","-crf","23","-c:a","aac","/tmp/ep1_back.mp4"])
# Concat coherent: dive whole, new lines, promo v6 whole (own audio+subs), Cape whole, back scene
parts=[f"{Y}/god-molecule-duet-dive-cycles.mp4","/tmp/ep1_newlines.mp4",f"{Y}/god-molecule-promo-v6-dec19.mp4",f"{Y}/god-molecule-cape-cameo-3d-dec19.mp4","/tmp/ep1_back.mp4"]
inp=[];filt=[]
for i,p in enumerate(parts):
    inp+=["-i",p];filt.append(f"[{i}:v]scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1[v{i}];[{i}:a]aresample=48000[a{i}]")
filt.append("".join(f"[v{i}][a{i}]" for i in range(len(parts)))+f"concat=n={len(parts)}:v=1:a=1[v][a]")
for cards,out in [(False,"clean"),(True,"cards")]:
    f=list(filt);v="[v]"
    if cards:
        f.append("[v]drawtext=text='GOD MOLECULE':x=36:y=h-80:fontsize=32:fontcolor=white:borderw=2:bordercolor=black:enable='between(t\\,1\\,10)'[vd]");v="[vd]"
    run(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",";".join(f),"-map",v,"-map","[a]","-c:v","libx264","-preset","ultrafast","-crf","23","-c:a","aac","-b:a","192k",f"{Y}/god-molecule-ep1-coherent-{out}-dec19.mp4"])
print("DONE")
