extends CanvasLayer

var _overlay: Control
var _panel: PanelContainer
var _settings_open := false

const BG := Color(0.025, 0.039, 0.043, 0.97)
const EDGE := Color(0.34, 0.43, 0.41, 0.95)
const RED := Color(0.72, 0.16, 0.13, 1.0)
const TEXT := Color(0.91, 0.93, 0.88, 1.0)
const MUTED := Color(0.56, 0.64, 0.61, 1.0)

func _ready() -> void:
	layer = 110
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_overlay = Control.new()
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_overlay)
	var shade := ColorRect.new()
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(0.005, 0.010, 0.012, 0.78)
	_overlay.add_child(shade)
	_panel = PanelContainer.new()
	_panel.set_anchors_preset(Control.PRESET_CENTER)
	_panel.add_theme_stylebox_override("panel", _panel_style())
	_overlay.add_child(_panel)
	_build_pause_content()
	_overlay.resized.connect(_fit_panel)
	_fit_panel()

func _fit_panel() -> void:
	if not is_instance_valid(_panel):
		return
	var view := get_viewport().get_visible_rect().size
	var size := Vector2(minf(700.0, view.x - 40.0), minf(500.0, view.y - 28.0))
	_panel.position = -size * 0.5
	_panel.custom_minimum_size = size
	_panel.size = size

func open_pause() -> void:
	if visible:
		return
	visible = true
	_settings_open = false
	get_tree().paused = true
	if Engine.time_scale != 0.0:
		Engine.time_scale = 1.0
	GameManager.game_status = GameManager.GameStatus.PAUSED
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_show_pause_page()

func close_pause() -> void:
	visible = false
	get_tree().paused = false
	GameManager.game_status = GameManager.GameStatus.RUNNING
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _build_pause_content() -> void:
	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 22)
	margin.add_theme_constant_override("margin_bottom", 22)
	_panel.add_child(margin)
	var stack := VBoxContainer.new()
	stack.name = "Content"
	stack.add_theme_constant_override("separation", 12)
	margin.add_child(stack)
	var header := HBoxContainer.new()
	stack.add_child(header)
	var heading := VBoxContainer.new()
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(heading)
	var title := Label.new()
	title.text = "行动暂停  /  PAUSED"
	title.add_theme_font_size_override("font_size", 27)
	title.add_theme_color_override("font_color", TEXT)
	heading.add_child(title)
	var sub := Label.new()
	sub.text = "城市隔离区 · SECTOR 07     /     FIELD CONTROL"
	sub.add_theme_font_size_override("font_size", 12)
	sub.add_theme_color_override("font_color", MUTED)
	heading.add_child(sub)
	var status := Label.new()
	status.text = "BREACHED"
	status.add_theme_font_size_override("font_size", 14)
	status.add_theme_color_override("font_color", Color(0.92, 0.29, 0.22))
	header.add_child(status)
	var line := ColorRect.new()
	line.custom_minimum_size.y = 2
	line.color = RED
	stack.add_child(line)
	var pages := Control.new()
	pages.name = "Pages"
	pages.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(pages)
	var pause_page := VBoxContainer.new()
	pause_page.name = "PausePage"
	pause_page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pause_page.add_theme_constant_override("separation", 10)
	pages.add_child(pause_page)
	_add_action_button(pause_page, "继续行动", "RESUME", close_pause, true)
	_add_action_button(pause_page, "设置", "AUDIO · CONTROLS", _show_settings_page)
	_add_action_button(pause_page, "重开本波", "RESTART CURRENT WAVE", _restart_wave)
	_add_action_button(pause_page, "返回主菜单", "EXIT TO MAIN MENU", _return_to_menu)
	var footer := Label.new()
	footer.text = "提示：左侧触控区域用于移动，右侧用于控制视角。"
	footer.add_theme_font_size_override("font_size", 12)
	footer.add_theme_color_override("font_color", MUTED)
	pause_page.add_child(footer)
	var settings_page := VBoxContainer.new()
	settings_page.name = "SettingsPage"
	settings_page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	settings_page.visible = false
	settings_page.add_theme_constant_override("separation", 8)
	pages.add_child(settings_page)
	_add_slider(settings_page, "主音量 / MASTER", 0.0, 1.0, Settings.master_volume, func(v: float):
		Settings.master_volume = v
		Settings.save_settings())
	_add_slider(settings_page, "音效音量 / SFX", 0.0, 1.0, Settings.sfx_volume, func(v: float):
		Settings.sfx_volume = v
		Settings.save_settings())
	_add_slider(settings_page, "视角灵敏度 / LOOK", 0.0005, 0.005, Settings.mouse_sensitivity, func(v: float):
		Settings.mouse_sensitivity = v
		Settings.save_settings())
	_add_slider(settings_page, "触控视角 / TOUCH", 0.4, 2.0, Settings.touch_sensitivity, func(v: float):
		Settings.touch_sensitivity = v
		Settings.save_settings())
	_add_action_button(settings_page, "返回暂停菜单", "BACK", _show_pause_page)

func _show_pause_page() -> void:
	_settings_open = false
	var pages := _panel.get_node("MarginContainer/Content/Pages")
	pages.get_node("PausePage").show()
	pages.get_node("SettingsPage").hide()

func _show_settings_page() -> void:
	_settings_open = true
	var pages := _panel.get_node("MarginContainer/Content/Pages")
	pages.get_node("PausePage").hide()
	pages.get_node("SettingsPage").show()

func _add_action_button(parent: VBoxContainer, label: String, tag: String, action: Callable, primary := false) -> void:
	var button := Button.new()
	button.text = label + "     /     " + tag
	button.custom_minimum_size = Vector2(0, 58)
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 17)
	button.add_theme_color_override("font_color", TEXT)
	button.add_theme_stylebox_override("normal", _button_style(Color(0.31, 0.075, 0.065, 0.98) if primary else Color(0.075, 0.105, 0.11, 0.96), RED if primary else EDGE))
	button.add_theme_stylebox_override("hover", _button_style(Color(0.18, 0.22, 0.21, 1), RED))
	button.add_theme_stylebox_override("pressed", _button_style(Color(0.38, 0.10, 0.08, 1), Color(1, 0.55, 0.4, 1)))
	button.pressed.connect(action)
	parent.add_child(button)

func _add_slider(parent: VBoxContainer, label_text: String, minimum: float, maximum: float, current: float, callback: Callable) -> void:
	var row := VBoxContainer.new()
	row.add_theme_constant_override("separation", 1)
	var label := Label.new()
	label.text = label_text
	label.add_theme_font_size_override("font_size", 14)
	label.add_theme_color_override("font_color", TEXT)
	row.add_child(label)
	var slider := HSlider.new()
	slider.min_value = minimum
	slider.max_value = maximum
	slider.value = clampf(current, minimum, maximum)
	slider.step = 0.01 if minimum == 0.0 else 0.0001
	slider.custom_minimum_size = Vector2(0, 28)
	slider.value_changed.connect(callback)
	row.add_child(slider)
	parent.add_child(row)

func _restart_wave() -> void:
	var scene := get_tree().current_scene
	if scene and scene.has_method("restart_current_wave"):
		close_pause()
		scene.restart_current_wave()
	else:
		push_warning("Current scene does not expose restart_current_wave().")

func _return_to_menu() -> void:
	get_tree().paused = false
	GameManager.game_status = GameManager.GameStatus.NONE
	var scene := get_tree().current_scene
	if scene and scene.has_method("return_to_main_menu"):
		visible = false
		scene.return_to_main_menu()
	else:
		push_warning("Current scene does not expose return_to_main_menu().")

func _panel_style() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = BG
	style.border_color = EDGE
	style.set_border_width_all(1)
	style.border_width_left = 4
	style.set_corner_radius_all(7)
	style.shadow_color = Color(0, 0, 0, 0.68)
	style.shadow_size = 24
	return style

func _button_style(fill: Color, border: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = border
	style.set_border_width_all(1)
	style.border_width_left = 3
	style.set_corner_radius_all(4)
	style.content_margin_left = 18
	style.content_margin_right = 18
	return style
