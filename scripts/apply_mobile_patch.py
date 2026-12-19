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
			if event.position.x < screen_size.x * 0.50 and _move_touch_index == -1:
				_move_touch_index = event.index
				_mobile_hud.begin_move(event.position)
			elif _look_touch_index == -1:
				_look_touch_index = event.index
		else:
			if event.index == _move_touch_index:
				_move_touch_index = -1
				_mobile_move = Vector2.ZERO
				_mobile_hud.end_move()
			if event.index == _look_touch_index:
				_look_touch_index = -1
	elif active and event is InputEventScreenDrag:
		if event.index == _move_touch_index:
			_update_mobile_move(event.position)
		elif event.index == _look_touch_index:
			_apply_mobile_look(event.relative)
"""
if "InputEventScreenDrag" not in source:
    marker = "\t\tcamera.rotation.x = clamp(camera.rotation.x, -PI/2, PI/2)\n"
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

# Ignore Android touch-to-mouse emulation so the move finger never tilts the camera.
source = source.replace(
    "if active and event is InputEventMouseMotion:",
    'if active and event is InputEventMouseMotion and not OS.has_feature("mobile"):',
    1
)

# Move action polling out of _unhandled_input. HUD Buttons consume their touch
# events, so sprint/grenade/weapon switching must be polled in _process.
action_start = source.find('\tif Input.is_action_just_pressed("quick_select_1"):')
action_end = source.find('\n\n\nfunc _update_mobile_move', action_start)
if action_start >= 0 and action_end >= 0:
    action_block = source[action_start:action_end]
    source = source[:action_start] + source[action_end:]
    source = source.replace(
        '\tfps_camera.global_transform = camera.global_transform\n\tpass',
        '\tfps_camera.global_transform = camera.global_transform\n\t_process_mobile_actions()',
        1
    )
    if "func _process_mobile_actions()" not in source:
        source += "\nfunc _process_mobile_actions() -> void:\n" + action_block + "\n"
else:
    raise SystemExit("Could not relocate gameplay action polling")

player.write_text(source, encoding="utf-8")
ui = root / "src/ui/mobile_touch_hud.gd"
ui.parent.mkdir(parents=True, exist_ok=True)
hud_template = pathlib.Path(__file__).with_name("mobile_touch_hud.gd")
ui.write_text(hud_template.read_text(encoding="utf-8"), encoding="utf-8")
print("Applied mobile touch controls patch")


# Apply the DOOM LOCKDOWN brand to the existing menu without replacing game flow.
menu_script = root / "src/ui/menu_content.gd"
menu_source = menu_script.read_text(encoding="utf-8")
if "func _apply_doom_lockdown_skin()" not in menu_source:
    menu_source = menu_source.replace(
        '\t\tswitchToPanel(panels["Main"])',
        '\t\tswitchToPanel(panels["Main"])\n\t_apply_doom_lockdown_skin.call_deferred()',
        1
    )
    menu_source += """

func _apply_doom_lockdown_skin() -> void:
	var titles = {
		"BtnStart": "开始行动",
		"BtnQuit": "退出游戏",
		"BtnZombieSurvival": "生存行动",
		"BtnTesting": "训练场",
		"BtnBack": "返回",
		"BtnContinue": "继续行动",
		"BtnExitGame": "返回主菜单"
	}
	for node in find_children("*", "Button", true, false):
		var button := node as Button
		if titles.has(button.name):
			button.text = titles[button.name]
		button.custom_minimum_size = Vector2(0, 76)
		button.add_theme_font_size_override("font_size", 27)
		button.add_theme_color_override("font_color", Color(0.91, 0.94, 0.91, 1))
		button.add_theme_color_override("font_hover_color", Color(1, 1, 1, 1))
		button.add_theme_color_override("font_pressed_color", Color(1, 1, 1, 1))
		button.add_theme_stylebox_override("normal", _doom_button_style(Color(0.075, 0.095, 0.10, 0.96), Color(0.30, 0.36, 0.36, 0.95)))
		button.add_theme_stylebox_override("hover", _doom_button_style(Color(0.16, 0.20, 0.20, 1), Color(0.86, 0.22, 0.15, 1)))
		button.add_theme_stylebox_override("pressed", _doom_button_style(Color(0.34, 0.10, 0.08, 1), Color(1.0, 0.30, 0.18, 1)))
		button.add_theme_stylebox_override("focus", _doom_button_style(Color(0.12, 0.16, 0.16, 1), Color(0.86, 0.22, 0.15, 1)))
	var main := get_node_or_null("Main")
	if main and not main.has_node("DoomLockdownHeader"):
		var header := Label.new()
		header.name = "DoomLockdownHeader"
		header.text = "末日封锁  /  DOOM LOCKDOWN"
		header.position = Vector2(26, 24)
		header.size = Vector2(720, 58)
		header.add_theme_font_size_override("font_size", 36)
		header.add_theme_color_override("font_color", Color(0.94, 0.94, 0.88, 1))
		main.add_child(header)
		var sub := Label.new()
		sub.text = "城市隔离区 · 生存行动系统"
		sub.position = Vector2(28, 68)
		sub.size = Vector2(560, 34)
		sub.add_theme_font_size_override("font_size", 18)
		sub.add_theme_color_override("font_color", Color(0.78, 0.30, 0.22, 1))
		main.add_child(sub)

func _doom_button_style(fill: Color, border: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = border
	style.set_border_width_all(1)
	style.border_width_left = 4
	style.set_corner_radius_all(3)
	style.content_margin_left = 22
	style.content_margin_right = 22
	style.content_margin_top = 10
	style.content_margin_bottom = 10
	return style
"""
    menu_script.write_text(menu_source, encoding="utf-8")

# Give the outer menu panel a dark industrial treatment.
layout_script = root / "src/ui/menu_layout.gd"
layout_source = layout_script.read_text(encoding="utf-8")
if "func _apply_doom_lockdown_frame()" not in layout_source:
    layout_source += """

func _ready() -> void:
	_apply_doom_lockdown_frame()

func _apply_doom_lockdown_frame() -> void:
	var panel := get_node_or_null("HBoxContainer/MenuPanel") as PanelContainer
	if panel:
		panel.custom_minimum_size = Vector2(920, 620)
		var frame := StyleBoxFlat.new()
		frame.bg_color = Color(0.025, 0.035, 0.039, 0.97)
		frame.border_color = Color(0.52, 0.16, 0.12, 0.95)
		frame.set_border_width_all(1)
		frame.border_width_left = 5
		frame.set_corner_radius_all(5)
		frame.shadow_color = Color(0, 0, 0, 0.55)
		frame.shadow_size = 18
		panel.add_theme_stylebox_override("panel", frame)
	var logo := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/Logo") as TextureRect
	if logo:
		logo.custom_minimum_size = Vector2(820, 210)
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		logo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var version := get_node_or_null("VersionLabel") as Label
	if version:
		version.text = "DOOM LOCKDOWN  |  FIELD BUILD 0.1"
		version.add_theme_color_override("font_color", Color(0.70, 0.73, 0.70, 0.85))
		version.add_theme_font_size_override("font_size", 12)
"""
    layout_script.write_text(layout_source, encoding="utf-8")

print("Applied DOOM LOCKDOWN branded menu skin")
