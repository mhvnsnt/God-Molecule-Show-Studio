import json, math
reg=json.load(open('/home/hatch/workspace/god-molecule-world-v4-dec21/src/planet_physics.json'))
pre=json.load(open('/home/hatch/workspace/god-molecule-godot-physics-dec21/project/planet_presets.json'))
checks=[]
def chk(name,ok,detail=""): checks.append((name,bool(ok),detail))
chk("six presets",len(pre)==6)
for p in pre:
    v=reg[str(p['seed'])]; d=v['derived']
    for k,src in [('gravity_ms2',v),('wind_ms',v),('precip_fall_ms',d),('wave_hs_m',d),('wave_period_s',d),('g_rel',d),('flora_sway_hz',d),('bird_flap_hz',d),('cloud_drift_ms',d),('fog_extinction_per_m',d)]:
        chk(f"{p['name']} {k} matches registry", math.isclose(p[k],src[k],rel_tol=1e-9), f"{p[k]} vs {src[k]}")
    chk(f"{p['name']} gerstner 4 comps", len(p['gerstner'])==4)
    chk(f"{p['name']} precip type", p['precip_type']==v['precip_type'])
main=open('/home/hatch/workspace/god-molecule-godot-physics-dec21/project/main.gd').read()
chk("keys 1-6 wired","KEY_1" in main and "KEY_6" in main)
chk("no em dash in show text","\u2014" not in main)
chk("HUD physics line","Beaufort" in main and "fall" in main)
fails=[c for c in checks if not c[1]]
print(f"GATE {len(checks)-len(fails)}/{len(checks)} pass")
for n,ok,d in fails: print("FAIL",n,d)
json.dump({"pass":len(checks)-len(fails),"total":len(checks),"fails":[f[0] for f in fails]},
 open('/home/hatch/workspace/god-molecule-godot-physics-dec21/gate_metrics.json','w'),indent=1)
