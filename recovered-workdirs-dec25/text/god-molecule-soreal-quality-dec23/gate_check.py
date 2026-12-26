import json, math, os
ROOT=os.path.dirname(os.path.abspath(__file__))
reg=json.load(open('/home/hatch/workspace/god-molecule-world-v4-dec21/src/planet_physics.json'))
pre=json.load(open(os.path.join(ROOT,'project/planet_presets.json')))
checks=[]
def chk(name,ok,detail=""): checks.append((name,bool(ok),detail))
chk("six presets",len(pre)==6)
for p in pre:
    v=reg[str(p['seed'])]; d=v['derived']
    for k,src in [('gravity_ms2',v),('wind_ms',v),('precip_fall_ms',d),('wave_hs_m',d),('wave_period_s',d),('g_rel',d),('flora_sway_hz',d),('bird_flap_hz',d),('cloud_drift_ms',d),('fog_extinction_per_m',d)]:
        chk(f"{p['name']} {k} matches registry", math.isclose(p[k],src[k],rel_tol=1e-9), f"{p[k]} vs {src[k]}")
    chk(f"{p['name']} gerstner 4 comps", len(p['gerstner'])==4)
    chk(f"{p['name']} precip type", p['precip_type']==v['precip_type'])
main=open(os.path.join(ROOT,'project/main.gd')).read()
water=open(os.path.join(ROOT,'project/water_fallback.gdshader')).read()
chk("keys 1-6 wired","KEY_1" in main and "KEY_6" in main)
chk("no em dash in show text","\u2014" not in main)
chk("HUD physics + streaming line","Beaufort" in main and "chunks %d/%d active" in main)
chk("clustered forest scatter","centres" in main and "randfn" in main and "spacing" in main)
chk("forest caps 24/170/520","caps := [24, 170, 520]" in main)
chk("LOD2 wired","LOD_TRIS := [12858, 3177, 276]" in main)
chk("chunk streaming telemetry","_update_streaming" in main and "tris_culled" in main and "visibility_range_end" in main)
chk("grass-forward ground","auto_slope\", 3.4" in main and "set_texture_asset(1, grass_asset)" in main)
chk("storm front + mist","_build_storm" in main and "storm_puffs" in main and "mist_puffs" in main)
chk("storm honest label","not_true_volumetric" in main)
chk("biome transition","_lerp_visual" in main and "biome_t" in main)
chk("water fresnel sky reflection","sky_color" in water and "fres" in water)
chk("water sun glint + detail normal","glint" in water and "vnoise" in water)
chk("water crest + shore foam","crest_foam" in water and "shore_foam" in water)
chk("characters untouched wiring","kevin_dec.glb" in main and "MarsBackgroundHeadFeature" in main)
chk("planet colors registry in project", __import__("os").path.exists(os.path.join(ROOT,"project/planet_colors_registry.json")))
chk("planet colors noncanonical label","NONCANONICAL INTENTIONAL" in main)
chk("planet colors key C toggle","KEY_C" in main and "_apply_planet_colors" in main)
chk("foreground framing trees","GM_FOREGROUND" in main and "fg_spots" in main)
lod2=json.load(open(os.path.join(ROOT,'lod2_report.json')))
chk("lod2 tris 276",lod2['tree_lod2_tris']==276)
chk("lod2 glb exists",os.path.getsize(os.path.join(ROOT,'project/assets/island_tree_02/tree_lod2.glb'))>10000)
tele_path=os.path.join(ROOT,'project/telemetry.json')
if os.path.exists(tele_path):
    t=json.load(open(tele_path))
    if t.get('mode') in ('shots_all','proof_cycle') and 'tree_counts' in t:
        tc=t['tree_counts']; total=tc['near']+tc['mid']+tc['far']
        chk("telemetry forest denser than 120",total>400,str(tc))
        chk("telemetry streaming present",t.get('streaming',{}).get('chunks_total',0)>5,str(t.get('streaming')))
        chk("telemetry penetration zero",t.get('collision_max_penetration_m',1)==0)
        chk("telemetry fft honest false",t.get('fft_executed')==False)
        chk("telemetry gta/nms zero",t.get('gta_nms_files')==0)

# --- Dec23 So Real quality wave checks ---
import hashlib
main2=main
chk("hdri sky shader wired","sky_hdri.gdshader" in main2 and "sky_hdri_2k.hdr" in main2)
chk("hdri file md5",hashlib.md5(open(os.path.join(ROOT,"project/assets/sky_hdri_2k.hdr"),"rb").read()).hexdigest()=="2eba3a4d7eeb23cbfbeca364c97e7980")
chk("reflection source sky","REFLECTION_SOURCE_SKY" in main2)
chk("grade saturation 1.22","adjustment_saturation = 1.22" in main2)
chk("props scatter wired","_build_props" in main2 and "fern_02_dec.glb" in main2 and "rock_moss_set_01_dec.glb" in main2)
chk("leaves wired no square cards","_build_leaves" in main2 and "grass_cards=0" in main2)
chk("cloud sun dimming","sun_base * dim" in main2)
chk("ground detail uv up",'"grass_ground", 0.22' in main2)
chk("default regular","color_mode := false" in main2)
for slug in ["fern_02_dec.glb","grass_medium_01_dec.glb","rock_moss_set_01_dec.glb","dead_tree_trunk_02_dec.glb"]:
    chk(f"prop glb {slug}",os.path.getsize(os.path.join(ROOT,"project/assets",slug))>10000)
dec=json.load(open(os.path.join(ROOT,"decimate_report.json")))
chk("decimate fern 1556",dec["fern_02"]["tris_after"]==1556)
chk("decimate grass 1966",dec["grass_medium_01"]["tris_after"]==1966)
if os.path.exists(tele_path):
    t=json.load(open(tele_path))
    if "props" in t:
        chk("telemetry props 263",sum(t["props"].values())==263,str(t["props"]))
        chk("telemetry prop tris",t["prop_tris"]==703006)
        chk("telemetry prop clearance >5m",t["prop_min_clearance_m"]>5,str(t["prop_min_clearance_m"]))
        chk("telemetry leaves 36",t["leaves"]==36)
        chk("telemetry regular default",t["planet_color_default_mode"]=="regular")

fails=[c for c in checks if not c[1]]
print(f"GATE {len(checks)-len(fails)}/{len(checks)} pass")
for n,ok,d in fails: print("FAIL",n,d)
json.dump({"pass":len(checks)-len(fails),"total":len(checks),"fails":[f[0] for f in fails]},
 open(os.path.join(ROOT,'gate_metrics.json'),'w'),indent=1)
