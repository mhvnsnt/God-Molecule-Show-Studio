#!/usr/bin/env python3
"""Regenerable organized world saves registry, God Molecule Lane E Dec 23.
Reads planet presets + colors registry + universes + ep2 official rigs
hashes (recorded Dec 22) and emits JSON + markdown index. Run:
  python3 build_registry.py
Paths/hashes for held saves are recorded, never invented: missing
files are listed as route/gap, not claimed held."""
import hashlib, json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path.home()
presets = json.loads((ROOT / "project/planet_presets.json").read_text())
colors = json.loads((ROOT / "project/planet_colors_registry.json").read_text())
universes = json.loads((ROOT / "project/universes.json").read_text())

def sha(p):
    p = pathlib.Path(p)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

NPCS = [
    {"name": "Rain Carrier", "duty": "I CARRY RAIN", "kind": "background side inhabitant, living-object alien, translucent droplet body, mushroom cap, bucket", "main_character": False},
    {"name": "Lantern Keeper", "duty": "I KEEP THE DARK SMALL", "kind": "background side inhabitant, living lantern, warm emissive core, real point light", "main_character": False},
    {"name": "Door Tender", "duty": "I OPEN FOR WHO KNOCKS", "kind": "background side inhabitant, living door, eye knocker, brass knob", "main_character": False},
    {"name": "Bell Cousin", "duty": "I RING WHEN READY", "kind": "background side inhabitant, living service bell cousin, red button crown", "main_character": False},
]
FAUNA = ["birds x18 orbiting flock, flap at registry bird_flap_hz, facing equals velocity",
         "grazers x12 grounded herd, wander and graze head-bob, stride registry fauna_stride_hz",
         "dragonflies x24 darting hover over shore and clearing, 4 clear wings",
         "butterflies x30 flower-height wander, wing flap",
         "beetles x20 glossy ground crawlers, grounded scuttle",
         "pollen/firefly motes x90 in clearing light"]
FLORA = ["island_tree_02 forest x544 clustered LOD 34/170/340 (approved base, kept)",
         "fern_02 scanned CC0 x90 base + x70 Lane E = x160",
         "grass_medium_01 scanned CC0 x120 base + x90 Lane E = x210",
         "rock_moss_set_01 scanned CC0 x45 base + x20 Lane E = x65",
         "dead_tree_trunk_02 scanned CC0 x8",
         "falling leaves x36 gust drift, land on terrain"]
ITEMS_COMMON = ["Kevin static_v6_approved rig (only approved Kevin rig)",
                "Mars floating head + double-head feature (dimensional thought projection, never removed)",
                "HDRI CC0 sky kloofendal_48d_partly_cloudy_puresky 2k tinted per planet",
                "full-PBR ground grass_ground + rock_face_03 with grime macro variation",
                "Gerstner registry water, fresnel sky reflection, shore foam, whitecaps; FFT NOT executed, no Vulkan ICD"]

worlds = []
for i, p in enumerate(presets):
    c = colors["planets"][i]
    worlds.append({
        "id": p["name"].lower(), "name": p["name"], "seed": p["seed"], "biome": p["biome"],
        "ringed": bool(c.get("ring")), "approval_state": "APPROVED base Dec 23 So Real quality; Lane E upgrade candidate pending owner verdict",
        "palette_versions": {
            "default_regular_startup": p["palette"],
            "noncanonical_cartoony_key_C": c["palette"],
            "rule": "exactly two versions; default regular at startup, cartoony opt-in key C only"},
        "physics": {k: p[k] for k in ["gravity_ms2", "g_rel", "pressure_kpa", "temperature_c",
                    "wind_ms", "wind_dir_deg", "gust_factor", "precip_type", "precip_rate_mm_h",
                    "humidity", "wave_hs_m", "wave_period_s", "wave_wavelength_m",
                    "whitecap_fraction", "fog_extinction_per_m", "fog_visibility_m",
                    "flora_sway_hz", "bird_flap_hz", "fauna_stride_hz", "atmosphere"]},
        "inhabitants": ["Kevin (inside Mars's head)", "Mars floating head", "second Mars head, thought projection feature"] + [n["name"] + " (" + n["duty"] + ", background)" for n in NPCS],
        "fauna": FAUNA, "flora": FLORA, "items_props": ITEMS_COMMON,
        "save_paths": ["project/planet_presets.json (seed " + str(p["seed"]) + ")",
                       "project/planet_colors_registry.json",
                       "project/main.gd apply_planet(" + str(i) + "), keys 1-6, C toggles palette"],
    })

ep2 = {
    "id": "episode2-customer-desire", "name": "Episode 2 CUSTOMER (Desire reality)",
    "seed": None, "approval_state": "house + waiter OFFICIAL rigs locked Dec 22, do not upgrade/redraw; Ep2 v2 fix verdict pending; Mars recordings M2-01..30 and waiter W2-01..04 owed by owner",
    "inhabitants": ["Kevin", "Mars floating head, corner clean alpha circular fade, no square crop",
                    "vulture waiter, OFFICIAL rig, duty plaque I SERVE WHO WAITS",
                    "living restaurant house, OFFICIAL rig, mouth sign, window eyes",
                    "farm Kevins x21 actual Kevin mesh instanced rows 5/7/9, chant bob"],
    "fauna": ["vulture waiter (inhabitant, official rig)"],
    "flora": ["desert set dressing as built Dec 22, grounded in scene"],
    "items_props": ["desert sandwich mirage, full 3D layered sandwich, heat shimmer duplicate, DESERT SANDWICH flag",
                    "service bell, full 3D metal dome, red button, expanding ring waves",
                    "concept of food, glowing lips/cavity/teeth/tongue, molecule umbrella",
                    "Kevin farm: barn, silo, fences, furrows, hay bales, scarecrow"],
    "save_paths": ["~/workspace/god-molecule-ep02-3d-dec22/props/ (blend + GLB + alpha loops)",
                   "repo pack PR #114/#115 main"],
    "hashes_sha256_recorded_dec22": {
        "living-restaurant.glb": "be8ee0dc16ac6402b6c7bb21cece13b33cf158da21b96b68286362851e9a6a4d",
        "vulture-waiter.glb": "4ba9746249a648c780880d62ed17ca9e24f2ca69c43b3e45e8d026db781ffc74",
        "sandwich-mirage.glb": "aa79d34cfe372538dab95481c962d2064d22c75d372f4c3bca55af679aef0d10",
        "service-bell.glb": "6590b4d0efcb6da13f3779cad2e733582cb6698a588567917fab071b886c65fe",
        "kevin-farm.glb": "b65f68b1beda0c91dad8661c4fdde64501fd660fcf15bdf76f6bcffd5c50b694"},
}
nested = {
    "id": "gaussian-splat-nested", "name": "Gaussian splat nested world, 5 levels",
    "seed": None, "splats": 1113883,
    "approval_state": "held material, dive v3 shown Dec 19; Lane E solidity/clarity preview candidate pending verdict",
    "levels": [
        {"level": "L0", "world": "Mars head in canon starfield", "splats": 369430, "inhabitants": ["Mars"]},
        {"level": "L1", "world": "inside Mars head, dome sky, 9 floating islands, thought towers, neuron filaments, Kevin house", "splats": 569753, "inhabitants": ["Kevin", "Kevin house, lit window, porch light"]},
        {"level": "L2", "world": "inside Kevin head, night sky, small planet, 7 thought bubbles", "splats": 105100, "inhabitants": ["thought bubbles"]},
        {"level": "L3", "world": "inside thought bubble, concept lattice, nested icosahedra", "splats": 19800, "inhabitants": ["concept"]},
        {"level": "L4", "world": "God Molecule N,N-DMT, rings, chain, hydrogens, electron haze", "splats": 49800, "inhabitants": ["molecule"]}],
    "save_paths": ["world/god_molecule_nested/data/god_molecule_world.ply (repo)",
                   "world/god_molecule_nested/data/god_molecule_world.npz (repo)"],
    "local_npz_sha256": sha(HOME / "workspace/god-molecule-dec19/repo/world/god_molecule_nested/data/god_molecule_world.npz"),
}
draft = []
for u in universes:
    draft.append({"id": "draft-" + u["id"], "name": u["name"], "seed": u["seed"],
                  "tagline": u["tagline"], "approval_state": "DRAFT not canon until owner approves",
                  "settings": u,
                  "inhabitants": ["Kevin", "Mars floating head + double-head feature"] + [n["name"] + " (background)" for n in NPCS],
                  "fauna": FAUNA, "flora": FLORA, "items_props": ITEMS_COMMON,
                  "save_paths": ["project/universes.json seed " + str(u["seed"]),
                                 "scripts_pack/NEW_WORLDS_EPISODES_SCRIPTS_DEC23.md"]})

registry = {
    "lane": "God Molecule Lane E worlds, Dec 23 2026",
    "canon": "Mars floating head no body, Kevin inside head, nested worlds, double-head feature, two palette versions only, title only, Mars owner voice never TTS, Kevin Kokoro am_michael locked, main characters owner-made, background inhabitants background only",
    "held_vs_route_vs_gap": {
        "held": ["6 seeded planets + physics registry", "1,113,883 splat nested world PLY/NPZ",
                 "approved Dec 23 So Real quality Godot base (HDRI CC0, PBR, 263 scanned props, gate 73/73)",
                 "Ep2 official house/waiter rigs, sandwich, bell, farm Kevins",
                 "Kevin static_v6_approved, Mars floating head"],
        "route_lawful": ["Poly Haven CC0 fresh pulls with MD5 (used)", "Godot MIT, Blender, own code",
                         "NMS own-copy: HGPAKTool + MBINCompiler built/run Dec 20, pipeline wired, waits readable GAMEDATA/PCBANKS",
                         "GTA VI own-copy: OpenVI route documented, waits readable RPF9 archives + fresh owner yes after execution-risk notice",
                         "Steam/Xbox own-account depots where readable, extracted decoded lawful material only"],
        "gap_honest": ["0 GTA VI meshes/textures/clips held, never claimed pulled",
                       "0 NMS GAMEDATA held, never claimed",
                       "FFT ocean NOT executed, no Vulkan ICD on VM; Gerstner registry water labelled",
                       "Compatibility renderer: no volumetric fog; shafts + mist + exponential fog carry volume",
                       "no realtime fps claimed, llvmpipe CPU rendering"]},
    "background_inhabitants": NPCS,
    "worlds": worlds, "episode_worlds": [ep2], "nested_splat_world": nested,
    "draft_universes": draft,
    "regenerate": "python3 registry/build_registry.py",
}
out = ROOT / "registry"
(out / "WORLD_SAVES_REGISTRY_DEC23.json").write_text(json.dumps(registry, indent=1))

lines = ["# God Molecule organized world saves registry (Dec 23, 2026)", "",
         "Regenerable: `python3 registry/build_registry.py`. Machine-readable twin:",
         "`WORLD_SAVES_REGISTRY_DEC23.json`. Draft universes are not canon until",
         "the owner approves. Main characters are owner-made; background side",
         "inhabitants below are background only.", "",
         "## Held vs route vs gap (honest)", ""]
for k, v in registry["held_vs_route_vs_gap"].items():
    lines.append("### " + k)
    lines += ["- " + x for x in v] + [""]
lines += ["## Background side inhabitants (waiter/house/sandwich style)", ""]
for n in NPCS:
    lines.append("- **%s**, duty printed \"%s\": %s" % (n["name"], n["duty"], n["kind"]))
lines.append("")
def emit(w, title):
    lines.append("## " + title)
    lines.append("- Seed: %s. Approval: %s" % (w.get("seed"), w["approval_state"]))
    for key in ["inhabitants", "fauna", "flora", "items_props", "save_paths"]:
        if key in w:
            lines.append("- %s:" % key.replace("_", " "))
            lines.extend("  - " + str(x) for x in w[key])
    lines.append("")
for w in worlds:
    emit(w, "%s (seed %d, %s%s)" % (w["name"], w["seed"], w["biome"], ", ringed" if w["ringed"] else ""))
    ph = w["physics"]
    lines.insert(len(lines) - 1, "- Physics: %.2f m/s2 (%.3fg), wind %.1f m/s, %s %.1f mm/h, waves Hs %.2f m Tp %.2f s, whitecap %.4f, fog visibility %.0f m, palettes: default regular startup + noncanonical cartoony key C." % (
        ph["gravity_ms2"], ph["g_rel"], ph["wind_ms"], ph["precip_type"], ph["precip_rate_mm_h"],
        ph["wave_hs_m"], ph["wave_period_s"], ph["whitecap_fraction"], ph["fog_visibility_m"]))
emit(ep2, ep2["name"])
lines.append("## Gaussian splat nested world (1,113,883 splats, 5 levels)")
for lv in nested["levels"]:
    lines.append("- %s %s: %d splats, inhabitants %s" % (lv["level"], lv["world"], lv["splats"], ", ".join(lv["inhabitants"])))
lines += ["- Saves: " + "; ".join(nested["save_paths"]), ""]
for w in draft:
    emit(w, "DRAFT " + w["name"] + " (seed %d)" % w["seed"])
(out / "WORLD_SAVES_REGISTRY_DEC23.md").write_text("\n".join(lines) + "\n")
print("registry worlds", len(worlds), "draft", len(draft))
