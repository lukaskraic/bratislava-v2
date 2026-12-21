class_name Interior extends Node3D
var info: Dictionary; var rooms := {}; var cache := {}; var cur := ""; var main: Node; var acc := 0.0
const LEVELS := [[1.0, 1.0], [.45, 1.25], [.0, 1.0]]
func setup(s: Node3D) -> void:
	info = JSON.parse_string(FileAccess.get_file_as_string("res://interior.json"))
	for r: Dictionary in info.rooms: rooms[r.key] = {"r": r, "n": [], "box": aabb(r)}
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		var n := str(mi.name)
		if n.begins_with("IntCol"): mi.visible = false; continue
		mi.layers = 2; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var g := -1; var key := n.trim_prefix("D_NoCol_").trim_prefix("P_NoCol_").trim_prefix("G_NoCol_")
		if n.begins_with("A_"): g = int(n[2]); key = n.substr(4)
		if rooms.has(key): rooms[key].n.append(mi)
		else: print("miestnosť? ", n)
		for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, mat(mi.mesh.surface_get_material(i).resource_name, g))
	for k: String in rooms:
		var b: AABB = rooms[k].box; var p := ReflectionProbe.new(); p.size = b.size + Vector3(.1, .1, .1); p.position = b.get_center(); p.interior = true; p.box_projection = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.cull_mask = 3; p.reflection_mask = 2; p.max_distance = 60; p.blend_distance = .3; p.update_mode = ReflectionProbe.UPDATE_ONCE; add_child(p); rooms[k].probe = p
		var d: Array = rooms[k].r.poly; var a := Vector2(d[0][0], d[0][1]); var e := (Vector2(d[1][0], d[1][1]) - a); p.rotation.y = atan2(e.y, e.x); var sx := maxf(e.length(), Vector2(d[2][0] - d[3][0], d[2][1] - d[3][1]).length()); var sy := maxf(Vector2(d[2][0] - d[1][0], d[2][1] - d[1][1]).length(), Vector2(d[3][0] - a.x, d[3][1] - a.y).length()); p.size = Vector3(sx + .5, b.size.y + .1, sy + .5)
func aabb(r: Dictionary) -> AABB:
	var b := AABB(Vector3(r.poly[0][0], r.z, -r.poly[0][1]), Vector3.ZERO)
	for p: Array in r.poly: b = b.expand(Vector3(p[0], r.z, -p[1])).expand(Vector3(p[0], r.z + r.h, -p[1]))
	return b
func mat(n: String, g: int) -> Material:
	n = n.split(".")[0]; var k := "%s|%d" % [n, g]
	if cache.has(k): return cache[k]
	if n == "glass_case": return Mats.get_mat(n)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/int.gdshader"); m.set_shader_parameter("vtx", g < 0)
	if g >= 0 and ResourceLoader.exists("res://tex/lm%d_d.png" % g): m.set_shader_parameter("lm_d", load("res://tex/lm%d_d.png" % g)); m.set_shader_parameter("lm_l", load("res://tex/lm%d_l.png" % g))
	if Mats.T.has(n) or n == "stucco":
		var d: Array = Mats.T[n] if n != "stucco" else ["plastered_wall_04", 2.2, "f3efe6", .15, 1.0, 0.0, 0.0, 0.0, 1.0]
		m.set_shader_parameter("t_diff", Mats.tex(d[0] + "_diff.jpg")); m.set_shader_parameter("t_nor", Mats.tex(d[0] + "_nor.jpg")); m.set_shader_parameter("t_arm", Mats.tex(d[0] + "_arm.jpg")); m.set_shader_parameter("size", d[1]); m.set_shader_parameter("tint", Color(d[2] as String)); m.set_shader_parameter("nstr", d[3]); m.set_shader_parameter("rough", d[4]); m.set_shader_parameter("flat_col", d[8])
	elif n.begins_with("ph_"):
		var t: Dictionary = info.tex.get(n, {}); m.set_shader_parameter("metric", false); m.set_shader_parameter("nstr", 1.0); m.set_shader_parameter("arm_metal", true)
		if t.is_empty() or not t.has("diff"): m.set_shader_parameter("plain", true); m.set_shader_parameter("tint", Color(1, .85, .6)); m.set_shader_parameter("glow", 2.5)
		else:
			for q: Array in [["t_diff", "diff"], ["t_nor", "nor"], ["t_arm", "arm"]]: if t.has(q[1]): m.set_shader_parameter(q[0], load("res://models/phtex/" + (t[q[1]] as String).get_file()))
		if n.contains("glass") or n.contains("lamp") or n.contains("flame"): m.set_shader_parameter("glow", 2.0)
		if n.contains("mirror"): m.set_shader_parameter("rough", .6)
	elif n.begins_with("pic_"): m.set_shader_parameter("metric", false); m.set_shader_parameter("t_diff", load("res://pics/" + n.trim_prefix("pic_") + ".jpg")); m.set_shader_parameter("rough", .45); m.set_shader_parameter("nstr", 0.0)
	elif n == "emit": m.set_shader_parameter("plain", true); m.set_shader_parameter("tint", Color(1, .85, .65)); m.set_shader_parameter("glow", 4.0)
	else:
		var d: Array = Mats.FLAT.get(n, ["ff00ff", 1.0, 0.0]); if not Mats.FLAT.has(n): print("int. materiál bez definície ", n)
		m.set_shader_parameter("plain", true); m.set_shader_parameter("tint", Color(d[0] as String)); m.set_shader_parameter("rough", d[1]); m.set_shader_parameter("metal", d[2])
	cache[k] = m; return m
func set_tod(i: int) -> void:
	RenderingServer.global_shader_parameter_set("int_day", LEVELS[i][0] * 1.0); RenderingServer.global_shader_parameter_set("int_lamp", LEVELS[i][1] * 1.0)
	for k: String in rooms: var p: ReflectionProbe = rooms[k].probe; p.update_mode = ReflectionProbe.UPDATE_ALWAYS; p.set_deferred("update_mode", ReflectionProbe.UPDATE_ONCE)
func room_at(p: Vector3) -> String:
	for k: String in rooms:
		var r: Dictionary = rooms[k].r
		if p.y < r.z - .3 or p.y > r.z + r.h: continue
		var c := false; var j := 3
		for i in 4:
			var a: Array = r.poly[i]; var b: Array = r.poly[j]; var y := -p.z
			if (a[1] > y) != (b[1] > y) and p.x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
			j = i
		if c: return k
	return ""
func _process(dt: float) -> void:
	acc -= dt; if acc > 0: return
	acc = .1; var p: Vector3 = main.player.cam.global_position; var k := room_at(p)
	if k != cur:
		cur = k
		if k != "": main.hud.place(rooms[k].r.name)
	for q: String in rooms:      # detaily len tam, kam dovidno
		var b: AABB = rooms[q].box; var d := p.distance_to(p.clamp(b.position, b.end)); var same := absf(b.position.y - p.y + 1.6) < 3.5 or q == "schodisko" or cur == "schodisko"
		for mi: MeshInstance3D in rooms[q].n: var big := mi.name.begins_with("A_"); mi.visible = d < (90.0 if big else (26.0 if same and cur != "" else 9.0)) if cur != "" else d < (120.0 if big else 14.0)
