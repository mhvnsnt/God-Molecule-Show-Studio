import json,os,subprocess,time
import numpy as np
from faster_whisper import WhisperModel
def load(p):
 r=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
 return np.frombuffer(r.stdout,dtype=np.float32).copy()
m=WhisperModel(os.path.expanduser("~/workspace/god-molecule-wave4d/work/models/turbo-int8"),device="cpu",compute_type="int8",cpu_threads=4)
segs,info=m.transcribe(load("mars_layers_raw.wav"),language="en",beam_size=5,word_timestamps=True,vad_filter=False,temperature=0.0)
out=[]
for s in segs:
 out.append({"start":round(s.start,3),"end":round(s.end,3),"text":s.text.strip(),"words":[{"w":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3)} for w in (s.words or [])]})
 print(out[-1])
json.dump({"model":"Whisper large-v3-turbo int8","file":"becomes_real_6_29d7.wav","segments":out},open("transcript_layers.json","w"),indent=1)
