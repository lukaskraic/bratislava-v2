shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// animácia vrcholov z textúry; INSTANCE_CUSTOM = (snímka, začiatok pohybu, počet snímok, odtieň), COLOR = farba trička
uniform sampler2D pos : filter_nearest, repeat_disable; uniform sampler2D nor : filter_nearest, repeat_disable; uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic; uniform int rows = 8;
varying vec4 tint; varying float hs;
vec4 fetch(sampler2D t, int v, int f) { return texelFetch(t, ivec2(v % 2048, f * rows + v / 2048), 0); }
void vertex() {
	int v = int(UV2.x + .5); float fr = INSTANCE_CUSTOM.x; int a = int(floor(fr)); int n = int(INSTANCE_CUSTOM.z + .5); int s = int(INSTANCE_CUSTOM.y + .5); float t = fract(fr); int f0 = s + a % n; int f1 = s + (a + 1) % n;
	VERTEX = mix(fetch(pos, v, f0).xyz, fetch(pos, v, f1).xyz, t); NORMAL = normalize(mix(fetch(nor, v, f0).xyz, fetch(nor, v, f1).xyz, t) * 2.0 - 1.0); tint = COLOR; hs = INSTANCE_CUSTOM.w;
}
void fragment() {
	vec2 uv = UV; vec4 c = texture(tex, vec2(uv.x, uv.y / .75)); bool hair = uv.y > .5 && ((uv.x > .25 && uv.x < .5) || uv.x > .625); bool cloth = uv.x < .5 && uv.y < .5;
	vec3 a = c.rgb; if (hair) { if (c.a < .35) discard; a *= mix(vec3(.75), vec3(1.7, 1.4, 1.05), hs); }
	else if (cloth) { float m = 1.0 - smoothstep(.64, .9, c.a); a = mix(a, a * tint.rgb, m); }
	ALBEDO = a; ROUGHNESS = uv.x > .5 && uv.y < .5 ? .55 : .86; SPECULAR = .3; if (uv.x > .5 && uv.y < .5) { BACKLIGHT = vec3(.12, .03, .02); }
}
