shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
// Flora sway driven by the v4 registry: sway frequency per planet,
// amplitude scaled by wind. Per-instance colour variation kills the
// flat lollipop read.
uniform vec4 base_color : source_color = vec4(0.08, 0.28, 0.10, 1.0);
uniform float sway_hz = 0.2;
uniform float sway_amp = 0.12;
uniform vec2 wind_dir = vec2(1.0, 0.0);

void vertex() {
	float h = clamp(VERTEX.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float ph = TIME * 6.28318 * sway_hz + wp.x * 0.045 + wp.z * 0.038;
	float gust = 0.65 + 0.35 * sin(TIME * 0.37 + wp.x * 0.008);
	VERTEX.xz += wind_dir * (sin(ph) * sway_amp * h * gust);
	VERTEX.y -= abs(sin(ph)) * sway_amp * 0.18 * h;
}

void fragment() {
	ALBEDO = base_color.rgb * COLOR.rgb;
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
}
