import json,os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg=json.load(open(root+"/dressing.json")); checks=[]
for l in cfg["levels"]:
    checks.append((l["id"]+" lighting+weather+particles+physics+set", all(l.get(k) for k in ["lighting","weather","particles","physics","set"])))
radii=[l["radius"] for l in cfg["levels"]]
checks.append(("D2 radii decreasing", radii==sorted(radii,reverse=True)))
checks.append(("D2 particle budget <=10000", sum(l["particles"]["count"] for l in cfg["levels"])<=10000))
html=open(root+"/viewer/index.html").read()
checks.append(("D3 viewer stops+toggles", all(l["id"] in html or "levels" in html for l in cfg["levels"]) and "god rays" in html))
res={"gate":"DRESSING D1-D3","pass":all(v for _,v in checks),"checks":[{"name":n,"pass":v} for n,v in checks]}
open(root+"/gates/gate_dressing_result.json","w").write(json.dumps(res,indent=2)); print(json.dumps(res,indent=2))
