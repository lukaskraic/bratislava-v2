class_name Cli extends Node
## -- --shots "meno:x,y,z|g,smer,sklon[,tod];..." priečinok   |   -- --walk trasy.json   (z = g: na zem)
var main: Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.is_empty(): return
	main.hud.visible = false
	for h: String in OS.get_environment("SKRY").split(",", false):      # ladenie výkonu: skryje časť scény
		if h == "strom":
			for n in main.get_children():
				if n is MultiMeshInstance3D: n.visible = false
		elif h == "tien": main.sun.shadow_enabled = false
		elif h == "zivot": main.life.traffic.visible = false; main.life.crowd.visible = false; main.life.traffic.set_process(false); main.life.crowd.set_process(false)
		elif main.world.has(h): for mi in main.world[h].find_children("*", "MeshInstance3D", true, false): mi.layers = 0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if a[0] == "--shots": shots(a[1], a[2])
	elif a[0] == "--bench": bench(a[1])
	elif a[0] == "--walk": walk(a[1])
	elif a[0] == "--life": sim(int(a[1]))
func sim(sec: int) -> void:      # test premávky: prekrytia, zaseknutie, čas výpočtu
	await wait(4); var t: Traffic = main.life.traffic; var c: Crowd = main.life.crowd; t.set_process(false); c.set_process(false); var ov := {}; var t0 := Time.get_ticks_usec(); var dist := 0.0; main.player.global_position = Vector3(0, 400, 0); main.player.fly = true
	for i in sec * 30:
		t.step(1.0 / 30); c._process(1.0 / 30)
		for k in t.cars: dist += k.v / 30
		if i % 90 == 0 and i > 300: var h := t.check(); for k in h: ov[k] = ov.get(k, 0) + 1; if ov[k] == 1: print("PREKRYTIE ", k, " pri ", h[k], " električka" if t.cars[k.x].tram or t.cars[k.y].tram else "")
		if i % 600 == 0: await get_tree().process_frame
	var ms := (Time.get_ticks_usec() - t0) / 1000.0 / (sec * 30); var st := t.cars.filter(func(k: Traffic.Car) -> bool: return k.wait > 20); t0 = Time.get_ticks_usec(); main.player.fly = false; main.player.global_position = Vector3(477, -63, -147); for i in 60: c._process(1.0 / 60)
	print("DOPRAVA %d s: priemer %.1f km/h, prekrytia %d, stoja > 20 s: %d, najdlhšie státie %.0f s, výpočet %.2f ms/krok, chodci %.2f ms/snímku" % [sec, dist / sec / t.cars.size() * 3.6, ov.size(), st.size(), t.stats.max_wait, ms, (Time.get_ticks_usec() - t0) / 60000.0]); for k in st: print("STOJÍ pruh ", k.lane, " ", k.pos, " čaká na ", k.nxt, " ", k.why)
	print(t.stats)
	get_tree().quit()
func wait(n: int) -> void:
	for i in n:
		var f := Engine.get_frames_drawn(); await get_tree().process_frame
		if Engine.get_frames_drawn() == f and DisplayServer.get_name() != "headless": RenderingServer.force_draw(false)
func bench(s: String) -> void:      # ustálený čas snímky v ms na zadaných miestach
	await wait(30); var o := ""; var p: Player = main.player; p.fly = true
	for e in s.split(";", false):
		var k := e.split(":"); var v := k[1].split(","); var z: float = main.ground(float(v[0]), float(v[1])) if v[2] == "g" else float(v[2]); p.global_position = Vector3(float(v[0]), z, -float(v[1])); p.look(float(v[3]), float(v[4]))
		await wait(40); var t := Time.get_ticks_usec(); await wait(60); o += "%s %.1f ms / %dk / %d   " % [k[0], (Time.get_ticks_usec() - t) / 60000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
	print("BENCH ", o); get_tree().quit()
func shots(s: String, dir: String) -> void:
	await wait(8); var p: Player = main.player; var t0 := Time.get_ticks_msec()
	for e in s.split(";", false):
		if e.begins_with("@"):
			var n := int(e.substr(1).split(",")[0]); if e.contains(","): main.set_tod(int(e.split(",")[1]))
			await main.goto(n); await wait(16); get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [dir, e.substr(1)], .9); print(main.PLACES[n][0], " fps=", Engine.get_frames_per_second()); continue
		var k := e.split(":"); var v := k[1].split(","); var x := float(v[0]); var y := float(v[1]); p.fly = true
		if v.size() > 6: p.cam.keep_aspect = Camera3D.KEEP_WIDTH; p.cam.fov = clampf(float(v[6]), 30, 110)
		if v.size() > 5: main.set_tod(int(v[5]))
		var z: float = main.ground(x, y) if v[2] == "g" else float(v[2]); p.global_position = Vector3(x, z, -y); p.look(float(v[3]), float(v[4])); p.cam.position.y = 1.66
		await wait(45 if main.env.sdfgi_enabled else 14); get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [dir, k[0]], .9)
		print("%s z=%.2f fps=%d prim=%dk draw=%d" % [k[0], z, Engine.get_frames_per_second(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("SHOTS ", Time.get_ticks_msec() - t0, " ms"); get_tree().quit()
func walk(f: String) -> void:
	await wait(4); Engine.time_scale = 12; Engine.physics_ticks_per_second = 720; Engine.max_physics_steps_per_frame = 64; var R: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f)); var p: Player = main.player; var bad := 0
	for n: String in R:
		var pts: Array = R[n]; var s: Array = pts[0]; p.fly = false; p.global_position = Vector3(s[0], s[2] + .15 if s.size() > 2 else main.ground(s[0], s[1]) + .1, -s[1]); p.velocity = Vector3.ZERO; var ok := true; var len := 0.0
		for i in range(1, pts.size()):
			var g := Vector3(pts[i][0], 0, -pts[i][1]); var best := 1e9; var stall := 0.0
			while true:
				await get_tree().physics_frame; var d := g - p.global_position; d.y = 0
				if d.length() < .5: break
				if d.length() < best - .05: best = d.length(); stall = 0
				else: stall += 1.0 / 60
				if stall > 4: ok = false; break
				p.auto = d.normalized()
			if ok and pts[i].size() > 2 and absf(p.global_position.y - pts[i][2]) > .7: ok = false
			if not ok:
				var hit := []
				for hh: float in [.15, .45, .9, 1.5]:
					var r := PhysicsRayQueryParameters3D.create(p.global_position + Vector3.UP * hh, p.global_position + Vector3.UP * hh + p.auto * 1.6); var q := p.get_world_3d().direct_space_state.intersect_ray(r); if q: hit.append("%s@%.1f/%.1f" % [q.collider.get_meta("n", "strom"), hh, q.position.distance_to(r.from)])
				for ci in p.get_slide_collision_count(): var kc := p.get_slide_collision(ci); hit.append("dotyk %s n=%.2v" % [kc.get_collider().get_meta("n", "?"), kc.get_normal()])
				print(hit, "  ZLE ", n, " bod ", i, " cieľ ", pts[i], " som (%.1f, %.1f, %.1f)" % [p.global_position.x, -p.global_position.z, p.global_position.y]); break
			len += Vector2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]).length()
		p.auto = Vector3.ZERO; print("OK  " if ok else "ZLE ", n, " %.0f m" % len); bad += int(not ok)
	print("WALK HOTOVO, zlyhalo ", bad, " z ", R.size()); get_tree().quit(1 if bad else 0)
