extends Node3D
var life := Life.new(); var inter := Interior.new(); var player := Player.new(); var env := Environment.new(); var sun := DirectionalLight3D.new(); var world := {}; var tod := 0; var q := 2; var hud: Hud; var lamps: Array[Light3D] = []; var data: Dictionary
const TOD := [["Deň", "sky_day", 214.2, 47.9, 212.0, 42.0, 2.3, "ffeed6", .85], ["Podvečer", "sky_eve", 218.0, 2.5, 248.0, 13.0, 1.25, "ffb878", .8], ["Noc", "sky_night", 224.5, 20.0, 150.0, 38.0, .05, "a8c0ff", .05]]
## názov, x, y (sever), smer v stupňoch od severu, sklon
var PLACES := [["Čestné nádvorie", -8.5, -82.0, 4, 9], ["Nádvorie paláca", 12, -12, 318, 14], ["Svätopluk", -3, -78, 330, 12], ["Baroková záhrada", 48, 97, 190, 3], ["Záhradná fontána", 46, 133, 188, 3], ["Západné nádvorie", -70, -30, 20, 6], ["Východná lúka", 74, -28, 285, 14], ["Vyhliadka nad Dunajom", -20, -85.5, 195, -4], ["Severné hradby", 25, 176, 160, 2], ["Žigmundova brána", 162, -128, 280, 8], ["Pod západnou stenou", -58, -62, 35, 22], ["Letecký pohľad", -150, -190, 40, -14, 60], ["Čestné schodisko", "schodisko", .25, .55, 70, 14], ["Rytierska sieň", "rytierska", .1, .6, 350, 4], ["Klenotnica", "klenotnica", .5, .85, 180, -4], ["Reprezentačná sála", "s1b", .08, .7, 105, 4], ["Hudobná sieň", "n1b", .1, .62, 278, 4], ["Obrazáreň", "v1", .1, .3, 0, 4], ["Zlatý salón", "s1d", .1, .85, 120, 4], ["Výstavná sála", "n2b", .06, .3, 285, 0], ["Dejiny Slovenska", "s3a", .1, .8, 120, 2], ["Hradné pivnice", "pivnicaA", .5, .1, 95, 6], ["Pivnica pod nádvorím", "pivnicaB", .2, .7, 190, 0], ["Kaviareň", "sever0c", .1, .2, 300, 2], ["Zámocké schody", 214, -101, 62, 2, 80], ["Podhradie – Beblavého", 253, -61, 20, 4, 80], ["Židovská", 264, 11, 10, 5, 80], ["Dóm sv. Martina", 344, -13, 150, 14, 80], ["Dóm – hlavná loď", 349.5, -41.5, 72, 8, -54.5], ["Dóm – chór", 386, -29.6, 72, 8, -52], ["Dóm od juhu", 392, -80, 325, 14, 80], ["Hlavné námestie", 577, 128, 85, 7, 80], ["Michalská brána", 490, 255, 4, 14, 80], ["Michalská ulica", 477, 147, 2, 4, 80], ["Hviezdoslavovo námestie", 519, -103, 62, 3, 80], ["Nábrežie a Most SNP", 420, -298, 225, 6, 80]]
func _process(dt: float) -> void:      # na webe chýba globálne osvetlenie, vnútro potrebuje inú expozíciu než slnečné nádvorie
	if Web.on: env.tonemap_exposure = lerpf(env.tonemap_exposure, [1.05, .85, 1.25][tod] * (1.0 if inter.cur != "" else .46), minf(1, dt * 3)); env.adjustment_contrast = 1.0 if inter.cur != "" else .9
func tick(n: String) -> void: print("%6d ms  %s" % [Time.get_ticks_msec(), n])
func _ready() -> void:
	tick("štart"); Mats.init(); data = JSON.parse_string(FileAccess.get_file_as_string("res://data.json"))
	for n: String in ["terrain", "palace", "site", "interior", "tterrain", "town", "ramps"]:
		var p := "res://models/%s.glb" % n
		if not ResourceLoader.exists(p): print("chýba ", p); continue
		var s: Node3D = (load(p) as PackedScene).instantiate(); s.name = n; world[n] = s; add_child(s)
		if n == "ramps": s.visible = false
		if n not in ["ramps", "interior"]: Mats.apply(s)
		if n == "interior": inter.main = self; add_child(inter); inter.setup(s)
		collide(s, n)
		tick(n)
	tick("modely"); setup_env(); set_tod(0); set_quality(1 if OS.has_feature("web") else 2); plant(); tick("stromy"); props(); tick("rekvizity"); Town.build(self); tick("mesto"); life.main = self; add_child(life); tick("premávka a ľudia"); add_child(player); hud = Hud.new(); hud.main = self; add_child(hud); goto(0)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if DisplayServer.get_name() != "headless" and OS.get_cmdline_user_args().is_empty() and not OS.has_feature("web") else Input.MOUSE_MODE_VISIBLE
	if DisplayServer.get_name() != "headless": var au := Audio.new(); au.main = self; add_child(au)
	var cli := Cli.new(); cli.main = self; add_child(cli); await get_tree().process_frame; await get_tree().process_frame; Web.ready()
func collide(s: Node, n: String) -> void:
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		var nm := str(mi.name)
		if n in ["terrain", "tterrain"]: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if n in ["town", "tterrain"] and not nm.begins_with("Col"): continue
		if n == "site" and nm.begins_with("Steps") or nm.contains("NoCol"): continue
		var sh := mi.mesh.create_trimesh_shape(); if sh == null: continue
		sh.backface_collision = n not in ["terrain", "tterrain"]; var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = sh; b.add_child(c); b.set_meta("n", nm); add_child(b); b.global_transform = mi.global_transform
func setup_env() -> void:
	var w := WorldEnvironment.new(); w.environment = env; add_child(w); add_child(sun); env.background_mode = Environment.BG_SKY; env.sky = Sky.new(); env.sky.sky_material = ShaderMaterial.new(); (env.sky.sky_material as ShaderMaterial).shader = load("res://shaders/sky.gdshader"); env.sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_white = 6.0; env.ssao_enabled = true; env.ssao_radius = 1.6; env.ssao_intensity = 2.2; env.glow_enabled = true; env.glow_intensity = .35; env.glow_bloom = .02; env.glow_hdr_threshold = 1.3
	env.fog_enabled = true; env.fog_density = .00007; env.fog_aerial_perspective = .25; env.fog_sky_affect = 0.0; env.adjustment_enabled = true; env.adjustment_saturation = 1.02; env.adjustment_contrast = 1.0
	env.sdfgi_enabled = true; env.sdfgi_cascades = 5; env.sdfgi_min_cell_size = .3; env.sdfgi_use_occlusion = true; env.sdfgi_bounce_feedback = .45; env.sdfgi_y_scale = Environment.SDFGI_Y_SCALE_75_PERCENT
	sun.shadow_enabled = true; sun.directional_shadow_max_distance = 260; sun.directional_shadow_split_1 = .06; sun.directional_shadow_split_2 = .17; sun.directional_shadow_split_3 = .42; sun.shadow_blur = 1.1; sun.light_angular_distance = .5; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2
func set_tod(i: int) -> void:
	tod = i; var t: Array = TOD[i]; var m := env.sky.sky_material as ShaderMaterial; m.set_shader_parameter("pano", load("res://tex/%s.hdr" % t[1])); m.set_shader_parameter("energy", t[8]); m.set_shader_parameter("neutral", [.75, .4, .8][i])
	var az := deg_to_rad(t[4] as float); var el := deg_to_rad(t[5] as float); var d := Vector3(sin(az) * cos(el), sin(el), -cos(az) * cos(el)); sun.look_at_from_position(d, Vector3.ZERO); sun.light_energy = t[6]; sun.light_color = Color(t[7] as String)
	env.sky_rotation = Vector3(0, -deg_to_rad((t[4] as float) - ((t[2] as float) - 180.0)), 0); env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.fog_light_color = [Color(.62, .72, .85), Color(.75, .58, .5), Color(.02, .03, .06)][i]; env.fog_sun_scatter = [.05, .25, 0.0][i]; env.tonemap_exposure = [1.05, .85, 1.25][i] * (.46 if Web.on else 1.0); env.adjustment_saturation = .82 if Web.on else 1.02; env.adjustment_contrast = .9 if Web.on else 1.0; m.set_shader_parameter("bg", 1.75 if Web.on else 1.0)
	env.ambient_light_energy = [1.15, 1.0, .1][i] * (1.7 if Web.on else 1.0); if Web.on: sun.light_energy *= .6; env.ambient_light_energy *= 2.2 if i == 2 else 1.0
	if Web.on and i < 2: m.set_shader_parameter("soft", 1.0)
	elif Web.on: m.set_shader_parameter("soft", 0.0)
	env.ambient_light_color = [Color(1, .93, .82), Color(1, .85, .72), Color(.8, .6, .42)][i]; env.ambient_light_sky_contribution = [.45, .7, .35][i]
	for l in lamps: l.visible = i == 2 or (i == 1 and not l.has_meta("flood")); l.light_cull_mask = 1
	sun.light_cull_mask = 1; inter.set_tod(i); RenderingServer.global_shader_parameter_set("city_night", [0.0, .7, 2.2][i])
func set_quality(i: int) -> void:
	if Web.on: q = i; get_viewport().scaling_3d_scale = [.55, .75, 1.0, 1.0][i]; sun.directional_shadow_max_distance = [45, 80, 120, 200][i]; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_split_1 = .2; env.sdfgi_enabled = false; env.ssao_enabled = false; return
	q = i; env.sdfgi_enabled = i >= 2; env.ssao_enabled = i >= 1; env.ssil_enabled = i >= 3; env.ssr_enabled = i >= 3; get_viewport().scaling_3d_scale = [.6, .77, 1.0, 1.0][i]; get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if i < 2 else Viewport.SCALING_3D_MODE_BILINEAR; sun.directional_shadow_max_distance = [110, 180, 260, 320][i]
func ground(x: float, y: float, from := 80.0) -> float:
	var r := PhysicsRayQueryParameters3D.create(Vector3(x, from, -y), Vector3(x, -120, -y)); var h := get_world_3d().direct_space_state.intersect_ray(r); return h.position.y if h else 0.0
func goto(i: int) -> void:
	var p: Array = PLACES[i]; await get_tree().physics_frame; await get_tree().physics_frame
	if p[1] is String:
		var r: Dictionary = inter.rooms[p[1]].r; var f := func(k: int) -> float: return (1.0 - p[3]) * ((1.0 - p[2]) * r.poly[0][k] + p[2] * r.poly[1][k]) + p[3] * ((1.0 - p[2]) * r.poly[3][k] + p[2] * r.poly[2][k])
		player.fly = false; player.global_position = Vector3(f.call(0), r.z + .1, -f.call(1)); player.velocity = Vector3.ZERO; player.look(p[4], p[5])
		if hud: hud.place(p[0])
		return
	var fl: bool = p.size() > 5 and p[1] < -140; player.fly = fl; var top := 80.0
	if p.size() > 5 and not fl: top = p[5]
	player.global_position = Vector3(p[1], p[5] if fl else ground(p[1], p[2], top) + .1, -p[2]); player.velocity = Vector3.ZERO; player.look(p[3], p[4])
	if hud: hud.place(p[0])
func plant() -> void:
	var src: Node = (load("res://models/trees.glb") as PackedScene).instantiate(); var ms := {}; var cells := {}
	for mi: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
		ms[str(mi.name)] = mi.mesh
		for i in mi.mesh.get_surface_count():
			var n := mi.mesh.surface_get_material(i).resource_name; var m := Mats.get_mat(n)
			if n == "leaf" and str(mi.name).begins_with("ball"): m = m.duplicate(); (m as ShaderMaterial).set_shader_parameter("tex", Mats.tex("leaf_b.png")); (m as ShaderMaterial).set_shader_parameter("tint", Color(1.25, 1.3, 1.1))
			mi.mesh.surface_set_material(i, m)
	var rng := RandomNumberGenerator.new(); rng.seed = 5; var body := StaticBody3D.new(); add_child(body)
	var tw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://town.json")); data.town = tw
	for f: Array in tw.furn: if f[0] == "tree": data.trees.append([f[1], f[2], f[3], clampf(f[4] if f[4] else 8.0, 4.5, 24.0), "city"])
	var cs := 100.0 if Web.on else 60.0
	for t: Array in data.trees:
		var h: float = t[3]; var k := "ball%d" % rng.randi_range(0, 1) if t[4] == "ball" else ("bush0" if h < 4.2 else "big%d" % rng.randi_range(0, 2)); var w := h * rng.randf_range(.9, 1.2) * (1.0 if h < 14 else .85); var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(w, h, w)); var o := Vector3(t[0], t[2], -t[1])
		var key := "%s|%d|%d" % [k, floori(t[0] / cs), floori(t[1] / cs)]
		if not cells.has(key): cells[key] = []
		cells[key].append(Transform3D(b, o))
		if k != "bush0" and t[0] > -230 and t[0] < 775 and absf(t[1]) < 340: var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = clampf(h * .022, .08, .35); s.height = 3.0; c.shape = s; c.position = o + Vector3.UP * 1.4; body.add_child(c)
	for p: Array in data.plants:
		var key := "ball0|p|p"; if not cells.has(key): cells[key] = []
		cells[key].append(Transform3D(Basis.from_scale(Vector3(1.7, 1.7, 1.7)), Vector3(p[0], p[2], -p[1])))
	var fc := {}
	for t: Array in tw.forest:
		var key := Vector2i(floori(t[0] / 400.0), floori(t[1] / 400.0)); if not fc.has(key): fc[key] = []
		fc[key].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(t[3] * 1.25, t[3], t[3] * 1.25)), Vector3(t[0], t[2], -t[1])))
	for key: Vector2i in fc: Town.mm(self, ms["big%d_far" % (absi(key.x + key.y) % 3)], fc[key], Vector3((key.x + .5) * 400, -60, -(key.y + .5) * 400), 0, 0, false)
	var near := 34.0 if Web.on else 72.0
	for key: String in cells:
		var k := key.split("|")[0]; var ts: Array = cells[key]; var c := Vector3.ZERO
		for t: Transform3D in ts: c += t.origin / ts.size()
		for far: bool in [false, true]:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = ms[k + ("_far" if far else "")]; mm.instance_count = ts.size()
			for i in ts.size(): mm.set_instance_transform(i, Transform3D(ts[i].basis, ts[i].origin - c))
			var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.position = c; n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(n)
			if far: n.visibility_range_begin = near; n.visibility_range_begin_margin = 6
			else: n.visibility_range_end = near; n.visibility_range_end_margin = 6
func props() -> void:
	for p: Dictionary in data.points:
		if absf(p.x) > 215 or absf(p.y) > 235: continue
		var o := Vector3(p.x, p.z, -p.y)
		match p.kind:
			"bench": bench(o, deg_to_rad(-float(p.dir)) if str(p.dir).is_valid_float() else randf() * 0.2)
			"flagpole": flag(o)
			"lamp": lamp(o)
	for l: Array in [[-24, -76], [10, -78], [-30, -66], [16, -68], [-70, -35], [-88, -28], [-60, 32], [-98, 30], [60, 10], [68, 50], [70, 90], [66, 130], [20, 172], [56, 176], [100, 80], [96, 20], [92, -30], [60, -70], [112, -70], [150, -40], [152, 10], [-60, -58], [40, -92]]: lamp(Vector3(l[0], ground2(l[0], l[1]), -l[1]))
	# nočné nasvietenie fasád: reflektory [x, y, z, cieľ x, y, z]
	for f: Array in [[-30, -58, 9, -26, -36, 24], [-8, -58, 8, -8, -37, 24], [14, -58, 9, 14, -38, 24], [30, -56, 9, 26, -39, 24], [-54, -50, 6, -45, -33, 34], [62, -36, 3, 38, -24, 20], [66, -12, 3, 43, -4, 20], [68, 12, 3, 47, 12, 22], [44, 50, 3, 34, 23, 20], [16, 56, 3, 12, 28, 20], [-14, 60, 3, -14, 34, 20], [-62, 20, 4, -40, 20, 20], [-66, -8, 4, -44, -8, 22]]:
		var l := SpotLight3D.new(); l.position = Vector3(f[0], f[2], -f[1]); add_child(l); l.look_at(Vector3(f[3], f[5], -f[4])); l.spot_range = 62; l.spot_angle = 42; l.spot_angle_attenuation = .7; l.spot_attenuation = .7; l.light_energy = 9.0; l.light_color = Color(1, .84, .6); l.set_meta("flood", true); l.light_specular = .2; lamps.append(l)
	var hs: Node3D = gltf("horse_statue_01"); hs.scale = Vector3.ONE * 20.0; hs.position = Vector3(-7.55, ground2(-7.55, -69.99) + 3.8, 69.99); hs.rotation.y = PI; add_child(hs)
	for mi: MeshInstance3D in hs.find_children("*", "MeshInstance3D", true, false): for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, Mats.get_mat("bronze"))
func ground2(x: float, y: float) -> float:
	var b := 1e9; var z := 0.0
	for t: Array in data.grid:
		var d := absf(t[0] - x) + absf(t[1] - y); if d < b: b = d; z = t[2]
	return z
func gltf(n: String) -> Node3D: return (load("res://models/ph/%s/%s.gltf" % [n, n]) as PackedScene).instantiate()
func box(p: Node3D, s: Vector3, o: Vector3, m: String, r := Vector3.ZERO) -> void:
	var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = s; mi.mesh = b; mi.position = o; mi.rotation = r; mi.material_override = Mats.get_mat(m); p.add_child(mi)
func cyl(p: Node3D, r0: float, r1: float, h: float, o: Vector3, m: String) -> void:
	var mi := MeshInstance3D.new(); var b := CylinderMesh.new(); b.bottom_radius = r0; b.top_radius = r1; b.height = h; b.radial_segments = 12; b.rings = 1; mi.mesh = b; mi.position = o + Vector3.UP * h / 2; mi.material_override = Mats.get_mat(m); p.add_child(mi)
var benches: Array = []
func ground2h(x: float, y: float) -> float: return ground(x, y, 20.0)
func bench(o: Vector3, r: float) -> void:
	benches.append([o, r])
	var n := Node3D.new(); n.position = o; n.rotation.y = r; add_child(n)
	for i in 4: box(n, Vector3(1.8, .035, .1), Vector3(0, .45, -.18 + i * .125), "wood_oak")
	for i in 3: box(n, Vector3(1.8, .1, .035), Vector3(0, .6 + i * .125, .27 + i * .025), "wood_oak", Vector3(-.2, 0, 0))
	for x: float in [-.75, .75]: box(n, Vector3(.05, .45, .45), Vector3(x, .22, 0), "metal_dark"); box(n, Vector3(.05, .5, .05), Vector3(x, .68, .27), "metal_dark", Vector3(-.2, 0, 0))
func lamp(o: Vector3) -> void:
	var n := Node3D.new(); n.position = o; add_child(n); cyl(n, .11, .1, .5, Vector3.ZERO, "metal_dark"); cyl(n, .06, .045, 4.2, Vector3(0, .4, 0), "metal_dark"); var mi := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = .2; s.height = .4; mi.mesh = s; mi.position.y = 4.75; n.add_child(mi)
	var m := StandardMaterial3D.new(); m.albedo_color = Color(.95, .93, .88); m.emission_enabled = true; m.emission = Color(1, .8, .55); m.emission_energy_multiplier = .25; mi.material_override = m
	var l := OmniLight3D.new(); l.position.y = 4.4; l.omni_range = 20; l.omni_attenuation = .8; l.light_energy = 3.6; l.light_color = Color(1, .78, .5); l.distance_fade_enabled = true; l.distance_fade_begin = 90; n.add_child(l); lamps.append(l)
func flag(o: Vector3) -> void:
	var n := Node3D.new(); n.position = o; add_child(n); cyl(n, .07, .04, 9.5, Vector3.ZERO, "silver"); var mi := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(2.7, 1.8); p.orientation = PlaneMesh.FACE_Z; p.subdivide_width = 18; p.subdivide_depth = 4; mi.mesh = p; mi.position = Vector3(1.4, 8.4, 0); var s := ShaderMaterial.new(); s.shader = load("res://shaders/flag.gdshader"); mi.material_override = s; n.add_child(mi)
func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo: return
	var k: int = e.physical_keycode
	if k >= KEY_0 and k <= KEY_9: var i := (k - KEY_1 if k != KEY_0 else 9) + (10 if e.shift_pressed else 0) + (20 if e.alt_pressed else 0) + (30 if e.ctrl_pressed else 0); if i < PLACES.size(): goto(i)
	match k:
		KEY_F: player.fly = not player.fly; player.velocity = Vector3.ZERO; hud.place("Lietanie" if player.fly else "Chôdza")
		KEY_F1: set_quality((q + 1) % 4); hud.place("Kvalita: " + ["Nízka", "Stredná", "Vysoká", "Ultra"][q])
		KEY_F2: set_tod((tod + 1) % 3); hud.place(TOD[tod][0])
		KEY_F3: life.toggle(); hud.place("Premávka a ľudia: " + ("zapnuté" if life.on else "vypnuté"))
		KEY_TAB: hud.toggle_list()
		KEY_H: hud.visible = not hud.visible
		KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
