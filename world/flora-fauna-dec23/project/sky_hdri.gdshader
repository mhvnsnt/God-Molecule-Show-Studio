shader_type sky;
// CC0 HDRI sky + analytic atmosphere science: Rayleigh scattering
// (beta from planet composition/pressure, phase 1+cos^2) and Mie
// forward scattering (Henyey-Greenstein g=0.76, humidity aerosol),
// horizon haze, sun disc/halo, moon disc + glow, night darkening.
uniform sampler2D pano : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float energy = 1.0;
uniform float upgrade_amt = 0.0;
uniform vec4 horizon_color : source_color = vec4(0.72, 0.88, 0.82, 1.0);
uniform vec4 sun_color : source_color = vec4(1.0, 0.96, 0.88, 1.0);
uniform vec3 sun_dir = vec3(0.62, 0.72, -0.45);
uniform vec3 moon_dir = vec3(-0.5, 0.6, 0.45);
uniform float day_factor = 1.0;
uniform float rayleigh_beta = 1.0;
uniform float mie_beta = 1.0;
void sky() {
	vec2 uv = vec2(atan(EYEDIR.x, EYEDIR.z) / 6.2831853 + 0.5,
		acos(clamp(EYEDIR.y, -1.0, 1.0)) / 3.14159265);
	vec3 c = textureLod(pano, uv, 0.0).rgb;
	vec3 col = c * tint.rgb * energy * mix(0.10, 1.0, day_factor);
	vec3 dir = normalize(EYEDIR);
	float mu = clamp(dot(dir, normalize(sun_dir)), -1.0, 1.0);
	// Rayleigh: blue-weighted, stronger near horizon (air mass)
	float air_mass = 1.0 / max(dir.y + 0.18, 0.08);
	vec3 ray_col = vec3(0.20, 0.42, 0.95) * rayleigh_beta * 0.055
		* (1.0 + mu * mu) * clamp(air_mass, 0.6, 3.2);
	// Mie: Henyey-Greenstein forward lobe around the sun
	float g = 0.76;
	float mie_phase = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * mu, 1.5);
	vec3 mie_col = sun_color.rgb * mie_beta * 0.016 * mie_phase;
	// Sunset reddening: long path extinguishes blue first
	vec3 sunset = vec3(1.0, 0.38, 0.16) * pow(clamp(mu, 0.0, 1.0), 6.0)
		* clamp(1.0 - day_factor, 0.0, 1.0) * clamp(1.0 - abs(dir.y) * 2.2, 0.0, 1.0) * 0.9;
	col += (ray_col + mie_col) * day_factor * upgrade_amt + sunset * upgrade_amt;
	float haze = (1.0 - smoothstep(0.0, 0.34, abs(dir.y))) * upgrade_amt;
	col = mix(col, horizon_color.rgb * mix(0.12, 1.05, day_factor), haze * 0.18);
	float sd = clamp(mu, 0.0, 1.0);
	col += sun_color.rgb * (pow(sd, 350.0) * 1.6 + pow(sd, 90.0) * 0.55 + pow(sd, 8.0) * 0.16)
		* upgrade_amt * day_factor;
	// Moon: disc + halo, visible as day fades
	float md = clamp(dot(dir, normalize(moon_dir)), 0.0, 1.0);
	float moon_disc = smoothstep(0.9993, 0.9997, md);
	col += vec3(0.88, 0.92, 1.0) * (moon_disc * 1.35 + pow(md, 180.0) * 0.28)
		* (1.0 - day_factor) * upgrade_amt;
	// Faint stars at night (hash sparkle, labelled decorative)
	vec3 cell = floor(dir * 220.0);
	float star = step(0.9985, fract(sin(dot(cell, vec3(12.9898, 78.233, 37.719))) * 43758.5453));
	col += vec3(star) * 0.55 * (1.0 - day_factor) * smoothstep(0.05, 0.4, dir.y) * upgrade_amt;
	COLOR = col;
}
