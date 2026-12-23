extends RefCounted
## God Molecule seeded planet system — exactly 18,500,000,001 planets.
## Owner correction Dec 23 2026: 18.5 billion and one, no more.
## index 0 .. 18,500,000,000 inclusive; human number = index + 1.
## A planet is a pure function of its index: nothing stored for all of
## them, generated on demand (streaming/LOD), registry stores only
## discovered/pinned planets. Same hash streams as planet_seed.py, so
## name, biome and address agree bit for bit with the registry tool.
## Color versions: exactly two — regular (default at startup) and
## noncanonical cartoony (key C). Rigs/Episode 1 untouched.

const TOTAL := 18500000001
const MAX_INDEX := 18500000000
const MASK32 := 0xFFFFFFFF

const BIOMES := [
	# name, weight, temp lo/hi, humidity lo/hi, precip, hue deg
	["lush", 10, 16.0, 30.0, 0.65, 0.95, "rain", 110.0],
	["jungle", 7, 24.0, 36.0, 0.80, 1.00, "rain", 130.0],
	["meadow", 8, 10.0, 24.0, 0.45, 0.75, "rain", 95.0],
	["savanna", 8, 22.0, 38.0, 0.20, 0.45, "dust", 55.0],
	["desert", 8, 28.0, 52.0, 0.02, 0.18, "dust", 40.0],
	["canyon", 5, 18.0, 40.0, 0.05, 0.30, "dust", 25.0],
	["ocean", 9, 12.0, 28.0, 0.75, 1.00, "rain", 205.0],
	["violet_ocean", 4, 10.0, 26.0, 0.70, 0.98, "rain", 265.0],
	["swamp", 5, 18.0, 32.0, 0.80, 1.00, "rain", 150.0],
	["fungal", 4, 12.0, 26.0, 0.70, 0.98, "spores", 285.0],
	["crystal", 4, -5.0, 18.0, 0.30, 0.65, "crystal_dust", 195.0],
	["frost", 7, -35.0, -2.0, 0.40, 0.80, "snow", 210.0],
	["tundra", 6, -18.0, 8.0, 0.30, 0.65, "snow", 90.0],
	["ice_ocean", 4, -28.0, 2.0, 0.55, 0.90, "snow", 200.0],
	["ember", 4, 35.0, 65.0, 0.03, 0.25, "ash", 18.0],
	["volcanic", 4, 30.0, 70.0, 0.05, 0.35, "ash", 8.0],
	["toxic", 3, 15.0, 40.0, 0.40, 0.85, "acid_rain", 80.0],
	["radioactive", 2, 5.0, 35.0, 0.20, 0.60, "fallout", 65.0],
	["storm", 4, 8.0, 30.0, 0.60, 1.00, "rain", 230.0],
	["barren", 8, -40.0, 45.0, 0.00, 0.12, "none", 35.0],
]
const SYL_A := ["Lu","Si","Tho","Yla","Eka","Vel","Mar","Kor","Ari","Zen","Ora","Ilo","Nym","Tar","Sel","Vos","Ama","Rin","Kel","Ond","Pra","Umi","Gal","Hes","Ira","Jor","Lio","Mira","Noa","Ost"]
const SYL_B := ["ph","midr","kaor","eio","mi","ora","une","ath","essa","ilo","ara","oth","una","ek","ira","oss","ae","umo","era","ix","ala","or","una","es","ia","on","ur","ath","el","is"]
const SYL_C := ["","","","a","os","ia","en","ur","ath"," Prime"," Minor"]
const PINNED := {0: "Luph-73", 1: "Simidr-19", 2: "Thokaor-23",
		3: "Ylaeio-2", 4: "Lukaph-62", 5: "Ekmi-9"}

static func hash32(index: int, stream: int) -> int:
	var z: int = (index & MASK32) ^ ((index >> 32) & MASK32)
	z = (z + 0x9E3779B9 * (stream + 1)) & MASK32
	z = ((z ^ (z >> 16)) * 0x21F0AAAD) & MASK32
	z = ((z ^ (z >> 15)) * 0x735A2D97) & MASK32
	return (z ^ (z >> 15)) & MASK32

class Stream:
	var index: int
	var stream: int
	var n := 0
	static func _hash32(index: int, stream: int) -> int:
		var z: int = (index & 0xFFFFFFFF) ^ ((index >> 32) & 0xFFFFFFFF)
		z = (z + 0x9E3779B9 * (stream + 1)) & 0xFFFFFFFF
		z = ((z ^ (z >> 16)) * 0x21F0AAAD) & 0xFFFFFFFF
		z = ((z ^ (z >> 15)) * 0x735A2D97) & 0xFFFFFFFF
		return (z ^ (z >> 15)) & 0xFFFFFFFF
	func _init(i: int, s: int) -> void:
		index = i
		stream = s
	func u32() -> int:
		var v := _hash32(index, stream * 100000 + n)
		n += 1
		return v
	func f() -> float:
		return float(u32()) / 4294967296.0
	func rangef(lo: float, hi: float) -> float:
		return lo + (hi - lo) * f()
	func rangei(lo: int, hi: int) -> int:
		return lo + u32() % (hi - lo + 1)
	func pick(seq: Array):
		return seq[u32() % seq.size()]

static func address(index: int) -> Dictionary:
	assert(index >= 0 and index <= MAX_INDEX,
			"index outside exactly 18,500,000,001 planets")
	var slot := index % 10
	var system := index / 10
	var sys_in_region := system % 1000
	var region := system / 1000
	var reg_in_galaxy := region % 1000
	var galaxy := region / 1000
	return {"index": index, "human_number": index + 1, "galaxy": galaxy,
		"region": region, "system": system, "planet_slot_in_system": slot,
		"address_code": "G%04d-R%03d-S%03d-P%d" % [galaxy, reg_in_galaxy, sys_in_region, slot]}

static func _hsl(h_deg: float, s: float, l: float) -> Array:
	# HSL -> RGB, same math as Python colorsys.hls_to_rgb
	var h := fposmod(h_deg, 360.0) / 360.0
	var m2 := l * (1.0 + s) if l <= 0.5 else l + s - l * s
	var m1 := 2.0 * l - m2
	if s == 0.0:
		return [l, l, l]
	var out := []
	for off in [1.0 / 3.0, 0.0, -1.0 / 3.0]:
		var hue := fposmod(h + off, 1.0)
		var v: float
		if hue < 1.0 / 6.0:
			v = m1 + (m2 - m1) * hue * 6.0
		elif hue < 0.5:
			v = m2
		elif hue < 2.0 / 3.0:
			v = m1 + (m2 - m1) * (2.0 / 3.0 - hue) * 6.0
		else:
			v = m1
		out.append(snappedf(v, 0.0001))
	return out

static func _palettes(biome: String, hue: float, s: Stream) -> Array:
	var hj := hue + s.rangef(-14.0, 14.0)
	var sky_off := s.rangef(55.0, 95.0)
	var sky_h := fposmod(hj + sky_off, 360.0) if biome in ["violet_ocean", "fungal", "ember", "volcanic", "toxic", "radioactive"] else 212.0 + (sky_off - 75.0) * 0.7
	var land_h: float = {"ocean": 102.0, "ice_ocean": 165.0, "crystal": 190.0, "barren": 35.0}.get(biome, hj)
	var regular := {
		"sky_top": _hsl(sky_h, s.rangef(0.45, 0.65), s.rangef(0.32, 0.45)),
		"sky_horizon": _hsl(sky_h, s.rangef(0.30, 0.50), s.rangef(0.72, 0.85)),
		"fog": _hsl(sky_h, s.rangef(0.22, 0.40), s.rangef(0.62, 0.78)),
		"grass": _hsl(land_h, s.rangef(0.35, 0.55), s.rangef(0.22, 0.34)),
		"grass_dark": _hsl(land_h, s.rangef(0.35, 0.55), s.rangef(0.12, 0.20)),
		"canopy": _hsl(land_h + s.rangef(-12.0, 12.0), s.rangef(0.40, 0.60), s.rangef(0.18, 0.30)),
		"trunk": _hsl(28.0 + s.rangef(-10.0, 10.0), s.rangef(0.30, 0.45), s.rangef(0.16, 0.26)),
		"water_deep": _hsl(sky_h + 10.0, s.rangef(0.55, 0.75), s.rangef(0.10, 0.18)),
		"water_shallow": _hsl(sky_h + 10.0, s.rangef(0.50, 0.70), s.rangef(0.32, 0.45)),
		"sun": _hsl(45.0 + s.rangef(-18.0, 18.0), s.rangef(0.25, 0.55), s.rangef(0.82, 0.92)),
		"sun_energy": snappedf(s.rangef(0.95, 1.35), 0.001),
		"particle": _hsl(sky_h, 0.25, 0.88),
	}
	var cart := {}
	for k in regular:
		if k == "sun_energy":
			cart[k] = regular[k]
			continue
		var c := Color(regular[k][0], regular[k][1], regular[k][2])
		var shift := 0.38 if k in ["grass", "grass_dark", "canopy"] else (-0.22 if k.begins_with("sky") else 0.12)
		var c2 := Color.from_hsv(fposmod(c.h + shift, 1.0),
				minf(1.0, c.s * 1.9 + 0.18), minf(0.92, c.v * 1.08 + 0.03))
		cart[k] = [snappedf(c2.r, 0.0001), snappedf(c2.g, 0.0001), snappedf(c2.b, 0.0001)]
	return [regular, cart]

## Flat preset in the exact shape the existing Godot world reads
## (planet_presets.json entries), plus palette_noncanonical for key C.
## Pinned indices 0-5 keep their registry preset in the project file;
## this generator covers every other index (and names 0-5 correctly).
static func preset_for_godot(index: int) -> Dictionary:
	var addr := address(index)
	var s_biome := Stream.new(index, 1)
	var s_name := Stream.new(index, 2)
	var s_clim := Stream.new(index, 3)
	var s_phys := Stream.new(index, 4)
	var s_col := Stream.new(index, 5)
	var total_w := 0
	for b in BIOMES:
		total_w += b[1]
	var r := s_biome.f() * float(total_w)
	var biome_row: Array = BIOMES[-1]
	for b in BIOMES:
		r -= float(b[1])
		if r <= 0.0:
			biome_row = b
			break
	var biome: String = biome_row[0]
	var ringed := s_biome.f() < 0.14
	var pname: String
	if PINNED.has(index):
		pname = PINNED[index]
	else:
		pname = "%s%s%s-%d" % [s_name.pick(SYL_A), s_name.pick(SYL_B),
				s_name.pick(SYL_C), s_name.rangei(2, 99)]
	var temp_c := snappedf(s_clim.rangef(biome_row[2], biome_row[3]), 0.1)
	var humidity := snappedf(s_clim.rangef(biome_row[4], biome_row[5]), 0.001)
	var radius_km := s_phys.rangef(2400.0, 9800.0)
	var density := s_phys.rangef(3200.0, 6800.0)
	var gravity := clampf(6.674e-11 * (4.0 / 3.0 * PI * pow(radius_km * 1000.0, 3.0) * density) / pow(radius_km * 1000.0, 2.0), 2.5, 22.0)
	gravity = snappedf(gravity, 0.001)
	var pressure := snappedf(s_phys.rangef(18.0, 260.0) * (0.55 + gravity / 14.0), 0.01)
	var wind := snappedf(s_phys.rangef(1.5, 19.0) * (1.35 if biome == "storm" else 1.0), 0.01)
	var gust_factor := snappedf(s_phys.rangef(1.25, 2.1), 0.001)
	# atmosphere draws must stay in lockstep with planet_seed.py order
	var gases := {"N2": s_phys.rangef(0.35, 0.85), "O2": s_phys.rangef(0.0, 0.30),
			"CO2": s_phys.rangef(0.0, 0.45), "Ar": s_phys.rangef(0.0, 0.10),
			"H2O": humidity * s_phys.rangef(0.0, 0.10)}
	if biome in ["ember", "volcanic", "toxic"]:
		gases["SO2"] = s_phys.rangef(0.01, 0.10)
	if biome in ["frost", "ice_ocean", "tundra"]:
		gases["CH4"] = s_phys.rangef(0.0, 0.12)
	if biome == "crystal":
		gases["He"] = s_phys.rangef(0.0, 0.06)
	var gtot := 0.0
	for k in gases:
		gtot += gases[k]
	var atmo := {}
	for k in gases:
		if gases[k] / gtot >= 0.001:
			atmo[k] = snappedf(gases[k] / gtot, 0.0001)
	var hs := snappedf(0.021 * wind * wind / gravity * 9.81 / 4.2, 0.0001)
	var period := snappedf(TAU * sqrt(maxf(hs, 0.01) / gravity) * 2.4, 0.0001)
	var wavelength := snappedf(gravity * period * period / TAU, 0.001)
	var fog_ext := snappedf(0.0006 + humidity * 0.011 * s_phys.rangef(0.3, 1.4), 0.000001)
	var wind_dir := s_phys.rangef(0.0, 360.0)
	var gerstner := []
	for spec in [[0.275, 1.0, 0.0, 0.8], [0.15, 0.62, 0.31, 0.6],
			[0.09, 0.37, 0.70, 0.42], [0.05, 0.21, 1.01, 0.28]]:
		var wl: float = wavelength * spec[1]
		gerstner.append({"amplitude_m": snappedf(hs * spec[0], 0.00001),
			"wavelength_m": snappedf(wl, 0.001),
			"phase_speed_ms": snappedf(sqrt(gravity * wl / TAU), 0.0001),
			"direction_rad": snappedf(deg_to_rad(wind_dir) + spec[2], 0.00001),
			"steepness_q": spec[3]})
	# climate draws in planet_seed.py order, to land on ocean_fraction
	var pr: Array = {"rain": [0.5, 12.0], "snow": [0.3, 6.0], "dust": [0.1, 2.0],
			"ash": [0.2, 5.0], "crystal_dust": [0.1, 2.0], "spores": [0.1, 1.5],
			"acid_rain": [0.3, 6.0], "fallout": [0.05, 1.0], "none": [0.0, 0.0]}[biome_row[6]]
	s_clim.rangef(pr[0], pr[1])
	s_clim.rangef(0.02, 0.45) if biome == "storm" else s_clim.rangef(0.0, 0.22)
	s_clim.rangef(0.05, 0.95)
	s_clim.rangef(0.0, 0.25)
	s_clim.rangef(9.0, 60.0)
	s_clim.rangef(0.0, 42.0)
	s_clim.rangei(0, 4)
	var ocean_fraction := snappedf(s_clim.rangef(0.55, 0.95) if "ocean" in biome else s_clim.rangef(0.0, 0.65), 0.001)
	var pals := _palettes(biome, biome_row[7], s_col)
	return {
		"seed": index, "index": index, "name": pname, "biome": biome,
		"ringed": ringed, "address_code": addr["address_code"], "ocean_fraction": ocean_fraction,
		"gravity_ms2": gravity, "g_rel": snappedf(gravity / 9.81, 0.0001),
		"pressure_kpa": pressure, "temperature_c": temp_c,
		"wind_ms": wind, "wind_dir_deg": snappedf(wind_dir, 0.1),
		"gust_factor": gust_factor, "gust_wind_ms": snappedf(wind * gust_factor, 0.01),
		"beaufort": 0, "humidity": humidity, "atmosphere": atmo,
		"air_density_kg_m3": snappedf(pressure * 1000.0 / (287.05 * (temp_c + 273.15)), 0.0001),
		"scale_height_km": snappedf(287.05 * (temp_c + 273.15) / gravity / 1000.0, 0.001),
		"rayleigh_rel": snappedf(pressure / 101.3 * 288.15 / (temp_c + 273.15), 0.0001),
		"wave_hs_m": hs, "wave_period_s": period,
		"wave_wavelength_m": wavelength,
		"wave_phase_speed_ms": snappedf(wavelength / period, 0.0001),
		"whitecap_fraction": snappedf(minf(0.35, 3.84e-6 * pow(wind, 3.41) * (9.81 / gravity)), 0.000001),
		"gerstner": gerstner, "fog_extinction_per_m": fog_ext,
		"fog_visibility_m": snappedf(3.912 / fog_ext, 0.1),
		"flora_sway_hz": snappedf(0.12 + wind * 0.008 * sqrt(9.81 / gravity), 0.0001),
		"bird_flap_hz": snappedf(1.9 + 0.45 * sqrt(gravity / 9.81), 0.0001),
		"fauna_stride_hz": snappedf(1.75 * sqrt(gravity / 9.81), 0.0001),
		"cloud_drift_ms": snappedf(wind * 1.6, 0.01),
		"precip_type": biome_row[6], "precip_rate_mm_h": 2.0,
		"precip_fall_ms": 6.5 if biome_row[6] == "rain" else 1.2,
		"palette": pals[0], "palette_noncanonical": pals[1],
	}
