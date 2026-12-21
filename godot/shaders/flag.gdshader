shader_type spatial;
render_mode cull_disabled;
void vertex() { float k = UV.x; VERTEX.z += sin(k * 7.0 - TIME * 4.0) * .16 * k + sin(k * 13.0 - TIME * 6.3 + UV.y * 2.0) * .05 * k; VERTEX.y -= k * k * .22; }
void fragment() { vec3 c = UV.y < .333 ? vec3(.9) : UV.y < .666 ? vec3(.02, .09, .42) : vec3(.72, .02, .03); vec2 p = (UV - vec2(.32, .5)) * vec2(1.5, 1.0); float w = .2 * (1.0 - pow(clamp((p.y + .22) / .5, 0.0, 1.0), 3.0)); float s = step(abs(p.x), w) * step(abs(p.y), .27); float w2 = w - .018; float in_ = step(abs(p.x), w2) * step(abs(p.y), .25);
	c = mix(c, vec3(.9), s); c = mix(c, vec3(.72, .02, .03), in_); float cr = max(step(abs(p.x), .018) * step(abs(p.y + .02), .2), max(step(abs(p.x), .085) * step(abs(p.y + .13), .017), step(abs(p.x), .115) * step(abs(p.y + .04), .017))); c = mix(c, vec3(.9), cr * in_); float h = step(.13 - .06 * cos(p.x * 32.0) , p.y); c = mix(c, vec3(.02, .09, .42), h * in_); ALBEDO = c; ROUGHNESS = .85; BACKLIGHT = c * .4; }
