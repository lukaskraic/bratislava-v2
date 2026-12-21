class_name Crowd extends Node3D
class Man:
	var k := 0
	var r := -1
	var s := 0.0
	var d := 1.0
	var v := 1.3
	var off := 0.0
	var push := 0.0
	var act := "walk"
	var ph := 0.0
	var sc := 1.0
	var col := Color.WHITE
	var hs := 0.5
	var pos := Vector3.ZERO
	var yaw := 0.0
	var y := 0.0
	var yt := 0.0
	var rest := 0.0
	var acc := 0.0
	var road := false
var main: Node3D; var traffic: Traffic; var info: Array; var mm: Array = []; var men: Array[Man] = []; var R: Array[PackedVector3Array] = []; var W: Array[PackedFloat32Array] = []; var rng := RandomNumberGenerator.new(); var tick := 0; var roads := {}; var hot := {}
const SHIRT := ["f2f0ea", "e9e6df", "20242b", "2d3540", "8d9096", "a8322d", "35506f", "5b7a4c", "c9a227", "c77f8b", "6e8fae", "4a3b52", "d8c9ae", "1f4e4a", "b85c38"]
const LODD := [9.0, 40.0, 240.0]
func setup(m: Node3D, d: Dictionary, t: Traffic) -> void:
	main = m; traffic = t; rng.seed = 3; info = JSON.parse_string(FileAccess.get_file_as_string("res://people/people.json")); for p: Dictionary in info: mm.append(load_person(p))
	for l in t.P.size(): if t.live[l]: for q in t.P[l]: roads[Vector2i(floori(q.x / 4), floori(q.z / 4))] = true
	var wt: Array[float] = []; var tot := 0.0; var tc := 0.0
	for a: Array in [d.walk, d.castle]:
		for w: Dictionary in a:
			var p := PackedVector3Array(); for q: Array in w.p: p.append(Vector3(q[0], q[2], -q[1]))
			R.append(p); var f := PackedFloat32Array(); for x: float in w.get("f", []): f.append(x)
			W.append(f); var ww: float = w.w; if a == d.walk: tot += ww
			else: tc += ww
			wt.append(ww)
	var nw: int = d.walk.size()
	var np := 150 if Web.on else 400
	for i in np:
		var castle := i >= np * 3 / 4; var x := rng.randf() * (tc if castle else tot); var r := nw if castle else 0
		while r < R.size() - 1 and x > wt[r]: x -= wt[r]; r += 1
		var a := person(); a.r = r; a.s = rng.randf() * len_(r); a.d = 1.0 if rng.randf() < .5 else -1.0; a.v = rng.randf_range(1.0, 1.5) * (.75 if info[a.k].i in [4, 10] else 1.0); a.off = rng.randf_range(.25, 1.5); men.append(a)
		if rng.randf() < .4: var b := person(); b.r = r; b.s = a.s + rng.randf_range(-.25, .25); b.d = a.d; b.v = a.v; b.off = a.off + .72; men.append(b)
	for g: Array in d.groups:
		if Web.on and rng.randf() < .5: continue
		if main.PLACES.any(func(q: Array) -> bool: return not q[1] is String and Vector2(q[1], q[2]).distance_to(Vector2(g[0], g[1])) < 4.0): continue      # nestáť hráčovi v tvári po skoku na miesto
		var n := int(g[3]); var a0 := rng.randf() * TAU
		for i in n: var a := person(); var an := a0 + TAU * i / n; var rr := 0.0 if n == 1 else .42 + .1 * n; a.act = "talk" if i % 2 == 0 and n > 1 else "stand"; stand(a, Vector3(g[0] + cos(an) * rr, g[2], -g[1] + sin(an) * rr), atan2(cos(an), sin(an)) if n > 1 else a0)
	var tw: Dictionary = main.data.town; var cf: Array = tw.inst.get("cafe", [])
	for i in range(0, cf.size(), 6):
		for k in 4:
			if rng.randf() > .42: continue
			var an: float = cf[i + 3] + k * PI / 2; var o := Vector3(cf[i] + cos(an) * .87, cf[i + 2] + .03, -cf[i + 1] - sin(an) * .87); var a := person(); a.act = "sit"; stand(a, o, atan2(cos(an), -sin(an)))
	for b: Array in main.benches:
		if rng.randf() > .4: continue
		for k in 1 + int(rng.randf() < .5): var a := person(); a.act = "sit"; stand(a, b[0] + Basis(Vector3.UP, b[1]) * Vector3(-.4 + k * .75, 0, .02), b[1])
	print("ľudí ", men.size())
func stand(a: Man, o: Vector3, yaw: float) -> void: a.pos = o; a.yaw = yaw; a.y = o.y; men.append(a)
func person() -> Man:
	var a := Man.new(); var x := rng.randf(); a.k = rng.randi() % info.size(); if x < .5 and a.k in [2, 4, 6, 10, 11]: a.k = rng.randi() % info.size()
	var h: float = info[a.k].h; a.sc = (1.79 if info[a.k].sex == 1 else 1.67) / h * rng.randf_range(.95, 1.05); a.sc = clampf(a.sc, .95, 1.16); a.col = Color(SHIRT[rng.randi() % SHIRT.size()]).srgb_to_linear(); a.hs = rng.randf(); a.ph = rng.randf() * 60; return a
func len_(r: int) -> float: return (R[r].size() - 1) * R[r][0].distance_to(R[r][1])
func load_person(p: Dictionary) -> Array:
	var f := FileAccess.open("res://people/p%d.bin" % int(p.i), FileAccess.READ); var n := f.get_32(); var w := f.get_32(); var h := f.get_32(); var rows := f.get_32(); var c := [f.get_32(), f.get_32(), f.get_32()]
	var pb := f.get_buffer(w * h * 8); var pos := ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_RGBAH, pb)); var nor := ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, f.get_buffer(w * h * 4))); var uv := f.get_buffer(n * 8).to_vector2_array()
	var v := PackedVector3Array(); v.resize(n); var u2 := PackedVector2Array(); u2.resize(n); var s0: int = int(p.anim.stand[0]) * rows * w
	for i in n: var o := (s0 + i) * 8; v[i] = Vector3(pb.decode_half(o), pb.decode_half(o + 2), pb.decode_half(o + 4)); u2[i] = Vector2(i, 0)
	var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/person.gdshader"); mat.set_shader_parameter("pos", pos); mat.set_shader_parameter("nor", nor); mat.set_shader_parameter("rows", rows); mat.set_shader_parameter("tex", load("res://people/p%d.png" % int(p.i))); var out := []
	for l in 3:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = u2; a[Mesh.ARRAY_INDEX] = f.get_buffer(c[l] * 4).to_int32_array(); var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); me.surface_set_material(0, mat); out.append(traffic.inst(me, [12, 60, 120][l], l < 2))
	return out
func near_road(p: Vector3) -> Array: return hot.get(Vector2i(floori(p.x / 25), floori(p.z / 25)), [])
func _process(dt: float) -> void:
	dt = minf(dt, .1); tick += 1; var cam: Vector3 = main.player.cam.global_position; var pl: Vector3 = main.player.global_position; var fwd: Vector3 = -main.player.cam.global_basis.z; var cnt := []; hot.clear(); var space := get_world_3d().direct_space_state; var inside: bool = main.inter.cur != ""
	for i in info.size(): cnt.append([0, 0, 0])
	for i in men.size():
		var a := men[i]; var q := a.pos.distance_squared_to(cam); a.acc += dt; var skip := 1 if q < 2500 else 4 if q < 57600 else 30
		var an: Array
		if (tick + i) % skip == 0:
			var h := a.acc; a.acc = 0
			if a.r >= 0: walk(a, h, pl)
			else: a.ph += h * (7.0 if a.act == "talk" else 1.6 if a.act == "stand" else .5)
			if q < 14400 and (tick + i) % (skip * 8) == 0:      # presná výška podlahy podľa kolízií
				var r := PhysicsRayQueryParameters3D.create(a.pos + Vector3.UP * 1.1, a.pos + Vector3.DOWN * 1.6); var hit := space.intersect_ray(r); a.yt = hit.position.y - a.pos.y if hit and hit.normal.y > .5 else 0.0
			a.y = lerpf(a.y, a.pos.y + a.yt, 1.0 - exp(-7.0 * h)) if absf(a.y - a.pos.y) < 2.5 else a.pos.y + a.yt
			if a.road: var key := Vector2i(floori(a.pos.x / 25), floori(a.pos.z / 25)); for dx in [-1, 0, 1]: for dz in [-1, 0, 1]: var kk := key + Vector2i(dx, dz); if not hot.has(kk): hot[kk] = []
			if a.road: var key := Vector2i(floori(a.pos.x / 25), floori(a.pos.z / 25)); for dx in [-1, 0, 1]: for dz in [-1, 0, 1]: hot[key + Vector2i(dx, dz)].append(a.pos)
		if q > 57600 or inside and q > 900 or (a.pos - cam).dot(fwd) < -6: continue
		var l := 0 if q < 81 else 1 if q < 1600 else 2; var m: MultiMesh = mm[a.k][l]; var c: int = cnt[a.k][l]; if c >= m.instance_count: continue
		an = info[a.k].anim[a.act]; m.set_instance_transform(c, Transform3D(Basis(Vector3.UP, a.yaw).scaled(Vector3.ONE * a.sc), Vector3(a.pos.x, a.y, a.pos.z))); m.set_instance_color(c, a.col); m.set_instance_custom_data(c, Color(fmod(a.ph, an[1]), an[0], an[1], a.hs)); cnt[a.k][l] = c + 1
	for i in mm.size(): for l in 3: mm[i][l].visible_instance_count = cnt[i][l]
func walk(a: Man, h: float, pl: Vector3) -> void:
	if a.rest > 0: a.rest -= h; a.ph += h * 1.6; if a.rest <= 0: a.act = "walk"
	if a.act == "stand": return
	var p := R[a.r]; var u := p[0].distance_to(p[1]); var n := p.size() - 1; var v := a.v; var to := pl - a.pos; var f := Vector3(-sin(a.yaw), 0, -cos(a.yaw)); var want := 0.0
	if absf(to.y) < 2 and to.length_squared() < 9: var fr := to.dot(f); var sd := to.x * f.z - to.z * f.x; if fr > -.3 and absf(sd) < .8: want = -.9 if sd < 0 else .9; if fr < .65 and absf(sd) < .5: v = 0.0
	# pred vozovkou počká, kým prejde auto
	if not a.road and roads.has(cell(a.pos + f * 3.0)): for c in traffic.cars: if c.v > 2 and c.pos.distance_squared_to(a.pos) < 700 and (a.pos - c.pos).dot(c.dir) > 0: v = 0; break
	a.push = lerpf(a.push, want, minf(1, h * 2.5)); a.s += a.d * v * h; a.ph += v * h / (float(info[a.k].stride) * a.sc) * 20.0 if v > 0 else 0.0
	if a.s < 0 or a.s > n * u: a.s = clampf(a.s, 0, n * u); a.d = -a.d; a.act = "stand"; a.rest = rng.randf_range(1, 7)
	var i := clampi(int(a.s / u), 0, n - 1); var t := a.s / u - i; var d := ((p[mini(i + 2, n)] - p[maxi(i - 1, 0)]) * a.d); d.y = 0; d = d.normalized(); var o := a.off + a.push; var room := .35; if not W[a.r].is_empty(): room = maxf(0, lerpf(W[a.r][i], W[a.r][mini(i + 1, n)], t) - .25)
	o = clampf(o, -room, room); var q := p[i].lerp(p[i + 1], t) + Vector3(-d.z, 0, d.x) * o; var mv := q - a.pos; if mv.length_squared() < 4 and h < .2: q = a.pos + mv * minf(1, h * 6.0) + d * v * h * .8 if mv.length() > .02 else q
	a.pos = q; a.yaw = lerp_angle(a.yaw, atan2(-d.x, -d.z), minf(1, h * 5)); a.road = roads.has(cell(a.pos))
func cell(p: Vector3) -> Vector2i: return Vector2i(floori(p.x / 4), floori(p.z / 4))
