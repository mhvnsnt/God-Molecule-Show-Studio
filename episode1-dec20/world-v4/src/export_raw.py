#!/usr/bin/env python3
import numpy as np, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
try:
 from planet_physics import physics_for
except Exception as e:
 print("planet_physics unavailable, earthlike defaults",e); physics_for=None
PHYS_ORDER=["g_rel","wind_ms","wind_dir_rad","wave_amp_m","wave_len_m","wave_omega",
 "whitecap_fraction","precip_type_code","precip_fall_ms","precip_rate","fog_extinction",
 "cloud_drift_ms","flora_sway_hz","fauna_stride_hz","bird_flap_hz","rayleigh_rel",
 "scale_height_km","air_density","beaufort","gust_factor"]
PHYS_DEFAULT=dict(g_rel=1,wind_ms=6,wind_dir_rad=0.6,wave_amp_m=0.5,wave_len_m=18,
 wave_omega=1.8,whitecap_fraction=0.01,precip_type_code=0,precip_fall_ms=9,precip_rate=4,
 fog_extinction=0.002,cloud_drift_ms=5,flora_sway_hz=0.3,fauna_stride_hz=0.8,
 bird_flap_hz=2.2,rayleigh_rel=1,scale_height_km=8.5,air_density=1.2,beaufort=4,gust_factor=0.4)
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
 phys=dict(PHYS_DEFAULT)
 if physics_for:
  got=physics_for(s)
  for k in PHYS_ORDER:
   if k in got: phys[k]=float(got[k])
 np.array([phys[k] for k in PHYS_ORDER],np.float32).tofile(R/f"p{s}_phys.raw")
 print(s,"phys",{k:round(phys[k],3) for k in PHYS_ORDER})
 print(s,"ok")
z=np.load(D/"splats.npz")
np.array([len(z["pos"])],np.float32).tofile(R/"splat_meta.raw")
for k in ["pos","col","scale","quat","opa"]: z[k].astype(np.float32).tofile(R/f"splat_{k}.raw")
z["level"].astype(np.uint8).tofile(R/"splat_level.raw")
print("splats",len(z["pos"]))
