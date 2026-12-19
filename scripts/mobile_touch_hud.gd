extends CanvasLayer

var _root: Control
var _pad: Panel
var _nub: Panel
var _hint: Label
var _held_actions: Array[String] = []
var _font: Font
var _ui_scale := 1.0

const PAD_SIZE := Vector2(176, 176)
const NUB_SIZE := Vector2(76, 76)
const MOVE_RADIUS := 76.0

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
	_pad.add_theme_stylebox_override("panel", _style(Color(0.025, 0.055, 0.065, 0.34), Color(0.76, 0.86, 0.80, 0.72), 88, 3))
	_root.add_child(_pad)
	_nub = Panel.new()
	_nub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_nub.size = NUB_SIZE
	_nub.add_theme_stylebox_override("panel", _style(Color(0.27, 0.42, 0.36, 0.92), Color(0.92, 0.96, 0.90, 1.0), 44, 3))
	_pad.add_child(_nub)
	_hint = Label.new()
	_hint.text = "移动"
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_theme_font_size_override("font_size", 17)
	_hint.add_theme_color_override("font_color", Color(0.92, 0.96, 0.92, 0.94))
	if _font:
		_hint.add_theme_font_override("font", _font)
	_hint.position = Vector2(44, 12)
	_hint.size = Vector2(88, 26)
	_pad.add_child(_hint)
	_root.resized.connect(_layout_controls)
	_layout_controls()
	_add_pause_button()
	_add_touch_zone_hints()
	var pause_layer := preload("res://src/ui/pause_overlay.gd").new()
	pause_layer.name = "PauseOverlay"
	add_child(pause_layer)

func _layout_controls() -> void:
	if not is_instance_valid(_root):
		return
	_ui_scale = clampf(minf(_root.size.x / 1536.0, _root.size.y / 720.0), 0.72, 1.18)
	_add_button("开火", "shoot", 28, 26, Vector2(142, 142), 27, Color(0.70, 0.13, 0.10, 0.94), Color(1.0, 0.52, 0.35, 1))
	_add_button("瞄准", "aim", 184, 42, Vector2(98, 98), 21, Color(0.08, 0.19, 0.22, 0.92), Color(0.40, 0.82, 0.78, 1))
	_add_button("换弹", "reload", 184, 154, Vector2(98, 98), 21, Color(0.08, 0.19, 0.22, 0.92), Color(0.40, 0.82, 0.78, 1))
	_add_button("冲刺", "sprint", 294, 42, Vector2(92, 92), 19, Color(0.08, 0.19, 0.22, 0.92), Color(0.40, 0.82, 0.78, 1))
	_add_button("手雷", "grenade", 294, 148, Vector2(92, 92), 19, Color(0.25, 0.20, 0.08, 0.94), Color(0.90, 0.72, 0.34, 1))
	_add_button("跳跃", "jump", 398, 42, Vector2(92, 92), 19, Color(0.08, 0.19, 0.22, 0.92), Color(0.40, 0.82, 0.78, 1))
	_add_button("切枪", "equip_next_weapon", 398, 148, Vector2(92, 92), 19, Color(0.08, 0.19, 0.22, 0.92), Color(0.40, 0.82, 0.78, 1))
	_add_pause_button()

func _add_button(label_text: String, action: String, right_margin: float, bottom_margin: float, button_size: Vector2, font_size: int, fill: Color, edge: Color) -> void:
	var button := _root.get_node_or_null(action) as Button
	var s := _ui_scale
	if button == null:
		button = Button.new()
		button.name = action
		button.focus_mode = Control.FOCUS_NONE
		button.mouse_filter = Control.MOUSE_FILTER_STOP
		button.button_down.connect(_press_action.bind(action))
		button.button_up.connect(_release_action.bind(action))
		_root.add_child(button)
	button.text = label_text
	var actual_size := button_size * s
	button.anchor_left = 1.0
	button.anchor_right = 1.0
	button.anchor_top = 1.0
	button.anchor_bottom = 1.0
	button.offset_left = -right_margin * s - actual_size.x
	button.offset_right = -right_margin * s
	button.offset_top = -bottom_margin * s - actual_size.y
	button.offset_bottom = -bottom_margin * s
	button.custom_minimum_size = actual_size
	button.add_theme_font_size_override("font_size", int(round(font_size * s)))
	button.add_theme_color_override("font_color", Color(0.97, 0.98, 0.95, 1))
	button.add_theme_color_override("font_pressed_color", Color.WHITE)
	if _font:
		button.add_theme_font_override("font", _font)
	button.add_theme_stylebox_override("normal", _style(fill, edge, int(actual_size.x * 0.5), 2))
	button.add_theme_stylebox_override("hover", _style(fill.lightened(0.10), edge.lightened(0.10), int(actual_size.x * 0.5), 3))
	button.add_theme_stylebox_override("pressed", _style(fill.lightened(0.22), Color(1.0, 0.94, 0.78), int(actual_size.x * 0.5), 4))

func begin_move(screen_position: Vector2) -> void:
	_pad.visible = true
	_set_joystick_center(screen_position)
	set_move_vector(Vector2.ZERO)

func end_move() -> void:
	_pad.visible = false
	set_move_vector(Vector2.ZERO)

func _set_joystick_center(requested: Vector2) -> void:
	var viewport_size := _root.size
	var half := PAD_SIZE * _ui_scale * 0.5
	var pad_size := PAD_SIZE * _ui_scale
	var center_x := clampf(requested.x, half.x + 8.0, viewport_size.x * 0.5 - half.x - 8.0)
	var center_y := clampf(requested.y, half.y + 8.0, viewport_size.y - half.y - 8.0)
	_pad.size = pad_size
	_pad.position = Vector2(center_x, center_y) - half
	_nub.size = NUB_SIZE * _ui_scale
	_hint.position = Vector2(44, 12) * _ui_scale
	_hint.size = Vector2(88, 26) * _ui_scale
	_hint.add_theme_font_size_override("font_size", int(17 * _ui_scale))

func get_joystick_center() -> Vector2:
	return _pad.position + _pad.size * 0.5

func set_move_vector(value: Vector2) -> void:
	if is_instance_valid(_nub) and is_instance_valid(_pad):
		var nub_size := NUB_SIZE * _ui_scale
		_nub.position = (_pad.size - nub_size) * 0.5 + value * MOVE_RADIUS * _ui_scale

func _style(bg: Color, border: Color, radius: int, border_width: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = bg
	style.border_color = border
	style.set_border_width_all(border_width)
	style.set_corner_radius_all(radius)
	style.shadow_color = Color(0.0, 0.0, 0.0, 0.42)
	style.shadow_size = 9
	style.shadow_offset = Vector2(0, 3)
	return style

func _press_action(action: String) -> void:
	Input.action_press(action)
func _release_action(action: String) -> void:
	Input.action_release(action)

func _exit_tree() -> void:
	for action in ["shoot", "aim", "reload", "sprint", "grenade", "jump", "equip_next_weapon"]:
		Input.action_release(action)


func _add_pause_button() -> void:
	var button := _root.get_node_or_null("pause_action") as Button
	if button == null:
		button = Button.new()
		button.name = "pause_action"
		button.text = "Ⅱ"
		button.focus_mode = Control.FOCUS_NONE
		button.mouse_filter = Control.MOUSE_FILTER_STOP
		button.pressed.connect(func():
			var overlay := get_node_or_null("PauseOverlay")
			if overlay:
				overlay.open_pause()
		)
		_root.add_child(button)
	var pause_size := maxf(64.0, 76.0 * _ui_scale)
	var safe_right := 28.0
	var safe_top := 28.0
	button.anchor_left = 1.0
	button.anchor_right = 1.0
	button.anchor_top = 0.0
	button.anchor_bottom = 0.0
	button.offset_left = -safe_right - pause_size
	button.offset_right = -safe_right
	button.offset_top = safe_top
	button.offset_bottom = safe_top + pause_size
	button.custom_minimum_size = Vector2(pause_size, pause_size)
	button.add_theme_font_size_override("font_size", int(maxf(26.0, 31.0 * _ui_scale)))
	button.add_theme_color_override("font_color", Color(0.95, 0.95, 0.90, 1))
	button.add_theme_stylebox_override("normal", _style(Color(0.025, 0.045, 0.05, 0.88), Color(0.65, 0.72, 0.67, 0.9), 8, 2))
	button.add_theme_stylebox_override("pressed", _style(Color(0.35, 0.10, 0.08, 0.96), Color(0.95, 0.35, 0.25, 1), 8, 3))


func _add_touch_zone_hints() -> void:
	var hint := Label.new()
	hint.name = "TouchZoneHint"
	hint.text = "左侧按住并拖动：移动     ·     右侧滑动：转动视角"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hint.anchor_left = 0.5
	hint.anchor_right = 0.5
	hint.anchor_top = 0.0
	hint.anchor_bottom = 0.0
	hint.offset_left = -230
	hint.offset_right = 230
	hint.offset_top = 18
	hint.offset_bottom = 48
	hint.add_theme_font_size_override("font_size", 13)
	hint.add_theme_color_override("font_color", Color(0.88, 0.92, 0.88, 0.76))
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(hint)
	var timer := get_tree().create_timer(6.0)
	timer.timeout.connect(func():
		if is_instance_valid(hint):
			var tween := create_tween()
			tween.tween_property(hint, "modulate:a", 0.0, 0.8)
			tween.tween_callback(hint.queue_free)
	)
