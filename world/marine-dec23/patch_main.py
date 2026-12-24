#!/usr/bin/env python3
# Muse Fringe Dec 23: wire marine system into copied animal-facing project.
import pathlib, json, sys
ROOT = pathlib.Path.home() / "workspace/god-molecule-marine-dec23"
main = ROOT / "project/main.gd"
s = main.read_text()
if "MARINE LIFE SYSTEM" in s:
    print("already patched"); sys.exit(0)
# 1. lagoon/reef basin depression in height_at (offshore SE reef)
s = s.replace(
	"\treturn hill + roll * clamp(1.0 - d / 110.0, 0.15, 1.0) + shore + 1.2",
	"\tvar reef_d2 := (x - 82.0) * (x - 82.0) + (z - 82.0) * (z - 82.0)\n"
	"\tvar reef_basin := -3.4 * exp(-reef_d2 / 1352.0)  # marine reef basin (Muse Fringe)\n"
	"\treturn hill + roll * clamp(1.0 - d / 110.0, 0.15, 1.0) + shore + 1.2 + reef_basin")
# 2. ONE Mars default: remove second head node (canon Dec 23 21:51,
#    double head occasional only, never default in worlds/proofs)
s = s.replace("""	var mars2: Node3D = load("res://assets/mars_dec.glb").instantiate()
	mars2.scale = Vector3.ONE * 7.5
	mars2.position = Vector3(-34, height_at(-34, -58) + 16.0, -58)
	mars2.rotation_degrees.y = -8
	add_child(mars2)""",
	"\t# ONE Mars by default (canon lock Dec 23): second background head is\n"
	"\t# an occasional feature only, NOT built in worlds/proofs by default.")
# 3. build marine after fauna
s = s.replace("\t_build_fauna()\n", "\t_build_fauna()\n\t_build_marine()\n", 1)
# 4. advance marine in _advance
s = s.replace("\t_advance_atmo(dt)\n\t_advance_fauna(dt)",
	"\t_advance_atmo(dt)\n\t_advance_fauna(dt)\n\t_advance_marine(dt)")
# 5. per-planet roster at end of apply_planet (before universe override)
s = s.replace("\tprecip.emitting = upgrade_mode and not OS.get_cmdline_user_args().has(\"--movie\")",
	"\tprecip.emitting = upgrade_mode and not OS.get_cmdline_user_args().has(\"--movie\")\n\t_marine_apply_planet(idx)")
# 6. marine run modes in _ready
s = s.replace("""	elif "--movie" in OS.get_cmdline_user_args():
		await _run_movie()""",
	"""	elif "--marine-movie" in OS.get_cmdline_user_args():
		await _run_marine_movie()
	elif "--marine-stills" in OS.get_cmdline_user_args():
		await _run_marine_stills()
	elif "--marine-gate" in OS.get_cmdline_user_args():
		await _run_marine_gate()
	elif "--movie" in OS.get_cmdline_user_args():
		await _run_movie()""")
# 7. marine forward offsets (probed; filled by probe_offsets.json)
off_path = ROOT / "probe_offsets.json"
offsets = json.loads(off_path.read_text()) if off_path.exists() else {}
neg = [k for k, v in offsets.items() if v == -1]
entries = ", ".join(f'"{k}": PI' for k in neg)
s = s.replace('const FORWARD_OFFSET := {"low-poly-butterfly": PI}',
	'const FORWARD_OFFSET := {"low-poly-butterfly": PI' + (", " + entries if entries else "") + "}  # + marine head -Z species (probed Dec 23)")
# 8. HUD text: one Mars
s = s.replace("Kevin approved rig + Mars floating head + double-head feature",
	"Kevin inside Mars floating head (ONE Mars default) + marine life")
# 9. append marine system code
code = (ROOT / "marine_code.gd.txt").read_text()
s = s.rstrip() + "\n" + code
main.write_text(s)
print("patched main.gd bytes", len(s), "marine -Z offsets:", neg)
