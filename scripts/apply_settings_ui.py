import pathlib, sys

root = pathlib.Path(sys.argv[1])

settings = root / "src/globals/settings.gd"
settings.parent.mkdir(parents=True, exist_ok=True)
settings.write_text("""extends Node

# Canonical runtime settings. Keep these names aligned with pause_overlay.gd.
const DEFAULT_MOUSE_SENSITIVITY: float = 0.002
const DEFAULT_AIM_SENSITIVITY: float = 0.0014
const DEFAULT_TOUCH_SENSITIVITY: float = 1.0
const DEFAULT_JOYSTICK_SENSITIVITY: float = 1.0
const DEFAULT_MASTER_VOLUME: float = 0.85
const DEFAULT_SFX_VOLUME: float = 0.80
const DEFAULT_CONTROL_SCALE: float = 1.0

var mouse_sensitivity: float = DEFAULT_MOUSE_SENSITIVITY
var aim_sensitivity: float = DEFAULT_AIM_SENSITIVITY
var touch_sensitivity: float = DEFAULT_TOUCH_SENSITIVITY
var joystick_sensitivity: float = DEFAULT_JOYSTICK_SENSITIVITY
var invert_y: bool = false
var master_volume: float = DEFAULT_MASTER_VOLUME
var sfx_volume: float = DEFAULT_SFX_VOLUME
var control_scale: float = DEFAULT_CONTROL_SCALE
var graphics_quality: int = 2

const SAVE_PATH := "user://doom_lockdown_settings.cfg"

func _ready() -> void:
	load_settings()

func load_settings() -> void:
	var config := ConfigFile.new()
	var err := config.load(SAVE_PATH)
	if err != OK:
		_apply_audio()
		return

	var migrated := false
	var value_result: Dictionary

	value_result = _read_setting(config, "controls", "mouse_sensitivity", ["camera_sensitivity", "look_sensitivity", "sensitivity"], DEFAULT_MOUSE_SENSITIVITY)
	mouse_sensitivity = clampf(float(value_result.value), 0.0005, 0.005)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "controls", "aim_sensitivity", [], DEFAULT_AIM_SENSITIVITY)
	aim_sensitivity = clampf(float(value_result.value), 0.0004, 0.005)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "controls", "touch_sensitivity", ["camera_touch_sensitivity"], DEFAULT_TOUCH_SENSITIVITY)
	touch_sensitivity = clampf(float(value_result.value), 0.4, 2.0)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "controls", "joystick_sensitivity", ["move_sensitivity"], DEFAULT_JOYSTICK_SENSITIVITY)
	joystick_sensitivity = clampf(float(value_result.value), 0.5, 1.8)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "controls", "invert_y", [], false)
	invert_y = bool(value_result.value)

	value_result = _read_setting(config, "audio", "master_volume", ["volume", "bgm_volume"], DEFAULT_MASTER_VOLUME)
	master_volume = clampf(float(value_result.value), 0.0, 1.0)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "audio", "sfx_volume", ["sound_volume", "effects_volume"], DEFAULT_SFX_VOLUME)
	sfx_volume = clampf(float(value_result.value), 0.0, 1.0)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "interface", "control_scale", ["control_size", "touch_control_scale", "ui_scale"], DEFAULT_CONTROL_SCALE)
	control_scale = clampf(float(value_result.value), 0.8, 1.35)
	migrated = migrated or bool(value_result.legacy)

	value_result = _read_setting(config, "graphics", "quality", [], 2)
	graphics_quality = clampi(int(value_result.value), 0, 3)

	if migrated:
		push_warning("Legacy settings keys were found. Values were mapped to canonical keys and the settings file will be rewritten.")
		save_settings()
	else:
		_apply_audio()

func _read_setting(config: ConfigFile, section: String, key: String, legacy_keys: Array, fallback: Variant) -> Dictionary:
	if config.has_section_key(section, key):
		return {"value": config.get_value(section, key, fallback), "legacy": false}
	for legacy_key in legacy_keys:
		if config.has_section_key(section, legacy_key):
			return {"value": config.get_value(section, legacy_key, fallback), "legacy": true}
	return {"value": fallback, "legacy": false}

func save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("controls", "mouse_sensitivity", mouse_sensitivity)
	config.set_value("controls", "aim_sensitivity", aim_sensitivity)
	config.set_value("controls", "touch_sensitivity", touch_sensitivity)
	config.set_value("controls", "joystick_sensitivity", joystick_sensitivity)
	config.set_value("controls", "invert_y", invert_y)
	config.set_value("audio", "master_volume", master_volume)
	config.set_value("audio", "sfx_volume", sfx_volume)
	config.set_value("interface", "control_scale", control_scale)
	config.set_value("graphics", "quality", graphics_quality)
	var error := config.save(SAVE_PATH)
	if error != OK:
		push_warning("Could not save player settings: " + str(error))
	_apply_audio()

func _apply_audio() -> void:
	var master := AudioServer.get_bus_index("Master")
	if master >= 0:
		AudioServer.set_bus_volume_db(master, linear_to_db(maxf(master_volume, 0.0001)))
		AudioServer.set_bus_mute(master, master_volume <= 0.001)

	var sfx := AudioServer.get_bus_index("SFX")
	if sfx >= 0:
		AudioServer.set_bus_volume_db(sfx, linear_to_db(maxf(sfx_volume, 0.0001)))
		AudioServer.set_bus_mute(sfx, sfx_volume <= 0.001)
""", encoding="utf-8")

menu = root / "src/ui/menu_content.gd"
source = menu.read_text(encoding="utf-8")
if "func _open_settings()" not in source:
    source = source.replace(
        "\nfunc _doom_button_style(fill: Color, border: Color) -> StyleBoxFlat:",
        """
	_ensure_settings_buttons()

func _ensure_settings_buttons() -> void:
	for path in ["Main/VBoxContainer/BtnSettings", "InGame/VBoxContainer/BtnSettings"]:
		var button := get_node_or_null(path) as Button
		if button:
			button.visible = true
			button.text = "设置"
			if not button.pressed.is_connected(_open_settings):
				button.pressed.connect(_open_settings)

func _open_settings() -> void:
	if get_tree().root.get_node_or_null("SettingsOverlay"):
		return
	var overlay := Control.new()
	overlay.name = "SettingsOverlay"
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	get_tree().root.add_child(overlay)
	var shade := ColorRect.new()
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(0.008, 0.014, 0.018, 0.86)
	overlay.add_child(shade)
	var panel := PanelContainer.new()
	panel.name = "SettingsPanel"
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.position = Vector2(-430, -292)
	panel.custom_minimum_size = Vector2(860, 584)
	panel.add_theme_stylebox_override("panel", _settings_panel_style())
	overlay.add_child(panel)
	var outer := MarginContainer.new()
	outer.add_theme_constant_override("margin_left", 30)
	outer.add_theme_constant_override("margin_right", 30)
	outer.add_theme_constant_override("margin_top", 24)
	outer.add_theme_constant_override("margin_bottom", 24)
	panel.add_child(outer)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 14)
	outer.add_child(content)
	var header := HBoxContainer.new()
	content.add_child(header)
	var title_box := VBoxContainer.new()
	title_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title_box)
	var title := Label.new()
	title.text = "系统设置  /  SYSTEM CONFIG"
	title.add_theme_font_size_override("font_size", 30)
	title.add_theme_color_override("font_color", Color(0.94, 0.95, 0.90))
	title_box.add_child(title)
	var subtitle := Label.new()
	subtitle.text = "调整操作响应、触控布局与音频参数"
	subtitle.add_theme_font_size_override("font_size", 15)
	subtitle.add_theme_color_override("font_color", Color(0.55, 0.64, 0.62))
	title_box.add_child(subtitle)
	var close := Button.new()
	close.text = "×"
	close.custom_minimum_size = Vector2(58, 52)
	close.add_theme_font_size_override("font_size", 30)
	close.pressed.connect(overlay.queue_free)
	close.add_theme_stylebox_override("normal", _settings_button_style(Color(0.10, 0.15, 0.16), Color(0.40, 0.52, 0.50)))
	header.add_child(close)
	var divider := ColorRect.new()
	divider.custom_minimum_size = Vector2(0, 2)
	divider.color = Color(0.72, 0.20, 0.15)
	content.add_child(divider)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(scroll)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rows.add_theme_constant_override("separation", 13)
	scroll.add_child(rows)
	_add_settings_section(rows, "01  /  操作控制", "LOOK · AIM · MOVEMENT")
	_add_settings_slider(rows, "镜头灵敏度", "普通视角转动速度", 0.0007, 0.0045, 0.0001, Settings.mouse_sensitivity, "×", _set_camera_sensitivity)
	_add_settings_slider(rows, "瞄准灵敏度", "开镜/瞄准时的视角速度", 0.0004, 0.0035, 0.0001, Settings.aim_sensitivity, "×", _set_aim_sensitivity)
	_add_settings_slider(rows, "触控视角灵敏度", "右侧手指滑动转向速度", 0.4, 2.0, 0.05, Settings.touch_sensitivity, "×", _set_touch_sensitivity)
	_add_settings_slider(rows, "移动摇杆灵敏度", "控制移动响应幅度", 0.5, 1.8, 0.05, Settings.joystick_sensitivity, "×", _set_joystick_sensitivity)
	_add_settings_section(rows, "02  /  界面与音频", "INTERFACE · AUDIO")
	_add_settings_slider(rows, "按键尺寸", "调整屏幕右侧操作按钮大小", 0.8, 1.35, 0.05, Settings.control_scale, "×", _set_control_scale)
	_add_settings_slider(rows, "主音量", "游戏整体音量", 0.0, 1.0, 0.01, Settings.master_volume, "%", _set_master_volume)
	_add_settings_slider(rows, "音效音量", "枪声、脚步与环境音效", 0.0, 1.0, 0.01, Settings.sfx_volume, "%", _set_sfx_volume)
	var invert := CheckButton.new()
	invert.text = "反转 Y 轴视角"
	invert.button_pressed = Settings.invert_y
	invert.add_theme_font_size_override("font_size", 18)
	invert.add_theme_color_override("font_color", Color(0.86, 0.90, 0.86))
	invert.toggled.connect(_set_invert_y)
	rows.add_child(invert)
	var footer := HBoxContainer.new()
	footer.alignment = BoxContainer.ALIGNMENT_END
	content.add_child(footer)
	var reset := Button.new()
	reset.text = "恢复默认"
	reset.custom_minimum_size = Vector2(150, 48)
	reset.pressed.connect(func():
		Settings.mouse_sensitivity = 0.002
		Settings.aim_sensitivity = 0.0014
		Settings.touch_sensitivity = 1.0
		Settings.joystick_sensitivity = 1.0
		Settings.invert_y = false
		Settings.master_volume = 0.85
		Settings.sfx_volume = 0.80
		Settings.control_scale = 1.0
		Settings.save_settings()
		overlay.queue_free()
		call_deferred("_open_settings")
	)
	footer.add_child(reset)
	var save := Button.new()
	save.text = "保存并返回"
	save.custom_minimum_size = Vector2(190, 48)
	save.pressed.connect(func():
		Settings.save_settings()
		overlay.queue_free()
	)
	footer.add_child(save)
	for button in [reset, save]:
		button.add_theme_font_size_override("font_size", 18)
		button.add_theme_color_override("font_color", Color(0.95, 0.96, 0.91))
		button.add_theme_stylebox_override("normal", _settings_button_style(Color(0.10, 0.15, 0.16), Color(0.42, 0.54, 0.51)))
	save.add_theme_stylebox_override("normal", _settings_button_style(Color(0.42, 0.10, 0.09), Color(0.96, 0.36, 0.25)))

func _add_settings_slider(parent: VBoxContainer, heading: String, detail: String, minimum: float, maximum: float, step: float, current: float, suffix: String, callback: Callable) -> void:
	var row := VBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	parent.add_child(row)
	var top := HBoxContainer.new()
	row.add_child(top)
	var name := Label.new()
	name.text = heading
	name.add_theme_font_size_override("font_size", 18)
	name.add_theme_color_override("font_color", Color(0.91, 0.93, 0.88))
	name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(name)
	var value_label := Label.new()
	value_label.text = "%.3f %s" % [current, suffix]
	value_label.add_theme_font_size_override("font_size", 16)
	value_label.add_theme_color_override("font_color", Color(0.93, 0.43, 0.31))
	value_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	top.add_child(value_label)
	var desc := Label.new()
	desc.text = detail
	desc.add_theme_font_size_override("font_size", 13)
	desc.add_theme_color_override("font_color", Color(0.50, 0.59, 0.58))
	row.add_child(desc)
	var slider := HSlider.new()
	slider.min_value = minimum
	slider.max_value = maximum
	slider.step = step
	slider.value = clampf(current, minimum, maximum)
	slider.custom_minimum_size = Vector2(0, 28)
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var track := StyleBoxFlat.new()
	track.bg_color = Color(0.12, 0.17, 0.17, 1)
	track.set_corner_radius_all(4)
	var grabber := StyleBoxFlat.new()
	grabber.bg_color = Color(0.86, 0.25, 0.18, 1)
	grabber.set_corner_radius_all(8)
	grabber.set_border_width_all(1)
	grabber.border_color = Color(1.0, 0.58, 0.42, 1)
	slider.add_theme_stylebox_override("slider", track)
	slider.add_theme_stylebox_override("grabber_area", track)
	slider.add_theme_stylebox_override("grabber", grabber)
	slider.add_theme_stylebox_override("grabber_highlight", grabber)
	slider.value_changed.connect(func(value: float):
		value_label.text = "%.3f %s" % [value, suffix]
		callback.call(value)
	)
	row.add_child(slider)

func _add_settings_section(parent: VBoxContainer, heading: String, tag: String) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var title := Label.new()
	title.text = heading
	title.add_theme_font_size_override("font_size", 15)
	title.add_theme_color_override("font_color", Color(0.88, 0.91, 0.86))
	row.add_child(title)
	var caption := Label.new()
	caption.text = tag
	caption.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	caption.add_theme_font_size_override("font_size", 11)
	caption.add_theme_color_override("font_color", Color(0.45, 0.56, 0.53))
	row.add_child(caption)
	parent.add_child(row)

func _set_camera_sensitivity(value: float) -> void:
	Settings.mouse_sensitivity = value
	Settings.save_settings()

func _set_aim_sensitivity(value: float) -> void:
	Settings.aim_sensitivity = value
	Settings.save_settings()

func _set_touch_sensitivity(value: float) -> void:
	Settings.touch_sensitivity = value
	Settings.save_settings()

func _set_joystick_sensitivity(value: float) -> void:
	Settings.joystick_sensitivity = value
	Settings.save_settings()

func _set_control_scale(value: float) -> void:
	Settings.control_scale = value
	Settings.save_settings()

func _set_master_volume(value: float) -> void:
	Settings.master_volume = value
	Settings.save_settings()

func _set_sfx_volume(value: float) -> void:
	Settings.sfx_volume = value
	Settings.save_settings()

func _set_invert_y(value: bool) -> void:
	Settings.invert_y = value
	Settings.save_settings()

func _settings_panel_style() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.025, 0.040, 0.045, 0.99)
	style.border_color = Color(0.34, 0.46, 0.44, 1)
	style.set_border_width_all(1)
	style.border_width_left = 5
	style.set_corner_radius_all(8)
	style.shadow_color = Color(0, 0, 0, 0.65)
	style.shadow_size = 24
	return style

func _settings_button_style(fill: Color, edge: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = edge
	style.set_border_width_all(1)
	style.set_corner_radius_all(5)
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 8
	style.content_margin_bottom = 8
	return style

func _doom_button_style(fill: Color, border: Color) -> StyleBoxFlat:"""
    )
menu.write_text(source, encoding="utf-8")

# The mobile control layout reads its scale from the persistent settings.
hud = root / "src/ui/mobile_touch_hud.gd"
h = hud.read_text(encoding="utf-8")
if "func _process(_delta: float) -> void:" not in h:
    h = h.replace(
        "func _layout_controls() -> void:",
        """func _process(_delta: float) -> void:
	var desired := clampf(minf(_root.size.x / 1536.0, _root.size.y / 720.0) * Settings.control_scale, 0.68, 1.45)
	if absf(desired - _ui_scale) > 0.001:
		_layout_controls()

func _layout_controls() -> void:""",
        1
    )
h = h.replace(
    'clampf(minf(_root.size.x / 1536.0, _root.size.y / 720.0), 0.72, 1.18)',
    'clampf(minf(_root.size.x / 1536.0, _root.size.y / 720.0) * Settings.control_scale, 0.68, 1.45)'
)
hud.write_text(h, encoding="utf-8")

# Apply separate aim/touch sensitivity and optional inverted vertical look.
player = root / "scenes/player_control/player_control_fps.gd"
p = player.read_text(encoding="utf-8")
p = p.replace(
    'rotate_y(-relative.x * Settings.mouse_sensitivity * 1.7)\n\tcamera.rotate_x(-relative.y * Settings.mouse_sensitivity * 1.7)',
    'var sensitivity: float = Settings.aim_sensitivity if Input.is_action_pressed("aim") else Settings.mouse_sensitivity\n\tvar y_sign: float = 1.0 if Settings.invert_y else -1.0\n\trotate_y(-relative.x * sensitivity * Settings.touch_sensitivity * 1.7)\n\tcamera.rotate_x(relative.y * sensitivity * Settings.touch_sensitivity * 1.7 * y_sign)'
)
p = p.replace(
    '_mobile_move = ((screen_position - center) / 66.0).limit_length(1.0)',
    '_mobile_move = (((screen_position - center) / 66.0) * Settings.joystick_sensitivity).limit_length(1.0)'
)
# Keep movement magnitude so the joystick sensitivity slider changes speed,
# and apply aim sensitivity / inverted Y consistently to desktop mouse look.
p = p.replace(
    'rotate_y(-event.relative.x * Settings.mouse_sensitivity)\n\t\tcamera.rotate_x(-event.relative.y * Settings.mouse_sensitivity)',
    'var look_sensitivity: float = Settings.aim_sensitivity if Input.is_action_pressed("aim") else Settings.mouse_sensitivity\n\t\tvar y_sign: float = 1.0 if Settings.invert_y else -1.0\n\t\trotate_y(-event.relative.x * look_sensitivity)\n\t\tcamera.rotate_x(event.relative.y * look_sensitivity * y_sign)'
)
p = p.replace(
    'if _mobile_move.length() > 0.05:\n\t\tinput_dir = _mobile_move\n\tvar direction = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()',
    'if _mobile_move.length() > 0.05:\n\t\tinput_dir = _mobile_move\n\tvar move_strength = clampf(input_dir.length(), 0.0, 1.0)\n\tvar direction = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()'
)
p = p.replace(
    'velocity.x = direction.x * current_speed\n\t\tvelocity.z = direction.z * current_speed',
    'velocity.x = direction.x * current_speed * move_strength\n\t\tvelocity.z = direction.z * current_speed * move_strength'
)
player.write_text(p, encoding="utf-8")
print("Installed persistent player settings and in-game settings UI")
