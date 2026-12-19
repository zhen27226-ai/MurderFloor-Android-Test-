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

player.write_text(source, encoding="utf-8")
ui = root / "src/ui/mobile_touch_hud.gd"
ui.parent.mkdir(parents=True, exist_ok=True)
hud_template = pathlib.Path(__file__).with_name("mobile_touch_hud.gd")
ui.write_text(hud_template.read_text(encoding="utf-8"), encoding="utf-8")
print("Applied mobile touch controls patch")
