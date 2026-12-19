import pathlib
import sys

root = pathlib.Path(sys.argv[1])
player = root / "scenes/player_control/player_control_fps.gd"
source = player.read_text(encoding="utf-8")

if "var _mobile_move" not in source:
    marker = "var gravity = ProjectSettings.get_setting(\"physics/3d/default_gravity\")"
    additions = marker + """

# Mobile touch controls
var _mobile_move := Vector2.ZERO
var _move_touch_index := -1
var _look_touch_index := -1
var _mobile_hud: CanvasLayer
"""
    if marker not in source:
        raise SystemExit("Could not find player gravity declaration")
    source = source.replace(marker, additions, 1)

if 'preload("res://src/ui/mobile_touch_hud.gd")' not in source:
    source = source.replace(
        "\tsuper()\n\nfunc update_quick_slots():",
        "\tsuper()\n\t_mobile_hud = preload(\"res://src/ui/mobile_touch_hud.gd\").new()\n\tadd_child(_mobile_hud)\n\nfunc update_quick_slots():",
        1
    )

touch_block = """
	elif active and event is InputEventScreenTouch:
		if event.pressed:
			var screen_size = get_viewport().get_visible_rect().size
			if event.position.x < screen_size.x * 0.46 and _move_touch_index == -1:
				_move_touch_index = event.index
				_update_mobile_move(event.position)
			elif _look_touch_index == -1:
				_look_touch_index = event.index
		else:
			if event.index == _move_touch_index:
				_move_touch_index = -1
				_mobile_move = Vector2.ZERO
				_mobile_hud.set_move_vector(Vector2.ZERO)
			if event.index == _look_touch_index:
				_look_touch_index = -1
	elif active and event is InputEventScreenDrag:
		if event.index == _move_touch_index:
			_update_mobile_move(event.position)
		elif event.index == _look_touch_index:
			_apply_mobile_look(event.relative)
"""
if "InputEventScreenDrag" not in source:
    marker = "\t\t\tcamera.rotation.x = clamp(camera.rotation.x, -PI/2, PI/2)\n"
    if marker not in source:
        raise SystemExit("Could not find mouse-look block")
    source = source.replace(marker, marker + touch_block, 1)

helpers = """
func _update_mobile_move(screen_position: Vector2) -> void:
	var center = _mobile_hud.get_joystick_center()
	_mobile_move = ((screen_position - center) / 66.0).limit_length(1.0)
	_mobile_hud.set_move_vector(_mobile_move)

func _apply_mobile_look(relative: Vector2) -> void:
	rotate_y(-relative.x * Settings.mouse_sensitivity * 1.7)
	camera.rotate_x(-relative.y * Settings.mouse_sensitivity * 1.7)
	camera.rotation.x = clamp(camera.rotation.x, -PI / 2.0, PI / 2.0)

"""
if "func _update_mobile_move" not in source:
    marker = "func _process(delta):"
    if marker not in source:
        raise SystemExit("Could not find _process")
    source = source.replace(marker, helpers + marker, 1)

if "if _mobile_move.length() > 0.05:" not in source:
    source = source.replace(
        '\tvar input_dir = Input.get_vector("strafe_left", "strafe_right", "forward", "backward")',
        '\tvar input_dir = Input.get_vector("strafe_left", "strafe_right", "forward", "backward")\n\tif _mobile_move.length() > 0.05:\n\t\tinput_dir = _mobile_move',
        1
    )

if "camera.fov = 42.0" not in source:
    source = source.replace(
        "\tfps_camera.global_transform = camera.global_transform",
        "\tcamera.fov = 42.0 if Input.is_action_pressed(\"aim\") else 60.0\n\tfps_camera.fov = camera.fov\n\tfps_camera.global_transform = camera.global_transform",
        1
    )

player.write_text(source, encoding="utf-8")
ui = root / "src/ui/mobile_touch_hud.gd"
ui.parent.mkdir(parents=True, exist_ok=True)
ui.write_text("extends CanvasLayer\n\nvar _root: Control\nvar _pad: Panel\nvar _nub: Panel\nvar _held_actions: Array[String] = []\n\nfunc _ready() -> void:\n\t_root = Control.new()\n\t_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)\n\t_root.mouse_filter = Control.MOUSE_FILTER_IGNORE\n\tadd_child(_root)\n\n\t_pad = Panel.new()\n\t_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE\n\t_pad.add_theme_stylebox_override(\"panel\", _panel_style(Color(0.08, 0.13, 0.19, 0.34), Color(0.72, 0.88, 1.0, 0.48), 76))\n\t_root.add_child(_pad)\n\n\t_nub = Panel.new()\n\t_nub.mouse_filter = Control.MOUSE_FILTER_IGNORE\n\t_nub.add_theme_stylebox_override(\"panel\", _panel_style(Color(0.55, 0.78, 0.94, 0.48), Color(0.9, 0.97, 1.0, 0.72), 34))\n\t_pad.add_child(_nub)\n\n\t_add_button(\"FIRE\", \"shoot\", 26, 34, Vector2(116, 96), 21)\n\t_add_button(\"AIM\", \"aim\", 154, 42, Vector2(86, 66), 17)\n\t_add_button(\"RELOAD\", \"reload\", 154, 116, Vector2(86, 58), 14)\n\t_add_button(\"SPRINT\", \"sprint\", 254, 38, Vector2(82, 58), 14)\n\t_add_button(\"GRENADE\", \"grenade\", 254, 106, Vector2(82, 58), 12)\n\t_add_button(\"JUMP\", \"jump\", 26, 142, Vector2(78, 54), 14)\n\t_add_button(\"NEXT\", \"equip_next_weapon\", 26, 204, Vector2(78, 50), 13)\n\n\t_root.resized.connect(_layout)\n\t_layout()\n\nfunc _layout() -> void:\n\tif not is_instance_valid(_root) or not is_instance_valid(_pad):\n\t\treturn\n\t_pad.position = Vector2(38, _root.size.y - 188)\n\t_pad.size = Vector2(150, 150)\n\t_nub.size = Vector2(66, 66)\n\t_nub.position = (_pad.size - _nub.size) * 0.5\n\nfunc _panel_style(bg: Color, border: Color, radius: int) -> StyleBoxFlat:\n\tvar style := StyleBoxFlat.new()\n\tstyle.bg_color = bg\n\tstyle.border_color = border\n\tstyle.set_border_width_all(2)\n\tstyle.set_corner_radius_all(radius)\n\treturn style\n\nfunc _add_button(label_text: String, action: String, right_margin: float, bottom_margin: float, button_size: Vector2, font_size: int) -> void:\n\tvar button := Button.new()\n\tbutton.text = label_text\n\tbutton.focus_mode = Control.FOCUS_NONE\n\tbutton.custom_minimum_size = button_size\n\tbutton.anchor_left = 1.0\n\tbutton.anchor_right = 1.0\n\tbutton.anchor_top = 1.0\n\tbutton.anchor_bottom = 1.0\n\tbutton.offset_left = -right_margin - button_size.x\n\tbutton.offset_right = -right_margin\n\tbutton.offset_top = -bottom_margin - button_size.y\n\tbutton.offset_bottom = -bottom_margin\n\tbutton.add_theme_font_size_override(\"font_size\", font_size)\n\tbutton.add_theme_color_override(\"font_color\", Color(0.94, 0.98, 1.0))\n\tbutton.add_theme_color_override(\"font_hover_color\", Color.WHITE)\n\tbutton.add_theme_stylebox_override(\"normal\", _panel_style(Color(0.035, 0.075, 0.12, 0.56), Color(0.55, 0.78, 0.96, 0.68), 16))\n\tbutton.add_theme_stylebox_override(\"hover\", _panel_style(Color(0.08, 0.18, 0.27, 0.78), Color(0.72, 0.9, 1.0, 0.9), 16))\n\tbutton.add_theme_stylebox_override(\"pressed\", _panel_style(Color(0.18, 0.38, 0.52, 0.9), Color(0.88, 0.96, 1.0, 1.0), 16))\n\tbutton.button_down.connect(_press_action.bind(action))\n\tbutton.button_up.connect(_release_action.bind(action))\n\t_root.add_child(button)\n\nfunc _press_action(action: String) -> void:\n\tif not _held_actions.has(action):\n\t\t_held_actions.append(action)\n\tInput.action_press(action)\n\nfunc _release_action(action: String) -> void:\n\tInput.action_release(action)\n\t_held_actions.erase(action)\n\nfunc get_joystick_center() -> Vector2:\n\treturn _pad.position + _pad.size * 0.5\n\nfunc set_move_vector(value: Vector2) -> void:\n\tif is_instance_valid(_nub) and is_instance_valid(_pad):\n\t\t_nub.position = (_pad.size - _nub.size) * 0.5 + value * 42.0\n\nfunc _exit_tree() -> void:\n\tfor action in _held_actions:\n\t\tInput.action_release(action)\n\t_held_actions.clear()\n", encoding="utf-8")
print("Applied mobile touch controls patch")
