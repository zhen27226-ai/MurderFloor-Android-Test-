extends CanvasLayer

var _root: Control
var _pad: Panel
var _nub: Panel
var _held_actions: Array[String] = []

func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	_pad = Panel.new()
	_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pad.add_theme_stylebox_override("panel", _panel_style(Color(0.08, 0.13, 0.19, 0.34), Color(0.72, 0.88, 1.0, 0.48), 76))
	_root.add_child(_pad)

	_nub = Panel.new()
	_nub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_nub.add_theme_stylebox_override("panel", _panel_style(Color(0.55, 0.78, 0.94, 0.48), Color(0.9, 0.97, 1.0, 0.72), 34))
	_pad.add_child(_nub)

	_add_button("FIRE", "shoot", 26, 34, Vector2(116, 96), 21)
	_add_button("AIM", "aim", 154, 42, Vector2(86, 66), 17)
	_add_button("RELOAD", "reload", 154, 116, Vector2(86, 58), 14)
	_add_button("SPRINT", "sprint", 254, 38, Vector2(82, 58), 14)
	_add_button("GRENADE", "grenade", 254, 106, Vector2(82, 58), 12)
	_add_button("JUMP", "jump", 26, 142, Vector2(78, 54), 14)
	_add_button("NEXT", "equip_next_weapon", 26, 204, Vector2(78, 50), 13)

	_root.resized.connect(_layout)
	_layout()

func _layout() -> void:
	if not is_instance_valid(_root) or not is_instance_valid(_pad):
		return
	_pad.position = Vector2(38, _root.size.y - 188)
	_pad.size = Vector2(150, 150)
	_nub.size = Vector2(66, 66)
	_nub.position = (_pad.size - _nub.size) * 0.5

func _panel_style(bg: Color, border: Color, radius: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = bg
	style.border_color = border
	style.set_border_width_all(2)
	style.set_corner_radius_all(radius)
	return style

func _add_button(label_text: String, action: String, right_margin: float, bottom_margin: float, button_size: Vector2, font_size: int) -> void:
	var button := Button.new()
	button.text = label_text
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = button_size
	button.anchor_left = 1.0
	button.anchor_right = 1.0
	button.anchor_top = 1.0
	button.anchor_bottom = 1.0
	button.offset_left = -right_margin - button_size.x
	button.offset_right = -right_margin
	button.offset_top = -bottom_margin - button_size.y
	button.offset_bottom = -bottom_margin
	button.add_theme_font_size_override("font_size", font_size)
	button.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	button.add_theme_color_override("font_hover_color", Color.WHITE)
	button.add_theme_stylebox_override("normal", _panel_style(Color(0.035, 0.075, 0.12, 0.56), Color(0.55, 0.78, 0.96, 0.68), 16))
	button.add_theme_stylebox_override("hover", _panel_style(Color(0.08, 0.18, 0.27, 0.78), Color(0.72, 0.9, 1.0, 0.9), 16))
	button.add_theme_stylebox_override("pressed", _panel_style(Color(0.18, 0.38, 0.52, 0.9), Color(0.88, 0.96, 1.0, 1.0), 16))
	button.button_down.connect(_press_action.bind(action))
	button.button_up.connect(_release_action.bind(action))
	_root.add_child(button)

func _press_action(action: String) -> void:
	if not _held_actions.has(action):
		_held_actions.append(action)
	Input.action_press(action)

func _release_action(action: String) -> void:
	Input.action_release(action)
	_held_actions.erase(action)

func get_joystick_center() -> Vector2:
	return _pad.position + _pad.size * 0.5

func set_move_vector(value: Vector2) -> void:
	if is_instance_valid(_nub) and is_instance_valid(_pad):
		_nub.position = (_pad.size - _nub.size) * 0.5 + value * 42.0

func _exit_tree() -> void:
	for action in _held_actions:
		Input.action_release(action)
	_held_actions.clear()
