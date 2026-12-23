#!/usr/bin/env python3
"""God Molecule seeded planet system — exactly 18,500,000,001 planets.

Owner correction Dec 23 2026: 18.5 billion and one planets =
18,500,000,001 total. NOT any larger number. This module addresses
exactly that many planets and no more:

    index 0 .. 18,500,000,000 inclusive  (18,500,000,001 planets)
    human number = index + 1             (1 .. 18,500,000,001)

Nothing is stored for all of them. A planet is a pure function of its
index: same index in, same planet out, forever, on any machine.
Only discovered / pinned planets get written to the registry index.

Address hierarchy (plain division, exact, no gaps, no extras):
    10 planets per star system      -> 1,850,000,001 systems
       (the last system holds only planet 18,500,000,001 — the "+1")
    1,000 systems per region        -> 1,850,001 regions (last partial)
    1,000 regions per galaxy        -> 1,851 galaxies (last partial)

The six existing seeded planets are pinned at indices 0-5 with their
legacy seeds 20261-20266 and their registry physics/palettes kept.
Every other index is generated. Rigs and Episode 1 are untouched.
"""
import argparse, colorsys, gzip, hashlib, json, math, pathlib, sys

TOTAL = 18_500_000_001
MAX_INDEX = TOTAL - 1  # 18,500,000,000
PLANETS_PER_SYSTEM = 10
SYSTEMS_PER_REGION = 1_000
REGIONS_PER_GALAXY = 1_000
SCHEMA_VERSION = "god-molecule-planet-seed/1"

# ---------------------------------------------------------------- RNG
# SplitMix-style 32-bit hash streams: identical in Python and GDScript
# (planet_seed.gd), so the game and the registry agree bit for bit.
MASK32 = 0xFFFFFFFF

def hash32(index: int, stream: int) -> int:
    z = (index & MASK32) ^ ((index >> 32) & MASK32)
    z = (z + 0x9E3779B9 * (stream + 1)) & MASK32
    z = ((z ^ (z >> 16)) * 0x21F0AAAD) & MASK32
    z = ((z ^ (z >> 15)) * 0x735A2D97) & MASK32
    return (z ^ (z >> 15)) & MASK32

class Stream:
    """One deterministic stream of draws for one planet."""
    def __init__(self, index: int, stream: int):
        self.index, self.stream, self.n = index, stream, 0
    def u32(self) -> int:
        v = hash32(self.index, self.stream * 100000 + self.n)
        self.n += 1
        return v
    def f(self) -> float:            # [0,1)
        return self.u32() / 4294967296.0
    def range(self, lo: float, hi: float) -> float:
        return lo + (hi - lo) * self.f()
    def int(self, lo: int, hi: int) -> int:   # inclusive
        return lo + self.u32() % (hi - lo + 1)
    def pick(self, seq):
        return seq[self.u32() % len(seq)]
    def weighted(self, pairs):
        total = sum(w for _, w in pairs)
        r = self.f() * total
        for item, w in pairs:
            r -= w
            if r <= 0:
                return item
        return pairs[-1][0]
    def chance(self, p: float) -> bool:
        return self.f() < p

def seed64(index: int) -> int:
    """Display seed for a planet (identity is the index itself)."""
    lo = hash32(index, 900001)
    hi = hash32(index, 900002)
    return (hi << 32) | lo

# ---------------------------------------------------------------- address
def address(index: int) -> dict:
    if not 0 <= index <= MAX_INDEX:
        raise ValueError(
            f"index {index} outside 0..{MAX_INDEX} "
            f"(exactly {TOTAL:,} planets, no more)")
    system, slot = divmod(index, PLANETS_PER_SYSTEM)
    region, sys_in_region = divmod(system, SYSTEMS_PER_REGION)
    galaxy, reg_in_galaxy = divmod(region, REGIONS_PER_GALAXY)
    return {
        "index": index,
        "human_number": index + 1,
        "galaxy": galaxy,
        "region_in_galaxy": reg_in_galaxy,
        "region": region,
        "system_in_region": sys_in_region,
        "system": system,
        "planet_slot_in_system": slot,
        "address_code": f"G{galaxy:04d}-R{reg_in_galaxy:03d}-S{sys_in_region:03d}-P{slot}",
    }

# ---------------------------------------------------------------- tables
# biome: (weight, temp_c range, humidity range, precip, hue base deg)
BIOMES = {
    "lush":         (10, (16, 30), (0.65, 0.95), "rain",        110),
    "jungle":       (7,  (24, 36), (0.80, 1.00), "rain",        130),
    "meadow":       (8,  (10, 24), (0.45, 0.75), "rain",         95),
    "savanna":      (8,  (22, 38), (0.20, 0.45), "dust",         55),
    "desert":       (8,  (28, 52), (0.02, 0.18), "dust",         40),
    "canyon":       (5,  (18, 40), (0.05, 0.30), "dust",         25),
    "ocean":        (9,  (12, 28), (0.75, 1.00), "rain",        205),
    "violet_ocean": (4,  (10, 26), (0.70, 0.98), "rain",        265),
    "swamp":        (5,  (18, 32), (0.80, 1.00), "rain",        150),
    "fungal":       (4,  (12, 26), (0.70, 0.98), "spores",      285),
    "crystal":      (4,  (-5, 18), (0.30, 0.65), "crystal_dust",195),
    "frost":        (7,  (-35, -2),(0.40, 0.80), "snow",        210),
    "tundra":       (6,  (-18, 8), (0.30, 0.65), "snow",         90),
    "ice_ocean":    (4,  (-28, 2), (0.55, 0.90), "snow",        200),
    "ember":        (4,  (35, 65), (0.03, 0.25), "ash",          18),
    "volcanic":     (4,  (30, 70), (0.05, 0.35), "ash",           8),
    "toxic":        (3,  (15, 40), (0.40, 0.85), "acid_rain",    80),
    "radioactive":  (2,  (5, 35),  (0.20, 0.60), "fallout",      65),
    "storm":        (4,  (8, 30),  (0.60, 1.00), "rain",        230),
    "barren":       (8,  (-40, 45),(0.00, 0.12), "none",         35),
}
STAR_TYPES = [("G yellow dwarf", 22), ("K orange dwarf", 26),
              ("M red dwarf", 30), ("F pale star", 10),
              ("A white star", 4), ("binary pair", 8)]
FLORA = {
    "lush": ["canopy trees", "ferns", "grass meadows", "vine curtains"],
    "jungle": ["towering canopy", "broadleaf understory", "lianas", "orchid clusters"],
    "meadow": ["grass fields", "wildflower drifts", "scattered oaks"],
    "savanna": ["acacia-like trees", "dry grass", "thorn scrub"],
    "desert": ["cactus columns", "dry shrubs", "salt pans"],
    "canyon": ["cliff pines", "sage scrub", "hanging gardens"],
    "ocean": ["kelp forests", "coral gardens", "palm islets"],
    "violet_ocean": ["violet kelp", "glow coral", "sponge towers"],
    "swamp": ["mangroves", "reed beds", "moss drapes"],
    "fungal": ["mushroom towers", "spore caps", "mycelium mats"],
    "crystal": ["crystal spires", "glass grass", "prism shrubs"],
    "frost": ["snow pines", "ice ferns", "frozen moss"],
    "tundra": ["low shrubs", "lichen fields", "stunted pines"],
    "ice_ocean": ["ice shelves", "frost algae", "pressure ridges"],
    "ember": ["ash trees", "ember moss", "basalt columns"],
    "volcanic": ["lava tubes", "sulfur vents", "obsidian shards"],
    "toxic": ["acid reeds", "sulfur blooms", "wax-leaf shrubs"],
    "radioactive": ["glow ferns", "mutant pines", "glass craters"],
    "storm": ["wind-bent pines", "storm grass", "lightning rods of stone"],
    "barren": ["rock fields", "dust dunes", "crater rims"],
}
FAUNA = {
    "lush": ["grazers", "songbirds", "dragonflies", "butterflies"],
    "jungle": ["canopy apes", "parrots", "tree frogs", "beetles"],
    "meadow": ["grazers", "bees", "field birds", "rabbits"],
    "savanna": ["long-leg grazers", "raptors", "burrowers"],
    "desert": ["sand runners", "dune beetles", "rock lizards"],
    "canyon": ["cliff goats", "condors", "cave bats"],
    "ocean": ["reef fish", "sea birds", "turtles", "jelly drifters"],
    "violet_ocean": ["glow fish", "violet rays", "sponge crabs"],
    "swamp": ["frogs", "herons", "mud eels", "fireflies"],
    "fungal": ["spore moths", "cap beetles", "glow snails"],
    "crystal": ["prism birds", "glass crabs", "shard foxes"],
    "frost": ["snow hares", "white owls", "frost grazers"],
    "tundra": ["musk grazers", "lemmings", "snow foxes"],
    "ice_ocean": ["seals", "ice birds", "krill swarms"],
    "ember": ["ash hounds", "ember moths", "lava skimmers"],
    "volcanic": ["vent crabs", "ash bats", "magma eels"],
    "toxic": ["acid frogs", "wax beetles", "mist eels"],
    "radioactive": ["glow deer", "two-tailed foxes", "glass moths"],
    "storm": ["storm petrels", "wind hares", "kite rays"],
    "barren": ["rock mites", "dust worms", "none observed"],
}
RESOURCES = ["iron", "copper", "silica", "carbon", "sodium", "cobalt",
             "gold traces", "platinum traces", "crystal shards",
             "frost crystals", "sulfur", "phosphorus", "rare isotopes",
             "living glass", "ember cores", "spore samples", "salt",
             "obsidian", "magnetite", "water ice"]
ITEMS = ["weather shrine", "signal bell", "rain barrel", "lantern post",
         "offering bowl", "wind chime frame", "tide gauge", "seed vault",
         "rest bench", "map stone", "bell rope", "drying rack"]
# Background side inhabitants in the living-house / vulture-waiter /
# desert-sandwich style language. Background only; main characters are
# owner-made and none are invented here.
INHABITANTS = [
    ("Rain Carrier", "I CARRY RAIN"), ("Lantern Keeper", "I KEEP THE DARK SMALL"),
    ("Door Tender", "I OPEN FOR WHO KNOCKS"), ("Bell Cousin", "I RING WHEN READY"),
    ("Tide Counter", "I COUNT WHAT RETURNS"), ("Ash Sweeper", "I SWEEP THE SKY'S LEFTOVERS"),
    ("Seed Librarian", "I LEND SPRING"), ("Fog Shepherd", "I WALK THE FOG HOME"),
    ("Stone Listener", "I HEAR THE HILL THINK"), ("Wind Barber", "I TRIM THE WIND"),
    ("Puddle Mayor", "I GOVERN SMALL WATER"), ("Echo Janitor", "I CLEAN UP SOUNDS"),
]
SYL_A = ["Lu", "Si", "Tho", "Yla", "Eka", "Vel", "Mar", "Kor", "Ari", "Zen",
         "Ora", "Ilo", "Nym", "Tar", "Sel", "Vos", "Ama", "Rin", "Kel", "Ond",
         "Pra", "Umi", "Gal", "Hes", "Ira", "Jor", "Lio", "Mira", "Noa", "Ost"]
SYL_B = ["ph", "midr", "kaor", "eio", "mi", "ora", "une", "ath", "essa", "ilo",
         "ara", "oth", "una", "ek", "ira", "oss", "ae", "umo", "era", "ix",
         "ala", "or", "una", "es", "ia", "on", "ur", "ath", "el", "is"]
SYL_C = ["", "", "", "a", "os", "ia", "en", "ur", "ath", " Prime", " Minor"]

def planet_name(s: Stream) -> str:
    return f"{s.pick(SYL_A)}{s.pick(SYL_B)}{s.pick(SYL_C)}-{s.int(2, 99)}"

# ---------------------------------------------------------------- colors
def hsl(h_deg, s_, l_):
    r, g, b = colorsys.hls_to_rgb((h_deg % 360) / 360.0, l_, s_)
    return [round(r, 4), round(g, 4), round(b, 4)]

def hexcol(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02X}" for c in rgb)

def palettes(biome, hue, s: Stream):
    """Exactly two versions: regular (default at startup) and the
    noncanonical cartoony version (key C). No third version exists."""
    hj = hue + s.range(-14, 14)
    # Regular version keeps a real sky: blue family unless the biome
    # itself is exotic. Land hue is separate (ocean islands are not blue).
    sky_off = s.range(55, 95)
    if biome in ("violet_ocean", "fungal", "ember", "volcanic",
                 "toxic", "radioactive"):
        sky_h = (hj + sky_off) % 360
    else:
        sky_h = 212 + (sky_off - 75) * 0.7
    land_h = {"ocean": 102, "ice_ocean": 165, "crystal": 190,
              "barren": 35}.get(biome, hj)
    regular = {
        "sky_top": hsl(sky_h, s.range(0.45, 0.65), s.range(0.32, 0.45)),
        "sky_horizon": hsl(sky_h, s.range(0.30, 0.50), s.range(0.72, 0.85)),
        "fog": hsl(sky_h, s.range(0.22, 0.40), s.range(0.62, 0.78)),
        "grass": hsl(land_h, s.range(0.35, 0.55), s.range(0.22, 0.34)),
        "grass_dark": hsl(land_h, s.range(0.35, 0.55), s.range(0.12, 0.20)),
        "canopy": hsl(land_h + s.range(-12, 12), s.range(0.40, 0.60), s.range(0.18, 0.30)),
        "trunk": hsl(28 + s.range(-10, 10), s.range(0.30, 0.45), s.range(0.16, 0.26)),
        "water_deep": hsl(sky_h + 10, s.range(0.55, 0.75), s.range(0.10, 0.18)),
        "water_shallow": hsl(sky_h + 10, s.range(0.50, 0.70), s.range(0.32, 0.45)),
        "sun": hsl(45 + s.range(-18, 18), s.range(0.25, 0.55), s.range(0.82, 0.92)),
        "sun_energy": round(s.range(0.95, 1.35), 3),
        "particle": hsl(sky_h, 0.25, 0.88),
    }
    # Noncanonical cartoony: same planet, hue swung and saturation
    # pushed (pink ground / green sky family), labelled noncanonical.
    cart = {}
    for k, v in regular.items():
        if k == "sun_energy":
            cart[k] = v
            continue
        h, l, sat = colorsys.rgb_to_hls(*v)
        h2 = (h + (0.38 if k in ("grass", "grass_dark", "canopy") else
                   -0.22 if k.startswith("sky") else 0.12)) % 1.0
        r, g, b = colorsys.hls_to_rgb(h2, min(0.88, l * 1.12 + 0.04),
                                      min(1.0, sat * 1.9 + 0.18))
        cart[k] = [round(r, 4), round(g, 4), round(b, 4)]
    return regular, cart

# ---------------------------------------------------------------- physics
def beaufort(wind):
    for b, lim in enumerate([0.5, 1.5, 3.3, 5.5, 8.0, 10.8, 13.9, 17.2,
                             20.8, 24.5, 28.5, 32.7]):
        if wind < lim:
            return b
    return 12

def physics(s: Stream, biome, temp_c, humidity):
    radius_km = s.range(2400, 9800)
    density = s.range(3200, 6800)               # kg/m3 bulk
    gravity = 6.674e-11 * (4 / 3 * math.pi * (radius_km * 1000) ** 3 * density) \
        / (radius_km * 1000) ** 2
    gravity = round(max(2.5, min(22.0, gravity)), 3)
    pressure = round(s.range(18, 260) * (0.55 + gravity / 14.0), 2)
    wind = round(s.range(1.5, 19.0) * (1.35 if biome == "storm" else 1.0), 2)
    gust_factor = round(s.range(1.25, 2.1), 3)
    # atmosphere: weights normalized to exactly 1.0
    gases = {"N2": s.range(0.35, 0.85), "O2": s.range(0.0, 0.30),
             "CO2": s.range(0.0, 0.45), "Ar": s.range(0.0, 0.10),
             "H2O": humidity * s.range(0.0, 0.10)}
    if biome in ("ember", "volcanic", "toxic"):
        gases["SO2"] = s.range(0.01, 0.10)
    if biome in ("frost", "ice_ocean", "tundra"):
        gases["CH4"] = s.range(0.0, 0.12)
    if biome == "crystal":
        gases["He"] = s.range(0.0, 0.06)
    tot = sum(gases.values())
    atmo = {k: round(v / tot, 4) for k, v in sorted(gases.items()) if v / tot >= 0.001}
    drift = round(1.0 - sum(atmo.values()), 4)
    atmo[max(atmo, key=atmo.get)] = round(atmo[max(atmo, key=atmo.get)] + drift, 4)
    # waves: same registry family as the six pinned planets
    hs = 0.0248 * wind ** 2 / gravity * 9.81 / 9.81 * (9.81 / gravity) ** 0.0
    hs = round(0.021 * wind * wind / gravity * 9.81 / 4.2, 4)
    period = round(2 * math.pi * math.sqrt(max(hs, 0.01) / gravity) * 2.4, 4)
    wavelength = round(gravity * period ** 2 / (2 * math.pi), 3)
    phase = round(wavelength / period, 4)
    whitecap = round(min(0.35, 3.84e-6 * wind ** 3.41 * (9.81 / gravity)), 6)
    fog_ext = round(0.0006 + humidity * 0.011 * s.range(0.3, 1.4), 6)
    air_density = round(pressure * 1000 / (287.05 * (temp_c + 273.15)), 4)
    gerstner = []
    wind_dir = s.range(0, 360)
    for amp_f, wl_f, dir_off, q in [(0.275, 1.0, 0.0, 0.8), (0.15, 0.62, 0.31, 0.6),
                                    (0.09, 0.37, 0.70, 0.42), (0.05, 0.21, 1.01, 0.28)]:
        wl = wavelength * wl_f
        gerstner.append({
            "amplitude_m": round(hs * amp_f, 5), "wavelength_m": round(wl, 3),
            "phase_speed_ms": round(math.sqrt(gravity * wl / (2 * math.pi)), 4),
            "direction_rad": round(math.radians(wind_dir) + dir_off, 5),
            "steepness_q": q})
    return {
        "radius_km": round(radius_km, 1), "gravity_ms2": gravity,
        "g_rel": round(gravity / 9.81, 4), "pressure_kpa": pressure,
        "temperature_c": temp_c, "wind_ms": wind,
        "wind_dir_deg": round(wind_dir, 1), "gust_factor": gust_factor,
        "gust_wind_ms": round(wind * gust_factor, 2),
        "beaufort": beaufort(wind), "humidity": humidity,
        "atmosphere": atmo, "air_density_kg_m3": air_density,
        "scale_height_km": round(287.05 * (temp_c + 273.15) / gravity / 1000, 3),
        "rayleigh_rel": round(pressure / 101.3 * 288.15 / (temp_c + 273.15), 4),
        "wave_hs_m": hs, "wave_period_s": period,
        "wave_wavelength_m": wavelength, "wave_phase_speed_ms": phase,
        "whitecap_fraction": whitecap, "gerstner": gerstner,
        "fog_extinction_per_m": fog_ext,
        "fog_visibility_m": round(3.912 / fog_ext, 1),
        "flora_sway_hz": round(0.12 + wind * 0.008 * math.sqrt(9.81 / gravity), 4),
        "bird_flap_hz": round(1.9 + 0.45 * math.sqrt(gravity / 9.81), 4),
        "fauna_stride_hz": round(1.75 * math.sqrt(gravity / 9.81), 4),
        "cloud_drift_ms": round(wind * 1.6, 2),
    }

PRECIP_RATE = {"rain": (0.5, 12), "snow": (0.3, 6), "dust": (0.1, 2),
               "ash": (0.2, 5), "crystal_dust": (0.1, 2), "spores": (0.1, 1.5),
               "acid_rain": (0.3, 6), "fallout": (0.05, 1), "none": (0, 0)}

# ---------------------------------------------------------------- pinned six
PINNED = [
    # index, legacy seed, name, biome, ringed
    (0, 20261, "Luph-73", "lush", False),
    (1, 20262, "Simidr-19", "savanna", False),
    (2, 20263, "Thokaor-23", "violet_ocean", False),
    (3, 20264, "Ylaeio-2", "crystal", False),
    (4, 20265, "Lukaph-62", "ember", True),
    (5, 20266, "Ekmi-9", "frost", True),
]
_PRESETS = None
def _pinned_preset(name):
    global _PRESETS
    if _PRESETS is None:
        here = pathlib.Path(__file__).resolve().parent
        for cand in [here / "pinned_presets.json",
                     pathlib.Path.home() / "workspace/god-molecule-worlds-laneE-dec23/project/planet_presets.json"]:
            if cand.exists():
                _PRESETS = {p["name"]: p for p in json.loads(cand.read_text())}
                break
        else:
            _PRESETS = {}
    return _PRESETS.get(name)

# ---------------------------------------------------------------- generate
def generate(index: int) -> dict:
    addr = address(index)  # raises outside the exact count
    pin = next((p for p in PINNED if p[0] == index), None)
    s_biome, s_name = Stream(index, 1), Stream(index, 2)
    s_clim, s_phys = Stream(index, 3), Stream(index, 4)
    s_col, s_life = Stream(index, 5), Stream(index, 6)
    if pin:
        _, legacy_seed, name, biome, ringed = pin
    else:
        legacy_seed = None
        biome = s_biome.weighted([(b, v[0]) for b, v in BIOMES.items()])
        name = planet_name(s_name)
        ringed = s_biome.chance(0.14)
    _, (tlo, thi), (hlo, hhi), precip, hue = BIOMES[biome]
    temp_c = round(s_clim.range(tlo, thi), 1)
    humidity = round(s_clim.range(hlo, hhi), 3)
    phys = physics(s_phys, biome, temp_c, humidity)
    regular, cartoony = palettes(biome, hue, s_col)
    preset = _pinned_preset(name) if pin else None
    if preset:  # pinned planets keep their registry physics + palette
        for k in ("gravity_ms2", "g_rel", "pressure_kpa", "temperature_c",
                  "wind_ms", "wind_dir_deg", "gust_factor", "gust_wind_ms",
                  "beaufort", "humidity", "wave_hs_m", "wave_period_s",
                  "wave_wavelength_m", "wave_phase_speed_ms",
                  "whitecap_fraction", "fog_extinction_per_m",
                  "fog_visibility_m", "flora_sway_hz", "bird_flap_hz",
                  "cloud_drift_ms", "fauna_stride_hz", "air_density_kg_m3",
                  "rayleigh_rel", "scale_height_km", "atmosphere",
                  "gerstner"):
            if k in preset:
                phys[k] = preset[k]
        regular = preset["palette"]
        _, cartoony = palettes(biome, hue, Stream(index, 5))
    pr_lo, pr_hi = PRECIP_RATE[precip]
    weather = {
        "precip_type": precip,
        "precip_rate_mm_h": round(s_clim.range(pr_lo, pr_hi), 2),
        "storm_chance": round(s_clim.range(0.02, 0.45) if biome == "storm"
                              else s_clim.range(0.0, 0.22), 3),
        "cloud_cover": round(s_clim.range(0.05, 0.95), 3),
    }
    flora = [{"name": f, "density": round(s_life.range(0.1, 1.0), 3)}
             for f in FLORA[biome]]
    fauna = [{"name": f, "temperament": s_life.pick(
        ["calm", "curious", "skittish", "bold", "sleepy"]),
        "count_class": s_life.pick(["rare", "common", "abundant"])}
        for f in FAUNA[biome]]
    n_inhab = s_life.int(0, 3) if biome != "barren" else s_life.int(0, 1)
    inhabitants = []
    used = set()
    for _ in range(n_inhab):
        for _try in range(8):
            who = s_life.pick(INHABITANTS)
            if who[0] not in used:
                used.add(who[0])
                inhabitants.append({"name": who[0], "duty": who[1],
                                    "role": "background side inhabitant"})
                break
    resources = []
    for _ in range(s_life.int(2, 5)):
        r = s_life.pick(RESOURCES)
        if r not in [x["name"] for x in resources]:
            resources.append({"name": r, "abundance": s_life.pick(
                ["trace", "moderate", "rich"])})
    items = [s_life.pick(ITEMS) for _ in range(s_life.int(1, 3))]
    ocean_frac = round(s_clim.range(0.55, 0.95) if "ocean" in biome
                       else s_clim.range(0.0, 0.65), 3)
    rec = {
        "schema": SCHEMA_VERSION,
        "index": index, "human_number": index + 1,
        "seed": f"{seed64(index):016x}",
        "legacy_seed": legacy_seed,
        "pinned": bool(pin),
        "name": name, "biome": biome, "ringed": ringed,
        "address": addr,
        "star": Stream(addr["system"], 77).weighted(STAR_TYPES),
        "orbit_au": round(0.4 + addr["planet_slot_in_system"] * 0.35
                          + s_clim.range(0, 0.25), 3),
        "day_hours": round(s_clim.range(9, 60), 2),
        "axial_tilt_deg": round(s_clim.range(0, 42), 2),
        "moons": s_clim.int(0, 4),
        "ocean_fraction": ocean_frac,
        "continent_seed": f"{hash32(index, 424242):08x}",
        "physics": phys, "weather": weather,
        "palette_regular": regular,
        "palette_noncanonical_cartoony": cartoony,
        "color_versions": ["regular (default at startup)",
                           "noncanonical cartoony (key C)"],
        "flora": flora, "fauna": fauna, "inhabitants": inhabitants,
        "resources": resources, "items": items,
        "discovery_card": {
            "title": name, "subtitle": f"{biome.replace('_', ' ')} world",
            "address_code": addr["address_code"],
            "human_number": f"planet {index + 1:,} of {TOTAL:,}",
            "gravity_g": phys["g_rel"], "temperature_c": phys["temperature_c"],
            "weather": precip, "ringed": ringed,
            "first_discovered_by": None, "discovered": False,
        },
        "lod_plan": lod_plan(index),
    }
    return rec

def lod_plan(index: int) -> dict:
    """Streaming/LOD: generated on demand, never stored whole."""
    return {
        "orbital": "palette + continent_seed shader sphere, rings if ringed",
        "approach": "heightfield + water + fog from physics registry fields",
        "surface_near_m": "scanned PBR props, flora/fauna full, precip on",
        "surface_mid_m": "tree LOD 34/170/340, bugs culled <70m, motes <80m",
        "surface_far_m": "grazers culled <130m, birds <220m, impostor canopy",
        "storage": "index only (8 bytes); record regenerated, not stored",
    }

def preset_for_godot(index: int) -> dict:
    """Flat preset in the exact shape the existing Godot world reads
    (planet_presets.json entries), plus the noncanonical palette."""
    r = generate(index)
    p = dict(r["physics"])
    p.update({
        "seed": r["legacy_seed"] or index, "index": index,
        "name": r["name"], "biome": r["biome"], "ringed": r["ringed"],
        "precip_type": r["weather"]["precip_type"],
        "precip_rate_mm_h": r["weather"]["precip_rate_mm_h"],
        "precip_fall_ms": 6.5 if r["weather"]["precip_type"] == "rain" else 1.2,
        "palette": r["palette_regular"],
        "palette_noncanonical": r["palette_noncanonical_cartoony"],
        "address_code": r["address"]["address_code"],
    })
    return p

# ---------------------------------------------------------------- registry
class DiscoveryIndex:
    """Only discovered/pinned planets are stored. Lookup by index is
    O(1) regeneration; lookup by name searches this index only —
    a name cannot be inverted back to an index, stated plainly."""
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.entries = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    e = json.loads(line)
                    self.entries[e["index"]] = e
    def discover(self, index, by="owner"):
        r = generate(index)
        e = {"index": index, "name": r["name"], "biome": r["biome"],
             "address_code": r["address"]["address_code"],
             "discovered_by": by, "pinned": r["pinned"]}
        self.entries[index] = e
        self.save()
        return e
    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("".join(
            json.dumps(self.entries[k], sort_keys=True) + "\n"
            for k in sorted(self.entries)))
    def find_by_name(self, text):
        t = text.lower()
        return [e for e in self.entries.values() if t in e["name"].lower()]

# ---------------------------------------------------------------- CLI
def canonical_bytes(rec) -> bytes:
    return json.dumps(rec, sort_keys=True, separators=(",", ":")).encode()

def batch_hash(indices) -> str:
    h = hashlib.sha256()
    for i in indices:
        h.update(canonical_bytes(generate(i)))
        h.update(b"\n")
    return h.hexdigest()

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("show"); p.add_argument("index", type=int)
    p = sub.add_parser("preset"); p.add_argument("index", type=int)
    p = sub.add_parser("batch")
    p.add_argument("--count", type=int, default=10000)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--out", default="")
    p = sub.add_parser("verify")
    p.add_argument("--count", type=int, default=10000)
    sub.add_parser("count")
    a = ap.parse_args(argv)
    if a.cmd == "count":
        print(f"exactly {TOTAL:,} planets, index 0..{MAX_INDEX:,}, "
              f"human number 1..{TOTAL:,}")
    elif a.cmd == "show":
        print(json.dumps(generate(a.index), indent=1))
    elif a.cmd == "preset":
        print(json.dumps(preset_for_godot(a.index), indent=1))
    elif a.cmd == "batch":
        idx = range(a.start, a.start + a.count)
        h = batch_hash(idx)
        if a.out:
            with gzip.open(a.out, "wt") as f:
                for i in idx:
                    f.write(canonical_bytes(generate(i)).decode() + "\n")
        print(json.dumps({"count": a.count, "start": a.start,
                          "sha256": h}))
    elif a.cmd == "verify":
        idx = list(range(a.count))
        h1, h2 = batch_hash(idx), batch_hash(idx)
        edges = [generate(i)["name"] for i in (0, 5, 6, MAX_INDEX)]
        try:
            generate(TOTAL)
            rejected = False
        except ValueError:
            rejected = True
        print(json.dumps({"count": a.count, "hash_run1": h1,
                          "hash_run2": h2, "identical": h1 == h2,
                          "edge_names_0_5_6_last": edges,
                          "index_beyond_total_rejected": rejected}, indent=1))
        return 0 if h1 == h2 and rejected else 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
