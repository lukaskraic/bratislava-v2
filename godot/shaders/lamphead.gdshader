shader_type spatial;
global uniform float city_night;
varying vec3 n;
void vertex() { n = NORMAL; }
void fragment() { ALBEDO = vec3(.45); ROUGHNESS = .5; EMISSION = vec3(1.0, .82, .6) * step(n.y, -.5) * (.05 + 4.0 * city_night); }
