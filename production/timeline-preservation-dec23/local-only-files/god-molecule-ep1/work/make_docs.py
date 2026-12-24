import json, hashlib, os
base="/home/hatch/workspace/god-molecule-ep1"
cuts=json.load(open(base+"/work/cuts.json"))
text=json.load(open(base+"/work/final_text.json"))
chunks=json.load(open(base+"/work/chunks_base.json"))
words=[]
for k,v in chunks.items():
    for s in v["segments"]:
        for w in s["words"]: words.append(w)
words.sort(key=lambda w:w["start"])
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
timings={"sources":{"lines":"~/workspace/user/files/God_molecule_mats_lines_16_improv_lines_12_38r7.wav (148.16s)",
"back":"~/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav (50.24s)"},
"method":"faster-whisper base int8 CPU word timestamps, whole-file + chunked passes; large-v3-turbo int8 held weights attempted, OOM-killed twice under multi-lane load (partial turbo back-scene segments agreed). Cuts at silence-detected sentence stops, mid-line pauses kept, 0.3-0.45s head/tail room, full word tails. Mastered = HPF70 + afftdn nr=8 + God Voice 2 chain from voice/chains/chains.json + loudnorm I=-14 TP=-1.5.",
"lines":[]}
for c in cuts:
    n=c["name"]
    t=text["back_scene"] if n=="mars_back_scene" else text["lines"][str(int(n[-2:]))]
    ws=[w for w in words if c["start"]-0.2<=w["start"]<=c["end"]+0.2] if "ep1" in n else []
    timings["lines"].append({**c,"text":t,"words_whisper_raw":ws,
      "dry_sha256":sha(c["dry"]),"mastered_sha256":sha(c["mastered"]),
      "rhubarb":f"lines/rhubarb/{n}_rhubarb.json","dialog":f"lines/dialog/{n}.txt"})
json.dump(timings,open(base+"/lines/timings.json","w"),indent=1)
print("timings ok",len(timings["lines"]))
