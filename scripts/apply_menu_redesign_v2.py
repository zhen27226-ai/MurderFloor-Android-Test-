import pathlib, sys

root = pathlib.Path(sys.argv[1])
path = root / "src/ui/menu_layout.gd"
s = path.read_text(encoding="utf-8")

old = """func setContent(new_content:Control):
	if content:
		content.queue_free()
	content = new_content
	if content_panel:
		content_panel.add_child(content)
"""
if old in s:
    s = s.replace(old, old + '\tcall_deferred("_apply_full_bleed_command_layout")\n', 1)
elif 'call_deferred("_apply_full_bleed_command_layout")' not in s:
    raise SystemExit("setContent anchor not found")

a = s.find("func _apply_doom_lockdown_frame() -> void:")
b = s.find("\n\nfunc _apply_full_bleed_command_layout()", a)
if a < 0 or b < 0:
    raise SystemExit("frame function anchors not found")
s = s[:a] + """func _apply_doom_lockdown_frame() -> void:
	var panel := get_node_or_null("HBoxContainer/MenuPanel") as PanelContainer
	if panel:
		panel.custom_minimum_size = Vector2(450, 0)
		var frame := StyleBoxFlat.new()
		frame.bg_color = Color(0.012, 0.020, 0.023, 0.12)
		frame.set_border_width_all(0)
		frame.set_corner_radius_all(0)
		panel.add_theme_stylebox_override("panel", frame)
	var logo := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/Logo") as TextureRect
	if logo:
		logo.custom_minimum_size = Vector2(430, 116)
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var version := get_node_or_null("VersionLabel") as Label
	if version:
		version.text = "末日封锁  /  FIELD BUILD 0.2"
		version.add_theme_color_override("font_color", Color(0.72, 0.77, 0.74, 0.88))
		version.add_theme_font_size_override("font_size", 12)
""" + s[b:]

a = s.find("func _apply_full_bleed_command_layout() -> void:")
b = s.find("\nfunc _menu_hover_feedback", a)
if a < 0 or b < 0:
    raise SystemExit("layout function anchors not found")
s = s[:a] + """func _apply_full_bleed_command_layout() -> void:
	var viewport := get_viewport_rect().size
	var hbox := get_node_or_null("HBoxContainer") as HBoxContainer
	if hbox:
		hbox.offset_left = 28.0
		hbox.offset_right = -28.0
		hbox.offset_top = 24.0
		hbox.offset_bottom = -28.0
		var left_spacer := hbox.get_node_or_null("Spacer") as Control
		var right_spacer := hbox.get_node_or_null("Spacer2") as Control
		var panel := hbox.get_node_or_null("MenuPanel") as PanelContainer
		if left_spacer:
			left_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			left_spacer.size_flags_stretch_ratio = 0.02
		if right_spacer:
			right_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			right_spacer.size_flags_stretch_ratio = 1.65
		if panel:
			panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			panel.size_flags_stretch_ratio = 1.0
			panel.custom_minimum_size = Vector2(clampf(viewport.x * 0.29, 390.0, 500.0), 0.0)
			var rail := StyleBoxFlat.new()
			rail.bg_color = Color(0.012, 0.020, 0.023, 0.12)
			rail.set_border_width_all(0)
			rail.set_corner_radius_all(0)
			panel.add_theme_stylebox_override("panel", rail)
	var margin := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer") as MarginContainer
	if margin:
		margin.add_theme_constant_override("margin_left", 8)
		margin.add_theme_constant_override("margin_top", 20)
		margin.add_theme_constant_override("margin_right", 22)
		margin.add_theme_constant_override("margin_bottom", 18)
	var logo := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/Logo") as TextureRect
	if logo:
		logo.custom_minimum_size = Vector2(0, clampf(viewport.y * 0.19, 82.0, 126.0))
		logo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var buttons := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/MainContent")
	if buttons:
		buttons.size_flags_vertical = Control.SIZE_EXPAND_FILL
		buttons.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for node in find_children("*", "Button", true, false):
		var button := node as Button
		button.custom_minimum_size.y = clampf(viewport.y * 0.078, 54.0, 74.0)
		button.add_theme_font_size_override("font_size", int(clampf(viewport.y * 0.027, 18.0, 24.0)))
		button.add_theme_color_override("font_color", Color(0.88, 0.91, 0.88, 1.0))
		button.add_theme_color_override("font_hover_color", Color(1.0, 0.96, 0.90, 1.0))
		button.add_theme_color_override("font_pressed_color", Color(1.0, 1.0, 1.0, 1.0))
		button.add_theme_color_override("font_disabled_color", Color(0.48, 0.52, 0.50, 0.8))
		button.add_theme_color_override("font_outline_color", Color(0.01, 0.02, 0.02, 0.9))
		button.add_theme_constant_override("outline_size", 1)
		button.add_theme_stylebox_override("normal", _make_command_button_style(Color(0.035, 0.052, 0.055, 0.62), Color(0.34, 0.42, 0.40, 0.55), 1))
		button.add_theme_stylebox_override("hover", _make_command_button_style(Color(0.12, 0.075, 0.064, 0.88), Color(0.82, 0.25, 0.18, 0.98), 2))
		button.add_theme_stylebox_override("pressed", _make_command_button_style(Color(0.24, 0.065, 0.052, 0.94), Color(0.96, 0.34, 0.23, 1.0), 2))
		button.add_theme_stylebox_override("disabled", _make_command_button_style(Color(0.025, 0.035, 0.038, 0.38), Color(0.22, 0.28, 0.27, 0.28), 1))
		button.add_theme_stylebox_override("focus", _make_command_button_style(Color(0.08, 0.10, 0.095, 0.8), Color(0.95, 0.38, 0.25, 0.9), 2))
		button.mouse_filter = Control.MOUSE_FILTER_STOP
		button.focus_mode = Control.FOCUS_ALL
		if not button.has_meta("sector07_feedback_bound"):
			button.set_meta("sector07_feedback_bound", true)
			if not button.mouse_entered.is_connected(_menu_hover_feedback.bind(button)):
				button.mouse_entered.connect(_menu_hover_feedback.bind(button))
			if not button.button_down.is_connected(_menu_press_feedback.bind(button)):
				button.button_down.connect(_menu_press_feedback.bind(button))
	var version := get_node_or_null("VersionLabel") as Label
	if version:
		version.anchor_left = 1.0
		version.anchor_right = 1.0
		version.anchor_top = 1.0
		version.anchor_bottom = 1.0
		version.offset_left = -300.0
		version.offset_right = -26.0
		version.offset_top = -32.0
		version.offset_bottom = -10.0
		version.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_add_sector07_status_marks(viewport)

func _make_command_button_style(fill: Color, edge: Color, edge_width: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = edge
	style.border_width_left = edge_width
	style.border_width_top = 1
	style.border_width_bottom = 1
	style.border_width_right = 0
	style.set_corner_radius_all(2)
	style.content_margin_left = 22.0
	style.content_margin_right = 16.0
	style.content_margin_top = 10.0
	style.content_margin_bottom = 10.0
	return style

func _add_sector07_status_marks(viewport: Vector2) -> void:
	if get_node_or_null("Sector07StatusMarks"):
		return
	var marks := Control.new()
	marks.name = "Sector07StatusMarks"
	marks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(marks)
	var zone := Label.new()
	zone.text = "隔离区  /  SECTOR 07"
	zone.position = Vector2(viewport.x - 330.0, 34.0)
	zone.size = Vector2(290.0, 28.0)
	zone.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	zone.add_theme_font_size_override("font_size", 15)
	zone.add_theme_color_override("font_color", Color(0.86, 0.88, 0.82, 0.92))
	marks.add_child(zone)
	var state := Label.new()
	state.text = "●  生化警戒  /  CONTAINMENT BREACH"
	state.position = Vector2(viewport.x - 370.0, 62.0)
	state.size = Vector2(330.0, 24.0)
	state.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	state.add_theme_font_size_override("font_size", 10)
	state.add_theme_color_override("font_color", Color(0.86, 0.31, 0.23, 0.92))
	marks.add_child(state)
	var divider := ColorRect.new()
	divider.position = Vector2(viewport.x - 342.0, 96.0)
	divider.size = Vector2(302.0, 1.0)
	divider.color = Color(0.78, 0.25, 0.19, 0.55)
	marks.add_child(divider)
""" + s[b:]

path.write_text(s, encoding="utf-8")
print("Installed menu redesign v2: left command rail, transparent full-bleed layout, tactile button states, and zone telemetry.")
