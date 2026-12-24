import json,pathlib,re
ROOT=pathlib.Path.home()/"workspace/god-molecule-procedural-fix-dec23"
tel=json.loads((ROOT/"proof/movie/telemetry_proof.json").read_text())
main=(ROOT/"project/main.gd").read_text()
frames=len(list((ROOT/"proof/movie").glob("frame_*.png")))
checks={
 "hud_off_in_proof": tel.get("hud_visible_in_proof") is False,
 "shafts_deleted": tel.get("shafts")==0,
 "no_boxmesh_in_code": "BoxMesh" not in main,
 "no_ball_herd_code": "_ball(" not in main,
 "tree_species>=5": len(tel.get("trees",{}))>=5,
 "plant_kinds>=7": len(tel.get("props",{}))>=7,
 "grazer_species>=14": len(tel.get("grazer_species",[]))>=14,
 "birds_18": tel.get("birds")==18,
 "mist_puffs>=60": tel.get("mists",0)>=60,
 "npcs_4": tel.get("npc_background")==4,
 "fft_honest_false": tel.get("fft_executed") is False,
 "gta_nms_zero": tel.get("gta_nms_files")==0,
 "palette_default_regular": tel.get("planet_color_default_mode")=="regular",
 "proof_frames>=200": frames>=200,
}
gate={"pass":sum(checks.values()),"total":len(checks),"checks":checks,"frames":frames,
 "trees":tel.get("trees"),"props":tel.get("props"),"draw_calls":tel.get("draw_calls"),"primitives":tel.get("primitives")}
(ROOT/"proof/gate_metrics.json").write_text(json.dumps(gate,indent=1))
print(gate)
