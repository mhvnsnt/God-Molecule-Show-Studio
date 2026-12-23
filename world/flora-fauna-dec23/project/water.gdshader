shader_type spatial;
// Registry Gerstner water (FFT ocean NOT executed: no Vulkan ICD on
// this VM, labelled). 4 Gerstner components (amplitude scaled by
// gravity/wind from registry), fresnel, shore foam lace, whitecap
// crest foam, sun glint by day, moon glint by night.
uniform vec4 deep : source_color = vec4(0.01, 0.10, 0.16, 1.0);
uniform vec4 shallow : source_color = vec4(0.05, 0.30, 0.36, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.55, 0.72, 0.90, 1.0);
uniform float amp = 0.25;
uniform float flat_mode = 0.0;
uniform float upgrade_amt = 0.0;
uniform float whitecap = 0.0;
uniform vec4 foam_color : source_color = vec4(0.96, 0.99, 1.0, 1.0);
uniform vec3 sun_dir = vec3(0.62, 0.72, -0.45);
uniform vec3 moon_dir = vec3(-0.5, 0.6, 0.45);
uniform float day_factor = 1.0;
uniform float wave_speed = 1.0;
uniform float wind_ms = 6.5;
varying vec3 wpos;
varying float crest_v;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x),
		mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	vec3 p = VERTEX;
	float t = TIME * wave_speed;
	vec2 dirs[4] = vec2[4](vec2(0.97, -0.22), vec2(1.0, 0.09), vec2(0.89, 0.45), vec2(0.71, 0.71));
	float lens[4] = float[4](53.0, 33.0, 20.0, 11.0);
	float amps[4] = float[4](1.0, 0.55, 0.33, 0.18);
	float qs[4] = float[4](0.8, 0.6, 0.42, 0.28);
	float h = 0.0;
	vec2 horiz = vec2(0.0);
	float crest = 0.0;
	for (int i = 0; i < 4; i++) {
		float k = 6.28318 / lens[i];
		float phase = k * dot(dirs[i], p.xz) - t * sqrt(9.81 * k) * 0.55;
		float a = amp * amps[i];
		h += a * sin(phase);
		horiz += qs[i] * a * dirs[i] * cos(phase);
		crest += amps[i] * (0.5 + 0.5 * sin(phase));
	}
	p.y += h * (0.55 + 0.45 * upgrade_amt);
	p.xz += horiz * upgrade_amt;
	crest_v = crest / 2.06;
	VERTEX = p;
	wpos = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}
void fragment() {
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	float rip = noise(wpos.xz * 0.55 + TIME * wave_speed * vec2(0.35, 0.22));
	float rip2 = noise(wpos.xz * 1.7 - TIME * wave_speed * vec2(0.5, 0.3));
	NORMAL = normalize(NORMAL + vec3(rip - 0.5, 0.0, rip2 - 0.5) * (0.10 + wind_ms * 0.012) * upgrade_amt);
	vec3 alb = mix(deep.rgb, shallow.rgb, 0.35 + 0.3 * sin(wpos.x * 0.05 + TIME * 0.4));
	float r = length(wpos.xz);
	alb = mix(shallow.rgb, alb, smoothstep(70.0, 130.0, r));
	alb = mix(alb, sky_tint.rgb, fres * 0.5 * (0.35 + 0.65 * day_factor));
	ALBEDO = mix(alb, deep.rgb, flat_mode);
	ROUGHNESS = mix(0.10, 0.9, flat_mode);
	SPECULAR = mix(0.9, 0.2, flat_mode);
	EMISSION = sky_tint.rgb * fres * 0.04 * day_factor * (1.0 - flat_mode);
	float foam_band = smoothstep(62.0, 84.0, r) * (1.0 - smoothstep(92.0, 118.0, r));
	float foam_wave = 0.5 + 0.5 * sin(r * 0.85 - TIME * 1.7 * wave_speed + sin(atan(wpos.z, wpos.x) * 7.0) * 1.6);
	float lace = noise(wpos.xz * 1.35 + TIME * 0.35) * 0.6 + noise(wpos.xz * 3.6 - TIME * 0.5) * 0.4;
	float foam = foam_band * smoothstep(0.45, 0.95, foam_wave * 0.65 + lace * 0.55)
		* clamp(0.55 + wind_ms * 0.05, 0.55, 1.25) * mix(0.75, 1.0, upgrade_amt);
	float cap = smoothstep(0.72, 0.97, crest_v + (lace - 0.5) * 0.22)
		* clamp(whitecap * 16.0, 0.0, 0.9) * upgrade_amt;
	float foam_all = clamp(foam + cap, 0.0, 1.0) * (0.55 + 0.45 * day_factor);
	ALBEDO = mix(ALBEDO, foam_color.rgb, clamp(foam_all, 0.0, 0.92));
	ROUGHNESS = mix(ROUGHNESS, 0.55, clamp(foam_all, 0.0, 1.0));
	vec3 hv = normalize(normalize(VIEW) + normalize(sun_dir));
	float glint = pow(clamp(dot(normalize(NORMAL), hv), 0.0, 1.0), 240.0);
	EMISSION += vec3(1.0, 0.92, 0.76) * glint * 1.6 * day_factor * upgrade_amt;
	vec3 hm = normalize(normalize(VIEW) + normalize(moon_dir));
	float mglint = pow(clamp(dot(normalize(NORMAL), hm), 0.0, 1.0), 300.0);
	EMISSION += vec3(0.72, 0.82, 1.0) * mglint * 1.1 * (1.0 - day_factor) * upgrade_amt;
	float spark = pow(0.5 + 0.5 * sin(wpos.x * 6.1 + TIME * 2.3) * sin(wpos.z * 5.3 - TIME * 1.9), 18.0);
	EMISSION += vec3(1.0, 0.94, 0.80) * spark * 0.35 * day_factor * upgrade_amt;
}
