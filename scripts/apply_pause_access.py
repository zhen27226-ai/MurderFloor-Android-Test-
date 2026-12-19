import pathlib
import sys

root = pathlib.Path(sys.argv[1])


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise RuntimeError("apply_pause_access: expected anchor not found: " + label)
    return source.replace(old, new, 1)


# 1) Keep the in-game settings entry present, without changing unrelated settings.
menu = root / "src/ui/menu_content.gd"
s = menu.read_text(encoding="utf-8")

if "func _ensure_settings_buttons()" in s:
    start = s.find("func _ensure_settings_buttons() -> void:")
    end = s.find("\nfunc _open_settings()", start)
    if start < 0 or end < 0:
        raise RuntimeError("apply_pause_access: settings-button function boundaries not found")
    replacement = '''func _ensure_settings_buttons() -> void:
\tvar paths := ["Main/VBoxContainer/BtnSettings", "InGame/VBoxContainer/BtnSettings"]
\tvar ingame_box := get_node_or_null("InGame/VBoxContainer") as VBoxContainer
\tif ingame_box and ingame_box.get_node_or_null("BtnSettings") == null:
\t\tvar settings_button := Button.new()
\t\tsettings_button.name = "BtnSettings"
\t\tsettings_button.text = "系统设置"
\t\tsettings_button.custom_minimum_size = Vector2(0, 64)
\t\tsettings_button.pressed.connect(_open_settings)
\t\tingame_box.add_child(settings_button)
\tfor path in paths:
\t\tvar button := get_node_or_null(path) as Button
\t\tif button:
\t\t\tbutton.visible = true
\t\t\tbutton.text = "设置"
\t\t\tif not button.pressed.is_connected(_open_settings):
\t\t\t\tbutton.pressed.connect(_open_settings)
'''
    s = s[:start] + replacement + s[end:]

# Use the Android display safe-area insets for the existing menu settings overlay.
if "func _get_settings_safe_rect()" not in s:
    s += '''

func _get_settings_safe_rect() -> Rect2:
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar safe_screen := DisplayServer.get_display_safe_area()
\tvar window_pos := DisplayServer.window_get_position()
\tvar window_size := DisplayServer.window_get_size()
\tif window_size.x <= 0 or window_size.y <= 0:
\t\treturn Rect2(Vector2.ZERO, viewport_size)
\tvar scale := Vector2(viewport_size.x / float(window_size.x), viewport_size.y / float(window_size.y))
\tvar left := maxf(0.0, float(safe_screen.position.x - window_pos.x) * scale.x)
\tvar top := maxf(0.0, float(safe_screen.position.y - window_pos.y) * scale.y)
\tvar right := maxf(0.0, float(window_pos.x + window_size.x - safe_screen.end.x) * scale.x)
\tvar bottom := maxf(0.0, float(window_pos.y + window_size.y - safe_screen.end.y) * scale.y)
\treturn Rect2(Vector2(left, top), Vector2(maxf(1.0, viewport_size.x - left - right), maxf(1.0, viewport_size.y - top - bottom)))
'''
# Replace the old fixed-centre sizing only when this exact block is present.
old_panel = '''\tpanel.set_anchors_preset(Control.PRESET_CENTER)
\tpanel.position = Vector2(-430, -292)
\tpanel.custom_minimum_size = Vector2(860, 584)'''
new_panel = '''\tpanel.set_anchors_preset(Control.PRESET_CENTER)
\tvar safe_rect := _get_settings_safe_rect()
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar panel_size := Vector2(maxf(240.0, minf(860.0, safe_rect.size.x - 24.0)), maxf(180.0, minf(584.0, safe_rect.size.y - 20.0)))
\tpanel.position = safe_rect.position + safe_rect.size * 0.5 - viewport_size * 0.5 - panel_size * 0.5
\tpanel.custom_minimum_size = panel_size
\tpanel.size = panel_size'''
s = replace_once(s, old_panel, new_panel, "menu settings safe-area panel sizing") if old_panel in s else s

# Refit the menu settings panel when the phone rotates or the viewport changes.
if "overlay.resized.connect(_fit_settings_panel.bind" not in s:
    s = s.replace("\toverlay.add_child(panel)\n", "\toverlay.add_child(panel)\n\t_fit_settings_panel(overlay, panel)\n\toverlay.resized.connect(_fit_settings_panel.bind(overlay, panel))\n", 1)
if "func _fit_settings_panel(" not in s:
    s += '''

func _fit_settings_panel(overlay: Control, panel: PanelContainer) -> void:
\tif not is_instance_valid(overlay) or not is_instance_valid(panel):
\t\treturn
\tvar safe_rect := _get_settings_safe_rect()
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar panel_size := Vector2(maxf(240.0, minf(860.0, safe_rect.size.x - 24.0)), maxf(180.0, minf(584.0, safe_rect.size.y - 20.0)))
\tpanel.position = safe_rect.position + safe_rect.size * 0.5 - viewport_size * 0.5 - panel_size * 0.5
\tpanel.custom_minimum_size = panel_size
\tpanel.size = panel_size
'''
menu.write_text(s, encoding="utf-8")


# 2) Patch the pause overlay source used by apply_menu_hud_redesign.py later in the workflow.
# That later script copies this sibling file into src/ui/pause_overlay.gd.
overlay_path = pathlib.Path(__file__).with_name("pause_overlay.gd")
p = overlay_path.read_text(encoding="utf-8")

old_fit_start = "func _fit_panel() -> void:"
old_fit_end = "\nfunc open_pause() -> void:"
if "func _get_pause_safe_rect()" not in p:
    a = p.find(old_fit_start)
    b = p.find(old_fit_end, a)
    if a < 0 or b < 0:
        raise RuntimeError("apply_pause_access: pause overlay _fit_panel anchor not found")
    replacement = '''func _get_pause_safe_rect() -> Rect2:
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar safe_screen := DisplayServer.get_display_safe_area()
\tvar window_pos := DisplayServer.window_get_position()
\tvar window_size := DisplayServer.window_get_size()
\tif window_size.x <= 0 or window_size.y <= 0:
\t\treturn Rect2(Vector2.ZERO, viewport_size)
\tvar scale := Vector2(viewport_size.x / float(window_size.x), viewport_size.y / float(window_size.y))
\tvar left := maxf(0.0, float(safe_screen.position.x - window_pos.x) * scale.x)
\tvar top := maxf(0.0, float(safe_screen.position.y - window_pos.y) * scale.y)
\tvar right := maxf(0.0, float(window_pos.x + window_size.x - safe_screen.end.x) * scale.x)
\tvar bottom := maxf(0.0, float(window_pos.y + window_size.y - safe_screen.end.y) * scale.y)
\treturn Rect2(Vector2(left, top), Vector2(maxf(1.0, viewport_size.x - left - right), maxf(1.0, viewport_size.y - top - bottom)))

func _fit_panel() -> void:
\tif not is_instance_valid(_panel):
\t\treturn
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar safe_rect := _get_pause_safe_rect()
\tvar size := Vector2(maxf(260.0, minf(700.0, safe_rect.size.x - 24.0)), maxf(220.0, minf(500.0, safe_rect.size.y - 20.0)))
\t_panel.position = safe_rect.position + safe_rect.size * 0.5 - viewport_size * 0.5 - size * 0.5
\t_panel.custom_minimum_size = size
\t_panel.size = size
\tvar margin := _panel.get_node_or_null("MarginContainer") as MarginContainer
\tif margin:
\t\tvar horizontal := int(clampf(size.x * 0.04, 10.0, 28.0))
\t\tvar vertical := int(clampf(size.y * 0.035, 8.0, 22.0))
\t\tmargin.add_theme_constant_override("margin_left", horizontal)
\t\tmargin.add_theme_constant_override("margin_right", horizontal)
\t\tmargin.add_theme_constant_override("margin_top", vertical)
\t\tmargin.add_theme_constant_override("margin_bottom", vertical)
\tvar pause_page := _panel.get_node_or_null("MarginContainer/Content/Pages/PausePage") as VBoxContainer
\tif pause_page:
\t\tvar button_height := clampf(size.y * 0.12, 40.0, 58.0)
\t\tfor child in pause_page.get_children():
\t\t\tif child is Button:
\t\t\t\tchild.custom_minimum_size.y = button_height
'''
    p = p[:a] + replacement + p[b:]

old_open = '''func open_pause() -> void:
\tif visible:
\t\treturn
\tvisible = true
\t_settings_open = false
\tget_tree().paused = true
\tif Engine.time_scale != 0.0:
\t\tEngine.time_scale = 1.0
\tGameManager.game_status = GameManager.GameStatus.PAUSED
\tInput.mouse_mode = Input.MOUSE_MODE_VISIBLE
\t_show_pause_page()

func close_pause() -> void:
\tvisible = false
\tget_tree().paused = false
\tGameManager.game_status = GameManager.GameStatus.RUNNING
\tInput.mouse_mode = Input.MOUSE_MODE_CAPTURED'''
new_open = '''func open_pause() -> void:
\tif visible or GameManager.game_status != GameManager.GameStatus.RUNNING:
\t\treturn
\tvisible = true
\t_settings_open = false
\tget_tree().paused = true
\tEngine.time_scale = 1.0
\tGameManager.game_status = GameManager.GameStatus.PAUSED
\tInput.mouse_mode = Input.MOUSE_MODE_VISIBLE
\t_show_pause_page()

func close_pause() -> void:
\tif not visible or GameManager.game_status != GameManager.GameStatus.PAUSED:
\t\treturn
\tvisible = false
\tget_tree().paused = false
\tEngine.time_scale = 1.0
\tGameManager.game_status = GameManager.GameStatus.RUNNING
\tInput.mouse_mode = Input.MOUSE_MODE_CAPTURED'''

p = replace_once(p, old_open, new_open, "pause state guards")

old_restart = '''func _restart_wave() -> void:
\tvar scene := get_tree().current_scene'''
new_restart = '''func _restart_wave() -> void:
\tif not visible or GameManager.game_status != GameManager.GameStatus.PAUSED:
\t\treturn
\tvar scene := get_tree().current_scene'''
p = replace_once(p, old_restart, new_restart, "restart action state guard")

old_return = '''func _return_to_menu() -> void:
\tget_tree().paused = false'''
new_return = '''func _return_to_menu() -> void:
\tif not visible or GameManager.game_status != GameManager.GameStatus.PAUSED:
\t\treturn
\tget_tree().paused = false'''
p = replace_once(p, old_return, new_return, "return-to-menu state guard")
overlay_path.write_text(p, encoding="utf-8")


# 3) Keep the touch pause button inside the Android safe area.
hud = root / "src/ui/mobile_touch_hud.gd"
h = hud.read_text(encoding="utf-8")
h = h.replace('''\tvar safe_right := 28.0
\tvar safe_top := 28.0''','''\tvar safe_rect := _get_touch_safe_rect()
\tvar safe_right := maxf(12.0, _root.size.x - safe_rect.end.x + 16.0)
\tvar safe_top := maxf(12.0, safe_rect.position.y + 16.0)''')
if "func _get_touch_safe_rect()" not in h:
    h += '''

func _get_touch_safe_rect() -> Rect2:
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar safe_screen := DisplayServer.get_display_safe_area()
\tvar window_pos := DisplayServer.window_get_position()
\tvar window_size := DisplayServer.window_get_size()
\tif window_size.x <= 0 or window_size.y <= 0:
\t\treturn Rect2(Vector2.ZERO, viewport_size)
\tvar scale := Vector2(viewport_size.x / float(window_size.x), viewport_size.y / float(window_size.y))
\tvar left := maxf(0.0, float(safe_screen.position.x - window_pos.x) * scale.x)
\tvar top := maxf(0.0, float(safe_screen.position.y - window_pos.y) * scale.y)
\tvar right := maxf(0.0, float(window_pos.x + window_size.x - safe_screen.end.x) * scale.x)
\tvar bottom := maxf(0.0, float(window_pos.y + window_size.y - safe_screen.end.y) * scale.y)
\treturn Rect2(Vector2(left, top), Vector2(maxf(1.0, viewport_size.x - left - right), maxf(1.0, viewport_size.y - top - bottom)))
'''
hud.write_text(h, encoding="utf-8")

print("Applied pause entry guards, state validation, and Android safe-area layout")
