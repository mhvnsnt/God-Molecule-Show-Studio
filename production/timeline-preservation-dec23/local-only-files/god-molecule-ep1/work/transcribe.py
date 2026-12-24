import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
def load(path):
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",path,"-ac","1","-ar","16000","-f","f32le","-"])
    return np.frombuffer(raw, dtype=np.float32).copy()
model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=1, local_files_only=True, num_workers=1)
for name, path in [("back","/home/hatch/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav"),
                   ("lines","/home/hatch/workspace/user/files/God_molecule_mats_lines_16_improv_lines_12_38r7.wav")]:
    audio = load(path)
    segs, info = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
    out={"file":path,"duration":len(audio)/16000,"segments":[]}
    for s in segs:
        out["segments"].append({"start":s.start,"end":s.end,"text":s.text,
          "words":[{"w":w.word,"start":w.start,"end":w.end,"p":w.probability} for w in (s.words or [])]})
        print(name, f"{s.start:.2f}-{s.end:.2f}", s.text, flush=True)
    json.dump(out, open(f"/home/hatch/workspace/god-molecule-ep1/work/{name}_base.json","w"), indent=1)
print("DONE")
