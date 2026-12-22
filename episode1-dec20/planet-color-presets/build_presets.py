import json, pathlib
root=pathlib.Path.home()/"workspace/god-molecule-godot-world-v2-dec21/project"
presets=json.load(open(root/"planet_presets.json"))
non=json.load(open(root/"planet_colors_registry.json"))
nonmap={p["name"]:p for p in non["planets"]}
def hx(c): return "#%02X%02X%02X"%tuple(round(max(0,min(1,v))*255) for v in c[:3])
out={"registry":"God Molecule planet color presets","date":"2026-12-21",
 "owner_direction":"Save each world as the default (regular) colors and the noncanonical colors; worlds stay default regular, noncanonical only when we want to go noncanonical (Dec 21 22:58 CST).",
 "default_mode":"regular","toggle_key":"C","toggle":"key C switches regular default <-> noncanonical intentional, per planet, physics unchanged",
 "modes":{"regular":{"label":"DEFAULT regular colors","canon":"default","source":"planet_presets.json palette (world-v4 physics registry palette, PR #109 palette)"},
          "noncanonical":{"label":"NONCANONICAL INTENTIONAL designed colors","canon":"noncanonical intentional, opt-in only","source":"planet_colors_registry.json designed palettes (pink ground, green skies, scientific but cartoony)"}},
 "planets":[]}
for p in presets:
    pal=p["palette"]; n=nonmap[p["name"]]
    out["planets"].append({"seed":p["seed"],"name":p["name"],"biome":p["biome"],"default_mode":"regular",
      "regular":{"sky_zenith":hx(pal["sky_top"]),"sky_horizon":hx(pal["sky_horizon"]),"atmosphere_fog":hx(pal["fog"]),
        "ground_grass":hx(pal["grass"]),"ground_dark":hx(pal["grass_dark"]),"flora_canopy":hx(pal["canopy"]),"trunk":hx(pal["trunk"]),
        "water_deep":hx(pal["water_deep"]),"water_shallow":hx(pal["water_shallow"]),"sun":hx(pal["sun"]),"sun_energy":pal["sun_energy"],"particle":hx(pal["particle"])},
      "noncanonical":n["palette"],"noncanonical_mechanisms":n["mechanisms"],
      "cartoony_exaggeration_factor":n["cartoony_exaggeration_factor"]})
for dest in [root/"planet_color_presets.json", pathlib.Path.home()/"workspace/god-molecule-planet-color-presets-dec21/planet_color_presets.json"]:
    dest.write_text(json.dumps(out,indent=2)+"\n")
print("planets",len(out["planets"]),"default",out["default_mode"])
