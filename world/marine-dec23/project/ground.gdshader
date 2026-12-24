shader_type spatial;
// So Real v15-v17 systems: full-PBR sibling maps (diffuse+normal),
// authored normal strength, grime/weathering macro variation so the
// ground stops reading as a uniform slab. flat_mode = before baseline.
uniform sampler2D grass_alb : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D grass_nor : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D rock_alb : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D rock_nor : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D grass_rough : filter_linear_mipmap, repeat_enable;
uniform vec4 grass_tint : source_color = vec4(1.0);
uniform vec4 rock_tint : source_color = vec4(1.0);
uniform float uv_scale = 0.35;
uniform float grime_amt = 1.0;
uniform float flat_mode = 0.0;
uniform float upgrade_amt = 0.0;
uniform vec4 caustic_tint : source_color = vec4(0.65, 0.9, 1.0, 1.0);
uniform float water_y = 0.15;
varying vec3 wpos;
varying vec3 wnormal;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x),
		mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec2 uv = wpos.xz * uv_scale;
	vec3 g = texture(grass_alb, uv).rgb * grass_tint.rgb;
	vec3 r = texture(rock_alb, wpos.xz * 0.14).rgb * rock_tint.rgb;
	float slope = 1.0 - smoothstep(0.72, 0.92, wnormal.y);
	vec3 alb = mix(g, r, slope);
	// shore sand band near water level
	float shore = 1.0 - smoothstep(0.4, 1.6, wpos.y);
	alb = mix(alb, vec3(0.55, 0.48, 0.34), shore * 0.55);
	// grime macro variation (So Real add_grime): two octaves, 0.80-1.09
	float grime = 0.72 + 0.45 * (0.65 * vnoise(wpos.xz * 0.045) + 0.35 * vnoise(wpos.xz * 0.35));
	alb *= mix(1.0, grime, grime_amt);
	vec3 flat_alb = mix(grass_tint.rgb * vec3(0.16, 0.30, 0.12), rock_tint.rgb * 0.22, slope);
	ALBEDO = mix(alb, flat_alb, flat_mode);
	vec3 n = mix(texture(grass_nor, uv).rgb, texture(rock_nor, wpos.xz * 0.14).rgb, slope);
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = mix(1.6, 0.0, flat_mode);
	float wet = (1.0 - smoothstep(0.25, 1.35, wpos.y)) * upgrade_amt;
	ROUGHNESS = mix(mix(texture(grass_rough, uv).r, 0.22, wet * 0.8), 0.96, flat_mode);
	// Lane E: second macro tint octave + mineral sparkle glints
	float macro = 0.92 + 0.16 * vnoise(wpos.xz * 0.013 + 7.0);
	ALBEDO *= mix(1.0, macro, upgrade_amt);
	float glint = step(0.997, hash(floor(wpos.xz * 14.0))) * upgrade_amt;
	EMISSION = vec3(0.9, 0.95, 1.0) * glint * 0.35;
	// Muse Fringe marine: animated caustics + depth tint below waterline
	float under = smoothstep(water_y + 0.4, water_y - 1.2, wpos.y) * upgrade_amt;
	if (under > 0.001) {
		float ca1 = vnoise(wpos.xz * 1.5 + vec2(TIME * 0.55, TIME * 0.36));
		float ca2 = vnoise(wpos.xz * 2.6 - vec2(TIME * 0.4, TIME * 0.6));
		float ca = pow(clamp(ca1 * ca2 * 2.6, 0.0, 1.0), 2.0);
		float depth_f = clamp((water_y - wpos.y) / 7.0, 0.0, 1.0);
		ALBEDO = mix(ALBEDO, ALBEDO * caustic_tint.rgb * 0.55, under * (0.35 + 0.45 * depth_f));
		EMISSION += caustic_tint.rgb * ca * 0.5 * under * (1.0 - depth_f * 0.6);
		ROUGHNESS = mix(ROUGHNESS, 0.35, under * 0.6);
	}
	SPECULAR = 0.0;
}
