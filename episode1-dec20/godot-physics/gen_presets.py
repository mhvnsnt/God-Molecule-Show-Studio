import json, pathlib
src=json.load(open('/home/hatch/workspace/god-molecule-world-v4-dec21/src/planet_physics.json'))
order=["20261","20262","20263","20264","20265","20266"]
palettes={
 "20261":dict(sky_top=[0.16,0.38,0.66],sky_horizon=[0.72,0.88,0.82],fog=[0.58,0.76,0.69],grass=[0.16,0.30,0.11],grass_dark=[0.07,0.17,0.06],canopy=[0.08,0.28,0.10],trunk=[0.28,0.18,0.10],water_deep=[0.01,0.10,0.16],water_shallow=[0.05,0.36,0.42],sun=[1.0,0.96,0.88],sun_energy=1.15,particle=[0.75,0.85,0.95]),
 "20262":dict(sky_top=[0.20,0.44,0.78],sky_horizon=[0.95,0.85,0.62],fog=[0.86,0.75,0.55],grass=[0.45,0.42,0.18],grass_dark=[0.28,0.26,0.10],canopy=[0.30,0.36,0.13],trunk=[0.36,0.25,0.14],water_deep=[0.02,0.14,0.28],water_shallow=[0.10,0.42,0.55],sun=[1.0,0.92,0.78],sun_energy=1.3,particle=[0.85,0.72,0.45]),
 "20263":dict(sky_top=[0.27,0.20,0.55],sky_horizon=[0.76,0.60,0.85],fog=[0.53,0.47,0.72],grass=[0.16,0.28,0.30],grass_dark=[0.08,0.15,0.20],canopy=[0.20,0.24,0.42],trunk=[0.22,0.16,0.24],water_deep=[0.10,0.05,0.30],water_shallow=[0.38,0.22,0.62],sun=[0.92,0.85,1.0],sun_energy=1.0,particle=[0.80,0.82,1.0]),
 "20264":dict(sky_top=[0.45,0.66,0.90],sky_horizon=[0.90,0.95,1.0],fog=[0.80,0.87,0.95],grass=[0.55,0.68,0.72],grass_dark=[0.32,0.48,0.55],canopy=[0.55,0.85,0.88],trunk=[0.45,0.55,0.62],water_deep=[0.05,0.25,0.38],water_shallow=[0.45,0.78,0.85],sun=[0.95,0.98,1.0],sun_energy=1.2,particle=[0.85,0.95,1.0]),
 "20265":dict(sky_top=[0.38,0.20,0.15],sky_horizon=[0.88,0.52,0.28],fog=[0.66,0.40,0.26],grass=[0.24,0.16,0.11],grass_dark=[0.12,0.08,0.06],canopy=[0.20,0.10,0.07],trunk=[0.16,0.10,0.07],water_deep=[0.08,0.04,0.05],water_shallow=[0.55,0.22,0.08],sun=[1.0,0.72,0.50],sun_energy=1.05,particle=[0.55,0.50,0.48]),
 "20266":dict(sky_top=[0.34,0.50,0.72],sky_horizon=[0.92,0.96,1.0],fog=[0.83,0.90,0.96],grass=[0.82,0.88,0.94],grass_dark=[0.55,0.65,0.78],canopy=[0.16,0.32,0.34],trunk=[0.24,0.20,0.18],water_deep=[0.03,0.16,0.30],water_shallow=[0.35,0.60,0.78],sun=[0.92,0.96,1.0],sun_energy=1.1,particle=[0.97,0.98,1.0]),
}
out=[]
for k in order:
    v=src[k]; d=v['derived']
    p=dict(seed=int(k),name=v['name'],biome=v['biome'],gravity_ms2=v['gravity_ms2'],g_rel=d['g_rel'],
      pressure_kpa=v['pressure_kpa'],temperature_c=v['temperature_c'],wind_ms=v['wind_ms'],wind_dir_deg=v['wind_dir_deg'],
      gust_factor=v['gust_factor'],gust_wind_ms=d['gust_wind_ms'],beaufort=d['beaufort'],
      precip_type=v['precip_type'],precip_rate_mm_h=v['precip_rate_mm_h'],precip_fall_ms=d['precip_fall_ms'],
      humidity=v['humidity'],wave_hs_m=d['wave_hs_m'],wave_period_s=d['wave_period_s'],wave_wavelength_m=d['wave_peak_wavelength_m'],
      wave_phase_speed_ms=d['wave_phase_speed_ms'],whitecap_fraction=d['whitecap_fraction'],
      fog_extinction_per_m=d['fog_extinction_per_m'],fog_visibility_m=d['fog_visibility_m'],
      flora_sway_hz=d['flora_sway_hz'],bird_flap_hz=d['bird_flap_hz'],cloud_drift_ms=d['cloud_drift_ms'],
      fauna_stride_hz=d['fauna_stride_hz'],air_density_kg_m3=d['air_density_kg_m3'],rayleigh_rel=d['rayleigh_rel'],
      scale_height_km=d['scale_height_km'],atmosphere=v['atmosphere'],palette=palettes[k],
      gerstner=[dict(amplitude_m=g['amplitude_m'],wavelength_m=g['wavelength_m'],phase_speed_ms=g['phase_speed_ms'],direction_rad=g['direction_rad'],steepness_q=g['steepness_q']) for g in d['gerstner_components']])
    out.append(p)
pathlib.Path('/home/hatch/workspace/god-molecule-godot-physics-dec21/project/planet_presets.json').write_text(json.dumps(out,indent=1)+'\n')
print('presets',len(out),[p['name'] for p in out])
