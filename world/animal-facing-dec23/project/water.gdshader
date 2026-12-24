shader_type spatial;
// Gerstner-style 4-wave water (FFT ocean NOT executed: no Vulkan ICD on
// this VM, labelled honestly). Analytic normals, wavy shore foam,
// whitecaps, fresnel sky reflection, horizon haze so no ruler edge.
uniform vec4 deep : source_color = vec4(0.01, 0.10, 0.16, 1.0);
uniform vec4 shallow : source_color = vec4(0.05, 0.30, 0.36, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.55, 0.72, 0.90, 1.0);
uniform float amp = 0.25;
uniform float flat_mode = 0.0;
uniform float upgrade_amt = 1.0;
uniform float whitecap = 0.0;
uniform vec4 foam_color : source_color = vec4(0.96, 0.99, 1.0, 1.0);
varying vec3 wpos;
varying float crest_v;
float wave_h(vec2 p, float t) {
	return sin(p.x * 0.16 + t * 1.25) + 0.55 * sin(p.y * 0.27 - t * 1.6)
		+ 0.32 * sin((p.x + p.y) * 0.45 + t * 2.15)
		+ 0.18 * sin((p.x - p.y) * 0.9 - t * 2.8);
}
void vertex() {
	vec3 p = VERTEX;
	float h = wave_h(p.xz, TIME);
	crest_v = h;
	p.y += amp * h * (1.0 - flat_mode);
	// Gerstner-style horizontal pinch toward crests
	p.x += amp * 0.35 * cos(p.x * 0.16 + TIME * 1.25) * (1.0 - flat_mode);
	p.z += amp * 0.25 * cos(p.z * 0.27 - TIME * 1.6) * (1.0 - flat_mode);
	VERTEX = p;
	wpos = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	float e = 1.4;
	float hx = wave_h(p.xz + vec2(e, 0.0), TIME) - wave_h(p.xz - vec2(e, 0.0), TIME);
	float hz = wave_h(p.xz + vec2(0.0, e), TIME) - wave_h(p.xz - vec2(0.0, e), TIME);
	NORMAL = normalize(vec3(-hx * amp * 0.55, 2.0 * e, -hz * amp * 0.55));
}
void fragment() {
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	float r = length(wpos.xz);
	float ang = atan(wpos.z, wpos.x);
	// wavy shoreline: foam edge radius breathes with angle + time
	float shore_r = 86.0 + sin(ang * 7.0 + TIME * 0.7) * 5.0 + sin(ang * 13.0 - TIME * 1.1) * 2.5;
	float foam_band = smoothstep(shore_r - 22.0, shore_r - 4.0, r) * (1.0 - smoothstep(shore_r + 6.0, shore_r + 26.0, r));
	float foam_wave = 0.5 + 0.5 * sin(r * 0.9 - TIME * 1.9 + sin(ang * 9.0) * 2.2);
	float foam = foam_band * smoothstep(0.55, 0.92, foam_wave) * upgrade_amt;
	float cap = smoothstep(1.15, 1.6, crest_v) * clamp(whitecap * 16.0, 0.0, 0.85) * upgrade_amt;
	vec3 alb = mix(deep.rgb, shallow.rgb, 0.35 + 0.3 * sin(wpos.x * 0.05 + TIME * 0.4) + foam_band * 0.25);
	alb = mix(alb, sky_tint.rgb, fres * 0.55);
	// horizon haze: distant water melts into sky, no straight edge
	float haze = smoothstep(95.0, 240.0, r);
	alb = mix(alb, sky_tint.rgb * 1.05, haze * 0.92);
	ALBEDO = mix(alb, deep.rgb, flat_mode);
	ALBEDO = mix(ALBEDO, foam_color.rgb, clamp(foam + cap, 0.0, 1.0) * 0.85);
	ROUGHNESS = mix(mix(0.08, 0.55, clamp(foam + cap, 0.0, 1.0)), 0.9, flat_mode);
	SPECULAR = mix(0.95, 0.2, flat_mode);
	float spark = pow(0.5 + 0.5 * sin(wpos.x * 6.1 + TIME * 2.3) * sin(wpos.z * 5.3 - TIME * 1.9), 18.0);
	EMISSION = sky_tint.rgb * fres * 0.05 + vec3(1.0, 0.94, 0.8) * spark * 0.45 * upgrade_amt;
}
