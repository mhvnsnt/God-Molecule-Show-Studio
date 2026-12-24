import json, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
path, ss, t, gain, outname = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(ss),"-t",str(t),"-i",path,"-ac","1","-ar","16000","-f","f32le","-"])
audio=np.clip(np.frombuffer(raw,dtype=np.float32).copy()*gain,-1,1)
model=WhisperModel("/home/hatch/workspace/god-molecule-wave4d/work/models/turbo-int8",device="cpu",compute_type="int8",cpu_threads=1,local_files_only=True)
print("loaded",flush=True)
segs,info=model.transcribe(audio,language="en",word_timestamps=True,vad_filter=False,beam_size=1,condition_on_previous_text=False)
out={"file":path,"offset":ss,"segments":[]}
for s in segs:
    out["segments"].append({"start":s.start+ss,"end":s.end+ss,"text":s.text,"words":[{"w":w.word,"start":w.start+ss,"end":w.end+ss,"p":w.probability} for w in (s.words or [])]})
    print(f"{s.start+ss:.2f}-{s.end+ss:.2f}",s.text,flush=True)
json.dump(out,open(outname,"w"),indent=1)
print("DONE")
