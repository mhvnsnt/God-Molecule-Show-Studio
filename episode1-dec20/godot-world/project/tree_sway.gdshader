shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx, cull_disabled;
// Real CC0 tree mesh (Poly Haven island_tree_02, cluster-decimated LODs)
// with registry flora sway: frequency per planet, amplitude from wind,
// gust modulation, per-instance colour variation.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float sway_hz = 0.2;
uniform float sway_amp = 0.12;
uniform vec2 wind_dir = vec2(1.0, 0.0);
uniform float alpha_cut = 0.0;

void vertex() {
	float h = clamp(VERTEX.y / 3.4, 0.0, 1.0);
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float ph = TIME * 6.28318 * sway_hz + wp.x * 0.045 + wp.z * 0.038;
	float gust = 0.6 + 0.4 * sin(TIME * 0.53 + wp.x * 0.008 + wp.z * 0.006);
	VERTEX.xz += wind_dir * (sin(ph) * sway_amp * h * h * gust);
	VERTEX.y -= abs(sin(ph)) * sway_amp * 0.15 * h;
}

void fragment() {
	vec4 tex = texture(albedo_tex, UV);
	if (alpha_cut > 0.0 && tex.a < alpha_cut) discard;
	ALBEDO = tex.rgb * tint.rgb * COLOR.rgb;
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
}
