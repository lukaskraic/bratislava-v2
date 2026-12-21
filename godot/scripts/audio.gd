class_name Audio extends Node
## kroky podľa povrchu a tiché prostredie (vonku vietor a vtáky, vnútri šum sály)
var main: Node; var step := AudioStreamPlayer.new(); var out := AudioStreamPlayer.new(); var ins := AudioStreamPlayer.new(); var last := 0.0; var img: Array[Image] = []; var bank := {}
func _ready() -> void:
	for n: String in ["kamen", "parkety", "strk", "trava"]: bank[n] = [0, 1, 2, 3].map(func(i: int) -> AudioStream: return load("res://snd/%s%d.wav" % [n, i]))
	for p: Array in [[out, "vonku"], [ins, "vnutri"]]: var s := load("res://snd/%s.wav" % p[1]) as AudioStreamWAV; s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); p[0].stream = s; p[0].volume_db = -60; add_child(p[0]); p[0].play()
	add_child(step)
	for i in 2: var im: Image = (load("res://tex/splat%d.png" % i) as Texture2D).get_image(); im.decompress(); im.resize(1024, 1024); img.append(im)
func surface(p: Vector3) -> String:
	if main.inter.cur != "": var k: String = main.inter.cur; return "parkety" if k[0] in "svnzk" and k.length() <= 3 and k != "n1b" else "kamen"
	var x := clampi(int((p.x + 300) / 600 * 1024), 0, 1023); var y := clampi(int((p.z + 300) / 600 * 1024), 0, 1023); var a := img[0].get_pixel(x, y); var b := img[1].get_pixel(x, y)
	return "trava" if a.r + a.g > .5 else "strk" if b.r + b.b > .5 else "kamen"
func _process(dt: float) -> void:
	var p: Player = main.player; var inside: bool = main.inter.cur != ""; out.volume_db = lerpf(out.volume_db, -46.0 if inside else -22.0, minf(1, dt * 2)); ins.volume_db = lerpf(ins.volume_db, -34.0 if inside else -60.0, minf(1, dt * 2))
	if p.fly or not p.is_on_floor(): return
	if p.bob - last > (.72 if Vector2(p.velocity.x, p.velocity.z).length() < 3 else 1.05): last = p.bob; step.stream = bank[surface(p.global_position)].pick_random(); step.pitch_scale = randf_range(.92, 1.08); step.volume_db = -15; step.play()
