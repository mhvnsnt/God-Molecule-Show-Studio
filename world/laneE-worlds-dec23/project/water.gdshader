shader_type spatial;
// Registry Gerstner-style components (FFT ocean NOT executed: no Vulkan
// on this VM, labelled). Fresnel sky reflection + sun glint.
uniform vec4 deep : source_color = vec4(0.01, 0.10, 0.16, 1.0);
uniform vec4 shallow : source_color = vec4(0.05, 0.30, 0.36, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.55, 0.72, 0.90, 1.0);
uniform float amp = 0.25;
uniform float flat_mode = 0.0;
uniform float upgrade_amt = 0.0;
uniform float whitecap = 0.0;
uniform vec4 foam_color : source_color = vec4(0.96, 0.99, 1.0, 1.0);
varying vec3 wpos;
vec3 sun_glint() { return vec3(1.0, 0.94, 0.80); }
void vertex() {
	vec3 p = VERTEX;
	float t = TIME;
	p.y += amp * (sin(p.x * 0.17 + t * 1.28) + 0.55 * sin(p.z * 0.28 - t * 1.65)
		+ 0.3 * sin((p.x + p.z) * 0.47 + t * 2.2));
	VERTEX = p;
	wpos = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}
void fragment() {
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	vec3 alb = mix(deep.rgb, shallow.rgb, 0.35 + 0.3 * sin(wpos.x * 0.05 + TIME * 0.4));
	alb = mix(alb, sky_tint.rgb, fres * 0.5);
	ALBEDO = mix(alb, deep.rgb, flat_mode);
	ROUGHNESS = mix(0.10, 0.9, flat_mode);
	SPECULAR = mix(0.9, 0.2, flat_mode);
	EMISSION = sky_tint.rgb * fres * 0.04 * (1.0 - flat_mode);
	// Lane E: animated shore foam band + sun sparkle + shallow shelf.
	// Terrain shore sits near r 78-100 in the clearing island heightfield.
	float r = length(wpos.xz);
	float foam_band = smoothstep(62.0, 84.0, r) * (1.0 - smoothstep(92.0, 118.0, r));
	float foam_wave = 0.5 + 0.5 * sin(r * 0.85 - TIME * 1.7 + sin(atan(wpos.z, wpos.x) * 7.0) * 1.6);
	float foam = foam_band * smoothstep(0.62, 0.92, foam_wave) * upgrade_amt;
	ALBEDO = mix(ALBEDO, foam_color.rgb, foam * 0.85);
	ROUGHNESS = mix(ROUGHNESS, 0.55, foam);
	float spark = pow(0.5 + 0.5 * sin(wpos.x * 6.1 + TIME * 2.3) * sin(wpos.z * 5.3 - TIME * 1.9), 18.0);
	EMISSION += sun_glint() * spark * 0.5 * upgrade_amt;
	// Sea foam whitecaps: crest foam scaled by registry whitecap_fraction
	// (wind/gravity driven per planet; FFT ocean still NOT executed).
	float crest = sin(wpos.x * 0.17 + TIME * 1.28) + 0.55 * sin(wpos.z * 0.28 - TIME * 1.65);
	float cap = smoothstep(1.05, 1.45, crest) * clamp(whitecap * 14.0, 0.0, 0.85) * upgrade_amt;
	ALBEDO = mix(ALBEDO, foam_color.rgb, cap * 0.8);
}
