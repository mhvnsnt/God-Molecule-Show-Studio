shader_type spatial;
render_mode cull_disabled;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float roughness_v = 0.85;
uniform float mode = 0.0; // 0 leg-swing, 1 plant sway, 2 wing flap
uniform float phase = 0.0;
uniform float speed = 2.2;
uniform float leg_top = 0.38;
uniform float swing = 0.16;
uniform float alpha_scissor = 0.0;
void vertex() {
	float t = TIME * speed + phase;
	if (mode < 0.5) {
		// Diagonal-pair gait: vertices in the leg band swing fore/aft,
		// opposite diagonal legs in phase. Body above leg_top is still.
		float band = clamp((leg_top - VERTEX.y) / max(leg_top, 0.001), 0.0, 1.0);
		float side = smoothstep(0.03, 0.12, abs(VERTEX.x));
		float diag = (VERTEX.x * VERTEX.z > 0.0) ? 0.0 : 3.14159;
		float s = sin(t + diag);
		VERTEX.z += s * swing * band * band * side;
		VERTEX.y += max(s, 0.0) * swing * 0.35 * band * side;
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
}
