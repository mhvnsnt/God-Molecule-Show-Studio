# God Molecule World v4: Planet Physics Registry

Date: 2026-12-21. Module: `src/planet_physics.py` (Python 3, standard
library only). Running it validates the physics, prints the table below,
and writes `src/planet_physics.json` (full registry export) next to itself.

Each of the six seeded planets carries authored inputs (gravity, radius,
pressure, temperature, atmosphere composition, wind, humidity,
precipitation, surface, ocean density) and every renderer-facing quantity
is derived from those inputs with the standard formulas listed at the end
of this file. Gravity spans 0.65g to 1.28g so fauna stride, flora sway,
wave period, precipitation fall speed and atmospheric scale height all
read differently per world, from the same code path.

## Per-planet values (exact output of the module)

| Seed | Planet | Biome | Gravity | Pressure | Temp | Wind (Beaufort) | Waves Hs / Tp / L | Weather | Surface |
|---|---|---|---|---|---|---|---|---|---|
| 20261 | Luph-73 | lush | 9.50 m/s2 (0.968g) | 101.0 kPa | 24 C | 6.5 m/s at 70 deg, gust x1.45 (4) | 0.934 m / 4.90 s / 36.3 m | rain 4.2 mm/h, fall 6.543 m/s, humidity 0.82 | wet loam forest floor, friction 0.55, albedo 0.14 |
| 20262 | Simidr-19 | savanna | 8.20 m/s2 (0.836g) | 94.0 kPa | 28 C | 8.8 m/s at 115 deg, gust x1.70 (5) | 1.983 m / 7.69 s / 77.1 m | dust 0.6 mm/h equiv, fall 0.099 m/s, humidity 0.34 | dry grassland, friction 0.48, albedo 0.25 |
| 20263 | Thokaor-23 | violet_ocean | 11.20 m/s2 (1.142g) | 124.0 kPa | 19 C | 11.5 m/s at 200 deg, gust x1.55 (6) | 2.480 m / 7.36 s / 96.5 m | rain 7.5 mm/h, fall 6.278 m/s, humidity 0.90 | violet ocean shore, friction 0.38, albedo 0.08 |
| 20264 | Ylaeio-2 | crystal | 6.40 m/s2 (0.652g) | 62.0 kPa | 8 C | 5.2 m/s at 320 deg, gust x1.35 (3) | 0.887 m / 5.82 s / 34.5 m | crystal_dust 0.9 mm/h equiv, fall 0.337 m/s, humidity 0.48 | crystal fields, friction 0.42, albedo 0.55 |
| 20265 | Lukaph-62 | ember, ringed | 12.60 m/s2 (1.284g) | 148.0 kPa | 46 C | 13.8 m/s at 250 deg, gust x1.90 (6) | 3.174 m / 7.85 s / 123.5 m | ash 2.8 mm/h equiv, fall 1.748 m/s, humidity 0.14 | basalt ash plain, friction 0.62, albedo 0.10 |
| 20266 | Ekmi-9 | frost, ringed | 7.10 m/s2 (0.724g) | 78.0 kPa | -18 C | 9.6 m/s at 15 deg, gust x1.60 (5) | 2.726 m / 9.69 s / 106.0 m | snow 3.1 mm/h equiv, fall 1.652 m/s, humidity 0.66 | snow ice, friction 0.18, albedo 0.72 |

## Atmosphere and derived values

| Seed | Planet | Atmosphere (fractions) | Mean molar mass | Scale height H | Air density | Rayleigh rel. | Escape velocity | Ocean density |
|---|---|---|---|---|---|---|---|---|
| 20261 | Luph-73 | N2 0.76, O2 0.22, CO2 0.01, H2O 0.01 | 28.95 g/mol | 8.98 km | 1.184 kg/m3 | 0.975 | 10.78 km/s | 1025 kg/m3 |
| 20262 | Simidr-19 | N2 0.72, O2 0.19, CO2 0.07, Ar 0.02 | 30.13 g/mol | 10.13 km | 1.131 kg/m3 | 0.942 | 9.48 km/s | 1020 kg/m3 |
| 20263 | Thokaor-23 | N2 0.62, O2 0.18, CO2 0.08, H2O 0.08, Ar 0.04 | 29.69 g/mol | 7.31 km | 1.516 kg/m3 | 1.290 | 13.25 km/s | 1085 kg/m3 |
| 20264 | Ylaeio-2 | N2 0.55, O2 0.12, CO2 0.20, Ar 0.10, He 0.03 | 32.16 g/mol | 11.36 km | 0.853 kg/m3 | 0.724 | 7.70 km/s | 1120 kg/m3 |
| 20265 | Lukaph-62 | CO2 0.55, N2 0.30, SO2 0.05, O2 0.05, Ar 0.05 | 39.41 g/mol | 5.34 km | 2.198 kg/m3 | 2.021 | 14.38 km/s | 1150 kg/m3 |
| 20266 | Ekmi-9 | N2 0.72, O2 0.10, CH4 0.10, CO2 0.03, Ar 0.05 | 28.29 g/mol | 10.56 km | 1.040 kg/m3 | 0.966 | 8.43 km/s | 1010 kg/m3 |

## Motion and weather derived values

| Seed | Planet | Whitecap fraction | Fog extinction / visibility | Cloud drift | Fauna stride | Flora sway | Bird flap | Dust uplift threshold (wind above?) |
|---|---|---|---|---|---|---|---|---|
| 20261 | Luph-73 | 0.00214 | 0.005986 /m, 654 m | 13.98 m/s | 1.723 Hz | 0.200 Hz | 2.382 Hz | 6.94 m/s (no, wet ground holds) |
| 20262 | Simidr-19 | 0.00557 | 0.000900 /m, 4347 m | 17.20 m/s | 1.601 Hz | 0.186 Hz | 2.238 Hz | 3.10 m/s (yes, dust lifts) |
| 20263 | Thokaor-23 | 0.02285 | 0.014516 /m, 269 m | 18.56 m/s | 1.871 Hz | 0.217 Hz | 2.432 Hz | 5.18 m/s (yes, shore spray and sand) |
| 20264 | Ylaeio-2 | 0.00057 | 0.001350 /m, 2898 m | 9.69 m/s | 1.414 Hz | 0.164 Hz | 2.122 Hz | 2.59 m/s (yes, crystal dust lifts) |
| 20265 | Lukaph-62 | 0.08021 | 0.004200 /m, 931 m | 24.51 m/s | 1.984 Hz | 0.231 Hz | 2.350 Hz | 2.67 m/s (yes, ash lifts) |
| 20266 | Ekmi-9 | 0.00650 | 0.003945 /m, 992 m | 16.25 m/s | 1.490 Hz | 0.173 Hz | 2.127 Hz | 1.95 m/s (yes, blowing snow) |

Reading the table: Ekmi-9 has the longest wave period (9.69 s) and a tall
sea for its wind because low gravity lets waves grow slower and longer;
Lukaph-62 pairs the strongest wind with the densest, heaviest atmosphere,
so Rayleigh scattering is twice Earth's, whitecaps cover 8 percent of the
sea surface, and fauna stride and flora sway run fastest. Ylaeio-2 has the
thinnest air, the tallest scale height, the slowest stride and sway, and
crystal dust that falls at only 0.337 m/s, so it hangs and glitters.

## Renderer interface

`physics_for(seed)` returns a flat numeric dict for the renderer:
`g_rel`, `wind_ms`, `wind_dir_rad`, `wave_amp_m`, `wave_len_m`,
`wave_omega`, `whitecap_fraction`, `precip_type_code` (int: rain 0,
dust 1, mist 2, crystal_dust 3, ash 4, snow 5), `precip_fall_ms`,
`precip_rate`, `fog_extinction`, `cloud_drift_ms`, `flora_sway_hz`,
`fauna_stride_hz`, `bird_flap_hz`, `rayleigh_rel`, `scale_height_km`,
`air_density`, `beaufort`, `gust_factor`. All values are floats except
`precip_type_code`. `full_registry()` returns the nested authored plus
derived dict exported to `planet_physics.json`, including the four
Gerstner components per planet (wavelength, amplitude, direction spread
around the wind direction at -28, -10, +12, +30 degrees, phase and group
speed from dispersion, steepness Q 0.80 / 0.60 / 0.42 / 0.28 under the
Tessendorf clamp).

## Formulas and industry references

- Escape velocity `v = sqrt(2 g R)`. Classical mechanics.
- Atmospheric scale height `H = R_univ T / (mu g)` with mean molar mass
  `mu` from composition. Hydrostatic equilibrium with the ideal gas law,
  standard atmospheric physics.
- Surface air density `rho = P mu / (R_univ T)`. Ideal gas law.
- Rayleigh scattering relative strength proportional to number density
  (pressure over temperature) times composition-weighted molecular
  polarizability, normalised to Earth. Rayleigh scattering theory;
  polarizabilities are approximate relative values (N2 = 1.00, CO2 = 1.85,
  SO2 = 2.40, He = 0.13, and so on).
- Significant wave height, fully developed sea:
  `Hs = 0.21 U^2 / g`. Pierson-Moskowitz spectrum (Pierson and Moskowitz,
  1964). JONSWAP (Hasselmann et al., 1973) is the fetch-limited refinement
  of the same spectral family; these worlds use the fully developed
  Pierson-Moskowitz limit because no fetch geometry is authored yet.
- Peak wave period from the Pierson-Moskowitz spectral peak:
  `omega_p = 0.877 g / U`, so `Tp = 2 pi U / (0.877 g)`.
- Deep-water dispersion `omega^2 = g k`, phase speed `c = omega / k`,
  group speed `c / 2`. Linear wave theory, deep-water limit.
- Gerstner wave components after the Gerstner trochoidal wave model as
  used in real-time ocean rendering following Tessendorf, "Simulating
  Ocean Water" (SIGGRAPH course notes): four components per planet with
  wavelength, amplitude, direction spread, dispersion phase speed, and a
  steepness factor Q clamped by `Q <= 0.75 / (k A N)` so crests sharpen
  without looping.
- Whitecap fraction `W = 3.84e-6 U^3.41` (Monahan and O'Muircheartaigh,
  1980), with U scaled by `sqrt(rho_air / 1.225)` so denser atmospheres
  raise more whitecaps at the same wind speed.
- Beaufort number from 10 m wind speed thresholds. Beaufort wind force
  scale (WMO).
- Precipitation terminal fall speed: inertial drag balance
  `v = sqrt(4 g d rho_p / (3 Cd rho_air))` for particles over 100
  micrometres (rain, ash, snow), Stokes drag
  `v = (rho_p - rho_air) g d^2 / (18 eta)` for finer particles (mist,
  dust, crystal dust), where the inertial formula overestimates fall
  speed. Particle diameter, density and drag coefficient are authored
  per precipitation type.
- Fauna stride frequency by Froude dynamic similarity:
  `f = 0.5 sqrt(g / L_leg)`, reference leg 0.8 m (Alexander, Principles
  of Animal Locomotion). The 0.5 coefficient is the usual walking
  Froude-number calibration.
- Flora sway as a pendulum: `f = sqrt(g / L_canopy) / (2 pi)`,
  reference canopy 6 m.
- Bird flap frequency `f = 2.4 sqrt(g / g_earth) (1.225 / rho_air)^0.25`
  Hz. Authored allometric approximation: stronger gravity demands faster
  flapping, denser air gives more lift per stroke.
- Cloud drift from the wind power-law profile `U(z) = U10 (z / 10)^alpha`
  at z = 1200 m, alpha authored per surface roughness class.
- Fog extinction coefficient in Koschmieder form `beta = 3.912 /
  visibility`, visibility modelled empirically from relative humidity
  above 0.55 scaled by pressure, plus precipitation extinction terms.
  Authored empirical fit, labelled as such.
- Dust and ash uplift threshold: Bagnold (1941) threshold friction
  velocity `u*_t = 0.1 sqrt(((rho_grain - rho_air) / rho_air) g d)`,
  converted to a 10 m wind with the logarithmic profile
  `U10 = (u*_t / kappa) ln(10 / z0)`, kappa = 0.41 (von Karman
  constant), roughness length z0 authored per surface.

## Validation

Running `python3 src/planet_physics.py` asserts and prints PASS lines:
composition fractions sum to 1.0 for all six planets; dispersion
`omega^2 = g k` holds for the peak wave and every Gerstner component with
steepness Q inside its clamp; scale height ordering is inverse to gravity
ordering; the low-gravity planet has a longer wave period and higher Hs
than the high-gravity planet at the same 10 m/s wind; precipitation fall
speed increases with gravity for every precipitation type; fauna stride
and flora sway frequency increase with gravity; six distinct gravity
levels span 0.65g to 1.28g; `physics_for` returns the flat renderer dict
for every seed.

## Honest limits

- Planet inputs are authored, not measured. The formulas are the standard
  industry ones named above, but the input values are show choices.
- This is a CPU-side parameter source for the renderer, not a fluid
  simulation. Waves are a four-component Gerstner sum standing in for a
  Tessendorf FFT ocean; there is no fetch-limited JONSWAP growth, no wave
  breaking model beyond the whitecap fraction, and no shallow-water
  shoaling.
- Weather is parameterised, not integrated: wind, humidity and
  precipitation are steady per-planet values with a gust factor, not a
  time-stepped atmosphere. Fog extinction and bird flap frequency are
  labelled empirical approximations.
- Own code and textbook formulas only. No GTA or No Man's Sky assets,
  values or material are used or claimed.
