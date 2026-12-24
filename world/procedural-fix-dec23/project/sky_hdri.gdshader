shader_type sky;
// So Real v17 system: real CC0 HDRI sky (visible clouds + reflections),
// tinted per planet. Replaces flat procedural sky.
uniform sampler2D pano : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float energy = 1.0;
uniform float upgrade_amt = 0.0;
uniform vec4 horizon_color : source_color = vec4(0.72, 0.88, 0.82, 1.0);
uniform vec4 sun_color : source_color = vec4(1.0, 0.96, 0.88, 1.0);
void sky() {
	vec2 uv = vec2(atan(EYEDIR.x, EYEDIR.z) / 6.2831853 + 0.5,
		acos(clamp(EYEDIR.y, -1.0, 1.0)) / 3.14159265);
	vec3 c = textureLod(pano, uv, 0.0).rgb;
	vec3 col = c * tint.rgb * energy;
	// Lane E atmosphere: horizon haze band + sun halo (scattering feel)
	float haze = (1.0 - smoothstep(0.0, 0.34, abs(EYEDIR.y))) * upgrade_amt;
	col = mix(col, horizon_color.rgb * 1.05, haze * 0.18);
	vec3 sun_dir = normalize(vec3(0.62, 0.72, -0.45));
	float sd = clamp(dot(normalize(EYEDIR), sun_dir), 0.0, 1.0);
	col += sun_color.rgb * (pow(sd, 90.0) * 0.55 + pow(sd, 8.0) * 0.16) * upgrade_amt;
	COLOR = col;
}
