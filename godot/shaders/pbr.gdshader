shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// UV sú v metroch; makro šum rozbíja opakovanie, "dirt" pridáva stekance a zašpinenie pri zemi
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float size = 2.0; uniform float nstr = 1.0; uniform float rough = 1.0; uniform float metal = 0.0; uniform float macro = 0.15; uniform float dirt = 0.0; uniform float flat_col = 0.0; uniform bool triplanar = false; uniform float spec = 0.4;
varying vec3 wp; varying vec3 wn;
// dve pootočené vrstvy s nesúdeliteľnou mierkou, aby sa šum viditeľne neopakoval v mriežke
float n2(vec2 p) { return texture(noise, mat2(vec2(.819, .574), vec2(-.574, .819)) * p * .043).r * .55 + texture(noise, mat2(vec2(.342, -.94), vec2(.94, .342)) * p * .117 + .37).r * .45; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec2 uv = vec2(UV.x, 1.0 - UV.y) / size;
	vec3 a = texture(t_diff, uv).rgb; vec3 r = texture(t_arm, uv).rgb;
	a = mix(a, vec3(dot(a, vec3(.33))) / max(.05, dot(textureLod(t_diff, uv, 9.0).rgb, vec3(.33))), flat_col);
	float m1 = texture(noise, wp.xz * .021 + wp.y * .013).r, m2 = n2(vec2(wp.x + wp.z, wp.y * .6));
	a *= tint.rgb * (1.0 + macro * ((m1 + m2) - 1.0) * 2.0);
	if (dirt > 0.0) { float s = texture(noise, vec2((wp.x + wp.z) * .09, wp.y * .03)).r * .6 + texture(noise, vec2((wp.x + wp.z) * .31, wp.y * .05 + .4)).r * .4; a *= 1.0 - dirt * smoothstep(.5, .9, s) * .4; a = mix(a, a * vec3(.8, .78, .72), dirt * smoothstep(.45, .7, m1) * .6); }
	ALBEDO = a; NORMAL_MAP = texture(t_nor, uv).xyz; NORMAL_MAP_DEPTH = nstr; ROUGHNESS = clamp(r.g * rough, .04, 1.0); METALLIC = max(metal, 0.0); AO = mix(1.0, r.r, .55); AO_LIGHT_AFFECT = .3; SPECULAR = spec;
	if (!FRONT_FACING) NORMAL = NORMAL;
}
