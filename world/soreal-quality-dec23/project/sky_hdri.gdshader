shader_type sky;
// So Real v17 system: real CC0 HDRI sky (visible clouds + reflections),
// tinted per planet. Replaces flat procedural sky.
uniform sampler2D pano : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float energy = 1.0;
void sky() {
	vec2 uv = vec2(atan(EYEDIR.x, EYEDIR.z) / 6.2831853 + 0.5,
		acos(clamp(EYEDIR.y, -1.0, 1.0)) / 3.14159265);
	vec3 c = textureLod(pano, uv, 0.0).rgb;
	COLOR = c * tint.rgb * energy;
}
