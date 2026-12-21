class_name Town
## Mesto: opakované diely (okná, dvere, výklady, vikiere) ako MultiMesh po bunkách, mobiliár a svetlá.
const NEAR := {"w_plain": 90, "w_bar": 60, "w_shut": 110, "w_sill": 110, "w_corn": 120, "w_ped": 120, "door": 220, "door2": 220, "shop_c": 130, "shop_d": 130, "shop_a": 130, "shop_b": 130, "awning": 260, "lantern": 120, "cafe": 150, "chimney": 700, "dormer": 450, "bollard": 90}
static func mm(main: Node3D, mesh: Mesh, ts: Array, c: Vector3, r0: float, r1: float, sh: bool) -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = mesh; m.instance_count = ts.size()
	for i in ts.size(): m.set_instance_transform(i, Transform3D(ts[i].basis, ts[i].origin - c))
	var n := MultiMeshInstance3D.new(); n.multimesh = m; n.position = c; n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; n.visibility_range_begin = r0; n.visibility_range_end = r1
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; main.add_child(n)
static func build(main: Node3D) -> void:
	var tw: Dictionary = main.data.town; var kit := {}; var src: Node = (load("res://models/kit.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
		var me := mi.mesh; for i in me.get_surface_count(): me.surface_set_material(i, Mats.get_mat(me.surface_get_material(i).resource_name))
		kit[str(mi.name).trim_prefix("kit_")] = me
	for k: String in tw.inst:
		var a: Array = tw.inst[k]; var cells := {};
		for i in range(0, a.size(), 6):
			var b := Basis(Vector3.UP, a[i + 3]); var o := Vector3(a[i], a[i + 2], -a[i + 1]); var key := Vector2i(floori(a[i] / 45.0), floori(a[i + 1] / 45.0)); if not cells.has(key): cells[key] = []
			cells[key].append(Transform3D(b.scaled_local(Vector3(a[i + 4], a[i + 5], 1)), o))
		for key: Vector2i in cells:
			var c := Vector3.ZERO; for t: Transform3D in cells[key]: c += t.origin / cells[key].size()
			var r: float = NEAR[k] * (.6 if Web.on else 1.0); mm(main, kit[k], cells[key], c, 0, r, k in ["awning", "cafe", "chimney", "dormer"])
			if k.begins_with("w_"): mm(main, kit.far_w, cells[key], c, r, 1500 if k == "w_plain" else 1200, false)
			elif k.begins_with("shop"): mm(main, kit.far_s, cells[key], c, r, 900, false)
	for f: Array in tw.furn:
		if f[1] < 180 or f[1] > 775 or absf(f[2]) > 330: continue
		if f[0] == "bench": main.bench(Vector3(f[1], f[3], -f[2]), fmod(f[1] * 7.3, 6.28))
	for g: Array in tw.signs:
		var t := Label3D.new(); t.text = g[4]; t.font_size = 64; t.pixel_size = .0042; t.position = Vector3(g[0], g[2], -g[1]); t.rotation.y = g[3]; t.modulate = Color(.93, .88, .74); t.outline_modulate = Color(.05, .05, .05, .7); t.outline_size = 6; t.visibility_range_end = 45; t.shaded = false; t.double_sided = false; main.add_child(t)
	for l: Array in tw.lamps: main.lamp(Vector3(l[0], l[2], -l[1]))
	for i in tw.dom.size():
		var p: Array = tw.dom[i]; var l := OmniLight3D.new(); l.position = Vector3(p[0], p[2], -p[1]); l.omni_range = 15; l.omni_attenuation = .8; l.light_energy = 1.5 if i < 5 else 1.0; l.light_color = Color(1, .86, .68); l.shadow_enabled = i in [0, 2, 4]; l.distance_fade_enabled = true; l.distance_fade_begin = 70; l.distance_fade_shadow = 60; main.add_child(l)
	# nočné nasvietenie dominánt: [x, y, z, cieľ x, y, z, dosah, sila]
	for f: Array in [[352, -92, -58, 341, -46, -28, 80, 9], [318, -30, -50, 339, -44, -12, 80, 10], [385, -75, -60, 372, -38, -44, 60, 6], [345, -4, -57, 352, -30, -42, 45, 5], [490, 270, -58, 493.7, 311, -30, 70, 7], [612, 150, -64, 636, 166, -36, 60, 7]]:
		var l := SpotLight3D.new(); l.position = Vector3(f[0], f[2], -f[1]); main.add_child(l); l.look_at(Vector3(f[3], f[5], -f[4])); l.spot_range = f[6]; l.spot_angle = 36; l.spot_angle_attenuation = .7; l.spot_attenuation = .7; l.light_energy = f[7]; l.light_color = Color(1, .84, .62); l.light_specular = .2; l.light_cull_mask = 1; l.set_meta("flood", true); l.visible = main.tod == 2; main.lamps.append(l)
