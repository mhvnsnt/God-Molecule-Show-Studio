"""Ep2 voice alignment fix Dec24. Root cause of too-soon lines: previous
build used ffmpeg adelay+amix; adelay padding was not honoured by amix
timestamp sync, so every line landed seconds early (first line at ~0s
instead of 3.0s). This build places each line sample-exact in numpy at
its burned-subtitle slot start. Only exception: sand line M2-05 at
34.7s, 1.3s before its 36.0s subtitle, per owner (take ran long).
Chain/mix identical to previous: god-voice-2 main, duck bed, -16 LUFS.
Muse Fringe."""
import json, os, subprocess
import numpy as np
W=os.path.expanduser("~/workspace/god-molecule-ep02-voice-align-dec24")
Y=os.path.expanduser("~/workspace/your_files")
SRC1=os.path.expanduser("~/workspace/user/files/god_molecule_episode_2_lines_1_4_0vzs.wav")
SRC2=os.path.expanduser("~/workspace/user/files/god_molecule_lines_2_5_8lwl.wav")
SR=48000; PAUSE=0.22
# chunk, id, subtitle_start, place, tempo, segs, src
L=[
(1,"M2-01",3.0,3.0,1.00,[(3.00,4.54)],SRC1),
(1,"M2-02",5.6,5.6,1.38,[(5.93,11.48),(12.34,13.31),(14.04,16.92)],SRC1),
(1,"M2-03",13.1,13.1,1.18,[(18.09,18.91),(21.26,22.97),(23.70,25.79),(26.31,33.10)],SRC1),
(1,"M2-04",31.1,31.1,1.00,[(45.37,46.43)],SRC1),
(1,"M2-05",36.0,34.7,1.38,[(47.25,49.35),(52.75,56.91),(57.43,58.14),(58.76,61.14)],SRC1),
(1,"M2-06",45.2,45.2,1.09,[(63.74,67.21),(67.59,68.55)],SRC1),
(1,"M2-07",51.7,51.7,1.15,[(68.55,69.09),(70.00,72.01)],SRC1),
(1,"M2-08",54.4,54.4,1.00,[(72.42,76.19)],SRC1),
(1,"M2-09",61.6,61.6,1.00,[(79.16,85.37)],SRC1),
(2,"M2-10",4.6,4.6,1.51,[(4.00,7.08),(7.69,11.60)],SRC2),
(2,"M2-11",18.3,18.3,1.10,[(21.02,26.22)],SRC2),
(2,"M2-12",26.5,26.5,1.00,[(29.13,32.01)],SRC2),
(2,"M2-13",35.9,35.9,1.00,[(37.31,37.63),(39.01,42.42)],SRC2),
(2,"M2-14",49.5,49.5,1.00,[(53.39,55.54)],SRC2),
(2,"M2-15",58.5,58.5,1.00,[(60.44,63.31)],SRC2),
(2,"W2-01",62.4,62.4,1.00,[(66.95,68.60)],SRC2),
(2,"M2-16",67.5,67.5,1.00,[(70.77,71.94)],SRC2),
(3,"M2-17",9.1,9.1,1.00,[(84.46,86.85)],SRC2),
(3,"M2-18",31.5,31.5,1.00,[(103.47,109.91)],SRC2),
(3,"M2-19",51.1,51.1,1.00,[(122.51,124.99),(125.42,126.68)],SRC2),
(3,"M2-20",61.9,61.9,1.05,[(133.73,136.93),(137.49,142.92)],SRC2),
]
def run(c): subprocess.run(c,check=True)
def line_audio(src,tempo,segs):
    filt=[];parts=[]
    for j,(a,b) in enumerate(segs):
        filt.append(f"[0:a]atrim={max(0,a-0.06)}:{b+0.10},asetpts=PTS-STARTPTS,aresample={SR}[s{j}]")
        parts.append(f"[s{j}]")
        if j<len(segs)-1:
            filt.append(f"anullsrc=r={SR}:cl=stereo,atrim=0:{PAUSE}[p{j}]");parts.append(f"[p{j}]")
    filt.append("".join(parts)+f"concat=n={len(parts)}:v=0:a=1,atempo={tempo}[out]")
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",src,"-filter_complex",";".join(filt),
        "-map","[out]","-ac","2","-ar",str(SR),"-f","f32le","-"])
    return np.frombuffer(raw,dtype=np.float32).reshape(-1,2)
def write_wav(path,x):
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","f32le","-ac","2","-ar",str(SR),"-i","-",
        "-c:a","pcm_s16le",path],stdin=subprocess.PIPE)
    p.communicate(x.astype(np.float32).tobytes()); assert p.returncode==0
edl=[]
for chunk in (1,2,3):
    stem=np.zeros((72*SR,2),dtype=np.float32)
    for ch,lid,sub,place,tempo,segs,src in [x for x in L if x[0]==chunk]:
        clip=line_audio(src,tempo,segs)
        start=int(round(place*SR)); end=min(len(stem),start+len(clip))
        stem[start:end]+=clip[:end-start]
        dur=len(clip)/SR
        edl.append({"chunk":chunk,"id":lid,"subtitle_start":sub,"place":place,
                    "offset_vs_subtitle":round(place-sub,2),"tempo":tempo,
                    "dur":round(dur,2),"end":round(place+dur,2),"src":segs})
        print(chunk,lid,"sub",sub,"place",place,"dur",round(dur,2),"end",round(place+dur,2),flush=True)
    dry=f"{W}/out/chunk{chunk}_dry_aligned.wav"; write_wav(dry,stem)
    god=f"{W}/out/chunk{chunk}_godvoice2_aligned.wav"
    chain=("[0:a]highpass=f=70,afftdn=nf=-25,deesser=i=0.4,equalizer=f=180:t=q:w=1:g=2,"
     "equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=180,volume=9dB,"
     "asplit=6[dry][oct][form][slap][hall][sat];"
     "[oct]rubberband=pitch=0.5,lowpass=f=900,volume=0.16[octo];"
     "[form]rubberband=pitch=0.84,lowpass=f=5000,volume=0.10[formo];"
     "[slap]aecho=0.85:0.5:95|375|750:0.22|0.16|0.08,lowpass=f=7000,volume=0.55[slapo];"
     "[hall]adelay=55|55,aecho=0.8:0.6:210|430|860|1400:0.32|0.24|0.15|0.08,lowpass=f=6000,extrastereo=m=1.6,volume=0.34[hallo];"
     "[sat]asoftclip=type=tanh,lowpass=f=4500,volume=0.12[sato];"
     "[dry][octo][formo][slapo][hallo][sato]amix=inputs=6:normalize=0,"
     "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180,alimiter=limit=0.89,atrim=0:72,apad=whole_dur=72[out]")
    run(["ffmpeg","-y","-v","error","-i",dry,"-filter_complex",chain,"-map","[out]",
         "-c:a","pcm_s16le",god])
    pic=f"{Y}/god-molecule-ep02-chunk{chunk}-3d-v3-jitterfix-dec23.mp4"
    mixwav=f"{W}/out/chunk{chunk}_mix_aligned.wav"
    mix=("[1:a]asplit=2[voice][sc];[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bed];"
     "[bed][voice]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,"
     "aformat=sample_fmts=s16:channel_layouts=stereo,atrim=0:72,apad=whole_dur=72[out]")
    run(["ffmpeg","-y","-v","error","-i",pic,"-i",god,"-filter_complex",mix,"-map","[out]",
         "-c:a","pcm_s16le",mixwav])
    run(["ffmpeg","-y","-v","error","-i",pic,"-i",mixwav,"-map","0:v","-map","1:a","-c:v","copy",
         "-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart","-shortest",
         f"{Y}/god-molecule-ep02-chunk{chunk}-voiced-aligned-dec24.mp4"])
json.dump(edl,open(f"{W}/out/edl_aligned.json","w"),indent=1)
# full episode: aligned 1-3 + existing 4-6 picture/silent cards
parts=[f"{Y}/god-molecule-ep02-chunk{c}-voiced-aligned-dec24.mp4" for c in (1,2,3)]+[
 f"{Y}/god-molecule-ep02-chunk4-3d-v2-dec22.mp4",
 f"{Y}/god-molecule-ep02-chunk5-3d-v3-jitterfix-dec23.mp4",
 f"{Y}/god-molecule-ep02-chunk6-3d-v3-jitterfix-dec23.mp4"]
with open(f"{W}/concat.txt","w") as f:
    for p in parts: f.write(f"file '{p}'\n")
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{W}/concat.txt",
     "-c","copy","-movflags","+faststart",
     f"{Y}/god-molecule-ep02-full-voiced-aligned-dec24.mp4"])
print("DONE")
