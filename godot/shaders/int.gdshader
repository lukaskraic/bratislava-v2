shader_type spatial;
render_mode diffuse_burley;
// interiér: svetlo je predpočítané (deň + lampy) v lightmape alebo vo vrcholoch; odrazy dáva sonda miestnosti
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D t_arm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lm_d : filter_linear_mipmap, repeat_disable; uniform sampler2D lm_l : filter_linear_mipmap, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0); uniform float size = 1.0; uniform float nstr = .5; uniform float rough = 1.0; uniform float metal = 0.0; uniform float flat_col = 0.0; uniform bool vtx = false; uniform bool plain = false; uniform bool arm_metal = false; uniform bool metric = true; uniform float glow = 0.0;
global uniform float int_day; global uniform float int_lamp;
void fragment() {
	vec2 uv = metric ? vec2(UV.x, 1.0 - UV.y) / size : UV; vec3 a = plain ? vec3(1.0) : texture(t_diff, uv).rgb; vec3 r = plain ? vec3(1.0, 1.0, 1.0) : texture(t_arm, uv).rgb;
	a = mix(a, vec3(dot(a, vec3(.33))) / max(.05, dot(textureLod(t_diff, uv, 9.0).rgb, vec3(.33))), flat_col) * tint.rgb;
	vec3 d, l;
	if (vtx) { d = COLOR.r * COLOR.r * 4.0 * vec3(.93, 1.0, 1.08); l = COLOR.g * COLOR.g * 4.0 * vec3(1.13, .99, .81); } else { d = texture(lm_d, UV2).rgb; d *= d * 4.0; l = texture(lm_l, UV2).rgb; l *= l * 4.0; }
	float m = plain ? metal : (arm_metal ? r.b : metal); vec3 light = d * int_day + l * int_lamp;
	if (!plain) { NORMAL_MAP = texture(t_nor, uv).xyz; NORMAL_MAP_DEPTH = nstr; }
	ALBEDO = m > .5 ? a : a * .001; EMISSION = a * light * mix(1.0, .55, m) + a * glow * int_lamp; METALLIC = m; ROUGHNESS = clamp(r.g * rough, .05, 1.0); SPECULAR = .5; AO = clamp(dot(light, vec3(.6)), 0.0, 1.0); AO_LIGHT_AFFECT = 0.0;
}
