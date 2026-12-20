import subprocess, os
W=os.path.expanduser("~/workspace"); Y=f"{W}/your_files"; O=f"{W}/god-molecule-ep1/coherent-v2"
def ass(name, lines):
    p=f"{O}/{name}.ass"
    with open(p,"w") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 854\nPlayResY: 480\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\nStyle: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
        for s,e,t in lines: f.write(f"Dialogue: 0,{s},{e},Sub,{t}\n")
    return p
B1=ass("b1",[("0:00:00.70","0:00:05.17","He's the mayor of that area. He owns it."),("0:00:05.27","0:00:10.18","Yeah, that happens sometimes."),("0:00:10.28","0:00:14.60","This used to be a thought.")])
B2=ass("b2",[("0:00:01.70","0:00:05.79","We're over occupancy."),("0:00:05.89","0:00:10.98","If I'm the dreamer, the rent is still due."),("0:00:11.08","0:00:13.97","It's time to pay the price.")])
B3=ass("b3",[("0:00:00.70","0:00:05.09","Stop looking at me like that... you're furniture."),("0:00:05.19","0:00:09.29","Hey, Kevin. Chill out."),("0:00:09.39","0:00:13.84","This is God Molecule.")])
B4=ass("b4",[("0:00:03.20","0:00:07.00","Hey. Hi. I'm Kevin. I live in here now."),("0:00:07.00","0:00:11.30","It's honestly not bad. The rent is zero and the view is mostly thoughts.")])
B5=ass("b5",[("0:00:00.16","0:00:02.36","Oh... oh shit,"),("0:00:03.52","0:00:07.76","my fucking back. Oh God..."),("0:00:08.86","0:00:13.78","Hold up... we forgot... I don't have a back?"),("0:00:13.78","0:00:16.40","And I am God...")])
# inputs: 0 title generated in filter via color? use lavfi inputs list
inputs=[]
def inp(p): inputs.append(p); return len(inputs)-1
segs=[]  # (vfilter_source_label_expr, audio_input_idx, dur)
# title lavfi
t_v=inp("color=c=black:s=854x480:r=24:d=2.5"); t_a=inp("anullsrc=r=48000:cl=stereo")
segs.append((f"[{t_v}:v]drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='God Molecule':fontsize=64:fontcolor=0xFFE6BE:x=(w-text_w)/2:y=(h-text_h)/2,",t_a,2.5))
for i in range(1,6):
    idx=inp(f"{Y}/god-molecule-gapA3d-chunk0{i}.mp4"); segs.append((f"[{idx}:v]",idx,None))
gapB=f"{W}/god-molecule-ep1/gapB"
for vid,aud,sub in [
 ("god-molecule-gapB3d-chunk01-lines09-11-video.mp4","god-molecule-gapB3d-chunk01-lines09-11.mp4",B1),
 ("god-molecule-gapB3d-chunk04-kevin-interaction-video.mp4","god-molecule-gapB3d-chunk04-kevin-interaction.mp4",B4),
 ("god-molecule-gapB3d-chunk02-lines12-14-video.mp4","god-molecule-gapB3d-chunk02-lines12-14.mp4",B2),
 ("god-molecule-gapB3d-chunk03-lines15-17-video.mp4","god-molecule-gapB3d-chunk03-lines15-17.mp4",B3)]:
    vi=inp(f"{gapB}/{vid}"); ai=inp(f"{Y}/{aud}"); segs.append((f"[{vi}:v]ass={sub},",ai,None))
idx=inp(f"{Y}/god-molecule-planets-fly-ps5gate-clean-dec19.mp4"); segs.append((f"[{idx}:v]",idx,None))
vi=inp(f"{gapB}/god-molecule-gapB3d-chunk05-oh-god-my-back-video.mp4"); ai=inp(f"{Y}/god-molecule-gapB3d-chunk05-oh-god-my-back.mp4"); segs.append((f"[{vi}:v]ass={B5},",ai,None))
for i in range(1,4):
    vi=inp(f"{W}/god-molecule-gapC/gapC-chunk0{i}-silent.mp4"); ai=inp(f"{Y}/god-molecule-gapC-chunk0{i}-dec19.mp4"); segs.append((f"[{vi}:v]",ai,None))
cmd=["ffmpeg","-y"]
for p in inputs:
    if p.startswith("color=") or p.startswith("anullsrc"): cmd+=["-f","lavfi","-i",p]
    else: cmd+=["-i",p]
fc=[]
for n,(vexpr,ai,dur) in enumerate(segs):
    fc.append(f"{vexpr}scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1,format=yuv420p[v{n}]")
    a=f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo"
    if dur: a+=f",atrim=0:{dur}"
    fc.append(a+f"[a{n}]")
fc.append("".join(f"[v{n}][a{n}]" for n in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=1[vout][aout]")
out=f"{Y}/god-molecule-ep1-coherent-v2-dec20.mp4"
cmd+=["-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","27","-maxrate","900k","-bufsize","1800k","-c:a","aac","-b:a","96k","-movflags","+faststart",out]
print("segs",len(segs)); subprocess.run(cmd,check=True)
