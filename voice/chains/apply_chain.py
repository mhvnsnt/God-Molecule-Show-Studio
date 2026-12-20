#!/usr/bin/env python3
"""Apply a named God Molecule vocal chain. Usage: apply_chain.py CHAIN in.wav out.wav"""
import json, subprocess, sys, pathlib
here=pathlib.Path(__file__).parent
chains=json.loads((here/"chains.json").read_text())["chains"]
name,src,dst=sys.argv[1],sys.argv[2],sys.argv[3]
graph=chains[name]["ffmpeg"]
subprocess.run(["ffmpeg","-y","-v","error","-i",src,"-filter_complex",graph,"-map","[out]","-ar","48000",dst],check=True)
print(name,src,"->",dst)
