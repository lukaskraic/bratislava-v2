shader_type sky;
// Do nepriameho svetla ide menej sýta obloha: fotky majú vyváženie bielej, tieň na omietke v nich nie je modrý
uniform sampler2D pano : filter_linear, source_color, hint_default_black;
uniform float energy = 1.0;
uniform float neutral = 0.0;
uniform float bg = 1.0;
uniform float soft = 0.0;      // web: Compatibility nemá rovnakú kompresiu jasov, obloha by bola tmavá a presýtená
void sky() {
	vec3 c = texture(pano, SKY_COORDS).rgb * energy;
	if (AT_CUBEMAP_PASS) { c = mix(c, dot(c, vec3(.2126, .7152, .0722)) * vec3(1.05, 1.0, .92), neutral); }
	else { c = mix(c, vec3(dot(c, vec3(.2126, .7152, .0722))), (bg - 1.0) * .35) * bg; }
	if (!AT_CUBEMAP_PASS && soft > 0.0) { float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, .72) * pow(max(l, .001), -.32 * soft); }
	COLOR = c;
}
