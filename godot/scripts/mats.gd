class_name Mats
## Materiály podľa mena z Blenderu: [textúra, veľkosť v m, odtieň, sila normály, drsnosť, kov, makro, špina, odfarbenie]
const T := {
	"c_cream": ["plastered_wall_04", 2.5, "efe2c0", .6, 1.0, 0.0, .08, .3, 1.0], "c_white": ["plastered_wall_04", 2.5, "ebe7dc", .6, 1.0, 0.0, .08, .3, 1.0], "c_ochre": ["plastered_wall_04", 2.5, "dfb865", .6, 1.0, 0.0, .08, .3, 1.0], "c_sand": ["plastered_wall_04", 2.5, "d9c6a2", .6, 1.0, 0.0, .08, .3, 1.0], "c_pink": ["plastered_wall_04", 2.5, "e3bfae", .6, 1.0, 0.0, .08, .3, 1.0], "c_green": ["plastered_wall_04", 2.5, "bccbab", .6, 1.0, 0.0, .08, .3, 1.0], "c_blue": ["plastered_wall_04", 2.5, "b3c6d6", .6, 1.0, 0.0, .08, .3, 1.0], "c_grey": ["plastered_wall_04", 2.5, "cbc7bc", .6, 1.0, 0.0, .08, .3, 1.0], "c_yellow": ["plastered_wall_04", 2.5, "ecd38c", .6, 1.0, 0.0, .08, .3, 1.0], "c_peach": ["plastered_wall_04", 2.5, "ecc79c", .6, 1.0, 0.0, .08, .3, 1.0], "c_plinth": ["plastered_wall_04", 2.5, "a39c90", .6, 1.0, 0.0, .08, .3, 1.0], "dom_stone": ["plastered_wall_04", 3.0, "d6c9a8", 1.0, 1.0, 0.0, .3, .45, 1.0], "c_stone": ["plastered_wall_04", 1.4, "cbbb98", .8, 1.0, 0.0, .15, .3, 1.0], "dom_trim": ["large_sandstone_blocks_01", 3.0, "f3ead2", .5, 1.0, 0.0, .15, .2, 1.0], "dom_plaster": ["plastered_wall_04", 3.0, "d6cdb8", .8, 1.0, 0.0, .32, .85, .8], "roof_town": ["grey_roof_01", 1.7, "8a4232", 1.0, 1.0, 0.0, .35, .4, 1.0], "roof_old": ["grey_roof_01", 1.7, "7c4031", 1.0, 1.0, 0.0, .35, .45, 1.0], "roof_dark": ["grey_roof_01", 1.7, "67605c", .8, 1.0, 0.0, .2, .3, 1.0], "roof_flat": ["plastered_wall_04", 4.0, "8e8b86", .4, 1.0, 0.0, .2, .4, 1.0], "zinc": ["plastered_wall_04", 1.6, "8f979c", .2, .55, .35, .15, .3, 1.0], "copper": ["plastered_wall_04", 1.6, "78a893", .3, .75, .1, .3, .6, 1.0], "concrete": ["plastered_wall_04", 4.0, "aaa8a2", .5, 1.0, 0.0, .2, .4, 1.0], "asphalt": ["asphalt_04", 5.0, "535354", .6, 1.0, 0.0, .15, 0.0, 1.0],
		"facade": ["plastered_wall_04", 2.5, "f2eee4", .7, 1.0, 0.0, .06, .12, 1.0], "trim": ["plastered_wall_04", 2.0, "e6dfcc", .4, .9, 0.0, .05, .12, 1.0], "quoin": ["large_sandstone_blocks_01", 3.0, "eee9dc", .5, 1.0, 0.0, .08, .2, 1.0],
	"plaster_in": ["plastered_wall_04", 2.0, "efebe1", .3, 1.0, 0.0, .04, 0.0, 1.0], "ochre": ["plastered_wall_04", 2.5, "e3cd92", .6, 1.0, 0.0, .1, .4, 1.0], "ochre2": ["plastered_wall_04", 2.5, "d9b9a0", .6, 1.0, 0.0, .1, .4, 1.0], "grey_pl": ["plastered_wall_04", 2.5, "c9c6bb", .6, 1.0, 0.0, .1, .4, 1.0],
	"roof": ["grey_roof_01", 1.7, "a34a36", 1.0, 1.0, 0.0, .3, .35, 1.0], "roof_ridge": ["clay_roof_tiles_03", 1.0, "c07a58", .4, 1.0, 0.0, .1, .2, 0.0], "roof_metal": ["plastered_wall_04", 2.0, "566a66", .2, .6, .3, .1, .3, 1.0],
	"hills": ["forest_leaves_02", 70.0, "6e8a58", 0.0, 1.0, 0.0, .5, 0.0, .75], "citywall": ["rock_wall_04", 3.0, "9d917e", 1.2, 1.0, 0.0, .3, .4, .55], "rubble": ["old_stone_wall", 3.2, "b5ab97", 1.1, 1.0, 0.0, .3, .35, .7], "ashlar": ["large_sandstone_blocks_01", 3.2, "d8ccb0", 1.0, 1.0, 0.0, .2, .5, .2], "brick_cap": ["clay_roof_tiles_03", 1.3, "b0705a", .7, 1.0, 0.0, .2, .3, .85], "slab": ["stone_pavers", 2.4, "d8d3c8", .7, 1.0, 0.0, .15, .3, .7],
	"stair": ["granite_tile", 3.0, "c9c5bb", .5, 1.2, 0.0, .15, .2, .9], "sandstone": ["large_sandstone_blocks_01", 4.0, "e0c795", .5, 1.0, 0.0, .1, .2, .3], "statue": ["plastered_wall_04", 1.5, "e4ddcc", .5, .9, 0.0, .15, .7, 1.0], "granite": ["granite_tile", 4.0, "d2d0cc", .2, .7, 0.0, .1, .1, .9],
	"setts": ["cobblestone_square", 2.2, "c9c8c6", 1.0, 1.0, 0.0, .2, 0.0, .6], "hedge": ["boxwood", 1.0, "ffffff", 1.2, 1.0, 0.0, .3, 0.0, 0.0], "bark": ["bark_platanus", .5, "9c8b78", 1.0, 1.0, 0.0, .1, 0.0, .2],
	"brick": ["castle_brick_02_red", 2.4, "c9987c", 1.0, 1.0, 0.0, .2, .2, .55], "parquet": ["herringbone_parquet", 2.2, "c9a07a", .5, .55, 0.0, .06, 0.0, .45], "parquet2": ["diagonal_parquet", 2.6, "b98a62", .5, .5, 0.0, .06, 0.0, .45], "marble": ["marble_01", 3.0, "e8dcc8", .3, .45, 0.0, .06, 0.0, .3], "tiles": ["large_floor_tiles_02", 2.6, "a89682", .3, .5, 0.0, .1, 0.0, .85],
	"wood_dark": ["dark_wood", 1.2, "4a3022", .4, .7, 0.0, .1, 0.0, .8], "wood_oak": ["dark_wood", 1.6, "a87c52", .4, .7, 0.0, .1, 0.0, .85], "carpet": ["velour_velvet", 1.0, "7a5a38", .8, 1.0, 0.0, .05, 0.0, .9], "carpet_red": ["velour_velvet", 1.0, "8c1c22", .8, 1.0, 0.0, .05, 0.0, .9], "balustrade": ["marble_01", 1.6, "8f8c88", .3, .5, 0.0, .3, 0.0, .8], "marble_pink": ["marble_01", 1.4, "a8807a", .2, .35, 0.0, .35, 0.0, .8], "damask": ["velour_velvet", 1.5, "7e2426", .6, 1.0, 0.0, .05, 0.0, .9]}
const FLAT := {"seat_blue": ["2440a8", .5, 0.0], "lod_biela": ["e4e5e2", .35, 0.0], "lod_modra": ["24435c", .4, 0.0], "lod_siva": ["8b9093", .6, 0.0], "lod_zelena": ["3d6b4c", .5, 0.0], "metal_light": ["b9bcbd", .4, .3], "win_white": ["e6e2d8", .5, 0.0], "shutter": ["3f5a45", .6, 0.0], "wood_door": ["4a2f1e", .5, 0.0], "shop_wood": ["2b2a28", .45, 0.0], "shop_red": ["3d2a1e", .45, 0.0], "shop_blue": ["2a332e", .45, 0.0], "door_green": ["2f4636", .5, 0.0], "cloth_a": ["d9d0bd", .9, 0.0], "cloth_b": ["c9bda4", .9, 0.0], "hills": ["3f5236", 1.0, 0.0], "hills2": ["475a3a", 1.0, 0.0], "win_wood": ["3a1d12", .55, 0.0], "door_red": ["43130d", .5, 0.0], "metal_dark": ["1c1d1f", .45, .6], "gold": ["e0a83c", .28, .95], "bronze": ["4a3524", .38, .85], "black": ["040404", 1.0, 0.0], "white_wood": ["ece7da", .4, 0.0], "grey_panel": ["4a4c50", .7, 0.0], "silver": ["d8d8d4", .22, .95], "trim_flat": ["efe9db", .8, 0.0], "cloth_white": ["e8e4da", .9, 0.0]}
static var cache := {}
static var noise: NoiseTexture2D
static func tex(n: String) -> Texture2D: return load("res://tex/" + n)
static func init() -> void:
	var f := FastNoiseLite.new(); f.frequency = .012; f.fractal_octaves = 5; f.seed = 7
	noise = NoiseTexture2D.new(); noise.width = 512; noise.height = 512; noise.seamless = true; noise.noise = f; noise.generate_mipmaps = true
static func get_mat(n: String) -> Material:
	n = n.split(".")[0]
	if cache.has(n): return cache[n]
	var m: Material
	if T.has(n) or n.begins_with("x_"):
		var d: Array = T[n] if T.has(n) else ["plastered_wall_04", 2.5, Color(n.substr(2)).lerp(Color.from_hsv(0, 0, Color(n.substr(2)).get_luminance()), .08).to_html(false), .6, 1.0, 0.0, .08, .3, 1.0]; var s := ShaderMaterial.new(); s.shader = load("res://shaders/pbr.gdshader")
		s.set_shader_parameter("t_diff", tex(d[0] + "_diff.jpg")); s.set_shader_parameter("t_nor", tex(d[0] + "_nor.jpg")); s.set_shader_parameter("t_arm", tex(d[0] + "_arm.jpg")); s.set_shader_parameter("noise", noise)
		for p: Array in [["size", 1], ["nstr", 3], ["rough", 4], ["metal", 5], ["macro", 6], ["dirt", 7], ["flat_col", 8]]: s.set_shader_parameter(p[0], d[p[1]])
		s.set_shader_parameter("tint", Color(d[2] as String)); m = s
	elif FLAT.has(n):
		var s := StandardMaterial3D.new(); s.albedo_color = Color(FLAT[n][0] as String); s.roughness = FLAT[n][1]; s.metallic = FLAT[n][2]; m = s
	elif n == "terrain": m = terrain()
	elif n == "terrain_t":
		m = terrain(true); (m as ShaderMaterial).set_shader_parameter("splat0", tex("tsplat0.png")); (m as ShaderMaterial).set_shader_parameter("splat1", tex("tsplat1.png")); (m as ShaderMaterial).set_shader_parameter("rect", Vector4(-378.5, -700.5, 1481, 1385)); (m as ShaderMaterial).set_shader_parameter("slab", 4.8)
	elif n in ["cityglass", "shopglass", "stained"]:
		var s := ShaderMaterial.new(); s.shader = load("res://shaders/%s.gdshader" % ("stained" if n == "stained" else "cityglass")); s.set_shader_parameter("shop", n == "shopglass"); m = s
	elif n == "mozaika":
		var s := ShaderMaterial.new(); s.shader = load("res://shaders/mozaika.gdshader"); s.set_shader_parameter("mask", tex("mozaika.png")); s.set_shader_parameter("t_diff", tex("patterned_cobblestone_diff.jpg")); s.set_shader_parameter("t_nor", tex("patterned_cobblestone_nor.jpg")); m = s
	elif n == "ortho_far":
		var s := StandardMaterial3D.new(); s.albedo_texture = tex("ortho_far.jpg"); s.albedo_color = Color(.62, .58, .46); s.roughness = 1.0; s.metallic_specular = .1; m = s
	elif n == "obzor":
		var s := ShaderMaterial.new(); s.shader = load("res://shaders/obzor.gdshader"); s.set_shader_parameter("sat", tex("obzor.jpg")); m = s
	elif n.begins_with("pan_"):
		var s := ShaderMaterial.new(); s.shader = load("res://shaders/panelak.gdshader"); s.set_shader_parameter("col", Color({"pan_a": "d9d3c6", "pan_b": "d8c49c", "pan_c": "c9b3a4", "pan_d": "bcc4c2", "pan_o": "8d98a0"}[n] as String)); s.set_shader_parameter("office", n == "pan_o"); m = s
	elif n == "river":
		m = get_mat("water").duplicate(); (m as ShaderMaterial).set_shader_parameter("scale", .03); (m as ShaderMaterial).set_shader_parameter("col", Color(.3, .385, .31))
	elif n.begins_with("glass"):
		var s := StandardMaterial3D.new(); s.roughness = .06; s.metallic_specular = .9; s.albedo_color = Color(.035, .05, .07)
		if n == "glass": s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_color = Color(.05, .07, .09, .42); s.cull_mode = BaseMaterial3D.CULL_DISABLED
		if n == "glass_blue": s.albedo_color = Color(.02, .16, .27)
		if n == "glass_case": s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_color = Color(.8, .9, .9, .08); s.cull_mode = BaseMaterial3D.CULL_DISABLED
		m = s
	elif n == "water" or n == "leaf":
		var s := ShaderMaterial.new(); s.shader = load("res://shaders/%s.gdshader" % n); s.set_shader_parameter("noise", noise); s.set_shader_parameter("tex", tex("leaf_a.png")); m = s
	elif n.begins_with("emit") or n == "lampglass":
		var s := StandardMaterial3D.new(); s.albedo_color = Color(1, .9, .7); s.emission_enabled = true; s.emission = Color(1, .78, .5); s.emission_energy_multiplier = 3.0; m = s
	cache[n] = m; return m
static func terrain(town := false) -> Material:
	var names := ["leafy_grass", "forest_leaves_02", "cobblestone_square", "stone_pavers", "gravel_floor_02", "asphalt_04", "brick_gravel", "patterned_cobblestone", "castle_wall_slates"]
	if town: names[3] = "pavers_row"; names[2] = "mossy_cobblestone"; names[8] = "old_stone_wall"; names[6] = "pavers_row"
	var tint := PackedVector3Array([Vector3(.38, .74, .33), Vector3(.42, .66, .38), Vector3(1.15, 1.08, 1.0), Vector3(2.0, 2.3, 2.75), Vector3(1.35, 1.32, 1.26), Vector3(.5, .51, .53), Vector3(2.2, 1.35, 1.05), Vector3(1.9, 1.85, 1.85), Vector3(.9, .87, .8)])
	if town: tint[3] = Vector3(1.12, 1.1, 1.06); tint[7] = Vector3(1.75, 1.72, 1.7); tint[2] = Vector3(.86, .9, .98); tint[6] = Vector3(.72, .8, .95); tint[7] = Vector3(1.05, 1.15, 1.3)
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/terrain.gdshader")
	for k: String in ["diff", "nor", "arm"]:
		var im: Array[Image] = []
		for n: String in names: im.append(tex("%s_%s.jpg" % [n, k]).get_image())
		var a := Texture2DArray.new(); var e := a.create_from_images(im)
		if e: push_error("textúrové pole %s: %d" % [k, e])
		s.set_shader_parameter("a_" + k, a)
	s.set_shader_parameter("diag", .7 if town else 0.0); s.set_shader_parameter("slab", 2.2 if town else 3.2); s.set_shader_parameter("splat0", tex("splat0.png")); s.set_shader_parameter("splat1", tex("splat1.png")); s.set_shader_parameter("noise", noise); s.set_shader_parameter("tint", tint); return s
static func apply(root: Node) -> void:
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var o := mi.mesh.surface_get_material(i)
			if o:
				var m := get_mat(o.resource_name)
				if m: mi.set_surface_override_material(i, m)
				elif not o.resource_name.is_empty(): print("materiál bez definície: ", o.resource_name)
