shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, fog_disabled;
uniform vec4 tint : source_color = vec4(0.9, 0.95, 1.0, 1.0);
uniform float intensity = 0.20;
uniform float phase = 0.0;
varying vec2 uvv;
void vertex() { uvv = UV; }
void fragment() {
	vec2 c = uvv - 0.5;
	float r = length(c) * 2.0;
	float radial = 1.0 - smoothstep(0.15, 1.0, r);
	float wisp = 0.65 + 0.35 * sin(atan(c.y, c.x) * 5.0 + phase + TIME * 0.07 + r * 6.0);
	ALBEDO = tint.rgb;
	ALPHA = intensity * radial * radial * wisp;
}
