import pathlib, sys

root = pathlib.Path(sys.argv[1])

def patch(path, transform):
    p = root / path
    s = p.read_text(encoding="utf-8")
    n = transform(s)
    if n != s:
        p.write_text(n, encoding="utf-8")
        print("Updated", path)
    else:
        print("Already current:", path)

# Cinematic branded cold-open: a short, skippable-feeling title beat before the menu.
def main_patch(s):
    if "func _show_doom_lockdown_splash()" not in s:
        s = s.replace(
            "\tload_main_menu()",
            "\tload_main_menu()\n\t_show_doom_lockdown_splash()",
            1
        )
        s += '''

func _show_doom_lockdown_splash() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 120
	layer.name = "DoomLockdownIntro"
	ui.add_child(layer)
	var root_panel := Control.new()
	root_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root_panel)
	var backdrop := TextureRect.new()
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.expand = true
	backdrop.stretch_mode = TextureRect.STRETCH_SCALE
	var splash_path := "res://assets/textures/murderfloor_splash.png"
	if not ResourceLoader.exists(splash_path):
		splash_path = "res://assets/textures/sector07_menu_backdrop.svg"
	if ResourceLoader.exists(splash_path):
		backdrop.texture = load(splash_path)
	else:
		push_warning("No splash artwork found; continuing with branded intro without a background texture.")
	root_panel.add_child(backdrop)
	var atmosphere := ColorRect.new()
	atmosphere.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	atmosphere.color = Color(0.015, 0.022, 0.027, 0.30)
	root_panel.add_child(atmosphere)
	var top_line := ColorRect.new()
	top_line.color = Color(0.78, 0.16, 0.12, 1.0)
	top_line.anchor_left = 0.5
	top_line.anchor_right = 0.5
	top_line.anchor_top = 0.5
	top_line.anchor_bottom = 0.5
	top_line.offset_left = -190
	top_line.offset_right = -190
	top_line.offset_top = -48
	top_line.offset_bottom = -45
	root_panel.add_child(top_line)
	var title := Label.new()
	title.text = "MURDERFLOOR"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.anchor_left = 0.5
	title.anchor_right = 0.5
	title.anchor_top = 0.5
	title.anchor_bottom = 0.5
	title.offset_left = -300
	title.offset_right = 300
	title.offset_top = -28
	title.offset_bottom = 32
	title.add_theme_font_size_override("font_size", 52)
	title.add_theme_color_override("font_color", Color(0.94, 0.94, 0.88, 1.0))
	root_panel.add_child(title)
	var subtitle := Label.new()
	subtitle.text = "BIOHAZARD CONTAINMENT     /     SECTOR 07"
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.anchor_left = 0.5
	subtitle.anchor_right = 0.5
	subtitle.anchor_top = 0.5
	subtitle.anchor_bottom = 0.5
	subtitle.offset_left = -300
	subtitle.offset_right = 300
	subtitle.offset_top = 42
	subtitle.offset_bottom = 72
	subtitle.add_theme_font_size_override("font_size", 14)
	subtitle.add_theme_color_override("font_color", Color(0.76, 0.30, 0.23, 1.0))
	root_panel.add_child(subtitle)
	var status := Label.new()
	status.text = "BREACHED  //  SECURE THE PERIMETER  //  SURVIVE"
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.anchor_left = 0.5
	status.anchor_right = 0.5
	status.anchor_top = 1.0
	status.anchor_bottom = 1.0
	status.offset_left = -260
	status.offset_right = 260
	status.offset_top = -58
	status.offset_bottom = -30
	status.add_theme_font_size_override("font_size", 11)
	status.add_theme_color_override("font_color", Color(0.48, 0.53, 0.52, 1.0))
	root_panel.add_child(status)
	var tween := create_tween()
	tween.tween_property(top_line, "offset_left", -190.0, 0.55).from(0.0)
	tween.parallel().tween_property(top_line, "offset_right", 190.0, 0.55).from(0.0)
	tween.tween_interval(1.05)
	tween.tween_property(root_panel, "modulate:a", 0.0, 0.8)
	tween.tween_callback(layer.queue_free)
'''
    return s

patch("src/main.gd", main_patch)

# Install the approved horizontal brand logo and use it in the menu header.


# Real supplied raster artwork is installed by the workflow at this path.
splash_target = root / "assets" / "textures" / "murderfloor_splash.png"
if not splash_target.exists():
    print("Splash artwork placeholder: add branding/art/murderfloor_splash.png before export")

logo_source = pathlib.Path(__file__).resolve().parent.parent / "branding" / "logo.svg"
logo_target = root / "assets" / "textures" / "doom_lockdown_logo.svg"
logo_target.parent.mkdir(parents=True, exist_ok=True)
if logo_source.exists():
    logo_target.write_text(logo_source.read_text(encoding="utf-8"), encoding="utf-8")
    main_script = root / "src" / "main.gd"
    main_text = main_script.read_text(encoding="utf-8")
    main_text = main_text.replace(
        'preload("res://assets/textures/murder_floor_logo.png")',
        'preload("res://assets/textures/doom_lockdown_logo.svg")'
    )
    main_script.write_text(main_text, encoding="utf-8")
    print("Installed approved DOOM LOCKDOWN SVG logo")
else:
    raise SystemExit("Missing branding/logo.svg")

def health_patch(s):
    if "DOOM LOCKDOWN health treatment" in s:
        return s
    s = s.replace(
        "func _ready():\n\t# TODO get health from active player\n\tupdate_health_percent(100)",
        """func _ready():
	# DOOM LOCKDOWN health treatment
	var margin = $MarginContainer
	margin.offset_left = 34
	margin.offset_top = -76
	margin.offset_right = 270
	margin.offset_bottom = -30
	health_bar.custom_minimum_size = Vector2(236, 13)
	var bg = StyleBoxFlat.new()
	bg.bg_color = Color(0.035, 0.045, 0.048, 0.88)
	bg.set_corner_radius_all(3)
	var fill = StyleBoxFlat.new()
	fill.bg_color = Color(0.78, 0.16, 0.13, 1.0)
	fill.set_corner_radius_all(3)
	health_bar.add_theme_stylebox_override("background", bg)
	health_bar.add_theme_stylebox_override("fill", fill)
	var caption = Label.new()
	caption.name = "HealthCaption"
	caption.text = "生命状态  /  VITALS"
	caption.position = Vector2(0, -23)
	caption.add_theme_font_size_override("font_size", 11)
	caption.add_theme_color_override("font_color", Color(0.82, 0.85, 0.82, 1))
	add_child(caption)
	update_health_percent(100)"""
    )
    return s

patch("src/hud/hud_health_display.gd", health_patch)

def wave_patch(s):
    if "DOOM LOCKDOWN wave display" in s:
        return s
    s = s.replace(
        "func display_wave_info(wave_nr:int, active_zombies:int, remaining_zombies:int):",
        """# DOOM LOCKDOWN wave display
func _ready():
	var margin = $MarginContainer
	margin.offset_left = -224
	margin.offset_right = -28
	margin.offset_top = 24
	margin.offset_bottom = 104
	label.add_theme_font_size_override("font_size", 16)
	label.add_theme_color_override("font_color", Color(0.92, 0.93, 0.88, 1))
	label.add_theme_constant_override("outline_size", 2)
	label.add_theme_color_override("font_outline_color", Color(0.02, 0.03, 0.03, 1))
	var panel = StyleBoxFlat.new()
	panel.bg_color = Color(0.025, 0.04, 0.045, 0.82)
	panel.border_color = Color(0.58, 0.16, 0.12, 0.95)
	panel.border_width_left = 3
	panel.set_content_margin_all(10)
	label.add_theme_stylebox_override("normal", panel)

func display_wave_info(wave_nr:int, active_zombies:int, remaining_zombies:int):""",
        1
    )
    s = s.replace(
        'label.text = "Wave " + str(wave_nr) + "\\nZombies: " + str(active_zombies) + " (" + str(remaining_zombies) + ")"',
        'label.text = "行动波次  %02d\\n感染者  %02d / %02d" % [wave_nr, active_zombies, remaining_zombies]',
        1
    )
    return s

patch("src/hud/hud_wave_counter.gd", wave_patch)

def weapon_patch(s):
    if "DOOM LOCKDOWN weapon display" in s:
        return s
    s = s.replace(
        "func update_ammunition(magazin:int, reserve:int):",
        """func _ready():
	# DOOM LOCKDOWN weapon display
	var margin = $MarginContainer
	margin.offset_left = -230
	margin.offset_top = -126
	margin.offset_right = -28
	margin.offset_bottom = -28
	var box = $MarginContainer/VBoxContainer
	box.add_theme_constant_override("separation", 7)
	for item in [ammunition_label, grenade_label]:
		item.add_theme_font_size_override("font_size", 17)
		item.add_theme_color_override("font_color", Color(0.94, 0.94, 0.88, 1))
		item.add_theme_constant_override("outline_size", 2)
		item.add_theme_color_override("font_outline_color", Color(0.02, 0.03, 0.03, 1))

func update_ammunition(magazin:int, reserve:int):"""
    )
    s = s.replace('ammunition_label.set_text(str(magazin) + " / " + str(reserve))',
                  'ammunition_label.set_text("弹药  %02d / %02d" % [magazin, reserve])')
    s = s.replace('grenade_label.set_text("Grenades: " + str(amount))',
                  'grenade_label.set_text("手雷  × %02d" % amount)')
    return s

patch("src/hud/hud_weapon_info.gd", weapon_patch)

def crosshair_patch(s):
    if "DOOM LOCKDOWN reticle" in s:
        return s
    s = s.replace(
        "func _ready():\n\tglobal_position = get_viewport_rect().size / 2",
        """func _ready():
	# DOOM LOCKDOWN reticle
	global_position = get_viewport_rect().size / 2
	for segment in [top, left, down, right]:
		segment.default_color = Color(0.92, 0.91, 0.82, 0.94)
		segment.width = 2.2
		segment.antialiased = true"""
    )
    return s

patch("src/hud/crosshair.gd", crosshair_patch)
print("Applied DOOM LOCKDOWN intro and combat HUD polish")
