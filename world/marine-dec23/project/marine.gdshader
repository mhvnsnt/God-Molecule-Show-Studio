shader_type spatial;
render_mode cull_disabled;
// Muse Fringe Dec 23 2026 — marine swim shader on REAL models only.
// Source bodies are static CC0 meshes (no rig in source), so swim is a
// travelling-wave vertex undulation measured/gated in the proof:
//  mode 0 fish/shark lateral tail undulation (head +Z local, tail -Z)
//  mode 1 whale/dolphin vertical fluke undulation
//  mode 2 ray wing flap (both wings, |x| weighted)
//  mode 3 turtle/seal flipper stroke (|x| weighted, lower band)
//  mode 4 jellyfish bell pulse + tentacle sway
//  mode 5 octopus/squid/cuttle mantle pulse + arm sway
//  mode 6 reef/coral gentle sway
//  mode 7 crab/shrimp benthic leg scuttle
// Wet specular + fresnel sheen + animated caustic light on the body.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float mode = 0.0;
uniform float phase = 0.0;
uniform float speed = 6.0;      // undulation angular frequency
uniform float amp = 0.09;       // undulation amplitude (unit-model space)
uniform float head_sign = 1.0;  // +1 head local +Z, -1 head local -Z (probed)
uniform float wet = 1.0;
uniform float caustic_amt = 0.35;
uniform vec4 caustic_tint : source_color = vec4(0.65, 0.9, 1.0, 1.0);
uniform float alpha_scissor = 0.0;
varying vec3 wpos;
varying float v_bend;
float hash21(vec2 p) {
	p = fract(p * vec2(234.34, 435.345));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x),
		mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	float t = TIME * speed + phase;
	float zz = VERTEX.z * head_sign;              // +0.5 head .. -0.5 tail
	float tail_w = smoothstep(0.30, -0.50, zz);   // 0 at head, 1 at tail tip
	tail_w = tail_w * tail_w * (3.0 - 2.0 * tail_w);
	v_bend = 0.0;
	if (mode < 0.5) {
		// lateral travelling wave, amplitude grows head->tail (real fish)
		float w = sin(t - zz * 7.0);
		VERTEX.x += w * amp * (0.15 + 0.85 * tail_w);
		VERTEX.x += sin(t * 0.5) * amp * 0.12;    // whole-body counter sway
		v_bend = w * tail_w;
	} else if (mode < 1.5) {
		// vertical fluke wave (whales/dolphins/orca/narwhal/manatee)
		float w = sin(t - zz * 6.0);
		VERTEX.y += w * amp * (0.10 + 0.90 * tail_w);
		v_bend = w * tail_w;
	} else if (mode < 2.5) {
		// ray: wings beat, body core steady, tail trails
		float wing = smoothstep(0.04, 0.48, abs(VERTEX.x));
		VERTEX.y += sin(t - abs(VERTEX.x) * 4.5) * amp * 1.6 * wing;
		VERTEX.x += sin(t * 0.7 - zz * 5.0) * amp * 0.35 * tail_w;
		v_bend = sin(t) * wing;
	} else if (mode < 3.5) {
		// turtle/seal/penguin-swim: flipper band strokes, body pitches
		float flip = smoothstep(0.10, 0.45, abs(VERTEX.x)) * smoothstep(0.25, -0.15, VERTEX.y);
		VERTEX.y += sin(t) * amp * 1.3 * flip;
		VERTEX.y += sin(t - zz * 4.0) * amp * 0.25;
		v_bend = sin(t) * flip;
	} else if (mode < 4.5) {
		// jellyfish: bell contracts, tentacles (low y) trail and sway
		float pulse = sin(t);
		float bell = smoothstep(-0.1, 0.45, VERTEX.y);
		VERTEX.xz *= 1.0 - 0.16 * max(pulse, 0.0) * bell;
		VERTEX.y += 0.05 * pulse * bell;
		float tent = smoothstep(0.0, -0.5, VERTEX.y);
		VERTEX.x += sin(t * 0.8 + VERTEX.y * 6.0) * amp * tent;
		VERTEX.z += cos(t * 0.66 + VERTEX.y * 5.0) * amp * tent;
		v_bend = pulse;
	} else if (mode < 5.5) {
		// octopus/squid/cuttle: mantle pulse, arms (tail end) ripple
		float pulse = sin(t);
		VERTEX.x *= 1.0 + 0.07 * pulse * smoothstep(-0.2, 0.4, zz);
		VERTEX.y *= 1.0 + 0.05 * pulse * smoothstep(-0.2, 0.4, zz);
		VERTEX.x += sin(t * 1.3 - zz * 9.0) * amp * tail_w;
		VERTEX.y += cos(t * 1.1 - zz * 8.0) * amp * 0.7 * tail_w;
		v_bend = pulse * tail_w;
	} else if (mode < 6.5) {
		// reef: gentle current sway, top moves most
		float h = clamp(VERTEX.y + 0.5, 0.0, 1.0);
		VERTEX.x += sin(TIME * 1.2 + phase + VERTEX.y * 3.0) * 0.03 * h * h;
		VERTEX.z += cos(TIME * 0.9 + phase) * 0.02 * h * h;
	} else {
		// benthic scuttle: leg band swings, body bobs
		float band = smoothstep(0.05, -0.35, VERTEX.y);
		float side = smoothstep(0.03, 0.2, abs(VERTEX.x));
		VERTEX.z += sin(t + sign(VERTEX.x) * 1.57) * amp * 0.8 * band * side;
		VERTEX.y += abs(sin(t)) * 0.015;
		v_bend = sin(t) * band;
	}
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint;
	ALBEDO = c.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_scissor;
	// wet skin/scales: low roughness, strong specular, fresnel sheen
	ROUGHNESS = mix(0.55, 0.18, wet);
	SPECULAR = mix(0.35, 0.85, wet);
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	// animated caustic dapple (two interfering noise octaves)
	float ca = vnoise(wpos.xz * 1.6 + vec2(TIME * 0.55, TIME * 0.38))
		* vnoise(wpos.xz * 2.7 - vec2(TIME * 0.42, TIME * 0.61) + wpos.y);
	ca = pow(clamp(ca * 2.4, 0.0, 1.0), 2.0);
	float up_face = clamp(NORMAL.y * 0.5 + 0.5, 0.0, 1.0);
	EMISSION = caustic_tint.rgb * ca * caustic_amt * up_face
		+ vec3(0.35, 0.55, 0.65) * fres * 0.18 * wet;
}
