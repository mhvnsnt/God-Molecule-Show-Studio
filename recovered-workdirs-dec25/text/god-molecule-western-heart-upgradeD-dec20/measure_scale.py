import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render_upgradeD as R
def measure(char, clip, t=0.5):
    sk,_=char.skin(clip,t); out={}
    allp=np.concatenate([sp for sp,sn,m in sk])
    out["height_m"]=round(float(np.percentile(allp[:,1],99.9)-np.percentile(allp[:,1],0.1)),3)
    out["bbox_y"]=[round(float(allp[:,1].min()),3),round(float(allp[:,1].max()),3)]
    for sp,sn,m in sk:
        if "Cape" in m["name"] or "Body" in m["name"]:
            ext=sp.max(0)-sp.min(0)
            out[m["name"]]={"extents_m":[round(float(v),3) for v in ext],
                            "y_range":[round(float(sp[:,1].min()),3),round(float(sp[:,1].max()),3)]}
    return out
res={"render_scale_cape":1.0,"render_scale_pantera":1.0,
     "note":"tris_of default scale=1.0 both, identical call in lane B, C2, D; no creative scale change",
     "cape_idle":measure(R.CAPE,"idle_default_masc"),
     "pantera_neutral":measure(R.PAN,"neutral"),
     "pantera_intro":measure(R.PAN,"intro_a")}
print(json.dumps(res,indent=1))
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scale.json"),"w"),indent=1)
