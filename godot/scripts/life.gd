class_name Life extends Node3D
## Premávka (pruhy z OSM, odstupy, prednosť na križovatkách) a chodci (overené trasy chôdze). F3 zapína a vypína.
var main: Node3D; var on := true; var traffic := Traffic.new(); var crowd := Crowd.new()
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if not a.is_empty() and a[0] == "--walk": on = false; var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://traffic.json")); add_child(traffic); traffic.only_parked(main, q); return
	if DisplayServer.get_name() == "headless" and not a.has("--life"): on = false; return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://traffic.json")); add_child(traffic); add_child(crowd); traffic.setup(main, d); crowd.setup(main, d, traffic); traffic.crowd = crowd
func toggle() -> void:
	on = not on; if traffic.main == null: return
	for n: Node3D in [traffic, crowd]: n.visible = on; n.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
