#!/usr/bin/env python3
"""Owner Mars lines: pause-trim EDL from Whisper word gaps + production master.
Chain: trim pauses (keep <=0.55s, sentence beats <=0.8s) -> HPF -> denoise ->
de-ess -> EQ -> compression -> cosmic convolution reverb (12% wet, voice front)
-> two-pass loudnorm -14 LUFS / -1.5 dBTP. Outputs per-line + sequence master,
EDL mapping raw->mastered time for transcript/rhubarb/scene cuts."""
import json, os, subprocess, re, math
import numpy as np
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
SRC=os.path.expanduser("~/workspace/user/files")
FILES={1:"let_me_show_u_line_1_0_cqkl.wav",2:"darkest_fears_line_2_2_dn0t.wav",
       3:"the_molecule_line_3_1_eqwm.wav",4:"you_are_real_line_4_3_shee.wav"}
OUT=os.path.join(BASE,"mastered"); os.makedirs(OUT,exist_ok=True)
tr=json.load(open(os.path.join(BASE,"transcript_raw.json")))["lines"]

def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(cmd[0]+" "+r.stderr[-2000:])
    return r

def loudnorm_measure(path):
    r=run(["ffmpeg","-hide_banner","-i",path,"-af","loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json","-f","null","-"])
    m=re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S)
    return json.loads(m.group(0))

# --- cosmic IR: stereo exponential-decay noise, 2.2s, lowpassed by cumulative smoothing
rng=np.random.default_rng(19)
sr=48000; n=int(sr*2.2); t=np.arange(n)/sr
ir=np.stack([rng.standard_normal(n),rng.standard_normal(n)],axis=1)
ir*=np.exp(-t*2.6)[:,None]
for c in range(2):  # darken tail
    k=np.exp(-np.arange(240)/60.0); k/=k.sum()
    ir[:,c]=np.convolve(ir[:,c],k,mode='same')
ir[:int(sr*0.045)]=0  # predelay keeps voice front
ir/=np.max(np.abs(ir))
# write IR wav via ffmpeg raw
ir16=(ir*0.5*32767).astype('<i2')
open(os.path.join(OUT,"cosmic_ir.raw"),'wb').write(ir16.tobytes())
run(["ffmpeg","-v","error","-y","-f","s16le","-ar","48000","-ac","2","-i",os.path.join(OUT,"cosmic_ir.raw"),
     os.path.join(OUT,"cosmic_ir.wav")])

KEEPS={1:[(0.30,4.80),(13.30,18.40),(20.90,23.20),(24.40,27.60),(30.00,33.00),(35.20,36.80)],
2:[(0.30,5.90),(7.70,11.00),(12.70,16.20),(17.30,19.60),(22.80,26.20),(26.80,30.00),(30.10,32.00),(33.40,36.80),(37.50,39.80)],
3:[(0.50,3.40),(4.80,8.60),(9.80,11.80),(14.60,25.40),(26.20,29.80),(30.60,33.20),(34.50,36.40),(37.80,39.40)],
4:[(1.70,5.20),(5.80,8.90),(11.30,13.60),(14.40,15.90),(16.70,18.80),(19.90,22.20),(23.80,26.60),(28.20,29.90),(30.80,32.80)]}
edl_all={}
for ln,fn in FILES.items():
    segs=[list(x) for x in KEEPS[ln]]
    joins=[]; mt=0.0; prev_end=None
    for a,b in segs:
        gap=0.0 if prev_end is None else (0.7 if a-prev_end>2.0 else 0.45)
        mt+=gap; joins.append({"raw_start":round(a,3),"raw_end":round(b,3),
                               "master_start":round(mt,3),"master_end":round(mt+(b-a),3),"join_gap_before":gap})
        mt+=b-a; prev_end=b
    total=mt
    edl_all[str(ln)]={"file":fn,"segments":joins,"mastered_duration":round(total,3),
                      "raw_duration":tr[str(ln)]["duration"],
                      "edit_note":"manual keep ranges from Whisper word anchors + per-second RMS; non-speech/background stretches and tails excluded, quiet script phrases kept"}
    # ffmpeg: trim each seg, pad join gap as silence, concat with 25ms fades
    fc=[]; labels=[]
    for i,(a,b) in enumerate(segs):
        g=joins[i]["join_gap_before"]
        fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"afade=t=in:d=0.025,afade=t=out:st={b-a-0.025:.3f}:d=0.025"
                  + (f",adelay={int(g*1000)}:all=1" if g else "") + f"[s{i}]")
        labels.append(f"[s{i}]")
    fc.append("".join(labels)+f"concat=n={len(segs)}:v=0:a=1[cat]")
    # production chain (pre-loudnorm)
    fc.append("[cat]highpass=f=70,afftdn=nr=10:nf=-42:tn=1,deesser=i=0.35:m=0.5:f=0.5,"
              "equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2.0,"
              "highshelf=f=9000:g=1.5,acompressor=threshold=-26dB:ratio=3:attack=5:release=140:makeup=4dB[dry]")
    fc.append("[dry]asplit=2[d1][d2]")
    fc.append("[1:a]aresample=48000[ir]")
    fc.append("[d2][ir]afir=dry=1:wet=0.55[wet]")
    fc.append("[d1][wet]amix=inputs=2:weights=1 0.16:normalize=0,alimiter=limit=0.89:level=false[pre]")
    pre=os.path.join(OUT,f"mars_line{ln}_pre.wav")
    run(["ffmpeg","-v","error","-y","-i",os.path.join(SRC,fn),"-i",os.path.join(OUT,"cosmic_ir.wav"),
         "-filter_complex",";".join(fc),"-map","[pre]","-ar","48000","-ac","2","-c:a","pcm_s24le",pre])
    meas=loudnorm_measure(pre)
    lnorm=(f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
           f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:"
           f"offset={meas['target_offset']}:linear=true")
    final=os.path.join(OUT,f"mars_line{ln}_mastered.wav")
    run(["ffmpeg","-v","error","-y","-i",pre,"-af",lnorm+",alimiter=limit=0.84:level=false,aresample=48000","-ar","48000","-ac","2",
         "-c:a","pcm_s24le",final])
    m2=loudnorm_measure(final)
    edl_all[str(ln)]["pre_loudnorm"]=meas; edl_all[str(ln)]["final_measure"]=m2
    print(f"L{ln} raw {tr[str(ln)]['duration']:.1f}s -> mastered {total:.2f}s segs={len(segs)} "
          f"final I={m2['input_i']} TP={m2['input_tp']} LRA={m2['input_lra']}",flush=True)

# sequence master: L1..L4 with 1.0s beats, then final loudnorm pass to -14
inputs=[]; fc=[]; labels=[]
for i in range(1,5):
    inputs+=["-i",os.path.join(OUT,f"mars_line{i}_mastered.wav")]
    delay="" if i==1 else ",adelay=1000:all=1"
    fc.append(f"[{i-1}:a]aresample=48000{delay}[q{i}]"); labels.append(f"[q{i}]")
fc.append("".join(labels)+"concat=n=4:v=0:a=1[seq]")
pre=os.path.join(OUT,"mars_promo_sequence_pre.wav")
run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(fc),"-map","[seq]",
     "-ar","48000","-ac","2","-c:a","pcm_s24le",pre])
meas=loudnorm_measure(pre)
lnorm=(f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
       f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:"
       f"offset={meas['target_offset']}:linear=true")
final=os.path.join(OUT,"mars_promo_sequence_mastered.wav")
run(["ffmpeg","-v","error","-y","-i",pre,"-af",lnorm+",alimiter=limit=0.84:level=false,aresample=48000","-ar","48000","-ac","2",
     "-c:a","pcm_s24le",final])
m2=loudnorm_measure(final)
# sequence offsets
off=0.0; offsets={}
for i in range(1,5):
    offsets[str(i)]=round(off,3); off+=edl_all[str(i)]["mastered_duration"]+1.0
edl_all["sequence"]={"offsets":offsets,"duration":round(off-1.0,3),"final_measure":m2,"pre_loudnorm":meas}
print("SEQ",edl_all["sequence"])
json.dump(edl_all,open(os.path.join(BASE,"edl.json"),"w"),indent=1)
