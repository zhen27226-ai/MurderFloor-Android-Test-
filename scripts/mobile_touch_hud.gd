extends CanvasLayer

var _root: Control
var _pad: Panel
var _nub: Panel
var _hint: Label
var _held_actions: Array[String] = []
var _font: Font
var _joystick_active := false
const PAD_SIZE := Vector2(150, 150)
const NUB_SIZE := Vector2(66, 66)
const MOVE_RADIUS := 66.0

func _ready() -> void:
	if ResourceLoader.exists("res://assets/fonts/NotoSansSC.ttf"):
		_font = load("res://assets/fonts/NotoSansSC.ttf")
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	_pad = Panel.new()
	_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pad.size = PAD_SIZE
	_pad.visible = false
	_pad.add_theme_stylebox_override("panel", _style(Color(0.035, 0.075, 0.09, 0.38), Color(0.72, 0.83, 0.76, 0.62), 80, 2))
	_root.add_child(_pad)

	_nub = Panel.new()
	_nub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_nub.size = NUB_SIZE
	_nub.add_theme_stylebox_override("panel", _style(Color(0.36, 0.53, 0.43, 0.82), Color(0.88, 0.96, 0.88, 0.96), 40, 2))
	_pad.add_child(_nub)

	_hint = Label.new()
	_hint.text = "移动"
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_theme_font_size_override("font_size", 15)
	_hint.add_theme_color_override("font_color", Color(0.86, 0.94, 0.89, 0.9))
	if _font:
		_hint.add_theme_font_override("font", _font)
	_hint.position = Vector2(38, 10)
	_hint.size = Vector2(74, 24)
	_pad.add_child(_hint)

	_add_button("开火", "shoot", 28, 34, Vector2(112, 112), 23, Color(0.72, 0.20, 0.13, 0.82), Color(1.0, 0.54, 0.34, 0.98))
	_add_button("瞄准", "aim", 160, 48, Vector2(78, 78), 17, Color(0.10, 0.22, 0.25, 0.78), Color(0.38, 0.79, 0.75, 0.9))
	_add_button("换弹", "reload", 160, 138, Vector2(78, 78), 17, Color(0.10, 0.22, 0.25, 0.78), Color(0.38, 0.79, 0.75, 0.9))
	_add_button("冲刺", "sprint", 258, 42, Vector2(72, 72), 16, Color(0.10, 0.22, 0.25, 0.78), Color(0.38, 0.79, 0.75, 0.9))
	_add_button("手雷", "grenade", 258, 124, Vector2(72, 72), 16, Color(0.28, 0.25, 0.12, 0.82), Color(0.82, 0.69, 0.32, 0.95))
	_add_button("跳跃", "jump", 28, 158, Vector2(68, 68), 15, Color(0.10, 0.22, 0.25, 0.78), Color(0.38, 0.79, 0.75, 0.9))
	_add_button("切枪", "equip_next_weapon", 28, 236, Vector2(68, 68), 15, Color(0.10, 0.22, 0.25, 0.78), Color(0.38, 0.79, 0.75, 0.9))

	_root.resized.connect(_on_viewport_resized)

func _on_viewport_resized() -> void:
	if _joystick_active:
		var center := _pad.position + PAD_SIZE * 0.5
		_set_joystick_center(center)

func begin_move(screen_position: Vector2) -> void:
	_joystick_active = true
	_pad.visible = true
	_set_joystick_center(screen_position)
	set_move_vector(Vector2.ZERO)

func end_move() -> void:
	_joystick_active = false
	_pad.visible = false
	set_move_vector(Vector2.ZERO)

func _set_joystick_center(requested: Vector2) -> void:
	var viewport_size := _root.size
	var center_x := clampf(requested.x, PAD_SIZE.x * 0.5 + 8.0, viewport_size.x * 0.5 - PAD_SIZE.x * 0.5 - 8.0)
	var center_y := clampf(requested.y, PAD_SIZE.y * 0.5 + 8.0, viewport_size.y - PAD_SIZE.y * 0.5 - 8.0)
	_pad.position = Vector2(center_x, center_y) - PAD_SIZE * 0.5

func _style(bg: Color, border: Color, radius: int, border_width: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = bg
	style.border_color = border
	style.set_border_width_all(border_width)
	style.set_corner_radius_all(radius)
	style.shadow_color = Color(0.0, 0.0, 0.0, 0.32)
	style.shadow_size = 7
	style.shadow_offset = Vector2(0, 3)
	return style

func _add_button(label_text: String, action: String, right_margin: float, bottom_margin: float, button_size: Vector2, font_size: int, fill: Color, edge: Color) -> void:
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
	button.add_theme_color_override("font_color", Color(0.96, 0.98, 0.94))
	button.add_theme_color_override("font_pressed_color", Color.WHITE)
	if _font:
		button.add_theme_font_override("font", _font)
	button.add_theme_stylebox_override("normal", _style(fill, edge, int(button_size.x * 0.5), 2))
	button.add_theme_stylebox_override("hover", _style(fill.lightened(0.12), edge.lightened(0.12), int(button_size.x * 0.5), 3))
	button.add_theme_stylebox_override("pressed", _style(fill.lightened(0.24), Color(1.0, 0.94, 0.76), int(button_size.x * 0.5), 3))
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
	return _pad.position + PAD_SIZE * 0.5

func set_move_vector(value: Vector2) -> void:
	if is_instance_valid(_nub) and is_instance_valid(_pad):
		_nub.position = (PAD_SIZE - NUB_SIZE) * 0.5 + value * MOVE_RADIUS

func _exit_tree() -> void:
	for action in _held_actions:
		Input.action_release(action)
	_held_actions.clear()
