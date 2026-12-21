import json, math, os, hashlib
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
chk("keys 1-6 wired","KEY_1" in main and "KEY_6" in main)
chk("no em dash in show text","\u2014" not in main)
chk("HUD physics line","Beaufort" in main and "fall" in main)
chk("HUD weather strength","strength %d%%" in main)
chk("CC0 tree LODs wired","tree_lod%d.glb" in main and "island_tree_02" in main)
chk("PBR ground wired","grass_ground" in main and "rock_face_03" in main and "_pbr_asset" in main)
chk("pink macro path gone","sqrt(gt.r" not in main)
chk("Kevin approved wired","kevin_dec.glb" in main and "static_v6_approved" in main)
chk("Mars floating + double head","MarsFloatingHead" in main and "MarsBackgroundHeadFeature" in main)
chk("collision gate wired","max_penetration" in main and "capsule_r" in main)
chk("weather strength raised","5600.0" in main and "gust_now" in main)
# fetch manifest MD5s
fm=json.load(open(os.path.join(ROOT,'assets_src/fetch_manifest.json')))
chk("polyhaven fetch all md5 ok", all(m[3] for m in fm), f"{len(fm)} files")
br=json.load(open(os.path.join(ROOT,'build_report.json')))
chk("kevin decimated", br['kevin']['dec_tris']<60000 and br['kevin']['src_verts']==389329)
chk("mars decimated", br['mars']['dec_tris']<50000 and br['mars']['src_verts']==185099)
chk("tree lod tris", br['tree_lod0']['tris']==12858 and br['tree_lod1']['tris']==3177)
tele_path=os.path.join(ROOT,'project/telemetry.json')
if os.path.exists(tele_path):
    t=json.load(open(tele_path))
    if t.get('mode') in ('shots_all','proof_cycle'):
        chk("telemetry penetration zero", t.get('collision_max_penetration_m',1)==0, str(t.get('collision_max_penetration_m')))
        chk("telemetry fft honest false", t.get('fft_executed')==False)
        chk("telemetry gta/nms zero", t.get('gta_nms_files')==0)
fails=[c for c in checks if not c[1]]
print(f"GATE {len(checks)-len(fails)}/{len(checks)} pass")
for n,ok,d in fails: print("FAIL",n,d)
json.dump({"pass":len(checks)-len(fails),"total":len(checks),"fails":[f[0] for f in fails]},
 open(os.path.join(ROOT,'gate_metrics.json'),'w'),indent=1)
