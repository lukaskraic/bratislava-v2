class_name Hud extends CanvasLayer
var main: Node; var title := Label.new(); var list := PanelContainer.new(); var tw: Tween
func style(a: float) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = Color(.06, .055, .05, a); s.set_corner_radius_all(6); s.content_margin_left = 18; s.content_margin_right = 18; s.content_margin_top = 12; s.content_margin_bottom = 12; return s
func _ready() -> void:
	var f := SystemFont.new(); f.font_names = PackedStringArray(["Baskerville", "Georgia"]); title.add_theme_font_override("font", f); title.add_theme_font_size_override("font_size", 38); title.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .7)); title.add_theme_constant_override("shadow_offset_y", 2); title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); title.grow_horizontal = Control.GROW_DIRECTION_BOTH; title.offset_top = 46; add_child(title)
	var help := Label.new(); help.text = "WASD chôdza   Shift beh   Medzerník skok   F lietanie   Tab miesta   F1 kvalita   F2 denná doba   F3 premávka a ľudia   H skryť   Esc myš"; help.add_theme_font_size_override("font_size", 15); var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", style(.5)); pc.add_child(help); add_child(pc); pc.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); pc.grow_horizontal = Control.GROW_DIRECTION_BOTH; pc.grow_vertical = Control.GROW_DIRECTION_BEGIN; pc.offset_bottom = -18; pc.offset_top = -18
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 3); list.add_theme_stylebox_override("panel", style(.72)); list.add_child(v); var h := Label.new(); h.text = "Miesta"; h.add_theme_font_override("font", f); h.add_theme_font_size_override("font_size", 24); v.add_child(h)
	for i: int in main.PLACES.size(): var l := Label.new(); l.text = "%s%d   %s" % [["", "Shift ", "Alt ", "Ctrl "][i / 10], (i + 1) % 10, main.PLACES[i][0]]; l.add_theme_font_size_override("font_size", 14); v.add_child(l)
	add_child(list); list.position = Vector2(24, 40); list.visible = false
func toggle_list() -> void: list.visible = not list.visible
func place(t: String) -> void:
	title.text = t; title.modulate.a = 1; if tw: tw.kill()
	tw = create_tween(); tw.tween_interval(2.2); tw.tween_property(title, "modulate:a", 0.0, 1.2)
