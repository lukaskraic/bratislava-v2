shader_type spatial;
render_mode diffuse_burley;
uniform sampler2DArray a_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray a_nor : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray a_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D splat0 : filter_linear_mipmap, repeat_disable; uniform sampler2D splat1 : filter_linear_mipmap, repeat_disable; uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
const float size[9] = {2.6, 3.0, 2.2, 3.2, 2.0, 5.0, 1.6, 2.4, 3.0};
uniform vec3 tint[9]; uniform float slab = 3.2; uniform float diag = 0.0; uniform vec4 rect = vec4(-300.0, -300.0, 600.0, 600.0); varying vec3 wp; varying vec3 wn;
// dve pootočené vrstvy s nesúdeliteľnou mierkou, aby sa šum viditeľne neopakoval v mriežke
float n2(vec2 p) { return texture(noise, mat2(vec2(.819, .574), vec2(-.574, .819)) * p * .043).r * .55 + texture(noise, mat2(vec2(.342, -.94), vec2(.94, .342)) * p * .117 + .37).r * .45; }
void vertex() { wp = VERTEX; wn = NORMAL; }
void lay(int i, vec2 p, float w, inout vec3 a, inout vec3 n, inout vec3 r, inout float s) {
	if (w < .012) return; if (i == 6 && diag > 0.0) p = mat2(vec2(cos(diag), sin(diag)), vec2(-sin(diag), cos(diag))) * p * .72; vec3 uv = vec3(p / (i == 3 ? slab : size[i]), float(i)); vec4 d = texture(a_diff, uv); vec3 rr = texture(a_arm, uv).rgb;
	if (i < 2 || i == 4) { d = mix(d, texture(a_diff, vec3(p.yx / size[i] * .37 + .3, float(i))), .45); }
	float h = pow(w, 1.6) * (.35 + dot(d.rgb, vec3(.6))); a += d.rgb * tint[i] * h; n += (texture(a_nor, uv).rgb * 2.0 - 1.0) * h; r += rr * h; s += h; }
void fragment() {
	vec2 st = vec2((wp.x - rect.x) / rect.z, 1.0 - (-wp.z - rect.y) / rect.w); vec4 w0 = texture(splat0, st), w1 = texture(splat1, st); vec2 p = vec2(wp.x, wp.z);
	vec3 a = vec3(0), n = vec3(0), r = vec3(0); float s = 0.0;
	lay(0, p, w0.r, a, n, r, s); lay(1, p, w0.g, a, n, r, s); lay(2, p, w0.b, a, n, r, s); lay(3, p, w0.a, a, n, r, s); lay(4, p, w1.r, a, n, r, s); lay(5, p, w1.g, a, n, r, s); lay(6, p, w1.b, a, n, r, s); lay(7, p, w1.a, a, n, r, s);
	s = max(s, 1e-4); a /= s; n = normalize(n / s + vec3(0, 0, 1e-3)); r /= s; float m = n2(p * .31), m2 = n2(p); float g = w0.r + w0.g;
	a *= mix(1.0, .66 + .68 * m, .35 + .5 * g) * (.88 + .24 * m2); a = mix(a, a * vec3(1.1, 1.03, .85), g * smoothstep(.5, .75, m2) * .4);
	vec3 N = normalize(wn); float steep = smoothstep(.66, .5, N.y);
	if (steep > .01) { vec2 q = abs(N.x) > abs(N.z) ? vec2(wp.z, -wp.y) : vec2(wp.x, -wp.y); vec3 u = vec3(q / size[8], 8.0); a = mix(a, texture(a_diff, u).rgb * tint[8], steep); r = mix(r, texture(a_arm, u).rgb, steep); }
	vec3 T = normalize(vec3(1, 0, 0) - N * N.x), B = cross(N, T) ; vec3 wnr = normalize(T * n.x - B * n.y * -1.0 * -1.0 + N * n.z * 1.1); wnr = mix(wnr, N, steep);
	NORMAL = normalize((VIEW_MATRIX * vec4(wnr, 0.0)).xyz); ALBEDO = a; ROUGHNESS = r.g; AO = r.r; AO_LIGHT_AFFECT = .4; SPECULAR = .3; }
