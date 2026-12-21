shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;
// Registry-driven Gerstner ocean: components from the v4 planet physics
// registry. FFT compute does not execute on this VM (no Vulkan ICD).
uniform vec4 deep_color : source_color = vec4(0.012, 0.10, 0.16, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.05, 0.35, 0.42, 1.0);
uniform float foam_amount = 0.3;
uniform vec4 comp0 = vec4(1.0, 0.0, 0.25, 36.0);
uniform vec4 comp1 = vec4(1.0, 0.0, 0.14, 22.0);
uniform vec4 comp2 = vec4(1.0, 0.0, 0.08, 14.0);
uniform vec4 comp3 = vec4(1.0, 0.0, 0.05, 9.0);
uniform vec4 speeds = vec4(7.4, 5.8, 4.6, 3.6);
varying float crest;
varying vec3 world_pos;
vec3 wave(vec2 p, vec4 c, float speed, float t, inout vec3 tang, inout vec3 binorm) {
	vec2 dir = normalize(c.xy);
	float k = 6.28318 / max(c.w, 0.1);
	float f = k * (dot(dir, p) - speed * t);
	float steep = clamp(k * c.z, 0.0, 0.85);
	tang += vec3(-dir.x * dir.x * steep * sin(f), dir.x * steep * cos(f), -dir.x * dir.y * steep * sin(f));
	binorm += vec3(-dir.x * dir.y * steep * sin(f), dir.y * steep * cos(f), -dir.y * dir.y * steep * sin(f));
	return vec3(dir.x * c.z * cos(f), c.z * sin(f), dir.y * c.z * cos(f));
}
void vertex() {
	vec3 tang = vec3(1.0, 0.0, 0.0);
	vec3 binorm = vec3(0.0, 0.0, 1.0);
	vec3 disp = vec3(0.0);
	disp += wave(VERTEX.xz, comp0, speeds.x, TIME, tang, binorm);
	disp += wave(VERTEX.xz, comp1, speeds.y, TIME, tang, binorm);
	disp += wave(VERTEX.xz, comp2, speeds.z, TIME, tang, binorm);
	disp += wave(VERTEX.xz, comp3, speeds.w, TIME, tang, binorm);
	VERTEX += disp;
	NORMAL = normalize(cross(binorm, tang));
	crest = clamp(disp.y * 1.4 + 0.35, 0.0, 1.0);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 col = mix(deep_color.rgb, shallow_color.rgb, crest * 0.55 + fres * 0.45);
	float foam = smoothstep(1.0 - foam_amount * 0.35, 1.0, crest + sin(world_pos.x * 0.7 + TIME * 1.7) * sin(world_pos.z * 0.6 - TIME) * 0.05);
	col = mix(col, vec3(0.92, 0.96, 0.97), foam * clamp(foam_amount, 0.0, 1.0) * 0.7);
	ALBEDO = col;
	ROUGHNESS = mix(0.08, 0.45, foam);
	METALLIC = 0.0;
	SPECULAR = 0.85;
	ALPHA = 0.94;
}
