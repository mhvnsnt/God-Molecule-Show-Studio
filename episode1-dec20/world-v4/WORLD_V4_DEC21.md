# God Molecule world v4 physics, Dec 21 2026 (owner verdict pending)

Built on owner thumbs-up v3. Owner order: top industry waves, wind,
different gravity levels per planet, different atmosphere composition,
surfaces, environments and weather physics, wired into the worlds.
Proof 1280x720 24fps: clean 13.250s, cards 13.208s, side-by-side
v3 vs v4 (both moving) 10.625s, contact sheet. Title name only,
discovery cards now carry a physics line (gravity, wind, atmosphere,
weather), no em dashes in show text. Episode 1 posted cut untouched.
Mars floating head / double-head canon unchanged (no Mars material in
this world proof). 6 seeded planets (20261-20266) plus held splat
dive (1,113,883 splats, 5 levels) kept.

## Physics wired (src/planet_physics.py, registry PHYSICS_REGISTRY.md)
Authored per planet: gravity 0.65g to 1.28g, radius, pressure,
temperature, atmosphere composition, wind + gusts + direction,
humidity, precipitation type/rate, surface type/friction/albedo,
ocean density. Derived with standard formulas and validated by
8 asserts (all PASS): Pierson-Moskowitz significant wave height and
peak period (JONSWAP noted as fetch-limited refinement), deep-water
dispersion omega=sqrt(g*k), 4-component Gerstner waves around the
wind direction (Tessendorf steepness clamp), Beaufort number,
atmospheric scale height H=RT/(mu*g), air density, Rayleigh
scattering relative strength from composition/pressure, escape
velocity, whitecap fraction (Monahan), fog extinction + Koschmieder
visibility, cloud drift power-law profile, precipitation terminal
fall speed (inertial drag balance, Stokes for fine particles),
fauna stride frequency (Froude sqrt(g/L)), flora sway pendulum
frequency, bird flap frequency, Bagnold dust uplift threshold.

Per planet: Luph-73 0.97g N2/O2 rain; Simidr-19 0.84g dust;
Thokaor-23 1.14g dense wet air, heavy rain, densest fog;
Ylaeio-2 0.65g thin air, tallest scale height, crystal dust hangs
at 0.337 m/s fall; Lukaph-62 1.28g CO2/SO2 ash, Rayleigh 2.02x
Earth, whitecaps 8 percent, fastest stride/sway; Ekmi-9 0.72g
snow, longest wave period 9.69s. Full table in PHYSICS_REGISTRY.md.

## Renderer wiring (src/render.c, phys params via export_raw.py)
- Water: Gerstner-sum vertex waves, amplitude/wavelength from the
  wave spectrum, phase speed from dispersion at that planet gravity;
  normal-field chop and advection scaled by wind and gusts;
  whitecap foam from whitecap fraction plus shore foam.
- Weather precipitation particles by type: rain streaks, horizontal
  dust, crystal sparkle, ash, snow; fall speed from terminal
  velocity at that gravity/air density, drift from wind + gusts.
  Mist bank mode implemented (no current planet assigned mist).
- Atmosphere: orbital rim/halo thickness from scale height, strength
  from Rayleigh; surface fog density from Rayleigh, precipitation
  rate and fog extinction, fog colour saturated so weather haze does
  not wash the palette (20263 gate fix, see below).
- Motion: flora sway amplitude from wind/gusts, frequency pendulum
  sqrt(g/L); fauna stride/bob/wander Froude-scaled by gravity
  (low-g bounds higher, slower stride); birds flap sqrt(g), drift
  with wind, soar higher at low g; clouds drift at wind speed in
  wind direction, orbital and surface.

## Exact material state
NOT held / NOT used: 0 GTA VI meshes/textures/RAGE, 0 No Man's Sky
GAMEDATA/MBIN/tables, no pirated/leaked or commercial assets, nothing
claimed as GTA/NMS material. CC0 Poly Haven 2K maps re-pulled from
the manifest URLs, all 24 MD5-verified, plus own code, textbook
physics formulas and held splat only.

## Gate (v4 vs v3 frames, same timestamps, colourfulness/saturation)
13/13 pass. First pass was 12/13: 20263 surface colourfulness
0.2670 to 0.2304 (heavy rain + densest fog washing violet water).
Fixed by saturated fog colour, reduced fog-extinction contribution
and lighter rain alpha; final 20263 surface 0.2415 / saturation
0.4360, pass. Physics validation 8/8 PASS (composition sums,
dispersion, scale-height ordering, low-g longer period, fall speed
and stride/sway rising with gravity, six distinct gravities).

## Honest defects (eye-checked contact, cards, surface frames)
- Precipitation is screen-space particles, not volumetric weather;
  ash and dust read subtle in stills, clearer in motion.
- Water reflection still approximation; Gerstner vertex waves stand
  in for Tessendorf FFT ocean; wave length clamped to 64 scene units
  for the coarse grid, so the longest seas read shorter than spec.
- Flora sprites still cartoon/flat close; fauna bodies boxy prisms
  (known v3 defects, unchanged this wave).
- Steady weather per planet with gust modulation, no fronts/storm
  cells; CPU renderer, not real-time playable (Godot port lane).
- Splat outer level still diffuse cloud, not solid.

## Deliverables (sha256)
- god-molecule-world-v4-clean-dec21.mp4 13.250s
  fc0656727ffe0ae03b786bdebfe712059dbb753dde5a1fae8c6238379d1c1fa3
- god-molecule-world-v4-cards-dec21.mp4 13.208s
  77443d5f4140000027d2241341ce24bd223c7a75525903030095ccccb89809e2
- god-molecule-world-v4-sidebyside-dec21.mp4 10.625s
  8ae388a6648df21a7da8754290c145b1d4926fbff6f21c7fb18d62a204be8ee8
- god-molecule-world-v4-contact-dec21.jpg
  23e3a8240d8e35a9f56b71883ad899afb7ee36c0b0c910e2d79965c66d70c02d

## Ranked next
1. Owner verdict on v4 physics read (weather strength per planet).
2. Godot real-time port with same planet_physics registry driving
   Terrain3D/OceanFFT/Sky3D weather, playable fly.
3. Volumetric weather + storm fronts; FFT ocean on GPU route.
4. Fauna body geometry + flora close-up upgrade (known defects).
5. Own-copy NMS GAMEDATA / GTA readable archive routes when supplied.
