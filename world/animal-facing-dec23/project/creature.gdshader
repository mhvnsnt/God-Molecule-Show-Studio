shader_type spatial;
render_mode cull_disabled;
// Muse Fringe Dec 23: quality=1 adds rim sheen, procedural detail
// breakup, height AO, improved gait lift/body-bob/head-tail sway.
// quality=0 reproduces the pre-fix flat material + old gait (before proof).
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float roughness_v = 0.85;
uniform float mode = 0.0; // 0 leg-swing, 1 plant sway, 2 wing flap
uniform float phase = 0.0;
uniform float speed = 2.2;
uniform float leg_top = 0.38;
uniform float swing = 0.16;
uniform float alpha_scissor = 0.0;
uniform float quality = 1.0;
varying float v_y;
varying vec2 v_uv2;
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
	v_y = VERTEX.y;
	v_uv2 = UV;
	float t = TIME * speed + phase;
	if (mode < 0.5) {
		// Diagonal-pair gait: leg-band vertices swing fore/aft,
		// opposite diagonal legs in phase. Head is +Z (probed).
		float band = clamp((leg_top - VERTEX.y) / max(leg_top, 0.001), 0.0, 1.0);
		float side = smoothstep(0.03, 0.12, abs(VERTEX.x));
		float diag = (VERTEX.x * VERTEX.z > 0.0) ? 0.0 : 3.14159;
		float s = sin(t + diag);
		VERTEX.z += s * swing * band * band * side;
		if (quality > 0.5) {
			// foot lift peaks mid-swing, body bobs twice per cycle,
			// head/tail ends sway opposite each other
			VERTEX.y += pow(max(s, 0.0), 1.5) * swing * 0.55 * band * side;
			float body = smoothstep(leg_top, leg_top + 0.25, VERTEX.y);
			VERTEX.y += abs(sin(t)) * 0.014 * body;
			float ends = smoothstep(0.22, 0.5, abs(VERTEX.z)) * body;
			VERTEX.x += sin(t * 0.5) * 0.02 * ends * sign(VERTEX.z);
		} else {
			VERTEX.y += max(s, 0.0) * swing * 0.35 * band * side;
		}
	} else if (mode < 1.5) {
		float h = clamp(VERTEX.y, 0.0, 1.5);
		float ph = MODEL_MATRIX[3].x * 0.35 + MODEL_MATRIX[3].z * 0.27;
		VERTEX.x += sin(TIME * 1.4 + ph + VERTEX.y * 2.0) * 0.045 * h * h;
		VERTEX.z += cos(TIME * 1.1 + ph) * 0.03 * h * h;
	} else {
		float w = clamp(abs(VERTEX.x) * 2.2, 0.0, 1.0);
		VERTEX.y += sin(t) * 0.38 * w * w;
	}
}
void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint;
	ALBEDO = c.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_scissor;
	ROUGHNESS = roughness_v;
	SPECULAR = 0.35;
	if (quality > 0.5 && mode < 0.5 || quality > 0.5 && mode > 1.5) {
		// fine detail breakup so big smooth areas stop reading flat
		float n = vnoise(v_uv2 * 90.0) * 0.6 + vnoise(v_uv2 * 260.0) * 0.4;
		ALBEDO *= 0.90 + 0.20 * n;
		ROUGHNESS = clamp(roughness_v - 0.18 + 0.25 * n, 0.35, 1.0);
		SPECULAR = 0.55;
		// height AO: legs/belly darker, grounds the body
		float ao = mix(0.68, 1.0, clamp(v_y / 0.55, 0.0, 1.0));
		ALBEDO *= ao;
		// rim sheen (fur/feather edge light)
		float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
		EMISSION += fres * vec3(0.10, 0.11, 0.13);
	}
}
