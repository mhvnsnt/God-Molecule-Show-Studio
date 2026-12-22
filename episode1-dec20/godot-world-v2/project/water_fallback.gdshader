shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;
// Registry Gerstner ocean, lane C quality pass within Compatibility:
// fresnel sky reflection, sun glint, two scrolling detail-normal octaves,
// crest foam lace + shoreline foam band. FFT compute does not execute on
// this VM (no Vulkan ICD); no planar reflection in Compatibility, the
// sky reflection is fresnel-tinted analytic, labelled honestly.
uniform vec4 deep_color : source_color = vec4(0.012, 0.10, 0.16, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.05, 0.35, 0.42, 1.0);
uniform vec4 sky_color : source_color = vec4(0.72, 0.88, 0.82, 1.0);
uniform vec3 sun_dir = vec3(0.45, 0.78, 0.35);
uniform float glint_strength = 0.9;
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
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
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
	vec2 p1 = world_pos.xz * 0.11 + vec2(TIME * 0.35, TIME * 0.21);
	vec2 p2 = world_pos.xz * 0.33 - vec2(TIME * 0.52, TIME * 0.3);
	float e = 0.35;
	vec3 dn = vec3(
		(vnoise(p1 + vec2(e, 0.0)) - vnoise(p1 - vec2(e, 0.0))) + 0.6 * (vnoise(p2 + vec2(e, 0.0)) - vnoise(p2 - vec2(e, 0.0))),
		0.0,
		(vnoise(p1 + vec2(0.0, e)) - vnoise(p1 - vec2(0.0, e))) + 0.6 * (vnoise(p2 + vec2(0.0, e)) - vnoise(p2 - vec2(0.0, e))));
	vec3 nrm = normalize(NORMAL + dn * 0.55);
	NORMAL = nrm;
	float fres = pow(1.0 - clamp(dot(nrm, VIEW), 0.0, 1.0), 3.0);
	vec3 col = mix(deep_color.rgb, shallow_color.rgb, crest * 0.5 + fres * 0.3);
	col = mix(col, sky_color.rgb, clamp(fres * 0.85, 0.0, 0.8));
	vec3 hv = normalize(normalize(sun_dir) + VIEW);
	float glint = pow(clamp(dot(nrm, hv), 0.0, 1.0), 180.0) * glint_strength;
	col += vec3(1.0, 0.97, 0.9) * glint;
	float lace = vnoise(world_pos.xz * 0.55 + TIME * 0.4) * 0.6 + vnoise(world_pos.xz * 1.6 - TIME * 0.7) * 0.4;
	float crest_foam = smoothstep(1.0 - foam_amount * 0.4, 1.05, crest * 0.82 + lace * 0.3);
	float ang = atan(world_pos.z, world_pos.x);
	float shore_r = 428.0 + 46.0 * sin(ang * 3.0 + 1.7) + 24.0 * sin(ang * 7.0);
	float shore_d = abs(length(world_pos.xz) - shore_r);
	float shore_foam = smoothstep(26.0, 4.0, shore_d) * (0.45 + 0.55 * lace) * clamp(foam_amount + 0.25, 0.0, 1.0);
	float foam = clamp(crest_foam + shore_foam, 0.0, 1.0);
	col = mix(col, vec3(0.93, 0.96, 0.97), foam * 0.75);
	ALBEDO = col;
	ROUGHNESS = mix(0.06, 0.5, foam);
	METALLIC = 0.0;
	SPECULAR = 0.9;
	ALPHA = 0.95;
}
