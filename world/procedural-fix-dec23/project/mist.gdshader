shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, fog_disabled;
uniform vec4 tint : source_color = vec4(0.9, 0.95, 1.0, 1.0);
uniform float intensity = 0.16;
uniform float phase = 0.0;
varying vec2 uvv;
void vertex() { uvv = UV; }
void fragment() {
	vec2 c = uvv - 0.5;
	float r = length(c) * 2.0;
	// many small soft puffs: alpha is exactly 0 well before the quad edge
	float radial = pow(clamp(1.0 - r, 0.0, 1.0), 2.6);
	float wisp = 0.6 + 0.4 * sin(atan(c.y, c.x) * 5.0 + phase + TIME * 0.11 + r * 7.0);
	ALBEDO = tint.rgb;
	ALPHA = intensity * radial * wisp;
}
