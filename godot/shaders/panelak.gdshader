shader_type spatial;
// Vzdialené sídlisko: UV v metroch, okná a loggie sa kreslia v shaderi
global uniform float city_night;
uniform vec4 col : source_color; uniform bool office = false;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void fragment() {
	vec2 cell = office ? vec2(1.6, 3.6) : vec2(3.2, 2.95); vec2 q = UV / cell; vec2 id = floor(q), f = fract(q); vec2 fw = fwidth(q) + 1e-4;
	vec2 lo = office ? vec2(.06, .22) : vec2(.24, .3), hi = office ? vec2(.94, .92) : vec2(.76, .82);
	vec2 a = smoothstep(lo - fw, lo + fw, f) * (1.0 - smoothstep(hi - fw, hi + fw, f)); float cover = (hi.x - lo.x) * (hi.y - lo.y); float w = mix(a.x * a.y, cover, clamp(max(fw.x, fw.y) * 1.6 - .5, 0.0, 1.0)) * step(0.0, UV.y);
	float r = h21(id + floor(col.rg * 50.0)); vec3 wall = col.rgb * (.93 + .1 * h21(vec2(id.y, 3.0)));
	ALBEDO = mix(wall, vec3(.09, .11, .14), w); ROUGHNESS = mix(.95, .25, w); SPECULAR = mix(.2, .6, w);
	EMISSION = vec3(1.0, .74, .42) * w * step(.62, r) * city_night * (.5 + r) * 2.6;
}
