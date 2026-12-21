class_name Player extends CharacterBody3D
## Chodec: WASD, myš, Shift beh, medzerník skok, F lietanie. Schody rieši rampa + dokrok 35 cm.
var cam := Camera3D.new(); var fly := false; var pitch := 0.0; var auto := Vector3.ZERO; var locked := true; var bob := 0.0; var safe := Vector3(-7, 9, 60)
func _ready() -> void:
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .28; s.height = 1.75; c.shape = s; c.position.y = .875; add_child(c)
	cam.position.y = 1.66; cam.fov = 72; cam.near = .06; cam.far = 9000; add_child(cam); cam.current = true; floor_max_angle = deg_to_rad(52); floor_snap_length = .45; safe_margin = .02
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotation.y -= e.relative.x * .0022; pitch = clampf(pitch - e.relative.y * .0022, -1.5, 1.5); cam.rotation.x = pitch
	elif e is InputEventMouseButton and e.pressed: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func look(h: float, p: float) -> void: rotation.y = deg_to_rad(-h); pitch = deg_to_rad(p); cam.rotation.x = pitch
func _physics_process(dt: float) -> void:
	var k := func(a: Key, b: Key) -> float: return float(Input.is_physical_key_pressed(b)) - float(Input.is_physical_key_pressed(a))
	var d := Vector3(k.call(KEY_A, KEY_D), 0, k.call(KEY_W, KEY_S)); var run := Input.is_physical_key_pressed(KEY_SHIFT); var dir := (basis * d).normalized() if d.length() > 0 else Vector3.ZERO
	if auto != Vector3.ZERO: dir = auto
	if fly:
		var v := (cam.global_basis * d).normalized() * (45.0 if run else 14.0); v.y += (float(Input.is_physical_key_pressed(KEY_SPACE)) - float(Input.is_physical_key_pressed(KEY_C))) * 12.0; global_position += v * dt; return
	var sp := 5.2 if run else 2.1; if auto != Vector3.ZERO: sp = 4.0
	var h := Vector3(velocity.x, 0, velocity.z).lerp(dir * sp, 1.0 - exp(-12.0 * dt)); velocity.x = h.x; velocity.z = h.z
	velocity.y = (4.2 if Input.is_physical_key_pressed(KEY_SPACE) else 0.0) if is_on_floor() else velocity.y - 9.8 * dt
	if is_on_floor() and dir != Vector3.ZERO and h.length() > .4:      # dokrok na nízku prekážku
		var m := h * dt * 1.0 + dir * .06
		if test_move(global_transform, m) and not test_move(global_transform.translated(Vector3.UP * .36), m) and not test_move(global_transform, Vector3.UP * .36):
			var g := global_transform.translated(Vector3.UP * .36 + m); var r := KinematicCollision3D.new()
			if test_move(g, Vector3.DOWN * .37, r) and r.get_normal().y > .7: global_position = g.origin + r.get_travel() + Vector3.UP * .01
	move_and_slide()
	bob += h.length() * dt; cam.position.y = 1.66 + (sin(bob * 4.4) * .018 if is_on_floor() and h.length() > .5 else 0.0)
	if is_on_floor() and Engine.get_physics_frames() % 30 == 0: safe = global_position
	if global_position.y < -90:
		print("PREPAD pri ", safe); global_position = safe + Vector3.UP * .5; velocity = Vector3.ZERO
	if global_position.y < -140: global_position = Vector3(-7, 9, 60); velocity = Vector3.ZERO
