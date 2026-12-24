import subprocess, os, json
L="/home/hatch/workspace/user/files/God_molecule_mats_lines_16_improv_lines_12_38r7.wav"
B="/home/hatch/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav"
base="/home/hatch/workspace/god-molecule-ep1/lines"
os.makedirs(base+"/mastered",exist_ok=True)
cuts=[(1,L,0.69,2.69),(2,L,4.17,14.53),(3,L,15.62,31.33),(4,L,33.83,35.89),(5,L,38.00,48.07),
(6,L,51.76,57.52),(7,L,60.71,76.51),(8,L,79.60,88.88),(9,L,90.29,94.46),(10,L,98.63,103.24),
(11,L,104.73,108.75),(12,L,111.46,115.25),(13,L,118.59,123.38),(14,L,123.92,126.51),
(15,L,128.44,132.53),(16,L,136.48,140.28),(17,L,142.52,146.67)]
chain=("[0:a]highpass=f=70,afftdn=nr=8:nf=-25,aresample=48000,asplit=6[dry][oct][form][slap][hall][sat];"
"[oct]rubberband=pitch=0.5,lowpass=f=900,volume=0.16[octo];"
"[form]rubberband=pitch=0.84,lowpass=f=5000,volume=0.10[formo];"
"[slap]aecho=0.85:0.5:95|375|750:0.22|0.16|0.08,lowpass=f=7000,volume=0.55[slapo];"
"[hall]adelay=55|55,aecho=0.8:0.6:210|430|860|1400:0.32|0.24|0.15|0.08,lowpass=f=6000,extrastereo=m=1.6,volume=0.34[hallo];"
"[sat]asoftclip=type=tanh,lowpass=f=4500,volume=0.12[sato];"
"[dry][octo][formo][slapo][hallo][sato]amix=inputs=6:normalize=0,"
"acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180,alimiter=limit=0.89,"
"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
def run(cmd): subprocess.run(cmd,check=True,capture_output=True,text=True)
meta=[]
jobs=[(f"mars_ep1_line{n:02d}",src,s,e) for n,src,s,e in cuts]+[("mars_back_scene",B,0.80,48.10)]
for name,src,s,e in jobs:
    dry=f"{base}/{name}.wav"; mast=f"{base}/mastered/{name}_godvoice2.wav"
    run(["ffmpeg","-v","error","-y","-ss",str(s),"-to",str(e),"-i",src,"-af","afade=t=in:st=0:d=0.02,afade=t=out:st=%.3f:d=0.08"%(e-s-0.08),"-ar","48000","-c:a","pcm_s24le",dry])
    run(["ffmpeg","-v","error","-y","-i",dry,"-filter_complex",chain,"-map","[out]","-ar","48000","-c:a","pcm_s24le",mast])
    meta.append({"name":name,"source":src,"start":s,"end":e,"duration":round(e-s,3),"dry":dry,"mastered":mast})
    print(name,s,e,round(e-s,2),flush=True)
json.dump(meta,open("/home/hatch/workspace/god-molecule-ep1/work/cuts.json","w"),indent=1)
print("DONE")
