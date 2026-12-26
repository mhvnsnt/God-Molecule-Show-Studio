import json, os, time, subprocess
import numpy as np
from faster_whisper import WhisperModel
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
FILES={1:"let_me_show_u_line_1_0_cqkl.wav",2:"darkest_fears_line_2_2_dn0t.wav",3:"the_molecule_line_3_1_eqwm.wav",4:"you_are_real_line_4_3_shee.wav"}
SRC=os.path.expanduser("~/workspace/user/files")
def load_norm(path):
    r=subprocess.run(["ffmpeg","-v","error","-i",path,"-af",
      "highpass=f=70,acompressor=threshold=-38dB:ratio=4:attack=5:release=150:makeup=18dB,alimiter=limit=0.95,volume=6dB",
      "-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32).copy()
t0=time.time()
model=WhisperModel(os.path.join(BASE,"models/turbo-int8"),device="cpu",compute_type="int8",cpu_threads=6)
print("model loaded",round(time.time()-t0,1),flush=True)
out={}
for ln,fn in FILES.items():
    t=time.time(); audio=load_norm(os.path.join(SRC,fn))
    segs,info=model.transcribe(audio,language="en",beam_size=5,word_timestamps=True,
        vad_filter=True,vad_parameters={"min_silence_duration_ms":500,"speech_pad_ms":250,"threshold":0.45},
        condition_on_previous_text=False,temperature=0.0,no_speech_threshold=0.6)
    seglist=[]
    for s in segs:
        if not s.text.strip(): continue
        seglist.append({"start":round(s.start,3),"end":round(s.end,3),"text":s.text.strip(),
          "avg_logprob":round(s.avg_logprob,3),"no_speech_prob":round(s.no_speech_prob,3),
          "words":[{"w":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3),"p":round(w.probability,3)} for w in (s.words or [])]})
        print(ln,seglist[-1]["start"],seglist[-1]["end"],seglist[-1]["text"],flush=True)
    out[str(ln)]={"file":fn,"duration":round(len(audio)/16000,3),"segments":seglist,"seconds":round(time.time()-t,1)}
    print(f"L{ln} done {time.time()-t:.1f}s",flush=True)
    json.dump({"model":"Whisper large-v3-turbo, faster-whisper/CTranslate2 int8 (Zoont/faster-whisper-large-v3-turbo-int8-ct2), CPU beam5 word-timestamps, Silero VAD, loudness-lifted input","lines":out},
      open(os.path.join(BASE,"transcript_raw.json"),"w"),indent=1)
print("ALL",round(time.time()-t0,1))
