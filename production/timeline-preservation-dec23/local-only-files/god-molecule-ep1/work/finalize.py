import json, os, subprocess
base="/home/hatch/workspace/god-molecule-ep1/lines"
lines={
1:"Ah, okay.",2:"Okay. Before anyone panics, this is still my face.",
3:"I used to think consciousness was a room. Turns out the room has different rooms, and the rooms have weather systems.",
4:"Oh, there's a climate in here.",
5:"When I open my mouth, I'm not expressing myself. I'm doing construction.",
6:"Do you see this? It's called infrastructure.",
7:"This right here, this is what we call systems. I like to call this over here, architecture. Yes.",
8:"Also, I might have swallowed a god named Kevin in 2019. We're still mapping out that district.",
9:"He's the mayor of that area. He owns it.",
10:"Yeah, that happens sometimes.",11:"This used to be a thought.",12:"We're over occupancy.",
13:"If I'm the dreamer, the rent is still due.",14:"It's time to pay the price.",
15:"Stop looking at me like that. You're furniture.",16:"Hey, Kevin. Chill out.",17:"This is God Molecule."}
back="Oh shit, my fucking back. Oh God, I forgot I don't have a back. And I am God. Fuck. Why does it feel like I have a fucking back? It never feels like anyone else has my back. God damn it, it sucks."
os.makedirs(base+"/dialog",exist_ok=True); os.makedirs(base+"/rhubarb",exist_ok=True)
jobs=[(f"mars_ep1_line{n:02d}",t) for n,t in lines.items()]+[("mars_back_scene",back)]
for name,text in jobs:
    open(f"{base}/dialog/{name}.txt","w").write(text+"\n")
json.dump({"lines":{str(k):v for k,v in lines.items()},"back_scene":back},open("/home/hatch/workspace/god-molecule-ep1/work/final_text.json","w"),indent=1)
RH="/home/hatch/workspace/god-molecule-wave4d/work/rhubarb/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
for name,text in jobs:
    out=f"{base}/rhubarb/{name}_rhubarb.json"
    if os.path.exists(out) and os.path.getsize(out)>100:
        print("skip",name,flush=True); continue
    mono=f"/tmp/{name}_mono.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{base}/{name}.wav","-ac","1","-ar","16000",mono],check=True)
    subprocess.run([RH,"-f","json","-d",f"{base}/dialog/{name}.txt","-o",out,mono],check=True,capture_output=True,text=True)
    print("rhubarb",name,flush=True)
print("DONE")
