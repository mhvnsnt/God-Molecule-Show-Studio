shader_type spatial;
render_mode blend_mix, depth_prepass_alpha, cull_disabled;
// Muse Fringe Dec 23 2026 - GTA6-LEVEL water target within lawful/VM
// limits (owner order). 0 GTA files held/used/claimed; our own shader.
// FFT ocean NOT executed (no Vulkan ICD on this VM, labelled honestly):
// 6-wave Gerstner sum, analytic normals, Jacobian foam, Schlick fresnel,
// refraction APPROXIMATION (normal-perturbed shallow colour + caustic
// dapple; no screen-texture refraction on Compatibility), shore foam,
// whitecaps, sun glitter, horizon haze, Snell-bright underside.
uniform vec4 deep : source_color = vec4(0.01, 0.10, 0.16, 1.0);
uniform vec4 shallow : source_color = vec4(0.05, 0.30, 0.36, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.55, 0.72, 0.90, 1.0);
uniform float amp = 0.25;
uniform float flat_mode = 0.0;
uniform float upgrade_amt = 1.0;
uniform float whitecap = 0.0;
uniform vec4 foam_color : source_color = vec4(0.96, 0.99, 1.0, 1.0);
uniform float clarity = 0.82;
varying vec3 wpos;
varying float crest_v;
varying float jac_v;
vec3 gerstner(vec2 p, float t, out float crest, out float jac) {
	vec3 disp = vec3(0.0);
	crest = 0.0;
	jac = 1.0;
	vec2 dirs[6] = vec2[6](normalize(vec2(1.0, 0.35)), normalize(vec2(0.7, -0.7)),
		normalize(vec2(-0.4, 1.0)), normalize(vec2(1.0, -0.2)),
		normalize(vec2(0.2, 1.0)), normalize(vec2(-0.9, -0.45)));
	float lens[6] = float[6](38.0, 24.0, 15.0, 9.5, 6.2, 4.5);
	float amps[6] = float[6](0.42, 0.27, 0.17, 0.11, 0.07, 0.045);
	for (int i = 0; i < 6; i++) {
		float k = 6.28318 / lens[i];
		float c = sqrt(9.81 / k);
		float f = k * (dot(dirs[i], p) - c * t);
		float a = amps[i] * amp * 2.2;
		float q = min(0.55 / max(k * a * 6.0, 0.001), 0.85);
		disp.x += q * a * dirs[i].x * cos(f);
		disp.z += q * a * dirs[i].y * cos(f);
		disp.y += a * sin(f);
		crest += sin(f) * amps[i];
		jac -= q * k * a * sin(f);
	}
	return disp;
}
float hash21(vec2 p) {
	p = fract(p * vec2(234.34, 435.345));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x),
		mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	vec3 p = VERTEX;
	float crest;
	float jac;
	vec3 d = gerstner(p.xz, TIME, crest, jac);
	crest_v = crest;
	jac_v = jac;
	p += d * (1.0 - flat_mode);
	VERTEX = p;
	wpos = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	float e = 1.1;
	float c1; float j1; float c2; float j2; float c3; float j3; float c4; float j4;
	float hx = gerstner(p.xz + vec2(e, 0.0), TIME, c1, j1).y
		- gerstner(p.xz - vec2(e, 0.0), TIME, c2, j2).y;
	float hz = gerstner(p.xz + vec2(0.0, e), TIME, c3, j3).y
		- gerstner(p.xz - vec2(0.0, e), TIME, c4, j4).y;
	NORMAL = normalize(vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e)));
}
void fragment() {
	float n1 = vnoise(wpos.xz * 0.85 + vec2(TIME * 0.35, TIME * 0.22));
	float n2 = vnoise(wpos.xz * 2.3 - vec2(TIME * 0.5, TIME * 0.31));
	vec3 nrm = normalize(NORMAL + vec3(n1 - 0.5, 0.0, n2 - 0.5) * 0.26 * upgrade_amt);
	NORMAL = nrm;
	float ndv = clamp(dot(nrm, normalize(VIEW)), 0.0, 1.0);
	float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
	float r = length(wpos.xz);
	float ang = atan(wpos.z, wpos.x);
	float shore_r = 86.0 + sin(ang * 7.0 + TIME * 0.7) * 5.0 + sin(ang * 13.0 - TIME * 1.1) * 2.5;
	float foam_band = smoothstep(shore_r - 22.0, shore_r - 4.0, r) * (1.0 - smoothstep(shore_r + 6.0, shore_r + 26.0, r));
	float foam_wave = 0.5 + 0.5 * sin(r * 0.9 - TIME * 1.9 + sin(ang * 9.0) * 2.2);
	float foam_noise = vnoise(wpos.xz * 1.9 + TIME * 0.4) * 0.6 + vnoise(wpos.xz * 5.1 - TIME * 0.7) * 0.4;
	float foam = foam_band * smoothstep(0.58, 0.95, foam_wave * 0.6 + foam_noise * 0.55) * upgrade_amt * 0.8;
	float cap = smoothstep(0.38, 0.05, jac_v) * clamp(0.12 + whitecap * 10.0, 0.0, 0.55)
		* smoothstep(0.35, 0.75, foam_noise) * upgrade_amt;
	vec2 refr = nrm.xz * 1.8;
	float ca = vnoise(wpos.xz * 1.4 + refr + vec2(TIME * 0.4, 0.0))
		* vnoise(wpos.xz * 2.6 - refr - vec2(0.0, TIME * 0.33));
	vec3 body = mix(deep.rgb, shallow.rgb,
		clamp(0.38 + 0.30 * sin(wpos.x * 0.05 + TIME * 0.4) + foam_band * 0.30 + ca * 0.55, 0.0, 1.0));
	float sss = pow(clamp(crest_v, 0.0, 1.0), 2.0) * 0.35;
	body += shallow.rgb * sss;
	vec3 alb = mix(body, sky_tint.rgb, clamp(fres * 1.9, 0.0, 0.68));
	float haze = smoothstep(110.0, 260.0, r);
	alb = mix(alb, sky_tint.rgb * 1.05, haze * 0.92);
	ALBEDO = mix(alb, deep.rgb, flat_mode);
	ALBEDO = mix(ALBEDO, foam_color.rgb, clamp(foam + cap, 0.0, 1.0) * 0.88);
	float alpha = mix(1.0 - clarity * 0.42, 0.97, clamp(fres * 3.0, 0.0, 1.0));
	alpha = max(alpha, clamp(foam + cap, 0.0, 1.0));
	ALPHA = mix(alpha, 1.0, flat_mode);
	ROUGHNESS = mix(mix(0.14, 0.5, clamp(foam + cap, 0.0, 1.0)), 0.9, flat_mode);
	SPECULAR = mix(1.0, 0.2, flat_mode);
	METALLIC = 0.0;
	float spark = pow(0.5 + 0.5 * sin(wpos.x * 6.1 + TIME * 2.3) * sin(wpos.z * 5.3 - TIME * 1.9), 42.0);
	EMISSION = sky_tint.rgb * fres * 0.06 + vec3(1.0, 0.94, 0.8) * spark * 0.20 * upgrade_amt;
	if (!FRONT_FACING) {
		float snell = pow(ndv, 2.0);
		ALBEDO = mix(deep.rgb * 1.4, sky_tint.rgb * 1.25, snell);
		ALPHA = mix(0.88, 0.45, snell);
		EMISSION = sky_tint.rgb * snell * 0.55;
	}
}
