shader_type spatial;
render_mode cull_disabled;
global uniform float int_day;
varying vec3 wn;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
void fragment() { vec2 p = UV * vec2(4.2, 3.0); vec2 g = floor(p), f = fract(p); float d = 9.0, d2 = 9.0; vec2 id = g;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(float(x), float(y)); vec2 c = o + .15 + .7 * vec2(h(g + o), h(g + o + 7.3)) - f; float l = length(c); if (l < d) { d2 = d; d = l; id = g + o; } else if (l < d2) d2 = l; }
	float k = h(id + 3.1); vec3 c = k < .24 ? vec3(.62, .05, .05) : k < .5 ? vec3(.05, .12, .55) : k < .66 ? vec3(.85, .55, .1) : k < .8 ? vec3(.08, .38, .16) : vec3(.75, .74, .62); float lead = smoothstep(.04, .09, d2 - d);
	ALBEDO = FRONT_FACING ? vec3(.02) : c * .1 * lead; ROUGHNESS = .25; EMISSION = FRONT_FACING ? vec3(0.0) : c * lead * int_day * 1.1; }
