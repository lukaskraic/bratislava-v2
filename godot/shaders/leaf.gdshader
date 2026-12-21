shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha, diffuse_lambert_wrap;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic; uniform float wind = 1.0; uniform vec3 tint : source_color = vec3(1.0); varying float v; varying float ao;
void vertex() { vec3 o = MODEL_MATRIX[3].xyz; v = fract(sin(dot(o.xz, vec2(12.98, 78.2))) * 43758.5); vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float k = VERTEX.y * VERTEX.y * wind; float s = length(MODEL_MATRIX[1].xyz);
	vec3 d = vec3(sin(TIME * 1.1 + o.x * .2 + v * 6.0), 0.0, cos(TIME * .9 + o.z * .2)) * .012 * s * k + vec3(sin(TIME * 3.7 + w.x * 1.3 + w.y), sin(TIME * 4.3 + w.z), cos(TIME * 3.1 + w.z * 1.5)) * .018 * k; VERTEX += (inverse(mat3(MODEL_MATRIX)) * d); ao = clamp(.45 + .55 * length(vec3(VERTEX.x, (VERTEX.y - .55), VERTEX.z)) * 2.4, .4, 1.0); }
void fragment() { vec4 c = texture(tex, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .42; ALBEDO = c.rgb * tint * mix(vec3(.95, .95, .95), vec3(1.5, 1.25, 1.15), v) * ao; ROUGHNESS = .62; SPECULAR = .25; BACKLIGHT = c.rgb * vec3(.5, .55, .2) * ao; if (!FRONT_FACING) NORMAL = -NORMAL; NORMAL = FRONT_FACING ? NORMAL : -NORMAL; }
