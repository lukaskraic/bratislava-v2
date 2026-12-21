shader_type spatial;
render_mode diffuse_burley;
// svetlé a tmavé kocky podľa masky, kresbu kameňa dáva spoločná textúra dlažby
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	vec4 m = texture(mask, UV); vec2 p = wp.xz / 1.9; float d = dot(texture(t_diff, p).rgb, vec3(.333)) / max(.03, dot(textureLod(t_diff, p, 9.0).rgb, vec3(.333)));
	ALBEDO = mix(vec3(.07, .074, .082), vec3(.3, .28, .24), smoothstep(.35, .65, m.r)) * mix(1.0, d, .8); NORMAL_MAP = texture(t_nor, p).xyz; NORMAL_MAP_DEPTH = .8; ROUGHNESS = .85; SPECULAR = .3; ALPHA = m.g; ALPHA_SCISSOR_THRESHOLD = .5;
}
