shader_type spatial;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable; uniform vec3 col : source_color = vec3(.08, .14, .12); uniform float scale = .12; varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h(vec2 p) { return texture(noise, p * scale + TIME * .012).r + texture(noise, p.yx * scale * 2.3 - TIME * .019).r * .5; }
void fragment() { float e = .25; float k = h(wp.xz); vec3 n = normalize(vec3(k - h(wp.xz + vec2(e, 0)), .9, k - h(wp.xz + vec2(0, e)))); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0)).xyz); ALBEDO = col; ROUGHNESS = .06; SPECULAR = .6; }
