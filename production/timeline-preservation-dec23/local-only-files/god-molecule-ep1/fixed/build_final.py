import subprocess, os
F=os.path.dirname(__file__); Y=os.path.expanduser("~/workspace/your_files"); U=os.path.expanduser("~/workspace/user/files")
# exact spoken subtitles (owner improv, transcript corrected: guy/mapping/rent/furniture/back), offset title 3s
SUBS=[(3.0,17.2,"Ah, okay... before anyone panics, this is still my face."),
(19.5,33.4,"I used to think consciousness was a room. Turns out the room has different rooms, and the rooms have weather systems."),
(33.8,38.4,"Oh... there's a climate in here."),
(40.6,46.2,"When I open my mouth, I'm not expressing myself."),
(47.8,50.2,"I'm doing construction."),
(53.7,57.6,"Do you see this? It's called infrastructure."),
(62.8,65.6,"This right here..."),
(65.9,68.8,"This is what we call systems."),
(72.3,74.4,"I like to call this over here..."),
(75.9,78.8,"Architecture. Yes."),
(82.8,87.2,"Also, I might have swallowed a guy named Kevin in 2019."),
(89.3,91.2,"We're still mapping that district."),
(92.8,95.2,"He's the mayor of that area."),
(95.9,97.4,"He owns it."),
(102.1,105.6,"Yeah, that happens sometimes."),
(105.6,111.2,"This used to be a thought."),
(113.9,117.2,"We're over occupancy."),
(121.5,126.2,"If I'm the dreamer, the rent is still due."),
(126.2,128.8,"It's time to pay the price."),
(128.9,134.6,"Stop looking at me like that... you're furniture."),
(135.5,142.6,"Kevin... chill out."),
(143.0,149.0,"This is God Molecule."),
(153.5,156.2,"Oh shit, my fucking back."),
(157.0,159.2,"Oh God..."),
(162.3,164.8,"Hold up... we forgot..."),
(166.4,168.4,"I don't have a back?"),
(169.0,176.4,"And I am God... fuck, why does it feel like I have a fucking back?"),
(177.2,181.4,"Never feels like anyone else has my back."),
(186.5,189.3,"God damn it... it sucks.")]
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
def write_ass(path,cards):
 L=["[Script Info]","ScriptType: v4.00+","PlayResX: 854","PlayResY: 480","","[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
 "Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26",
 "Style: Title,DejaVu Sans,64,&H00FFE6BE,&H00000000,&H00000000,-1,1,3,2,5,20,20,0",
 "Style: Card,DejaVu Sans,26,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,7,36,20,36",
 "","[Events]","Format: Layer, Start, End, Style, Text",
 f"Dialogue: 0,{ts(0.3)},{ts(2.9)},Title,{{\\pos(427,220)}}God Molecule"]
 for a,b,t in SUBS: L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{t}")
 if cards:
  for a,b,t in [(19,27,"The Room"),(82,90,"Kevin's District"),(102,110,"The Thought"),(151,159,"The Back")]:
   L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Card,{t}")
 open(path,"w").write("\n".join(L)+"\n")
# God Voice 2 chain: dry front EQ/comp, octave-down layer, formant-ish pitch layer, slap+dotted delay, hall/cave echo, parallel saturation, stereo wet
VOX=("[1:a][2:a]concat=n=2:v=0:a=1,adelay=3000|3000,apad=whole_dur=189.4[raw];"
"[raw]aresample=48000,highpass=f=70,lowpass=f=12000,equalizer=f=250:width_type=o:width=1:g=-2,equalizer=f=3500:width_type=o:width=1:g=2,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,asplit=5[dry][oct][form][del][rev];"
"[oct]asetrate=24000,aresample=48000,lowpass=f=900,volume=0.16[octo];"
"[form]asetrate=38000,aresample=48000,lowpass=f=2500,volume=0.10[formo];"
"[del]aecho=0.8:0.5:140|420:0.22|0.14,volume=0.5[delo];"
"[rev]aecho=0.8:0.6:90|210|480|900:0.28|0.20|0.13|0.07,lowpass=f=4500,volume=0.55[revo];"
"[dry][octo][formo][delo][revo]amix=inputs=5:normalize=0,alimiter=limit=0.89[vox];"
"[3:a]aresample=48000,volume=0.07,atrim=0:189.4,afade=t=in:st=0:d=2,afade=t=out:st=185:d=4[mus];"
"[vox][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
def build(cards,out):
 ass=os.path.join(F,"cards.ass" if cards else "clean.ass"); write_ass(ass,cards)
 cmd=["ffmpeg","-y","-v","error","-i",os.path.join(F,"video_new.mp4"),
  "-i",os.path.join(U,"God_molecule_mats_lines_16_improv_lines_12_38r7.wav"),
  "-ss","12","-i",os.path.join(U,"oh_God_my_back_mars_line_1_11_i5cx.wav"),
  "-stream_loop","-1","-i",os.path.expanduser("~/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"),
  "-filter_complex",f"[0:v]ass={ass}[vout];"+VOX,
  "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","-b:a","192k","-t","189.4",out]
 print(out,flush=True); subprocess.run(cmd,check=True)
build(False,f"{Y}/god-molecule-ep1-fixed-clean-dec19.mp4")
build(True,f"{Y}/god-molecule-ep1-fixed-cards-dec19.mp4")
print("DONE")
