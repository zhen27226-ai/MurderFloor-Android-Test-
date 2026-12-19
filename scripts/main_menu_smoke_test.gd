extends SceneTree

func _initialize() -> void:
	print("MAIN_MENU_SMOKE_STAGE: initialize")
	call_deferred("_run_main_menu_smoke_test")

func _run_main_menu_smoke_test() -> void:
	print("MAIN_MENU_SMOKE_STAGE: loading main.tscn")
	var packed := load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("MAIN_MENU_SMOKE_FAIL: main.tscn could not be loaded")
		quit(1)
		return

	print("MAIN_MENU_SMOKE_STAGE: instantiating main scene")
	var main := packed.instantiate()
	root.add_child(main)
	current_scene = main
	print("MAIN_MENU_SMOKE_STAGE: waiting for scene ready frames")
	await process_frame
	await process_frame
	print("MAIN_MENU_SMOKE_STAGE: inspecting menu nodes")

	var layout := main.get_node_or_null("UI/MenuLayout") as Control
	if layout == null:
		push_error("MAIN_MENU_SMOKE_FAIL: UI/MenuLayout was not created")
		quit(1)
		return
	if not layout.visible:
		push_error("MAIN_MENU_SMOKE_FAIL: menu layout is hidden")
		quit(1)
		return

	var content := layout.get("content") as Control
	if content == null:
		push_error("MAIN_MENU_SMOKE_FAIL: menu content was not attached")
		quit(1)
		return

	var main_panel := content.get_node_or_null("Main") as Control
	var start_button := content.get_node_or_null("Main/VBoxContainer/BtnStart") as Button
	if main_panel == null or not main_panel.visible:
		push_error("MAIN_MENU_SMOKE_FAIL: main menu panel is missing or hidden")
		quit(1)
		return
	if start_button == null or not start_button.visible:
		push_error("MAIN_MENU_SMOKE_FAIL: start button is missing or hidden")
		quit(1)
		return

	var backdrop := layout.get_node_or_null("Sector07DepthBackdrop")
	if backdrop == null:
		push_error("MAIN_MENU_SMOKE_FAIL: menu backdrop was not installed")
		quit(1)
		return

	print("MAIN_MENU_SMOKE_STAGE: all required menu nodes visible")
	print("MAIN_MENU_SMOKE_OK: layout, content, main panel, start button, and backdrop are present and visible")
	quit(0)
