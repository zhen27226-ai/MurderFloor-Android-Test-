import pathlib, sys

root = pathlib.Path(sys.argv[1])

# Add a reliable in-game settings entry to the existing pause menu.
menu = root / "src/ui/menu_content.gd"
s = menu.read_text(encoding="utf-8")
if "func _ensure_settings_buttons()" in s and "InGame/VBoxContainer/BtnSettings" in s:
    s = s.replace(
        'for path in ["Main/VBoxContainer/BtnSettings", "InGame/VBoxContainer/BtnSettings"]:',
        'for path in ["Main/VBoxContainer/BtnSettings", "InGame/VBoxContainer/BtnSettings"]:'
    )
    marker = '\tfor path in ["Main/VBoxContainer/BtnSettings", "InGame/VBoxContainer/BtnSettings"]:\n'
    if marker in s and 'var ingame_box := get_node_or_null("InGame/VBoxContainer")' not in s:
        s = s.replace(marker, marker + '''\tvar ingame_box := get_node_or_null("InGame/VBoxContainer") as VBoxContainer
\tif ingame_box and ingame_box.get_node_or_null("BtnSettings") == null:
\t\tvar settings_button := Button.new()
\t\tsettings_button.name = "BtnSettings"
\t\tsettings_button.text = "系统设置"
\t\tsettings_button.custom_minimum_size = Vector2(0, 64)
\t\tsettings_button.pressed.connect(_open_settings)
\t\tingame_box.add_child(settings_button)
''', 1)
# Make the settings window adapt to landscape phones instead of forcing 860x584.
s = s.replace('''\tpanel.set_anchors_preset(Control.PRESET_CENTER)
\tpanel.position = Vector2(-430, -292)
\tpanel.custom_minimum_size = Vector2(860, 584)''','''\tpanel.set_anchors_preset(Control.PRESET_CENTER)
\tvar viewport_size := get_viewport().get_visible_rect().size
\tvar panel_size := Vector2(minf(860.0, viewport_size.x - 36.0), minf(584.0, viewport_size.y - 28.0))
\tpanel.position = -panel_size * 0.5
\tpanel.custom_minimum_size = panel_size
\tpanel.size = panel_size''')
# Keep content usable on short landscape screens.
s = s.replace('outer.add_theme_constant_override("margin_top", 24)','outer.add_theme_constant_override("margin_top", 12)')
s = s.replace('outer.add_theme_constant_override("margin_bottom", 24)','outer.add_theme_constant_override("margin_bottom", 12)')
s = s.replace('outer.add_theme_constant_override("margin_left", 30)','outer.add_theme_constant_override("margin_left", 18)')
s = s.replace('outer.add_theme_constant_override("margin_right", 30)','outer.add_theme_constant_override("margin_right", 18)')
s = s.replace('title.add_theme_font_size_override("font_size", 30)','title.add_theme_font_size_override("font_size", 24)')
s = s.replace('content.add_theme_constant_override("separation", 14)','content.add_theme_constant_override("separation", 8)')
# Make the overlay respond to rotation/resizing while open.
if 'overlay.resized.connect' not in s:
    s = s.replace('\toverlay.add_child(panel)\n', '''\toverlay.add_child(panel)
\toverlay.resized.connect(func():
\t\tvar size := Vector2(minf(860.0, overlay.size.x - 36.0), minf(584.0, overlay.size.y - 28.0))
\t\tpanel.position = -size * 0.5
\t\tpanel.custom_minimum_size = size
\t\tpanel.size = size
\t)
''', 1)
# Add real rendering quality selection to the settings panel.
if '画质等级' not in s:
    s = s.replace('''\t_add_settings_slider(rows, "主音量", "游戏整体音量", 0.0, 1.0, 0.01, Settings.master_volume, "%", _set_master_volume)''','''\t_add_settings_slider(rows, "主音量", "游戏整体音量", 0.0, 1.0, 0.01, Settings.master_volume, "%", _set_master_volume)
\t_add_settings_section(rows, "03  /  图像质量", "RENDER QUALITY")
\tvar quality_row := HBoxContainer.new()
\tvar quality_label := Label.new()
\tquality_label.text = "画质等级"
\tquality_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
\tquality_row.add_child(quality_label)
\tvar quality := OptionButton.new()
\tquality.add_item("低", 0)
\tquality.add_item("中", 1)
\tquality.add_item("高", 2)
\tquality.add_item("超高", 3)
\tquality.select(clampi(Settings.graphics_quality, 0, 3))
\tquality.item_selected.connect(_set_graphics_quality)
\tquality_row.add_child(quality)
\trows.add_child(quality_row)''')
    s += '''

func _set_graphics_quality(index: int) -> void:
\tSettings.graphics_quality = clampi(index, 0, 3)
\tSettings.apply_graphics()
\tSettings.save_settings()
'''
menu.write_text(s, encoding="utf-8")

# Add persistent quality state and a real viewport MSAA mapping.
settings = root / "src/globals/settings.gd"
t = settings.read_text(encoding="utf-8")
if "var graphics_quality" not in t:
    t = t.replace('var control_scale: float = 1.0', 'var control_scale: float = 1.0\nvar graphics_quality: int = 2')
    t = t.replace('control_scale = float(config.get_value("interface", "control_scale", control_scale))', 'control_scale = float(config.get_value("interface", "control_scale", control_scale))\n\t\tgraphics_quality = int(config.get_value("graphics", "quality", graphics_quality))')
    t = t.replace('config.set_value("interface", "control_scale", control_scale)', 'config.set_value("interface", "control_scale", control_scale)\n\tconfig.set_value("graphics", "quality", graphics_quality)')
    t = t.replace('\t_apply_audio()\n\nfunc save_settings()', '\t_apply_audio()\n\tapply_graphics()\n\nfunc save_settings()', 1)
    t += '''

func apply_graphics() -> void:
\tvar viewport := get_tree().root.get_viewport()
\tmatch clampi(graphics_quality, 0, 3):
\t\t0:
\t\t\tviewport.msaa_3d = Viewport.MSAA_DISABLED
\t\t\tviewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
\t\t1:
\t\t\tviewport.msaa_3d = Viewport.MSAA_2X
\t\t\tviewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
\t\t2:
\t\t\tviewport.msaa_3d = Viewport.MSAA_4X
\t\t\tviewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
\t\t3:
\t\t\tviewport.msaa_3d = Viewport.MSAA_8X
\t\t\tviewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
'''
settings.write_text(t, encoding="utf-8")

print("Installed responsive in-game settings, pause-menu entry and graphics quality control")
