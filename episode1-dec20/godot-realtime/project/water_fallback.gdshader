shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;
// Compatibility-renderer fallback when Forward+ FFT compute is unavailable.
// Gerstner-sum waves, fresnel, sun glint, foam crests. FFT path is primary.
uniform vec4 deep_color : source_color = vec4(0.012, 0.10, 0.16, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.05, 0.35, 0.42, 1.0);
uniform float wave_amp = 0.38;
varying float crest;
varying vec3 world_pos;

vec3 gerstner(vec2 p, vec2 dir, float steep, float len, float speed, float t, inout vec3 tang, inout vec3 binorm) {
	float k = 6.28318 / len;
	float f = k * (dot(dir, p) - speed * t);
	float a = steep / k;
	tang += vec3(-dir.x * dir.x * steep * sin(f), dir.x * steep * cos(f), -dir.x * dir.y * steep * sin(f));
	binorm += vec3(-dir.x * dir.y * steep * sin(f), dir.y * steep * cos(f), -dir.y * dir.y * steep * sin(f));
	return vec3(dir.x * a * cos(f), a * sin(f), dir.y * a * cos(f));
}

void vertex() {
	vec3 tang = vec3(1.0, 0.0, 0.0);
	vec3 binorm = vec3(0.0, 0.0, 1.0);
	vec3 p = VERTEX;
	vec3 disp = vec3(0.0);
	disp += gerstner(p.xz, normalize(vec2(1.0, 0.35)), 0.16, 62.0, 7.0, TIME, tang, binorm);
	disp += gerstner(p.xz, normalize(vec2(0.6, -1.0)), 0.13, 31.0, 5.2, TIME, tang, binorm);
	disp += gerstner(p.xz, normalize(vec2(-0.8, 0.5)), 0.09, 15.0, 3.8, TIME, tang, binorm);
	disp += gerstner(p.xz, normalize(vec2(0.2, 1.0)), 0.06, 7.0, 2.6, TIME, tang, binorm);
	VERTEX += disp * wave_amp;
	NORMAL = normalize(cross(binorm, tang));
	crest = clamp(disp.y * 0.9 + 0.35, 0.0, 1.0);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 col = mix(deep_color.rgb, shallow_color.rgb, crest * 0.55 + fres * 0.45);
	float foam = smoothstep(0.90, 1.0, crest + sin(world_pos.x * 0.7 + TIME * 1.7) * sin(world_pos.z * 0.6 - TIME) * 0.06);
	col = mix(col, vec3(0.92, 0.96, 0.97), foam * 0.55);
	ALBEDO = col;
	ROUGHNESS = mix(0.08, 0.45, foam);
	METALLIC = 0.0;
	SPECULAR = 0.85;
	ALPHA = 0.94;
}
