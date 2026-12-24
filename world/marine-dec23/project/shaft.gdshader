shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, fog_disabled;
uniform vec4 tint : source_color = vec4(1.0, 0.92, 0.72, 1.0);
uniform float intensity = 0.16;
varying vec2 uvv;
varying vec3 nrm;
varying vec3 viewv;
void vertex() { uvv = UV; nrm = NORMAL; viewv = -VERTEX; }
void fragment() {
	float vert = smoothstep(0.0, 0.45, uvv.y) * (1.0 - smoothstep(0.55, 1.0, uvv.y));
	vert *= smoothstep(0.0, 0.38, uvv.x) * (1.0 - smoothstep(0.62, 1.0, uvv.x));
	float edge = abs(dot(normalize(nrm), normalize(viewv)));
	float soft = pow(1.0 - edge, 1.6);
	ALBEDO = tint.rgb;
	ALPHA = intensity * vert * (0.25 + 0.75 * soft);
}
