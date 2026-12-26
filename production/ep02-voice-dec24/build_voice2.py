"""Ep2 chunks2-3 owner voice Dec24, god-voice-2 main, waiter clean hall.
Missed: W2-02,W2-03,W2-04 not in recording (only quiet playback bleed).
Kevin owner readings present but Kokoro locked stays. Muse Fringe."""
import json,os,subprocess
W=os.path.expanduser("~/workspace/god-molecule-ep02-voice-dec24")
SRC=os.path.expanduser("~/workspace/user/files/god_molecule_lines_2_5_8lwl.wav")
Y=os.path.expanduser("~/workspace/your_files")
CH={2:f"{Y}/god-molecule-ep02-chunk2-3d-v3-jitterfix-dec23.mp4",
    3:f"{Y}/god-molecule-ep02-chunk3-3d-v3-jitterfix-dec23.mp4"}
# chunk,id,kind,place,tempo,segs,spoken
L=[
(2,"M2-10","mars",4.3,1.35,[(4.00,7.08),(7.69,11.60)],"Desert sandwich. Very on-theme."),
(2,"M2-11","mars",18.3,1.10,[(21.02,26.22)],"You see? You are becoming transparent. That's growth."),
(2,"M2-12","mars",26.5,1.00,[(29.13,32.01)],"Then look through them and tell me what you see."),
(2,"M2-13","mars",35.9,1.00,[(37.31,37.63),(39.01,42.42)],"Ha. Noted. The customer has spoken. We escalate."),
(2,"M2-14","mars",49.5,1.00,[(53.39,55.54)],"It cannot sue me. I made it."),
(2,"M2-15","mars",58.5,1.00,[(60.44,63.31)],"...That is a strong case."),
(2,"W2-01","waiter",62.4,1.00,[(66.95,68.60)],"I serve who waits."),
(2,"M2-16","mars",67.5,1.00,[(70.77,71.94)],"We are waiting."),
(3,"M2-17","mars",9.1,1.00,[(84.46,86.85)],"I would like to speak to the manager."),
(3,"M2-18","mars",31.5,1.00,[(103.47,109.91)],"The customer has spoken again. We escalate further. We go to the source. We go to the farm."),
(3,"M2-19","mars",51.1,1.00,[(122.51,124.99),(125.42,126.68)],"You see? The problem has been diversified."),
(3,"M2-20","mars",61.9,1.05,[(133.73,136.93),(137.49,142.92)],"I made more customer. The customer is always right. Now we are right hundreds of times. Reality has to listen now. It is outnumbered."),
]
PAUSE=0.22
def run(c): subprocess.run(c,check=True)
for chunk in (2,3):
    filt=[];labels=[]
    for i,(ch,lid,kind,place,tempo,segs,text) in enumerate([x for x in L if x[0]==chunk]):
        parts=[]
        for j,(a,b) in enumerate(segs):
            filt.append(f"[0:a]atrim={max(0,a-0.06)}:{b+0.10},asetpts=PTS-STARTPTS,aresample=48000[s{i}_{j}]")
            parts.append(f"[s{i}_{j}]")
            if j<len(segs)-1:
                filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{PAUSE}[p{i}_{j}]");parts.append(f"[p{i}_{j}]")
        filt.append("".join(parts)+f"concat=n={len(parts)}:v=0:a=1,atempo={tempo},adelay={int(place*1000)}|{int(place*1000)}[L{i}]")
        labels.append(f"[L{i}]")
        dur=(sum(b-a for a,b in segs)+PAUSE*(len(segs)-1))/tempo
        print(chunk,lid,place,round(dur,2),round(place+dur,2),flush=True)
    filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,atrim=0:72,apad=whole_dur=72[dry]")
    run(["ffmpeg","-y","-v","error","-i",SRC,"-filter_complex",";".join(filt),"-map","[dry]",
         "-c:a","pcm_s16le",f"{W}/out/chunk{chunk}_dry_placed.wav"])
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
    run(["ffmpeg","-y","-v","error","-i",f"{W}/out/chunk{chunk}_dry_placed.wav","-filter_complex",chain,
         "-map","[out]","-c:a","pcm_s16le",f"{W}/out/chunk{chunk}_godvoice2_stem.wav"])
    mix=("[1:a]asplit=2[voice][sc];[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bed];"
     "[bed][voice]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,"
     "aformat=sample_fmts=s16:channel_layouts=stereo,atrim=0:72,apad=whole_dur=72[out]")
    run(["ffmpeg","-y","-v","error","-i",CH[chunk],"-i",f"{W}/out/chunk{chunk}_godvoice2_stem.wav",
         "-filter_complex",mix,"-map","[out]","-c:a","pcm_s16le",f"{W}/out/chunk{chunk}_mix_master.wav"])
    run(["ffmpeg","-y","-v","error","-i",CH[chunk],"-i",f"{W}/out/chunk{chunk}_mix_master.wav",
         "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2",
         "-movflags","+faststart","-shortest",f"{Y}/god-molecule-ep02-chunk{chunk}-voiced-dec24.mp4"])
json.dump([{"chunk":x[0],"id":x[1],"kind":x[2],"place":x[3],"tempo":x[4],"src":x[5],"spoken":x[6]} for x in L],
          open(f"{W}/out/edl2.json","w"),indent=1)
print("DONE")
