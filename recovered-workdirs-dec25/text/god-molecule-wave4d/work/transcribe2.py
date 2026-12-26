import json, os, time, subprocess, re
import numpy as np
from faster_whisper import WhisperModel
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
FILES={1:"let_me_show_u_line_1_0_cqkl.wav",2:"darkest_fears_line_2_2_dn0t.wav",3:"the_molecule_line_3_1_eqwm.wav",4:"you_are_real_line_4_3_shee.wav"}
SRC=os.path.expanduser("~/workspace/user/files")

def load_norm(path):
    # loudness-lift for ASR: HPF + compressor + loudnorm-ish gain, 16k mono float
    r=subprocess.run(["ffmpeg","-v","error","-i",path,"-af",
      "highpass=f=70,acompressor=threshold=-38dB:ratio=4:attack=5:release=150:makeup=18dB,alimiter=limit=0.95,volume=6dB",
      "-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32).copy()

def speech_chunks(audio,sr=16000):
    # energy VAD: 30ms frames, threshold adaptive
    fr=int(sr*0.03); n=len(audio)//fr
    rms=np.sqrt((audio[:n*fr].reshape(n,fr)**2).mean(axis=1)+1e-12)
    db=20*np.log10(rms+1e-9)
    thr=-44.0  # raw noise floor ~-60dB, speech RMS -40..-25dB
    active=db>thr
    # merge gaps <0.7s, drop <0.25s, pad 0.25
    chunks=[]; i=0
    idx=np.where(active)[0]
    if len(idx)==0: return [(0,len(audio)/sr)]
    start=prev=idx[0]
    for j in idx[1:]:
        if (j-prev)*0.03>0.7:
            chunks.append((start,prev)); start=j
        prev=j
    chunks.append((start,prev))
    out=[]
    for a,b in chunks:
        if (b-a)*0.03<0.2: continue
        out.append((max(0,a*0.03-0.25),min(len(audio)/sr,(b+1)*0.03+0.3)))
    return out

t0=time.time()
model=WhisperModel(os.path.join(BASE,"models/turbo-int8"),device="cpu",compute_type="int8",cpu_threads=4)
print("model loaded",round(time.time()-t0,1),flush=True)
out={}
for ln,fn in FILES.items():
    t=time.time(); audio=load_norm(os.path.join(SRC,fn)); dur=len(audio)/16000
    r=subprocess.run(["ffmpeg","-v","error","-i",os.path.join(SRC,fn),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
    raw=np.frombuffer(r.stdout,dtype=np.float32).copy()
    chunks=speech_chunks(raw)
    print(f"L{ln} dur={dur:.1f} chunks={[(round(a,1),round(b,1)) for a,b in chunks]}",flush=True)
    seglist=[]
    for a,b in chunks:
        seg_audio=audio[int(a*16000):int(b*16000)]
        segs,info=model.transcribe(seg_audio,language="en",beam_size=5,word_timestamps=True,
            vad_filter=False,condition_on_previous_text=False,temperature=0.0,
            no_speech_threshold=0.6,log_prob_threshold=-1.0)
        for s in segs:
            if not s.text.strip(): continue
            seglist.append({"start":round(a+s.start,3),"end":round(a+s.end,3),"text":s.text.strip(),
              "words":[{"w":w.word.strip(),"start":round(a+w.start,3),"end":round(a+w.end,3),"p":round(w.probability,3)} for w in (s.words or [])]})
            print(ln,seglist[-1]["start"],seglist[-1]["end"],seglist[-1]["text"],flush=True)
    out[str(ln)]={"file":fn,"duration":round(dur,3),"chunks":chunks,"segments":seglist,"seconds":round(time.time()-t,1)}
    print(f"L{ln} done {time.time()-t:.1f}s",flush=True)
json.dump({"model":"Whisper large-v3-turbo, faster-whisper/CTranslate2 int8 (Zoont/faster-whisper-large-v3-turbo-int8-ct2), CPU, beam5, word timestamps, loudness-lifted VAD chunks",
 "lines":out},open(os.path.join(BASE,"transcript_raw.json"),"w"),indent=1)
print("ALL",round(time.time()-t0,1))
