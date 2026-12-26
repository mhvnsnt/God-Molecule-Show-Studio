"""Ep2 chunk1 Mars owner voice Dec24. Default main chain = god-voice-2
(dry front parallel omniscient), NOT god-voice-1 inner-monologue cave.
Sand line M2-05 placed 1.3s early per owner. Muse Fringe."""
import json, os, subprocess
W=os.path.expanduser("~/workspace/god-molecule-ep02-voice-dec24")
SRC=os.path.expanduser("~/workspace/user/files/god_molecule_episode_2_lines_1_4_0vzs.wav")
CHUNK=os.path.expanduser("~/workspace/your_files/god-molecule-ep02-chunk1-3d-v3-jitterfix-dec23.mp4")
# id, place_start, tempo, [(src_start,src_end)...] speech groups (silence-measured), spoken text
LINES=[
 ("M2-01",3.0,1.00,[(3.00,4.54)],"Oh, hey."),
 ("M2-02",5.6,1.22,[(5.93,11.48),(12.34,13.31),(14.04,16.92)],
  "They say the customer is always right. But who's the customer of existence? I am, and I would like to speak to the manager of reality."),
 ("M2-03",13.9,1.18,[(18.09,18.91),(21.26,22.97),(23.70,25.79),(26.31,33.10)],
  "...I will wait. I'm very good at waiting. I invented waiting. Before me, everything just happened immediately and nobody appreciated it at all."),
 ("M2-04",31.1,1.00,[(45.37,46.43)],"This is a desert, Kevin."),
 ("M2-05",34.7,1.38,[(47.25,49.35),(52.75,56.91),(57.43,58.14),(58.76,61.14)],
  "There is no food part. There is sand, and the idea of sand, and under that, more sand, but the sand is shy."),
 ("M2-06",45.2,1.05,[(63.74,67.21),(67.59,68.55)],
  "Hunger is the body remembering it was once empty. I'll fix this."),
 ("M2-07",51.7,1.03,[(68.55,69.09),(70.00,72.01)],"Soup is the only honest food."),
 ("M2-08",54.6,1.00,[(72.42,76.19)],
  "I do not know what that means either. I just felt it was true when I said it."),
 ("M2-09",61.6,1.00,[(79.16,85.37)],
  "No. Soup must come to you. That is the law of soup. We'll do this properly. We'll do this like a customer."),
]
PAUSE=0.22
def run(cmd): subprocess.run(cmd,check=True)
# build dry placed stem: each line segments joined with PAUSE, tempo, delayed
inputs=[]; filt=[]; labels=[]
for i,(lid,place,tempo,segs,text) in enumerate(LINES):
    parts=[]
    for j,(a,b) in enumerate(segs):
        a=max(0,a-0.06); b=b+0.10
        filt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000[s{i}_{j}]")
        parts.append(f"[s{i}_{j}]")
        if j<len(segs)-1:
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{PAUSE}[p{i}_{j}]")
            parts.append(f"[p{i}_{j}]")
    filt.append("".join(parts)+f"concat=n={len(parts)}:v=0:a=1,atempo={tempo},adelay={int(place*1000)}|{int(place*1000)}[L{i}]")
    labels.append(f"[L{i}]")
    dur=(sum(b-a for a,b in segs)+PAUSE*(len(segs)-1))/tempo
    print(lid,"place",place,"tempo",tempo,"dur",round(dur,2),"end",round(place+dur,2),flush=True)
filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,atrim=0:72,apad=whole_dur=72[dry]")
run(["ffmpeg","-y","-v","error","-i",SRC,"-filter_complex",";".join(filt),
     "-map","[dry]","-c:a","pcm_s16le",f"{W}/out/mars_dry_placed.wav"])
# clean + god-voice-2 (chains.json main default, dry front; not inner monologue)
chain=("[0:a]highpass=f=70,afftdn=nf=-25,deesser=i=0.4,"
 "equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=2.5,"
 "acompressor=threshold=-20dB:ratio=3:attack=8:release=180,volume=9dB,"
 "asplit=6[dry][oct][form][slap][hall][sat];"
 "[oct]rubberband=pitch=0.5,lowpass=f=900,volume=0.16[octo];"
 "[form]rubberband=pitch=0.84,lowpass=f=5000,volume=0.10[formo];"
 "[slap]aecho=0.85:0.5:95|375|750:0.22|0.16|0.08,lowpass=f=7000,volume=0.55[slapo];"
 "[hall]adelay=55|55,aecho=0.8:0.6:210|430|860|1400:0.32|0.24|0.15|0.08,lowpass=f=6000,extrastereo=m=1.6,volume=0.34[hallo];"
 "[sat]asoftclip=type=tanh,lowpass=f=4500,volume=0.12[sato];"
 "[dry][octo][formo][slapo][hallo][sato]amix=inputs=6:normalize=0,"
 "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180,alimiter=limit=0.89,"
 "atrim=0:72,apad=whole_dur=72[out]")
run(["ffmpeg","-y","-v","error","-i",f"{W}/out/mars_dry_placed.wav",
     "-filter_complex",chain,"-map","[out]","-c:a","pcm_s16le",
     f"{W}/out/mars_godvoice2_stem.wav"])
# mix: duck existing bed/Kevin/SFX under Mars, master loudnorm -16 LUFS
mix=("[1:a]asplit=2[voice][sc];"
 "[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bed];"
 "[bed][voice]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,"
 "aresample=48000,atrim=0:72,apad=whole_dur=72[out]")
run(["ffmpeg","-y","-v","error","-i",CHUNK,"-i",f"{W}/out/mars_godvoice2_stem.wav",
     "-filter_complex",mix,"-map","[out]","-c:a","pcm_s16le",
     f"{W}/out/chunk1_mix_master.wav"])
run(["ffmpeg","-y","-v","error","-i",CHUNK,"-i",f"{W}/out/chunk1_mix_master.wav",
     "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k",
     "-movflags","+faststart","-shortest",
     os.path.expanduser("~/workspace/your_files/god-molecule-ep02-chunk1-voiced-dec24.mp4")])
json.dump([{"id":l[0],"place":l[1],"tempo":l[2],"src":l[3],"spoken":l[4]} for l in LINES],
          open(f"{W}/out/edl.json","w"),indent=1)
print("DONE")
