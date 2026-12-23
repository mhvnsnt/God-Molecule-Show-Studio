shader_type spatial;
// Registry Gerstner-style components (FFT ocean NOT executed: no Vulkan
// on this VM, labelled). Fresnel sky reflection + sun glint.
uniform vec4 deep : source_color = vec4(0.01, 0.10, 0.16, 1.0);
uniform vec4 shallow : source_color = vec4(0.05, 0.30, 0.36, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.55, 0.72, 0.90, 1.0);
uniform float amp = 0.25;
uniform float flat_mode = 0.0;
varying vec3 wpos;
void vertex() {
	vec3 p = VERTEX;
	float t = TIME;
	p.y += amp * (sin(p.x * 0.17 + t * 1.28) + 0.55 * sin(p.z * 0.28 - t * 1.65)
		+ 0.3 * sin((p.x + p.z) * 0.47 + t * 2.2));
	VERTEX = p;
	wpos = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}
void fragment() {
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	vec3 alb = mix(deep.rgb, shallow.rgb, 0.35 + 0.3 * sin(wpos.x * 0.05 + TIME * 0.4));
	alb = mix(alb, sky_tint.rgb, fres * 0.5);
	ALBEDO = mix(alb, deep.rgb, flat_mode);
	ROUGHNESS = mix(0.10, 0.9, flat_mode);
	SPECULAR = mix(0.9, 0.2, flat_mode);
	EMISSION = sky_tint.rgb * fres * 0.04 * (1.0 - flat_mode);
}
