#!/usr/bin/env python3
import numpy as np, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; D=ROOT/"out/data"; R=ROOT/"out/raw"; R.mkdir(parents=True,exist_ok=True)
meta=json.load(open(D/"planets_meta.json"))
for m in meta:
 s=m["seed"]; z=np.load(D/f"planet_{s}.npz")
 def w(name,arr): arr.astype(np.float32).tofile(R/f"p{s}_{name}.raw")
 w("alb",z["alb"]);w("height",z["height"]);w("water",z["water"]);w("cloud",z["cloud"])
 w("pal",z["pal"].reshape(-1));w("sh",z["sh"]);w("salb",z["salb"]);w("shadow",z["shadow"]);w("ao",z["ao"])
 w("detD",z["det_diff"]);w("detN",z["det_nor"]);w("detR",z["det_rough"][...,0]);w("detDisp",z["det_disp"][...,0]);w("fauna",z["fauna"])
 w("sprite",z["sprite"].astype(np.float32)/255);w("sprite2",z["sprite2"].astype(np.float32)/255)
 w("inst",z["inst"]);w("rocks",z["rocks"])
 np.array([float(z["sea"]),float(z["sea_h"]),float(z["ring"]),len(z["inst"])],np.float32).tofile(R/f"p{s}_meta.raw")
 print(s,"ok")
z=np.load(D/"splats.npz")
np.array([len(z["pos"])],np.float32).tofile(R/"splat_meta.raw")
for k in ["pos","col","scale","quat","opa"]: z[k].astype(np.float32).tofile(R/f"splat_{k}.raw")
z["level"].astype(np.uint8).tofile(R/"splat_level.raw")
print("splats",len(z["pos"]))
