import subprocess, os
Y=os.path.expanduser("~/workspace/your_files"); U=os.path.expanduser("~/workspace/user/files")
# visuals: dive, promo Mars rig, Kevin, planets, Cape, promo tail
segs=[(f"{Y}/god-molecule-duet-dive-cycles.mp4",0,11),(f"{Y}/god-molecule-promo-v6-dec19.mp4",5,55),
(f"{Y}/god-molecule-duet-kevin-line01-talk.mp4",0,8),(f"{Y}/god-molecule-planets-fly-quality-clean-dec19.mp4",0,42),
(f"{Y}/god-molecule-cape-cameo-3d-dec19.mp4",0,16),(f"{Y}/god-molecule-promo-v6-dec19.mp4",60,119)]
# total visual 11+50+8+42+16+59=186 ; audio lines148+back36=184
def build(cards,out):
    inp=[]; filt=[]
    for i,(p,s,e) in enumerate(segs):
        inp+=["-ss",str(s),"-to",str(e),"-i",p]
        grade="eq=saturation=1.15:contrast=1.06,unsharp=5:5:0.6" if i==0 else "null"
        filt.append(f"[{i}:v]scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2,fps=24,{grade},setsar=1[v{i}]")
    filt.append("".join(f"[v{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=0[vc]")
    v="[vc]"
    if cards:
        labels=[(1,10,"THE DIVE","space to molecule"),(62,68,"KEVIN","lives in here now"),(72,82,"SEEDED WORLDS","discovery"),(114,128,"CAPE JONES","cameo")]
        for j,(a,b,t,s) in enumerate(labels):
            filt.append(f"{v}drawtext=text='{t}':x=36:y=h-92:fontsize=30:fontcolor=white:borderw=2:bordercolor=black:enable='between(t,{a},{b})',drawtext=text='{s}':x=36:y=h-52:fontsize=20:fontcolor=0xaaddff:borderw=2:bordercolor=black:enable='between(t,{a},{b})'[vd{j}]")
            v=f"[vd{j}]"
    filt.append(f"{v}format=yuv420p[vout]")
    n=len(segs)
    inp+=["-i",f"{U}/God_molecule_mats_lines_16_improv_lines_12_38r7.wav","-ss","12","-to","48","-i",f"{U}/oh_God_my_back_mars_line_1_11_i5cx.wav","-stream_loop","-1","-i",os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")]
    # owner voice front, light God Voice 2 echo layer, pauses untouched (no silence removal)
    filt.append(f"[{n}:a][{n+1}:a]concat=n=2:v=0:a=1[voice]")
    filt.append("[voice]aresample=48000,highpass=f=70,acompressor=threshold=-18dB:ratio=3,asplit=2[dry][wet]")
    filt.append("[wet]aecho=0.8:0.35:180|360:0.25|0.15,volume=0.35[echo]")
    filt.append("[dry][echo]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5[vox]")
    filt.append(f"[{n+2}:a]aresample=48000,volume=0.10,atrim=0:186[mus]")
    filt.append("[vox][mus]amix=inputs=2:duration=first:normalize=0[aout]")
    cmd=["ffmpeg","-y","-v","error"]+inp+["-filter_complex",";".join(filt),"-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k","-shortest",out]
    print(out); subprocess.run(cmd,check=True)
build(False,f"{Y}/god-molecule-ep1-assembly-clean-dec19.mp4")
build(True,f"{Y}/god-molecule-ep1-assembly-cards-dec19.mp4")
print("DONE")
