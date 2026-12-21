#!/usr/bin/env python3
"""God Molecule world v4: per-planet physics module (own code, stdlib only).

Six seeded planets get distinct gravity, atmosphere composition, pressure,
temperature, wind, humidity, precipitation, surface and ocean inputs
(authored below), and every renderer-facing quantity is derived from those
inputs with the standard formulas named here. No GTA or No Man's Sky assets
or values are used or claimed; this is original code with textbook formulas.

Formulas and industry references
---------------------------------
- Escape velocity: v_esc = sqrt(2 * g * R). (Classical mechanics.)
- Mean molar mass mu from atmosphere composition fractions.
- Atmospheric scale height: H = R_univ * T / (mu * g).
  (Hydrostatic equilibrium, ideal gas; standard atmospheric physics.)
- Surface air density: rho = P * mu / (R_univ * T). (Ideal gas law.)
- Rayleigh scattering relative strength: proportional to number density
  (P / T) times composition-weighted molecular polarizability, normalised
  to Earth. (Rayleigh scattering theory; polarizabilities are approximate
  relative values per gas, N2 = 1.00.)
- Significant wave height, fully developed sea (Pierson-Moskowitz spectrum,
  Pierson and Moskowitz 1964): Hs = 0.21 * U^2 / g, with U the 10 m wind.
  JONSWAP (Hasselmann et al. 1973) is the fetch-limited refinement of the
  same spectral family; these worlds use the fully developed PM limit.
- Peak wave period from the Pierson-Moskowitz spectral peak:
  omega_p = 0.877 * g / U, so Tp = 2 * pi * U / (0.877 * g).
- Deep-water dispersion: omega^2 = g * k, phase speed c = omega / k,
  group speed c_g = c / 2. (Linear wave theory, deep-water limit.)
- Gerstner wave components (4 per planet) follow the Gerstner / trochoidal
  wave model as used in real-time ocean rendering after Tessendorf,
  "Simulating Ocean Water" (SIGGRAPH course notes): each component carries
  wavelength, amplitude, direction spread around the wind direction, phase
  speed from the dispersion relation, and a steepness factor Q clamped so
  crests sharpen without self-intersecting loops.
- Whitecap fraction: Monahan and O'Muircheartaigh (1980),
  W = 3.84e-6 * U^3.41, with U scaled by sqrt(rho_air / 1.225) so denser
  atmospheres raise more whitecaps at the same wind speed.
- Beaufort number from 10 m wind speed thresholds (Beaufort wind force
  scale, WMO).
- Precipitation terminal fall speed: inertial drag balance
  v = sqrt(4 * g * d * rho_p / (3 * Cd * rho_air)) for particles larger
  than 100 micrometres; Stokes drag v = (rho_p - rho_air) * g * d^2 /
  (18 * eta) for finer particles (mist, fine dust, crystal dust), where
  the inertial formula overestimates fall speed. Particle diameter,
  density and drag coefficient are authored per precipitation type.
- Fauna stride frequency by Froude dynamic similarity (Alexander,
  Principles of Animal Locomotion): f_stride = 0.5 * sqrt(g / L_leg)
  with a 0.8 m reference leg; the 0.5 coefficient is the usual walking
  Froude-number calibration, so stride quickens on high-gravity worlds.
- Flora sway as a pendulum: f_sway = sqrt(g / L_canopy) / (2 * pi),
  L_canopy = 6 m reference tree.
- Bird flap frequency: f_flap = 2.4 * sqrt(g / g_earth) *
  (1.225 / rho_air)^0.25 Hz, an authored allometric approximation:
  stronger gravity demands faster flapping, denser air gives more lift
  per stroke.
- Cloud drift speed: wind power-law profile U(z) = U10 * (z / 10)^alpha
  at z = 1200 m, alpha authored per surface roughness class.
- Fog extinction coefficient beta (per metre), empirical Koschmieder
  form: beta = 3.912 / visibility, with visibility modelled from
  relative humidity above 0.55, scaled by pressure, plus precipitation
  extinction terms (rain, snow, dust, ash, crystal dust). Authored
  empirical fit, labelled as such.
- Dust and ash uplift threshold: Bagnold (1941) threshold friction
  velocity u*_t = 0.1 * sqrt(((rho_grain - rho_air) / rho_air) * g * d),
  converted to a 10 m wind with the logarithmic profile
  U10 = (u*_t / kappa) * ln(10 / z0), kappa = 0.41 (von Karman constant),
  z0 authored per surface.

Honest limits: planet inputs are authored, not measured. This module is a
CPU-side parameter source for the renderer, not a fluid simulation: waves
are a 4-component Gerstner sum standing in for a Tessendorf FFT ocean, and
weather is parameterised, not integrated. See PHYSICS_REGISTRY.md.
"""

import json
import math
import os

G_EARTH = 9.81            # m/s^2
R_UNIV = 8.314462618      # J/(mol*K)
KAPPA = 0.41              # von Karman constant
RHO_AIR_EARTH = 1.225     # kg/m^3, sea level standard

# Molar masses in kg/mol and relative molecular polarizability (N2 = 1.00,
# approximate, for the Rayleigh strength estimate).
GASES = {
    "N2":  {"molar_mass": 0.028014, "polarizability": 1.00},
    "O2":  {"molar_mass": 0.031999, "polarizability": 1.05},
    "CO2": {"molar_mass": 0.044010, "polarizability": 1.85},
    "H2O": {"molar_mass": 0.018015, "polarizability": 0.95},
    "Ar":  {"molar_mass": 0.039948, "polarizability": 1.16},
    "He":  {"molar_mass": 0.004003, "polarizability": 0.13},
    "CH4": {"molar_mass": 0.016043, "polarizability": 1.84},
    "SO2": {"molar_mass": 0.064066, "polarizability": 2.40},
}

# Precipitation particle properties per type. diameter_m, density kg/m^3,
# drag coefficient Cd. Fine types (d <= 100 um) use Stokes drag.
PRECIP_PARTICLES = {
    "rain":         {"diameter_m": 2.0e-3, "density": 1000.0, "cd": 0.50},
    "dust":         {"diameter_m": 4.0e-5, "density": 2500.0, "cd": 1.00},
    "mist":         {"diameter_m": 2.0e-5, "density": 1000.0, "cd": 1.00},
    "crystal_dust": {"diameter_m": 8.0e-5, "density": 2600.0, "cd": 0.80},
    "ash":          {"diameter_m": 2.0e-4, "density": 1800.0, "cd": 0.90},
    "snow":         {"diameter_m": 3.0e-3, "density": 100.0,  "cd": 1.00},
}
PRECIP_TYPE_CODE = {
    "rain": 0, "dust": 1, "mist": 2, "crystal_dust": 3, "ash": 4, "snow": 5,
}

# Authored per-planet inputs. Gravity spans roughly 0.65g to 1.28g.
# Atmosphere fractions sum to 1.0 (asserted in validation).
PLANETS = {
    20261: {
        "name": "Luph-73",
        "biome": "lush",
        "ringed": False,
        "gravity_ms2": 9.5,
        "radius_km": 6120.0,
        "pressure_kpa": 101.0,
        "temperature_c": 24.0,
        "atmosphere": {"N2": 0.76, "O2": 0.22, "CO2": 0.01, "H2O": 0.01},
        "wind_ms": 6.5,
        "gust_factor": 1.45,
        "wind_dir_deg": 70.0,
        "humidity": 0.82,
        "precip_type": "rain",
        "precip_rate_mm_h": 4.2,
        "surface_type": "wet_loam_forest_floor",
        "friction_coeff": 0.55,
        "albedo": 0.14,
        "ocean_density_kg_m3": 1025.0,
        "roughness_z0_m": 0.05,
        "wind_profile_alpha": 0.16,
        "grain_diameter_m": 2.0e-3,
        "grain_density_kg_m3": 1800.0,
    },
    20262: {
        "name": "Simidr-19",
        "biome": "savanna",
        "ringed": False,
        "gravity_ms2": 8.2,
        "radius_km": 5480.0,
        "pressure_kpa": 94.0,
        "temperature_c": 28.0,
        "atmosphere": {"N2": 0.72, "O2": 0.19, "CO2": 0.07, "Ar": 0.02},
        "wind_ms": 8.8,
        "gust_factor": 1.70,
        "wind_dir_deg": 115.0,
        "humidity": 0.34,
        "precip_type": "dust",
        "precip_rate_mm_h": 0.6,
        "surface_type": "dry_grassland",
        "friction_coeff": 0.48,
        "albedo": 0.25,
        "ocean_density_kg_m3": 1020.0,
        "roughness_z0_m": 0.03,
        "wind_profile_alpha": 0.14,
        "grain_diameter_m": 2.5e-4,
        "grain_density_kg_m3": 2650.0,
    },
    20263: {
        "name": "Thokaor-23",
        "biome": "violet_ocean",
        "ringed": False,
        "gravity_ms2": 11.2,
        "radius_km": 7840.0,
        "pressure_kpa": 124.0,
        "temperature_c": 19.0,
        "atmosphere": {"N2": 0.62, "O2": 0.18, "CO2": 0.08,
                       "H2O": 0.08, "Ar": 0.04},
        "wind_ms": 11.5,
        "gust_factor": 1.55,
        "wind_dir_deg": 200.0,
        "humidity": 0.90,
        "precip_type": "rain",
        "precip_rate_mm_h": 7.5,
        "surface_type": "violet_ocean_shore",
        "friction_coeff": 0.38,
        "albedo": 0.08,
        "ocean_density_kg_m3": 1085.0,
        "roughness_z0_m": 0.001,
        "wind_profile_alpha": 0.10,
        "grain_diameter_m": 3.0e-4,
        "grain_density_kg_m3": 2400.0,
    },
    20264: {
        "name": "Ylaeio-2",
        "biome": "crystal",
        "ringed": False,
        "gravity_ms2": 6.4,
        "radius_km": 4630.0,
        "pressure_kpa": 62.0,
        "temperature_c": 8.0,
        "atmosphere": {"N2": 0.55, "O2": 0.12, "CO2": 0.20,
                       "Ar": 0.10, "He": 0.03},
        "wind_ms": 5.2,
        "gust_factor": 1.35,
        "wind_dir_deg": 320.0,
        "humidity": 0.48,
        "precip_type": "crystal_dust",
        "precip_rate_mm_h": 0.9,
        "surface_type": "crystal_fields",
        "friction_coeff": 0.42,
        "albedo": 0.55,
        "ocean_density_kg_m3": 1120.0,
        "roughness_z0_m": 0.02,
        "wind_profile_alpha": 0.13,
        "grain_diameter_m": 1.5e-4,
        "grain_density_kg_m3": 2600.0,
    },
    20265: {
        "name": "Lukaph-62",
        "biome": "ember",
        "ringed": True,
        "gravity_ms2": 12.6,
        "radius_km": 8210.0,
        "pressure_kpa": 148.0,
        "temperature_c": 46.0,
        "atmosphere": {"CO2": 0.55, "N2": 0.30, "SO2": 0.05,
                       "O2": 0.05, "Ar": 0.05},
        "wind_ms": 13.8,
        "gust_factor": 1.90,
        "wind_dir_deg": 250.0,
        "humidity": 0.14,
        "precip_type": "ash",
        "precip_rate_mm_h": 2.8,
        "surface_type": "basalt_ash_plain",
        "friction_coeff": 0.62,
        "albedo": 0.10,
        "ocean_density_kg_m3": 1150.0,
        "roughness_z0_m": 0.01,
        "wind_profile_alpha": 0.12,
        "grain_diameter_m": 2.0e-4,
        "grain_density_kg_m3": 2200.0,
    },
    20266: {
        "name": "Ekmi-9",
        "biome": "frost",
        "ringed": True,
        "gravity_ms2": 7.1,
        "radius_km": 5010.0,
        "pressure_kpa": 78.0,
        "temperature_c": -18.0,
        "atmosphere": {"N2": 0.72, "O2": 0.10, "CH4": 0.10,
                       "CO2": 0.03, "Ar": 0.05},
        "wind_ms": 9.6,
        "gust_factor": 1.60,
        "wind_dir_deg": 15.0,
        "humidity": 0.66,
        "precip_type": "snow",
        "precip_rate_mm_h": 3.1,
        "surface_type": "snow_ice",
        "friction_coeff": 0.18,
        "albedo": 0.72,
        "ocean_density_kg_m3": 1010.0,
        "roughness_z0_m": 0.005,
        "wind_profile_alpha": 0.11,
        "grain_diameter_m": 1.8e-4,
        "grain_density_kg_m3": 900.0,
    },
}

# Beaufort thresholds: lower bound wind speed (m/s) for forces 1..12.
BEAUFORT_THRESHOLDS = [0.5, 1.5, 3.3, 5.5, 8.0, 10.8,
                       13.9, 17.2, 20.8, 24.5, 28.5, 32.7]


def mean_molar_mass(atmosphere):
    """Mean molar mass mu in kg/mol from composition fractions."""
    return sum(frac * GASES[gas]["molar_mass"]
               for gas, frac in atmosphere.items())


def weighted_polarizability(atmosphere):
    return sum(frac * GASES[gas]["polarizability"]
               for gas, frac in atmosphere.items())


def beaufort_number(wind_ms):
    return sum(1 for t in BEAUFORT_THRESHOLDS if wind_ms >= t)


def wave_height_m(wind_ms, gravity_ms2):
    """Pierson-Moskowitz fully developed significant wave height."""
    return 0.21 * wind_ms ** 2 / gravity_ms2


def wave_period_s(wind_ms, gravity_ms2):
    """Pierson-Moskowitz peak period: omega_p = 0.877 * g / U."""
    return 2.0 * math.pi * wind_ms / (0.877 * gravity_ms2)


def terminal_fall_speed(precip_type, gravity_ms2, rho_air, temperature_k):
    """Terminal fall speed in m/s.

    Inertial drag balance for particles over 100 um; Stokes drag for finer
    particles. Air viscosity eta scales weakly with temperature
    (Sutherland-style linear approximation around 273 K).
    """
    p = PRECIP_PARTICLES[precip_type]
    d = p["diameter_m"]
    rho_p = p["density"]
    if d <= 1.0e-4:
        eta = 1.716e-5 * (temperature_k / 273.15) ** 0.735
        return max(rho_p - rho_air, 0.0) * gravity_ms2 * d ** 2 / (18.0 * eta)
    return math.sqrt(4.0 * gravity_ms2 * d * rho_p
                     / (3.0 * p["cd"] * rho_air))


def gerstner_components(wind_ms, wind_dir_rad, gravity_ms2, hs_m, peak_len_m):
    """Four Gerstner components spread around the wind direction.

    Wavelengths are fractions of the Pierson-Moskowitz peak wavelength,
    amplitudes fractions of Hs / 2. Phase speed comes from deep-water
    dispersion per component. Steepness Q is authored per component
    (longest wave sharpest) and clamped by the Tessendorf limit
    Q_i <= 0.75 / (k_i * A_i * N) so crests sharpen but the surface
    does not loop if amplitudes are scaled up later.
    """
    len_frac = [1.00, 0.62, 0.37, 0.21]
    amp_frac = [0.55, 0.30, 0.18, 0.10]
    base_q = [0.80, 0.60, 0.42, 0.28]
    dir_offsets_deg = [-28.0, -10.0, 12.0, 30.0]
    comps = []
    for lf, af, bq, off in zip(len_frac, amp_frac, base_q, dir_offsets_deg):
        wavelength = peak_len_m * lf
        amplitude = 0.5 * hs_m * af
        k = 2.0 * math.pi / wavelength
        omega = math.sqrt(gravity_ms2 * k)
        q_limit = 0.75 / (k * amplitude * len(len_frac)) if amplitude > 0 else 0.0
        q = min(bq, q_limit)
        comps.append({
            "wavelength_m": wavelength,
            "amplitude_m": amplitude,
            "direction_rad": wind_dir_rad + math.radians(off),
            "direction_offset_deg": off,
            "wavenumber_rad_m": k,
            "omega_rad_s": omega,
            "phase_speed_ms": omega / k,
            "group_speed_ms": 0.5 * omega / k,
            "steepness_q": q,
        })
    return comps


def derive(planet):
    """Full derived-physics dict for one authored planet entry."""
    g = planet["gravity_ms2"]
    radius_m = planet["radius_km"] * 1000.0
    temp_k = planet["temperature_c"] + 273.15
    pressure_pa = planet["pressure_kpa"] * 1000.0
    mu = mean_molar_mass(planet["atmosphere"])
    wind = planet["wind_ms"]
    wind_dir_rad = math.radians(planet["wind_dir_deg"])

    escape_ms = math.sqrt(2.0 * g * radius_m)
    scale_height_m = R_UNIV * temp_k / (mu * g)
    rho_air = pressure_pa * mu / (R_UNIV * temp_k)

    # Rayleigh strength relative to Earth (P0 = 101.325 kPa, T0 = 288.15 K,
    # Earth weighted polarizability approx 1.01).
    rayleigh_rel = ((planet["pressure_kpa"] / 101.325)
                    * (288.15 / temp_k)
                    * (weighted_polarizability(planet["atmosphere"]) / 1.01))

    hs = wave_height_m(wind, g)
    tp = wave_period_s(wind, g)
    omega_p = 2.0 * math.pi / tp
    k_p = omega_p ** 2 / g                     # deep-water dispersion
    peak_len = 2.0 * math.pi / k_p
    phase_speed = omega_p / k_p
    group_speed = 0.5 * phase_speed

    u_eff = wind * math.sqrt(rho_air / RHO_AIR_EARTH)
    whitecap = min(0.5, 3.84e-6 * u_eff ** 3.41)

    precip_fall = terminal_fall_speed(
        planet["precip_type"], g, rho_air, temp_k)

    # Fog extinction (Koschmieder form, empirical humidity fit + aerosol).
    rh_excess = max(0.0, (planet["humidity"] - 0.55) / 0.45)
    fog_beta = 0.02 * rh_excess ** 3 * (planet["pressure_kpa"] / 101.325)
    precip_extinction = {"rain": 0.0004, "snow": 0.0012, "mist": 0.0020,
                         "dust": 0.0015, "ash": 0.0015, "crystal_dust": 0.0015}
    fog_beta += (precip_extinction[planet["precip_type"]]
                 * planet["precip_rate_mm_h"])

    cloud_drift = wind * (1200.0 / 10.0) ** planet["wind_profile_alpha"]

    # Bagnold uplift threshold converted to 10 m wind via log profile.
    u_star_t = 0.1 * math.sqrt(
        max(planet["grain_density_kg_m3"] - rho_air, 0.0) / rho_air
        * g * planet["grain_diameter_m"])
    uplift_wind = (u_star_t / KAPPA) * math.log(10.0 / planet["roughness_z0_m"])

    return {
        "g_rel": g / G_EARTH,
        "escape_velocity_km_s": escape_ms / 1000.0,
        "mean_molar_mass_g_mol": mu * 1000.0,
        "scale_height_km": scale_height_m / 1000.0,
        "air_density_kg_m3": rho_air,
        "rayleigh_rel": rayleigh_rel,
        "beaufort": beaufort_number(wind),
        "gust_wind_ms": wind * planet["gust_factor"],
        "wave_hs_m": hs,
        "wave_period_s": tp,
        "wave_peak_wavelength_m": peak_len,
        "wave_omega_rad_s": omega_p,
        "wave_wavenumber_rad_m": k_p,
        "wave_phase_speed_ms": phase_speed,
        "wave_group_speed_ms": group_speed,
        "whitecap_fraction": whitecap,
        "gerstner_components": gerstner_components(
            wind, wind_dir_rad, g, hs, peak_len),
        "precip_fall_ms": precip_fall,
        "fog_extinction_per_m": fog_beta,
        "fog_visibility_m": (3.912 / fog_beta) if fog_beta > 0 else float("inf"),
        "cloud_drift_ms": cloud_drift,
        "fauna_stride_hz": 0.5 * math.sqrt(g / 0.8),
        "flora_sway_hz": math.sqrt(g / 6.0) / (2.0 * math.pi),
        "bird_flap_hz": 2.4 * math.sqrt(g / G_EARTH) * (RHO_AIR_EARTH / rho_air) ** 0.25,
        "dust_uplift_threshold_ms": uplift_wind,
        "wind_above_uplift": wind >= uplift_wind,
    }


def registry_entry(seed):
    """Full registry dict for one seed: authored inputs plus derived."""
    planet = PLANETS[seed]
    entry = {"seed": seed}
    entry.update(planet)
    entry["derived"] = derive(planet)
    return entry


def full_registry():
    """Full registry dict for JSON export, keyed by seed as string."""
    return {str(seed): registry_entry(seed) for seed in sorted(PLANETS)}


def physics_for(seed):
    """Flat numeric dict for the renderer.

    Keys: g_rel, wind_ms, wind_dir_rad, wave_amp_m, wave_len_m, wave_omega,
    whitecap_fraction, precip_type_code (int), precip_fall_ms, precip_rate,
    fog_extinction, cloud_drift_ms, flora_sway_hz, fauna_stride_hz,
    bird_flap_hz, rayleigh_rel, scale_height_km, air_density, beaufort,
    gust_factor. All other values are floats.
    """
    planet = PLANETS[seed]
    d = derive(planet)
    return {
        "g_rel": float(d["g_rel"]),
        "wind_ms": float(planet["wind_ms"]),
        "wind_dir_rad": float(math.radians(planet["wind_dir_deg"])),
        "wave_amp_m": float(0.5 * d["wave_hs_m"]),
        "wave_len_m": float(d["wave_peak_wavelength_m"]),
        "wave_omega": float(d["wave_omega_rad_s"]),
        "whitecap_fraction": float(d["whitecap_fraction"]),
        "precip_type_code": int(PRECIP_TYPE_CODE[planet["precip_type"]]),
        "precip_fall_ms": float(d["precip_fall_ms"]),
        "precip_rate": float(planet["precip_rate_mm_h"]),
        "fog_extinction": float(d["fog_extinction_per_m"]),
        "cloud_drift_ms": float(d["cloud_drift_ms"]),
        "flora_sway_hz": float(d["flora_sway_hz"]),
        "fauna_stride_hz": float(d["fauna_stride_hz"]),
        "bird_flap_hz": float(d["bird_flap_hz"]),
        "rayleigh_rel": float(d["rayleigh_rel"]),
        "scale_height_km": float(d["scale_height_km"]),
        "air_density": float(d["air_density_kg_m3"]),
        "beaufort": float(d["beaufort"]),
        "gust_factor": float(planet["gust_factor"]),
    }


def validate():
    """Run validation asserts; print and return PASS lines."""
    lines = []

    for seed, planet in sorted(PLANETS.items()):
        total = sum(planet["atmosphere"].values())
        assert abs(total - 1.0) < 1e-9, (seed, total)
    lines.append("PASS composition fractions sum to 1.0 for all 6 planets")

    for seed, planet in sorted(PLANETS.items()):
        d = derive(planet)
        g = planet["gravity_ms2"]
        assert abs(d["wave_omega_rad_s"] ** 2
                   - g * d["wave_wavenumber_rad_m"]) < 1e-9, seed
        for comp in d["gerstner_components"]:
            assert abs(comp["omega_rad_s"] ** 2
                       - g * comp["wavenumber_rad_m"]) < 1e-9, seed
            assert 0.0 < comp["steepness_q"] <= 0.9, seed
    lines.append("PASS dispersion omega^2 = g*k for peak wave and all "
                 "Gerstner components (steepness Q within clamp)")

    # Scale height ordering vs gravity: sorted by gravity ascending,
    # scale height must descend (authored T and mu keep the ordering).
    by_g = sorted(PLANETS.items(), key=lambda kv: kv[1]["gravity_ms2"])
    heights = [derive(p)["scale_height_km"] for _, p in by_g]
    assert all(a > b for a, b in zip(heights, heights[1:])), heights
    lines.append("PASS scale height ordering is inverse to gravity "
                 "ordering across the 6 planets")

    # Low gravity gives longer wave period at the same wind.
    assert wave_period_s(10.0, 6.4) > wave_period_s(10.0, 12.6)
    assert wave_height_m(10.0, 6.4) > wave_height_m(10.0, 12.6)
    lines.append("PASS low-gravity planet has longer wave period and "
                 "higher Hs than high-gravity at the same 10 m/s wind")

    # Precipitation fall speed increases with gravity (same air, same type).
    for ptype in PRECIP_PARTICLES:
        slow = terminal_fall_speed(ptype, 6.4, 1.0, 288.15)
        fast = terminal_fall_speed(ptype, 12.6, 1.0, 288.15)
        assert fast > slow, ptype
    lines.append("PASS precipitation fall speed increases with gravity "
                 "for every precipitation type")

    # Stride and sway frequency increase with gravity.
    strides = [derive(p)["fauna_stride_hz"] for _, p in by_g]
    sways = [derive(p)["flora_sway_hz"] for _, p in by_g]
    assert all(a < b for a, b in zip(strides, strides[1:]))
    assert all(a < b for a, b in zip(sways, sways[1:]))
    lines.append("PASS fauna stride frequency and flora sway frequency "
                 "increase with gravity (Froude / pendulum scaling)")

    gravities = [p["gravity_ms2"] for p in PLANETS.values()]
    assert len(set(gravities)) == 6
    assert 0.6 <= min(gravities) / G_EARTH and max(gravities) / G_EARTH <= 1.3
    lines.append("PASS six distinct gravity levels spanning "
                 "%.2fg to %.2fg" % (min(gravities) / G_EARTH,
                                     max(gravities) / G_EARTH))

    for seed in PLANETS:
        flat = physics_for(seed)
        assert isinstance(flat["precip_type_code"], int)
        assert all(isinstance(v, float) for k, v in flat.items()
                   if k != "precip_type_code")
    lines.append("PASS physics_for returns flat renderer dict "
                 "(floats plus integer precip_type_code) for every seed")
    return lines


def main():
    for line in validate():
        print(line)
    print()
    header = ("seed   planet       biome         g(m/s2) g_rel  P(kPa) T(C)  "
              "wind Beau Hs(m) Tp(s)  L(m)   precip        fall(m/s) "
              "H(km)  rho_air rayleigh")
    print(header)
    print("-" * len(header))
    for seed in sorted(PLANETS):
        p = PLANETS[seed]
        d = derive(p)
        print("%d %-12s %-13s %6.2f  %.3f  %6.1f %5.1f %5.1f  %2d   "
              "%.3f %.2f  %6.1f %-13s %6.3f   %5.2f  %.3f   %.3f"
              % (seed, p["name"], p["biome"], p["gravity_ms2"], d["g_rel"],
                 p["pressure_kpa"], p["temperature_c"], p["wind_ms"],
                 d["beaufort"], d["wave_hs_m"], d["wave_period_s"],
                 d["wave_peak_wavelength_m"], p["precip_type"],
                 d["precip_fall_ms"], d["scale_height_km"],
                 d["air_density_kg_m3"], d["rayleigh_rel"]))

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "planet_physics.json")
    registry = full_registry()
    # JSON cannot hold inf; cap fog visibility at a large finite value.
    for entry in registry.values():
        if math.isinf(entry["derived"]["fog_visibility_m"]):
            entry["derived"]["fog_visibility_m"] = 1.0e7
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(registry, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print()
    print("Wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))


if __name__ == "__main__":
    main()
