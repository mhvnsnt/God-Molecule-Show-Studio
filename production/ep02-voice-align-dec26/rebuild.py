"""Rebuild Ep2 aligned voiced cut Dec26. Same EDL/chain as Dec24 build_align,
one change: sand line M2-05 placed exact at 36.0 subtitle (was 34.7, owner
said too early). Full-length stem placed sample-exact in numpy. Muse Fringe."""
import os, subprocess
import numpy as np
W=os.path.expanduser("~/workspace/god-molecule-ep02-realign-dec26")
Y=os.path.expanduser("~/workspace/your_files")
SRC1=os.path.expanduser("~/workspace/user/files/god_molecule_episode_2_lines_1_4_0vzs.wav")
SRC2=os.path.expanduser("~/workspace/user/files/god_molecule_lines_2_5_8lwl.wav")
SR=48000; PAUSE=0.22; TOTAL=410.010667
L=[
(1,"M2-01",3.0,1.00,[(3.00,4.54)],SRC1),
(1,"M2-02",5.6,1.38,[(5.93,11.48),(12.34,13.31),(14.04,16.92)],SRC1),
(1,"M2-03",13.1,1.18,[(18.09,18.91),(21.26,22.97),(23.70,25.79),(26.31,33.10)],SRC1),
(1,"M2-04",31.1,1.00,[(45.37,46.43)],SRC1),
(1,"M2-05",36.0,1.38,[(47.25,49.35),(52.75,56.91),(57.43,58.14),(58.76,61.14)],SRC1),
(1,"M2-06",45.2,1.09,[(63.74,67.21),(67.59,68.55)],SRC1),
(1,"M2-07",51.7,1.15,[(68.55,69.09),(70.00,72.01)],SRC1),
(1,"M2-08",54.4,1.00,[(72.42,76.19)],SRC1),
(1,"M2-09",61.6,1.00,[(79.16,85.37)],SRC1),
(2,"M2-10",4.6,1.51,[(4.00,7.08),(7.69,11.60)],SRC2),
(2,"M2-11",18.3,1.10,[(21.02,26.22)],SRC2),
(2,"M2-12",26.5,1.00,[(29.13,32.01)],SRC2),
(2,"M2-13",35.9,1.00,[(37.31,37.63),(39.01,42.42)],SRC2),
(2,"M2-14",49.5,1.00,[(53.39,55.54)],SRC2),
(2,"M2-15",58.5,1.00,[(60.44,63.31)],SRC2),
(2,"W2-01",62.4,1.00,[(66.95,68.60)],SRC2),
(2,"M2-16",67.5,1.00,[(70.77,71.94)],SRC2),
(3,"M2-17",9.1,1.00,[(84.46,86.85)],SRC2),
(3,"M2-18",31.5,1.00,[(103.47,109.91)],SRC2),
(3,"M2-19",51.1,1.00,[(122.51,124.99),(125.42,126.68)],SRC2),
(3,"M2-20",61.9,1.05,[(133.73,136.93),(137.49,142.92)],SRC2),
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
stem=np.zeros((int(TOTAL*SR),2),dtype=np.float32)
for chunk,lid,place,tempo,segs,src in L:
    clip=line_audio(src,tempo,segs)
    at=(chunk-1)*72+place
    start=int(round(at*SR)); end=min(len(stem),start+len(clip))
    stem[start:end]+=clip[:end-start]
    print(lid,"at",at,"dur",round(len(clip)/SR,2),"end",round(at+len(clip)/SR,2),flush=True)
dry=f"{W}/dry_aligned_full.wav"; write_wav(dry,stem)
god=f"{W}/godvoice2_aligned_full.wav"
chain=("[0:a]highpass=f=70,afftdn=nf=-25,deesser=i=0.4,equalizer=f=180:t=q:w=1:g=2,"
 "equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=180,volume=9dB,"
 "asplit=6[dry][oct][form][slap][hall][sat];"
 "[oct]rubberband=pitch=0.5,lowpass=f=900,volume=0.16[octo];"
 "[form]rubberband=pitch=0.84,lowpass=f=5000,volume=0.10[formo];"
 "[slap]aecho=0.85:0.5:95|375|750:0.22|0.16|0.08,lowpass=f=7000,volume=0.55[slapo];"
 "[hall]adelay=55|55,aecho=0.8:0.6:210|430|860|1400:0.32|0.24|0.15|0.08,lowpass=f=6000,extrastereo=m=1.6,volume=0.34[hallo];"
 "[sat]asoftclip=type=tanh,lowpass=f=4500,volume=0.12[sato];"
 "[dry][octo][formo][slapo][hallo][sato]amix=inputs=6:normalize=0,"
 f"acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180,alimiter=limit=0.89,atrim=0:{TOTAL},apad=whole_dur={TOTAL}[out]")
run(["ffmpeg","-y","-v","error","-i",dry,"-filter_complex",chain,"-map","[out]","-c:a","pcm_s16le",god])
pic=f"{W}/ep02-v3-full.mp4"
mixwav=f"{W}/mix_aligned_full.wav"
mix=("[1:a]asplit=2[voice][sc];[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bed];"
 "[bed][voice]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,"
 f"aformat=sample_fmts=s16:channel_layouts=stereo,atrim=0:{TOTAL},apad=whole_dur={TOTAL}[out]")
run(["ffmpeg","-y","-v","error","-i",pic,"-i",god,"-filter_complex",mix,"-map","[out]","-c:a","pcm_s16le",mixwav])
out=f"{Y}/god-molecule-ep02-full-voiced-aligned-dec26.mp4"
run(["ffmpeg","-y","-v","error","-i",pic,"-i",mixwav,"-map","0:v","-map","1:a","-c:v","copy",
     "-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart","-shortest",out])
# chunk 1 only, quick check copy
run(["ffmpeg","-y","-v","error","-i",out,"-t","72","-c","copy","-movflags","+faststart",
     f"{Y}/god-molecule-ep02-chunk1-voiced-aligned-dec26.mp4"])
print("DONE",out)
