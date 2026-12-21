shader_type spatial;
global uniform float city_night;
// UV.x = materiál, UV2 = stred kolesa; COLOR = lak, INSTANCE_CUSTOM = (natočenie kolies, brzdové svetlá, svieti)
varying flat float id; varying vec4 paint; varying vec3 cu; varying vec3 lp;
void vertex() {
	id = UV.x; paint = COLOR; cu = INSTANCE_CUSTOM.xyz; lp = VERTEX;
	if (UV2.y > -5.0) { vec2 c = UV2; vec2 d = VERTEX.xy - c; float s = sin(-cu.x), k = cos(-cu.x); VERTEX.xy = c + vec2(d.x * k - d.y * s, d.x * s + d.y * k); vec2 n = NORMAL.xy; NORMAL.xy = vec2(n.x * k - n.y * s, n.x * s + n.y * k); }
}
void fragment() {
	int m = int(id + .5); vec3 a = paint.rgb; float r = .28, me = .0, sp = .6; vec3 e = vec3(0.0);
	if (m == 0) { CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = .04; r = .42; me = paint.a > .9 ? .35 : .05; a *= 1.0 - .35 * smoothstep(.7, .2, lp.y); }
	else if (m == 1) { a = vec3(.012, .015, .018); r = .05; sp = .85; e = vec3(1.0, .82, .55) * .25 * city_night * step(cu.z, -.5); }
	else if (m == 2) { a = vec3(.025); r = .75; }
	else if (m == 3) { a = vec3(.55, .56, .58); r = .3; me = .85; }
	else if (m == 4) { a = vec3(.8, .83, .86); r = .1; sp = .9; e = vec3(1.0, .95, .85) * (.6 + 5.0 * city_night) * abs(cu.z); }
	else if (m == 5) { a = vec3(.35, .01, .012); r = .15; e = vec3(1.0, .03, .02) * (cu.y * 2.2 + city_night * .8 * abs(cu.z)); }
	else if (m == 6) { a = vec3(.78); r = .5; }
	else if (m == 7) { a = vec3(.012); r = .9; sp = .1; }
	else if (m == 8) { a = vec3(.8, .35, .02); r = .2; }
	else { a = vec3(.02); r = .3; vec2 g = fract(lp.zy * vec2(14.0, 14.0)) - .5; e = vec3(1.0, .55, .08) * step(length(g), .33) * step(.35, fract(sin(floor(lp.z * 2.4) * 12.9) * 43.7)) * 1.3; }
	ALBEDO = a; ROUGHNESS = r; METALLIC = me; SPECULAR = sp; EMISSION = e;
}
