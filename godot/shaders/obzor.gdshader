shader_type spatial;
// Krajina do 12,8 km zo satelitnej mozaiky; zastavané plochy v noci svietia pouličnými lampami
global uniform float city_night;
uniform sampler2D sat : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void fragment() {
	vec2 st = vec2(UV.x, UV.y); vec3 c = texture(sat, st).rgb; vec3 b = textureLod(sat, st, 2.5).rgb;
	ALBEDO = c * vec3(1.0, .97, .9) * 1.1; ROUGHNESS = 1.0; SPECULAR = .1;
	float mx = max(b.r, max(b.g, b.b)), mn = min(b.r, min(b.g, b.b)); float urb = smoothstep(.045, .11, mx) * smoothstep(.5, .28, (mx - mn) / max(mx, .01));
	vec2 q = st * 25600.0 / 42.0; vec2 id = floor(q); vec2 o = vec2(h21(id), h21(id + 7.7)) * .6 + .2; float fw = max(fwidth(q).x, fwidth(q).y); float r = .07 + fw * .6; float d = smoothstep(r, 0.0, length(fract(q) - o)) * min(1.0, .02 / (r * r)); d = mix(d, .02, smoothstep(.5, 1.5, fw));
	EMISSION = mix(vec3(1.0, .62, .28), vec3(1.0, .86, .66), h21(id + 3.1)) * urb * d * step(.35, h21(id + 1.3)) * city_night * 2.2;
}
