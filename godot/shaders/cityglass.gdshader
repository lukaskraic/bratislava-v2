shader_type spatial;
global uniform float city_night;
uniform bool shop = false; varying float rnd; varying vec3 wn;
void vertex() { vec3 o = floor(MODEL_MATRIX[3].xyz * 2.0); rnd = fract(sin(dot(o, vec3(12.99, 78.23, 37.72))) * 43758.5); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() { float c = smoothstep(.2, .5, abs(UV.x)); vec3 base = mix(vec3(.03, .04, .05), vec3(.32, .30, .27), shop ? 0.0 : c * step(.35, rnd) * .8);
	ALBEDO = base; ROUGHNESS = .12; SPECULAR = .8; float on = shop ? step(.12, rnd) : step(.6, rnd); EMISSION = vec3(1.0, .66, .34) * on * city_night * (shop ? .34 * (.55 + .45 * smoothstep(2.4, .3, UV.y)) : .75) * (.5 + .5 * fract(rnd * 17.0)) * (1.0 - .4 * c); }
