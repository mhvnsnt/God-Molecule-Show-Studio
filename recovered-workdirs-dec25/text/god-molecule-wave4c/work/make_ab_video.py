#!/usr/bin/env python3
"""Build candidate A/B video: labelled cards + waveform, each take in order.
1 Kevin Kokoro am_michael APPROVED LOCKED, 2 Kevin Chatterbox Nano CANDIDATE,
3 Mars Kokoro am_fenrir provisional, 4 Mars Chatterbox Nano CANDIDATE."""
import subprocess, pathlib
W = pathlib.Path.home()/"workspace/god-molecule-wave4c/work"
R = pathlib.Path.home()/"workspace/god-molecule-wave4c/repo"
takes = [
 ("1  KEVIN - Kokoro am_michael 0.95  APPROVED LOCKED", R/"voice/ab/kevin_kokoro_am_michael.wav", "0x1a2b1a"),
 ("2  KEVIN - Kokoro am_puck  CANDIDATE ONLY", R/"voice/ab/kevin_kokoro_am_puck.wav", "0x2b1a1a"),
 ("3  MARS Kokoro am_fenrir SUPERSEDED", R/"voice/ab/mars_kokoro_am_fenrir.wav", "0x1a1a2b"),
]
segs = []
for i, (label, wav, bg) in enumerate(takes):
    out = W/f"ab_seg{i}.mp4"
    vf = (f"[0:a]showwaves=s=960x300:mode=line:colors=white,pad=960:540:0:120:color={bg}[wv];"
          f"[wv]drawtext=text='{label}':fontsize=30:fontcolor=white:x=(w-text_w)/2:y=40,"
          f"drawtext=text='God Molecule voice candidate A/B - Dec 19 wave4c':fontsize=20:fontcolor=0xaaaaaa:x=(w-text_w)/2:y=490[v]")
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-filter_complex",vf,
                    "-map","[v]","-map","0:a","-c:v","libx264","-pix_fmt","yuv420p","-r","24",
                    "-c:a","aac","-shortest",str(out)], check=True)
    segs.append(out); print(out)
lst = W/"ab_list.txt"; lst.write_text("".join(f"file '{s}'\n" for s in segs))
final = W/"god-molecule-wave4c-voice-ab-chatterbox.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),
                "-c","copy",str(final)], check=True)
print(final)
