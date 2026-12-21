class_name Traffic extends Node3D
class Car:
	var lane := 0
	var s := 0.0
	var v := 0.0
	var L := 4.7
	var segs: Array = []
	var col := Color.WHITE
	var nxt := -1
	var hist: Array[int] = []
	var occ: Array = []
	var res: Array[int] = []
	var plan: Array[int] = []
	var wait := 0.0
	var rot := 0.0
	var brake := 0.0
	var why := ""
	var tram := false
	var bus := false
	var pos := Vector3.ZERO
	var dir := Vector3.RIGHT
	var acc := 1.6
	var f := 1.0
var main: Node3D; var crowd: Crowd; var P: Array[PackedVector3Array] = []; var C: Array[PackedFloat32Array] = []; var NX: Array = []; var V: PackedFloat32Array; var X: PackedByteArray; var CF: Array = []; var tramL: PackedByteArray; var live: PackedByteArray; var src: Array[int] = []; var srcT: Array[int] = []; var on_lane: Array = []; var occ: PackedInt32Array
var cars: Array[Car] = []; var mm := {}; var meta := {}; var rng := RandomNumberGenerator.new(); var bodies: Array = []; var spots: Array[SpotLight3D] = []; var snd: Array[AudioStreamPlayer3D] = []; var tick := 0; var stats := {"max_wait": 0.0, "min_gap": 1e9}
## podiel na skutočných cestách: prevažujú biele, sivé a čierne autá
const COLS := ["e8e8e6", "e4e4e2", "9a9d9f", "8b8e90", "5c6064", "3a3d40", "17181a", "1b1c1e", "1c2f52", "24466f", "7d1a1c", "9c1f20", "6d6a5f", "b9bcbd", "2b4438"]
const KIND := {"combi": 26, "lift": 20, "hatch": 26, "suv": 24, "van": 7, "cargo": 6}
func setup(m: Node3D, d: Dictionary) -> void:
	main = m; rng.seed = 11; meta = JSON.parse_string(FileAccess.get_file_as_string("res://cars.json"))
	for l: Dictionary in d.lanes:
		var a: Array = l.p; var p := PackedVector3Array(); var c := PackedFloat32Array(); var t := 0.0
		for i in range(0, a.size(), 3): var q := Vector3(a[i], a[i + 2], -a[i + 1]); t += 0.0 if p.is_empty() else p[-1].distance_to(q); p.append(q); c.append(t)
		P.append(p); C.append(c); NX.append(l.nx.map(func(x: float) -> int: return int(x))); V.append(l.v / 3.6); X.append(int(l.x)); CF.append(l.c.map(func(x: float) -> int: return int(x))); tramL.append(int(l.k == "tram")); on_lane.append([])
	occ.resize(P.size()); prune(); meshes(); parked(d.parked); poles(d.poles)
	var pool: Array[int] = []
	for i in P.size():
		if live[i] and not tramL[i] and not X[i] and C[i][-1] > 9:
			for k in int(C[i][-1] / 9.0 * (V[i] / 8.0)): pool.append(i)
	for i in 60 if Web.on else 150:
		var c := make(i % 16 == 3)
		for t in 12:
			var l: int = pool[rng.randi() % pool.size()]; var s := rng.randf_range(0, C[l][-1]); if c.bus and V[l] < 10: continue
			if put(c, l, s): break
	var tp: Array[int] = []; for i in P.size(): if live[i] and tramL[i] and C[i][-1] > 20: tp.append(i)
	for i in 6 if not tp.is_empty() else 0:
		var c := tram()
		for t in 10:
			if put(c, tp[rng.randi() % tp.size()], 15.0): break
	for i in 6:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; var cs := CollisionShape3D.new(); cs.shape = BoxShape3D.new(); b.add_child(cs); b.set_meta("n", "auto"); b.position.y = -500; add_child(b); bodies.append(b)
		var s := SpotLight3D.new(); s.spot_range = 26; s.spot_angle = 32; s.light_energy = 5; s.light_color = Color(1, .94, .84); s.visible = false; add_child(s); spots.append(s)
	if DisplayServer.get_name() != "headless":
		for i in 4: var a := AudioStreamPlayer3D.new(); a.stream = motor(); a.unit_size = 5; a.max_distance = 70; a.volume_db = -14; add_child(a); a.play(); snd.append(a)
	print("premávka: vozidiel ", cars.size(), ", vjazdov ", src.size(), "+", srcT.size())
func only_parked(m: Node3D, d: Dictionary) -> void:      # pri teste chôdze zavadzajú iba stojace autá a stĺpy
	main = m; meta = JSON.parse_string(FileAccess.get_file_as_string("res://cars.json")); set_process(false); meshes(); parked(d.parked); poles(d.poles)
var heads: Array = []; var glow: Array[OmniLight3D] = []
func poles(lp: Array) -> void:
	var st := StaticBody3D.new(); st.set_meta("n", "stĺp"); add_child(st); var cells := {}
	for a: Array in lp:
		var n := Vector3(a[3], 0, -a[4]); var t := Transform3D(Basis(n, Vector3.UP, n.cross(Vector3.UP)), Vector3(a[0], a[2], -a[1])); var k := Vector2i(floori(a[0] / 150), floori(a[1] / 150)); if not cells.has(k): cells[k] = []
		cells[k].append(t); heads.append(t.origin + n * 1.7 + Vector3.UP * 9.0); var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = .11; s.height = 4; c.shape = s; c.position = t.origin + Vector3.UP * 2; st.add_child(c)
	var parts: Array = []; var grey := StandardMaterial3D.new(); grey.albedo_color = Color(.42, .44, .45); grey.metallic = .5; grey.roughness = .5; var lit := ShaderMaterial.new(); lit.shader = load("res://shaders/lamphead.gdshader")
	var p := CylinderMesh.new(); p.bottom_radius = .1; p.top_radius = .055; p.height = 9; p.radial_segments = 8; p.rings = 1; p.material = grey; parts.append([p, Transform3D(Basis(), Vector3(0, 4.5, 0))])
	var q := CylinderMesh.new(); q.bottom_radius = .045; q.top_radius = .04; q.height = 1.7; q.radial_segments = 6; q.rings = 1; q.material = grey; parts.append([q, Transform3D(Basis(Vector3.FORWARD, PI / 2 - .12), Vector3(.8, 9.05, 0))])
	var h := BoxMesh.new(); h.size = Vector3(.7, .1, .28); h.material = lit; parts.append([h, Transform3D(Basis(), Vector3(1.75, 9.13, 0))])
	for k: Vector2i in cells:
		for e: Array in parts: Town.mm(self, e[0], cells[k].map(func(t: Transform3D) -> Transform3D: return t * (e[1] as Transform3D)), cells[k][0].origin, 0, 700, true)
	for i in 10: var l := OmniLight3D.new(); l.omni_range = 26; l.omni_attenuation = .9; l.light_energy = 7; l.light_color = Color(1, .84, .62); l.visible = false; add_child(l); glow.append(l)
func motor() -> AudioStreamWAV:      # hukot pneumatík a motora
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = 22050; var n := 22050 * 2; var b := PackedByteArray(); b.resize(n * 2); var lp := 0.0; var l2 := 0.0
	for i in n: var t := i / 22050.0; lp = lerpf(lp, rng.randf_range(-1, 1), .09); l2 = lerpf(l2, lp, .25); var e := l2 * 2.6 + .09 * sin(TAU * 62 * t) + .06 * sin(TAU * 93 * t) + .03 * sin(TAU * 186 * t); e *= minf(1.0, minf(i, n - i) / 900.0 + .55); b.encode_s16(i * 2, int(clampf(e, -1, 1) * 15000))
	w.data = b; w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = n; return w
func edge(q: Vector3) -> bool: return q.x > 840 or q.x < -200 or q.z < -500 or q.z > 520 or q.x > 760 and q.z < -20 or q.x < 60 and q.z > 200
func prune() -> void:      # iba pruhy, z ktorých sa dá dôjsť po okraj mapy
	live.resize(P.size()); var prev: Array = []; prev.resize(P.size()); for i in P.size(): prev[i] = []
	for i in P.size(): for j: int in NX[i]: prev[j].append(i)
	var st: Array[int] = []; for i in P.size(): if NX[i].is_empty() and (tramL[i] or edge(P[i][-1])): live[i] = 1; st.append(i)
	while not st.is_empty(): var j: int = st.pop_back(); for i: int in prev[j]: if not live[i]: live[i] = 1; st.append(i)
	for i in P.size():
		NX[i] = NX[i].filter(func(j: int) -> bool: return live[j] == 1)
		if live[i] and prev[i].is_empty() and (tramL[i] or edge(P[i][0])): (srcT if tramL[i] else src).append(i)
func meshes() -> void:
	var f := FileAccess.open("res://cars.bin", FileAccess.READ); var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/car.gdshader")
	for k: String in meta:
		mm[k] = []
		for lod in 2:
			var h: Array = meta[k][lod]; f.seek(int(h[0])); var n := int(h[1]); var v := f.get_buffer(n * 12).to_vector3_array(); var no := f.get_buffer(n * 12).to_vector3_array(); var id := f.get_buffer(n * 4).to_float32_array(); var w := f.get_buffer(n * 8).to_vector2_array(); var ix := f.get_buffer(int(h[2]) * 4).to_int32_array()
			var uv := PackedVector2Array(); for x in id: uv.append(Vector2(x, 0))
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = no; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = w; a[Mesh.ARRAY_INDEX] = ix; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); me.surface_set_material(0, mat); mm[k].append(inst(me, 170, lod == 0))
func inst(me: Mesh, n: int, sh: bool) -> MultiMesh:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = me; m.instance_count = n; m.visible_instance_count = 0; m.custom_aabb = AABB(Vector3(-900, -120, -900), Vector3(2400, 300, 2400))
	var i := MultiMeshInstance3D.new(); i.multimesh = m; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i); return m
func pick() -> String:
	var r := rng.randf() * 109.0; for k: String in KIND: r -= KIND[k]; if r <= 0: return k
	return "combi"
func make(b: bool) -> Car:
	var c := Car.new()
	if b:
		c.bus = true; c.col = Color("b5161a"); c.acc = 1.0; if rng.randf() < .55: c.segs = [["busA", 0.0, 10.3], ["busB", 10.75, 17.95]]; c.L = 18.0
		else: c.segs = [["bus", 0.0, 12.0]]; c.L = 12.0
	else: var k := pick(); c.L = meta[k][2]; c.segs = [[k, 0.0, c.L]]; c.col = Color("e8e8e6") if k == "cargo" and rng.randf() < .7 else Color(COLS[rng.randi() % COLS.size()]); c.acc = rng.randf_range(1.4, 2.2)
	c.f = rng.randf_range(.86, 1.08); return c
func tram() -> Car: var c := Car.new(); c.tram = true; c.col = Color("b5161a"); c.acc = .9; c.segs = [["tramA", 0.0, 10.6], ["tramM", 10.95, 21.55], ["tramB", 21.9, 32.5]]; c.L = 32.5; return c
func put(c: Car, l: int, s: float) -> bool:
	var a: Array = on_lane[l]; var i := 0
	while i < a.size() and a[i].s > s: i += 1
	if i > 0 and a[i - 1].s - a[i - 1].L < s + 2.5 or i < a.size() and s - c.L < a[i].s + 2.5: return false
	if s < c.L and s > 0 and C[l][-1] > c.L + 4: s = minf(s + c.L, C[l][-1] - 1); if i > 0: return false
	a.insert(i, c); c.lane = l; c.s = s; c.v = V[l] * .5; c.hist.clear(); c.occ.clear(); c.res.clear(); c.plan.clear(); c.wait = 0; choose(c)
	if not cars.has(c): cars.append(c)
	return true
func choose(c: Car) -> void:      # trasa dopredu až po prvý bežný pruh za križovatkou
	var l: int = c.plan[-1] if not c.plan.is_empty() else c.lane; var seen := false
	for q in c.plan: seen = seen or X[q] == 1
	while c.plan.size() < 9 and not (seen and not X[l] and c.plan.size() > 2):
		var n: Array = NX[l]; if n.is_empty(): break
		var m: int = n[rng.randi() % n.size()]
		if c.bus: for j: int in n: if V[j] > V[m]: m = j
		c.plan.append(m); l = m; seen = seen or X[m] == 1
	c.nxt = c.plan[0] if not c.plan.is_empty() else -1
func at(l: int, s: float) -> Vector3:
	var c := C[l]; var p := P[l]; if s <= 0: return p[0] + (p[0] - p[1]).normalized() * -s
	if s >= c[-1]: return p[-1]
	var i := maxi(0, c.bsearch(s) - 1); return p[i].lerp(p[i + 1], (s - c[i]) / maxf(1e-4, c[i + 1] - c[i]))
func behind(c: Car, d: float) -> Vector3:
	var s := c.s - d; var l := c.lane; var k := c.hist.size() - 1
	while s < 0 and k >= 0: l = c.hist[k]; s += C[l][-1]; k -= 1
	return at(l, s)
func own(c: Car, q: int) -> int:
	var n := 0; for o in c.occ: if o[0] == q: n += 1
	return n + c.res.count(q)
func clear_x(c: Car, ch: Array[int]) -> bool:
	for x in ch: for q: int in CF[x]: if occ[q] - own(c, q) > 0: return false
	var e: Array = NX[ch[-1]]; var z: int = c.plan[c.plan.find(ch[-1]) + 1] if c.plan.find(ch[-1]) + 1 < c.plan.size() else (e[0] if e.size() == 1 else -1)
	if z >= 0: var a: Array = on_lane[z]; if not a.is_empty() and a[-1].s - a[-1].L < minf(c.L + 1.5, C[z][-1] * .8) and a[-1].v < 2.0: return false
	return true
func stuck(c: Car, x: int) -> bool:      # vzájomné zablokovanie: všetci na križovatke stoja
	for o in cars: if o != c and o.v > .3 and o.pos.distance_squared_to(c.pos) < 900 and (X[o.lane] or not o.res.is_empty()) and o.lane in CF[x]: return false
	return true
func step(dt: float) -> void:
	var pl: Vector3 = main.player.global_position; var gone: Array[Car] = []
	for c in cars:
		var a: Array = on_lane[c.lane]; var i := a.find(c); var rem := C[c.lane][-1] - c.s; var gap := 1e9; var lv := 0.0; var v0 := V[c.lane] * c.f; var b := 2.2
		if i > 0: gap = a[i - 1].s - a[i - 1].L - c.s; lv = a[i - 1].v; c.why = "kolóna"
		else:
			c.why = ""
			for j: int in NX[c.lane]: var o: Array = on_lane[j]; if not o.is_empty() and (j == c.nxt or o[-1].s < o[-1].L): var g: float = rem + o[-1].s - o[-1].L; if g < gap: gap = g; lv = o[-1].v
			var d := rem
			for k in c.plan.size():
				var l := c.plan[k]; if d > 60: break
				v0 = minf(v0, sqrt(V[l] * V[l] * c.f * c.f + 2 * 1.6 * d))
				if gap > 1e8 and k > 0: var o: Array = on_lane[l]; if not o.is_empty(): gap = d + o[-1].s - o[-1].L; lv = o[-1].v
				if X[l] and not c.res.has(l):
					if d < 7 + c.v * 1.4:
						var ch: Array[int] = []; 
						for m in range(k, c.plan.size()):
							if X[c.plan[m]] and not c.res.has(c.plan[m]): ch.append(c.plan[m])
							else: break
						if clear_x(c, ch) or c.wait > 25.0 and stuck(c, l):
							for m in ch: c.res.append(m); occ[m] += 1
							d += C[l][-1]; continue
					if d < gap: gap = maxf(d - .6, .05); lv = 0; c.why = "prednosť %d obsadené %s" % [l, CF[l].filter(func(q: int) -> bool: return occ[q] - own(c, q) > 0)]
					break
				d += C[l][-1]
			if c.nxt < 0 and not NX[c.lane].is_empty(): choose(c)
		# prekážky na ceste: hráč, chodci, električky
		if c.pos.distance_squared_to(pl) < 900 and not main.player.fly: gap = minf(gap, ahead(c, pl, 1.5)); lv = 0.0 if gap < 1e8 and ahead(c, pl, 1.5) <= gap else lv
		if crowd: for q in crowd.near_road(c.pos): var g := ahead(c, q, 1.35); if g < gap: gap = g; lv = 0; c.why = "chodec"
		if c.tram: for o in cars: if o != c and o.pos.distance_squared_to(c.pos) < 1200 and (not o.tram or o.lane != c.lane): for u: float in [0.0, o.L * .5, o.L]:
			var g := ahead(c, behind(o, u), 2.1); if g < gap and (not o.tram or o.dir.dot(c.dir) > .3): gap = g; lv = 0; c.why = "auto na koľajach"
		if not c.tram: for o in cars: if o.tram and o.pos.distance_squared_to(c.pos) < 1600: for u in [0.0, 5.0, 10.0, 16.0, 22.0, 28.0]: var g := ahead(c, behind(o, u), 1.9); if g < gap: gap = g; lv = 0; c.why = "električka"
		var ss := 2.2 + maxf(0, c.v * 1.1 + c.v * (c.v - lv) / (2 * sqrt(c.acc * b))); var ac := c.acc * (1 - pow(c.v / maxf(v0, .5), 4) - pow(ss / maxf(gap, .1), 2)); ac = clampf(ac, -7, c.acc); c.brake = lerpf(c.brake, 1.0 if ac < -.5 or c.v < .2 else 0.0, .2); c.v = maxf(0, c.v + ac * dt); if gap < .4: c.v = 0
		c.wait = c.wait + dt if c.v < .15 else 0.0; stats.max_wait = maxf(stats.max_wait, c.wait); var ds := c.v * dt; c.s += ds; c.rot = fmod(c.rot + ds / .33, TAU)
		for q in c.occ: q[1] += ds
		while not c.occ.is_empty() and c.occ[0][1] > c.L: occ[c.occ.pop_front()[0]] -= 1
		if c.wait > 40 and c.pos.distance_squared_to(pl) > 14400: stats.moved = stats.get("moved", 0) + 1; stats[c.why.split(" ")[0]] = stats.get(c.why.split(" ")[0], 0) + 1; gone.append(c); continue
		while c.s > C[c.lane][-1]:
			if c.nxt < 0: gone.append(c); break
			c.s -= C[c.lane][-1]; a = on_lane[c.lane]; a.erase(c); c.hist.append(c.lane); if c.hist.size() > 14: c.hist.pop_front()
			for q in c.occ: if q[1] < -1e8 and q[0] == c.lane: q[1] = c.s
			c.lane = c.nxt; c.plan.pop_front(); on_lane[c.lane].append(c)
			if X[c.lane]:
				if c.res.has(c.lane): c.res.erase(c.lane)
				else: occ[c.lane] += 1
			if X[c.lane]: c.occ.append([c.lane, -1e9])
			choose(c)
		c.pos = at(c.lane, c.s); var bk := c.pos - behind(c, 2.5); if bk.length_squared() > .01: c.dir = bk.normalized()
	for c in gone: respawn(c)
func ahead(c: Car, q: Vector3, w: float) -> float:
	var r := q - c.pos; if absf(r.y) > 2.5: return 1e9
	var f := r.dot(c.dir); return f - .3 if f > 0 and f < 22 and absf(r.x * c.dir.z - r.z * c.dir.x) < w else 1e9
func respawn(c: Car) -> void:
	on_lane[c.lane].erase(c); for q in c.occ: occ[q[0]] -= 1
	c.occ.clear(); for q in c.res: occ[q] -= 1
	c.res.clear(); c.plan.clear()
	var pool := srcT if c.tram else src
	for t in 12:
		var l: int = pool[rng.randi() % pool.size()]; if c.bus and V[l] < 10 and t < 9: continue
		if put(c, l, 0.0): c.v = V[l] * .8; return
	c.lane = pool[rng.randi() % pool.size()]; c.s = -c.L - 30.0 * rng.randf(); c.hist.clear(); c.v = 0; on_lane[c.lane].append(c); choose(c)
func parked(pk: Array) -> void:
	var by := {}; var ctr := {}; var st := StaticBody3D.new(); st.set_meta("n", "parkujúce"); add_child(st); var ks := ["combi", "lift", "hatch", "suv", "hatch", "suv", "combi", "van"]
	for a: Array in pk:
		var k: String = ks[rng.randi() % ks.size()]; var d := Vector3(a[4], (a[3] - a[2]) / 3.6, -a[5]).normalized(); if rng.randf() < .06: d = -d
		var t := Transform3D(frame(d), Vector3(a[0], (a[2] + a[3]) / 2, -a[1])); var kk := "%s|%d|%d" % [k, floori(a[0] / 70.0), floori(a[1] / 70.0)]; if not by.has(kk): by[kk] = []
		by[kk].append(t); var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(meta[k][2], 1.45, 1.78); cs.shape = bx; cs.transform = t.translated_local(Vector3.UP * .8); st.add_child(cs)
	by.loco = [Transform3D(frame(Vector3(.96, 0, .27)), Vector3(-140, -6.5, 21.5))]; by.wagon = []
	var o: Vector3 = by.loco[0].origin; var dl := Vector3(.96, 0, .27).normalized(); for i in 2: by.wagon.append(Transform3D(frame(dl), o - dl * (4.9 + 5.7 * i)))
	for k: String in ["loco", "wagon"]: for i in by[k].size(): var t: Transform3D = by[k][i]; t.origin.y = main.ground2h(t.origin.x, -t.origin.z); by[k][i] = t; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(4.9, 2.2, 1.6); cs.shape = bx; cs.transform = t.translated_local(Vector3.UP * 1.1); st.add_child(cs)
	for k: String in by:
		var src_: Array = mm[k.split("|")[0]]; ctr[k] = Vector3.ZERO; for t: Transform3D in by[k]: ctr[k] += t.origin / by[k].size()
		for lod in 2:
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = src_[lod].mesh; m.instance_count = by[k].size(); rng.seed = hash(k)
			for i in by[k].size(): m.set_instance_transform(i, Transform3D(by[k][i].basis, by[k][i].origin - ctr[k])); m.set_instance_color(i, (Color("b0171b") if k in ["loco", "wagon"] else Color(COLS[rng.randi() % COLS.size()])).srgb_to_linear()); m.set_instance_custom_data(i, Color(rng.randf() * 6, 0, 0, 0))
			var i := MultiMeshInstance3D.new(); i.multimesh = m; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.position = ctr[k]; add_child(i); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if lod == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if lod == 0: i.visibility_range_end = 62
			else: i.visibility_range_begin = 62; i.visibility_range_end = 520
func frame(d: Vector3) -> Basis: var z := d.cross(Vector3.UP).normalized(); return Basis(d, z.cross(d).normalized(), z)
func check() -> Dictionary:      # prekrytia vozidiel a najdlhšie státie
	var hit := {}; var pts := []
	for c in cars:
		var u := 1.0; var a := []
		while u < c.L: a.append(behind(c, u)); u += 1.6
		pts.append(a)
	for i in cars.size(): for j in range(i + 1, cars.size()):
		if cars[i].pos.distance_squared_to(cars[j].pos) > 2500: continue
		for p: Vector3 in pts[i]: for q: Vector3 in pts[j]: if p.distance_squared_to(q) < 1.5: hit[Vector2i(i, j)] = p
	return hit
func _process(dt: float) -> void:
	dt = minf(dt, .1); tick += 1; var n := maxi(1, ceili(dt / .034)); for i in n: step(dt / n)
	var cam: Vector3 = main.player.cam.global_position; var cnt := {}; var near: Array = []; var night: bool = main.tod > 0
	for k: String in mm: cnt[k] = [0, 0]
	for c in cars:
		for g: Array in c.segs:
			var a := behind(c, g[1]); var b := behind(c, g[2]); var d := a - b; if d.length_squared() < .01: d = c.dir
			d = d.normalized(); var o := (a + b) / 2
			var q := o.distance_squared_to(cam); if q > 1.7e6: continue
			var lod := 0 if q < 3600 else 1; var m: MultiMesh = mm[g[0]][lod]; var i: int = cnt[g[0]][lod]; if i >= 170: continue
			m.set_instance_transform(i, Transform3D(frame(d), o)); m.set_instance_color(i, Color(c.col.srgb_to_linear(), .5 if c.bus or c.tram else 1.0)); m.set_instance_custom_data(i, Color(c.rot, c.brake, -1.0 if c.bus or c.tram else 1.0, 0)); cnt[g[0]][lod] = i + 1
			if q < 2500: near.append([q, d, o, g[2] - g[1], c])
	for k: String in mm: for l in 2: mm[k][l].visible_instance_count = cnt[k][l]
	if tick % 20 == 1:
		var hs: Array = heads.filter(func(v: Vector3) -> bool: return v.distance_squared_to(cam) < 14400); hs.sort_custom(func(x: Vector3, y: Vector3) -> bool: return x.distance_squared_to(cam) < y.distance_squared_to(cam))
		for i in glow.size(): glow[i].visible = night and i < hs.size(); if i < hs.size(): glow[i].position = hs[i] + Vector3.DOWN * .3
	near.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for i in 6:
		var ok := i < near.size(); var b: AnimatableBody3D = bodies[i]; spots[i].visible = ok and night
		if not ok: b.global_position = Vector3(0, -500, 0); continue
		var e: Array = near[i]; ((b.get_child(0) as CollisionShape3D).shape as BoxShape3D).size = Vector3(e[3], 1.5 if e[3] < 7 else 3.0, 1.8 if e[3] < 7 else 2.5); b.global_transform = Transform3D(frame(e[1]), e[2] + Vector3.UP * (.85 if e[3] < 7 else 1.7))
		if night: spots[i].global_transform = Transform3D(Basis.looking_at(e[1] + Vector3.DOWN * .09), e[2] + e[1] * (e[3] / 2 + .1) + Vector3.UP * .65)
		if i < snd.size(): snd[i].global_position = e[2]; snd[i].pitch_scale = .7 + e[4].v * .045; snd[i].volume_db = -22 + minf(9, e[4].v)
