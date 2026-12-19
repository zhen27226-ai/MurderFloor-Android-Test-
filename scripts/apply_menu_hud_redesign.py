import pathlib, re, sys
root=pathlib.Path(sys.argv[1])

# Add a real SFX bus and persist its independent level.
settings=root/"src/globals/settings.gd"
s=settings.read_text(encoding="utf-8")
if "var sfx_volume" not in s:
 s=s.replace("var master_volume: float = 0.85","var master_volume: float = 0.85\nvar sfx_volume: float = 0.80")
 s=s.replace('master_volume = float(config.get_value("audio", "master_volume", master_volume))','master_volume = float(config.get_value("audio", "master_volume", master_volume))\n\t\tsfx_volume = float(config.get_value("audio", "sfx_volume", sfx_volume))')
 s=s.replace('config.set_value("audio", "master_volume", master_volume)','config.set_value("audio", "master_volume", master_volume)\n\tconfig.set_value("audio", "sfx_volume", sfx_volume)')
 s=s.replace('\t_apply_audio()\n\nfunc save_settings()', '\t_ensure_sfx_bus()\n\t_apply_audio()\n\nfunc save_settings()',1)
 s=s.replace('\t_apply_audio()\n\nfunc _apply_audio()', '\t_ensure_sfx_bus()\n\t_apply_audio()\n\nfunc _ensure_sfx_bus() -> void:\n\tvar index := AudioServer.get_bus_index("SFX")\n\tif index < 0:\n\t\tindex = AudioServer.bus_count\n\t\tAudioServer.add_bus(index)\n\t\tAudioServer.set_bus_name(index, "SFX")\n\t\tAudioServer.set_bus_send(index, "Master")\n\nfunc _apply_audio()',1)
 s=s.replace('\t\tAudioServer.set_bus_mute(master, master_volume <= 0.001)','\t\tAudioServer.set_bus_mute(master, master_volume <= 0.001)\n\tvar sfx := AudioServer.get_bus_index("SFX")\n\tif sfx >= 0:\n\t\tAudioServer.set_bus_volume_db(sfx, linear_to_db(maxf(sfx_volume, 0.0001)))\n\t\tAudioServer.set_bus_mute(sfx, sfx_volume <= 0.001)')
s=s.replace("AudioServer.set_bus_volume_linear(master, clampf(master_volume, 0.0, 1.0))", "AudioServer.set_bus_volume_db(master, linear_to_db(maxf(master_volume, 0.0001)))")
settings.write_text(s,encoding="utf-8")

# Route scene-authored sound players to the independent SFX bus.
for scene in root.rglob("*.tscn"):
 lines=scene.read_text(encoding="utf-8").splitlines()
 out=[]
 i=0
 changed=False
 while i < len(lines):
  line=lines[i]
  out.append(line)
  if line.startswith("[node ") and 'type="AudioStreamPlayer' in line:
   j=i+1
   while j < len(lines) and not lines[j].startswith("[node "):
    j+=1
   block=lines[i+1:j]
   if not any(x.startswith("bus =") for x in block):
    out.append('bus = "SFX"')
    changed=True
  i+=1
 if changed:
  scene.write_text("\n".join(out)+"\n",encoding="utf-8")

# Replace the centered opaque slab with a full-bleed layered command-screen layout.
layout=root/"src/ui/menu_layout.gd"
l=layout.read_text(encoding="utf-8")
if "func _apply_full_bleed_command_layout()" not in l:
 l=l.replace("\t_build_doom_lockdown_backdrop()","\t_build_doom_lockdown_backdrop()\n\t_apply_full_bleed_command_layout()",1)
 l += '''

func _apply_full_bleed_command_layout() -> void:
	var viewport := get_viewport_rect().size
	var hbox := get_node_or_null("HBoxContainer") as HBoxContainer
	if hbox:
		hbox.offset_top = 18.0
		hbox.offset_bottom = -18.0
		var left_spacer := hbox.get_node_or_null("Spacer") as Control
		var right_spacer := hbox.get_node_or_null("Spacer2") as Control
		var panel := hbox.get_node_or_null("MenuPanel") as PanelContainer
		if left_spacer:
			left_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			left_spacer.size_flags_stretch_ratio = 1.30
		if right_spacer:
			right_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			right_spacer.size_flags_stretch_ratio = 0.06
		if panel:
			panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			panel.size_flags_stretch_ratio = 1.0
			panel.custom_minimum_size = Vector2(420, 0)
			var transparent := StyleBoxFlat.new()
			transparent.bg_color = Color(0.018, 0.028, 0.031, 0.36)
			transparent.border_color = Color(0.35, 0.44, 0.41, 0.50)
			transparent.set_border_width_all(1)
			transparent.border_width_left = 2
			transparent.set_corner_radius_all(3)
			panel.add_theme_stylebox_override("panel", transparent)
	var logo := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/Logo") as TextureRect
	if logo:
		logo.custom_minimum_size = Vector2(0, minf(112.0, viewport.y * 0.22))
		logo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var buttons := get_node_or_null("HBoxContainer/MenuPanel/MarginContainer/VBoxContainer/MainContent")
	if buttons:
		buttons.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for node in find_children("*", "Button", true, false):
		var button := node as Button
		if button.has_meta("sector07_feedback_bound"):
			continue
		button.set_meta("sector07_feedback_bound", true)
		button.custom_minimum_size.y = maxf(58.0, viewport.y * 0.105)
		button.add_theme_font_size_override("font_size", int(clampf(viewport.y * 0.045, 20.0, 29.0)))
		button.mouse_filter = Control.MOUSE_FILTER_STOP
		button.focus_mode = Control.FOCUS_NONE
		if not button.mouse_entered.is_connected(_menu_hover_feedback.bind(button)):
			button.mouse_entered.connect(_menu_hover_feedback.bind(button))
		if not button.button_down.is_connected(_menu_press_feedback.bind(button)):
			button.button_down.connect(_menu_press_feedback.bind(button))

func _menu_hover_feedback(button: Button) -> void:
	if not is_instance_valid(button):
		return
	var tween := create_tween()
	tween.tween_property(button, "scale", Vector2(1.025, 1.025), 0.10)

func _menu_press_feedback(button: Button) -> void:
	if not is_instance_valid(button):
		return
	var tween := create_tween()
	tween.tween_property(button, "scale", Vector2(0.985, 0.985), 0.06)
	tween.tween_property(button, "scale", Vector2.ONE, 0.10)
	_play_menu_tick()

func _play_menu_tick() -> void:
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = 22050
	var samples := PackedByteArray()
	var count := 1323
	samples.resize(count * 2)
	for i in range(count):
		var envelope := 1.0 - float(i) / float(count)
		var sample := int(sin(TAU * 520.0 * float(i) / 22050.0) * envelope * 4200.0)
		samples[i * 2] = sample & 255
		samples[i * 2 + 1] = (sample >> 8) & 255
	wav.data = samples
	var player := AudioStreamPlayer.new()
	player.stream = wav
	add_child(player)
	player.finished.connect(player.queue_free)
	player.play()
'''
# Ensure the newly authored responsive layout and backdrop are actually installed at startup.
ready_anchor = "func _ready() -> void:\n\t_apply_doom_lockdown_frame()"
ready_calls = "func _ready() -> void:\n\t_apply_doom_lockdown_frame()\n\t_apply_full_bleed_command_layout()\n\t_install_sector07_backdrop()"
if ready_anchor in l:
    l = l.replace(ready_anchor, ready_calls, 1)
elif ready_calls not in l:
    raise RuntimeError("apply_menu_hud_redesign: menu _ready startup anchor not found")

layout.write_text(l,encoding="utf-8")

# Install a full-bleed vector city backdrop with depth planes, haze, scan lines and moving sweep.
assets=root/"assets/textures"; assets.mkdir(parents=True,exist_ok=True)
svg=assets/"sector07_menu_backdrop.svg"
svg.write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#111c20"/><stop offset=".55" stop-color="#263238"/><stop offset="1" stop-color="#080d10"/></linearGradient><linearGradient id="haze" x2="0" y2="1"><stop stop-color="#9a5540" stop-opacity=".08"/><stop offset="1" stop-color="#0b1113" stop-opacity=".78"/></linearGradient><linearGradient id="vignette"><stop stop-color="#05090b" stop-opacity=".78"/><stop offset=".52" stop-color="#05090b" stop-opacity=".06"/><stop offset="1" stop-color="#05090b" stop-opacity=".8"/></linearGradient><filter id="blur"><feGaussianBlur stdDeviation="22"/></filter></defs><rect width="1920" height="1080" fill="url(#sky)"/><circle cx="770" cy="490" r="280" fill="#a34c36" opacity=".13" filter="url(#blur)"/><path d="M0 640 110 590 180 620 270 470 350 520 440 390 520 450 620 330 700 390 790 510 870 440 970 570 1070 490 1160 550 1260 390 1360 460 1450 350 1540 430 1640 300 1740 390 1830 330 1920 410V1080H0Z" fill="#182428" opacity=".8"/><path d="M0 720 120 680V470h100v210l75-45V540h130v190l80-30V410h145v350l90-40V520h115v240l90-60V430h160v340l100-35V500h135v260l110-55V390h150v360l100-50V520h120v560H0Z" fill="#0d1519"/><g fill="#263438" opacity=".72"><path d="M150 470h60v210h-60zM430 410h96v340h-96zM810 520h86v220h-86zM1120 440h110v310h-110zM1490 390h115v360h-115zM1740 520h80v250h-80z"/></g><g fill="#d06b4e" opacity=".5"><rect x="457" y="468" width="12" height="22"/><rect x="490" y="468" width="12" height="22"/><rect x="1145" y="500" width="13" height="23"/><rect x="1180" y="500" width="13" height="23"/><rect x="1520" y="455" width="14" height="24"/><rect x="1560" y="455" width="14" height="24"/></g><path d="M0 810Q430 710 840 820T1920 790V1080H0Z" fill="#080e11" opacity=".92"/><rect width="1920" height="1080" fill="url(#haze)"/><rect width="1920" height="1080" fill="url(#vignette)"/><path d="M0 930H1920" stroke="#8b342b" stroke-opacity=".28" stroke-width="2"/><g stroke="#9ba9a4" stroke-opacity=".07" stroke-width="1"><path d="M0 180H1920M0 360H1920M0 540H1920M0 720H1920M0 900H1920"/></g><g fill="#c6d0c9" opacity=".05"><path d="M0 0h1920v3H0zM0 1077h1920v3H0z"/></g></svg>''',encoding="utf-8")
# Inject the backdrop and scanline layer behind the live menu controls.
if "_install_sector07_backdrop()" not in l:
 l=l.replace("\t_apply_full_bleed_command_layout()","\t_apply_full_bleed_command_layout()\n\t_install_sector07_backdrop()",1)
 l += '''

func _install_sector07_backdrop() -> void:
	var original_background := get_node_or_null("TitleBackground") as TextureRect
	if original_background:
		original_background.hide()
	var image := TextureRect.new()
	image.name = "Sector07DepthBackdrop"
	var art_path := "res://assets/textures/sector07_menu_backdrop.png"
	if not ResourceLoader.exists(art_path):
		art_path = "res://assets/textures/sector07_menu_backdrop.svg"
	image.texture = load(art_path)
	image.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(image)
	move_child(image, 0)
	var shade := ColorRect.new()
	shade.name = "Sector07Atmosphere"
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(0.015, 0.025, 0.029, 0.30)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	move_child(shade, 1)
	var scan := Control.new()
	scan.name = "Sector07Scanlines"
	scan.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scan.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(scan)
	move_child(scan, 2)
	for y in range(0, 1080, 8):
		var line := ColorRect.new()
		line.position = Vector2(0, y)
		line.size = Vector2(1920, 1)
		line.color = Color(0.65, 0.78, 0.75, 0.035)
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		scan.add_child(line)
	var sweep := ColorRect.new()
	sweep.name = "ScanSweep"
	sweep.anchor_left = 0.0
	sweep.anchor_right = 1.0
	sweep.anchor_top = 0.0
	sweep.anchor_bottom = 0.0
	sweep.offset_bottom = 2
	sweep.color = Color(0.80, 0.20, 0.15, 0.22)
	scan.add_child(sweep)
	var tween := create_tween().set_loops()
	tween.tween_property(sweep, "position:y", 1070.0, 7.0).from(-4.0)
'''
layout.write_text(l,encoding="utf-8")

# Add safe, wave-token-based restart and clean return-to-menu methods to the main scene.
main=root/"src/main.gd"
m=main.read_text(encoding="utf-8")
if "func restart_current_wave()" not in m:
 m=m.replace("var _wave_finished = true","var _wave_finished = true\nvar _wave_generation: int = 0",1)
 m=m.replace("func start_next_wave():\n\tGameManager.hud.notification.notify", "func start_next_wave():\n\t_wave_generation += 1\n\tGameManager.hud.notification.notify",1)
 m=m.replace('get_tree().create_timer(5.0).timeout.connect(interval_spawn)','get_tree().create_timer(5.0).timeout.connect(interval_spawn.bind(_wave_generation))',1)
 m=m.replace('func interval_spawn():\n\tif _wave_finished:', 'func interval_spawn(generation: int = -1):\n\tif generation != -1 and generation != _wave_generation:\n\t\treturn\n\tif _wave_finished:',1)
 m=m.replace('get_tree().create_timer(random_interval, false).timeout.connect(interval_spawn)','get_tree().create_timer(random_interval, false).timeout.connect(interval_spawn.bind(_wave_generation))',1)
 # Tag dynamically spawned enemies so restart only removes current-wave actors.
 m=m.replace('var zombie = zombie_head_scene.instantiate()','var zombie = zombie_head_scene.instantiate()\n\tzombie.add_to_group("wave_enemy")',1)
 m=m.replace('zombie = zombie_normal_scene.instantiate()', 'zombie = zombie_normal_scene.instantiate()\n\t\tzombie.add_to_group("wave_enemy")',1)
 m=m.replace('zombie = zombie_fast_scene.instantiate()', 'zombie = zombie_fast_scene.instantiate()\n\t\tzombie.add_to_group("wave_enemy")',1)
 m=m.replace('zombie = zombie_lightheaded_scene.instantiate()', 'zombie = zombie_lightheaded_scene.instantiate()\n\t\tzombie.add_to_group("wave_enemy")',1)
 m += '''

func restart_current_wave() -> void:
	if _current_wave < 0 or _current_wave >= waves.size() or GameManager.world == null:
		return
	_wave_generation += 1
	_wave_finished = true
	for enemy in get_tree().get_nodes_in_group("wave_enemy"):
		if is_instance_valid(enemy): enemy.queue_free()
	_active_enemies = 0
	_enemies_killed_in_wave = 0
	_wave_finished = false
	if is_instance_valid(player_fps):
		player_fps.global_transform = GameManager.world.get_random_player_spawn()
	for i in range(waves[_current_wave].initial_number_of_zombies):
		spawn_zombie()
	get_tree().create_timer(5.0, false).timeout.connect(interval_spawn.bind(_wave_generation))
	update_wave_info()
	if GameManager.hud.notification:
		GameManager.hud.notification.notify("本波重新开始")

func return_to_main_menu() -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	_wave_finished = true
	_wave_generation += 1
	for child in world.get_children():
		child.queue_free()
	for child in hud.get_children():
		child.queue_free()
	GameManager.world = null
	GameManager.game_status = GameManager.GameStatus.NONE
	active_player = null
	player_fps = null
	player_flying = null
	if GameManager.menu and GameManager.menu.content:
		GameManager.menu.content.switchToPanelNamed("Main")
		GameManager.menu.show()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
'''
main.write_text(m,encoding="utf-8")

# Install the pause overlay source from repository scripts.
pause_source=pathlib.Path(__file__).with_name("pause_overlay.gd")
(root/"src/ui/pause_overlay.gd").write_text(pause_source.read_text(encoding="utf-8"),encoding="utf-8")

# Ensure the mobile HUD mounts the pause overlay and action zone hint.
hud=root/"src/ui/mobile_touch_hud.gd"
h= hud.read_text(encoding="utf-8")
if 'preload("res://src/ui/pause_overlay.gd")' not in h:
 h=h.replace('\t_add_pause_button()','\t_add_pause_button()\n\t_add_touch_zone_hints()\n\tvar pause_layer := preload("res://src/ui/pause_overlay.gd").new()\n\tpause_layer.name = "PauseOverlay"\n\tadd_child(pause_layer)',1)
 h=h.replace('''\t\tbutton.pressed.connect(func():
\t\t\tif GameManager.game_status == GameManager.GameStatus.RUNNING:
\t\t\t\tGameManager.toggle_pause()
\t\t)''','''\t\tbutton.pressed.connect(func():
\t\t\tvar overlay := get_node_or_null("PauseOverlay")
\t\t\tif overlay: overlay.open_pause()
\t\t)''',1)
 h += '''

func _add_touch_zone_hints() -> void:
	var hint := Label.new()
	hint.text = "左侧按住并拖动：移动     ·     右侧滑动：转动视角"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hint.anchor_left = 0.5
	hint.anchor_right = 0.5
	hint.offset_left = -250
	hint.offset_right = 250
	hint.offset_top = 18
	hint.offset_bottom = 48
	hint.add_theme_font_size_override("font_size", 13)
	hint.add_theme_color_override("font_color", Color(0.88, 0.92, 0.88, 0.78))
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(hint)
	get_tree().create_timer(6.0).timeout.connect(func():
		if is_instance_valid(hint):
			var fade := create_tween()
			fade.tween_property(hint, "modulate:a", 0.0, 0.7)
			fade.tween_callback(hint.queue_free)
	)
'''
 hud.write_text(h,encoding="utf-8")
print("Applied full-bleed command menu, scanline backdrop, independent pause/settings UI, SFX routing and wave restart")
