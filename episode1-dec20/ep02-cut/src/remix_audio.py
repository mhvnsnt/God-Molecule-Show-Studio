import json, os, subprocess
D=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work")
Y=os.path.expanduser("~/workspace/your_files")
tl=json.load(open(f"{D}/timeline.json")); starts=tl["starts"]; TOTAL=tl["total"]
MUSIC=os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3")
kevin=[(7,"K2-01"),(9,"K2-02"),(11,"K2-03"),(13,"K2-04"),(16,"K2-05")]
bells=[starts[1]+0.5, starts[3]+6.9, starts[17]+5.8, starts[18]+3.8]
inputs=["-i",MUSIC]
fc=[f"[0:a]atrim=0:{TOTAL},aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st={TOTAL-2}:d=2[music]"]
labels=["[music]"]; idx=1
for seg,name in kevin:
    inputs+=["-i",f"{D}/voice/{name}.wav"]; delay=int((starts[seg]+0.4)*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume=1.15[v{idx}]"); labels.append(f"[v{idx}]"); idx+=1
for b in bells:
    inputs+=["-i",f"{D}/sfx/bell.wav"]; delay=int(b*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume=0.5[s{idx}]"); labels.append(f"[s{idx}]"); idx+=1
for seg,name,vol in [(5,"portal",0.55),(6,"growl",0.6)]:
    inputs+=["-i",f"{D}/sfx/{name}.wav"]; delay=int((starts[seg]+(0.2 if name=="portal" else 2.2))*1000)
    fc.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay},volume={vol}[s{idx}]"); labels.append(f"[s{idx}]"); idx+=1
inputs+=["-stream_loop","-1","-i",f"{D}/sfx/wind.wav"]
fc.append(f"[{idx}:a]atrim=0:{TOTAL},aresample=48000,volume=0.10,afade=t=in:st=0:d=1,afade=t=out:st={TOTAL-1.5}:d=1.5[wind]"); labels.append("[wind]")
fc.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(fc),
 "-map","[a]","-t",str(TOTAL),"-c:a","aac","-b:a","160k",f"{D}/ep02-audio.m4a"],check=True)
print("audio done")
# mux into clean (video copy), then cards
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4",
 "-i",f"{D}/ep02-audio.m4a","-map","0:v","-map","1:a","-c","copy","-movflags","+faststart",
 "-t",str(TOTAL),f"{D}/clean-final.mp4"],check=True)
os.replace(f"{D}/clean-final.mp4",f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-t","3","-i",f"{D}/card-open.png",
 "-i",f"{Y}/god-molecule-ep02-cut-dec21-clean.mp4","-loop","1","-t","4","-i",f"{D}/card-close.png",
 "-filter_complex","[0:v]fps=24,format=yuv420p[v0];[1:v]fps=24,format=yuv420p[v1];[2:v]fps=24,format=yuv420p[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v];[1:a]adelay=3000|3000,apad,atrim=0:79[a]",
 "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",
 "-r","24","-c:a","aac","-b:a","160k","-movflags","+faststart",
 f"{Y}/god-molecule-ep02-cut-dec21-cards.mp4"],check=True)
print("mux done")
