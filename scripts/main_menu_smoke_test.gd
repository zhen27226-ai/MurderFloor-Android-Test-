extends SceneTree

func _initialize() -> void:
	print("MAIN_MENU_SMOKE_STAGE: initialize")
	call_deferred("_run_main_menu_smoke_test")

func _run_main_menu_smoke_test() -> void:
	print("MAIN_MENU_SMOKE_STAGE: loading main.tscn")
	var packed: PackedScene = load("res://main.tscn") as PackedScene
	if packed == null:
		push_error("MAIN_MENU_SMOKE_FAIL: main.tscn could not be loaded")
		await _finish_smoke_test(1, null, null)
		return

	print("MAIN_MENU_SMOKE_STAGE: instantiating main scene")
	var main: Node = packed.instantiate()
	root.add_child(main)
	current_scene = main
	print("MAIN_MENU_SMOKE_STAGE: waiting for scene ready frames")
	await process_frame
	await process_frame
	print("MAIN_MENU_SMOKE_STAGE: waiting through previous intro duration")
	await create_timer(3.2).timeout
	print("MAIN_MENU_SMOKE_STAGE: inspecting menu after startup")

	var intro := main.get_node_or_null("UI/DoomLockdownIntro")
	if intro != null:
		push_error("MAIN_MENU_SMOKE_FAIL: startup overlay is still present after 3.2 seconds")
		await _finish_smoke_test(1, main, packed)
		return

	var layout := main.get_node_or_null("UI/MenuLayout") as Control
	if layout == null:
		push_error("MAIN_MENU_SMOKE_FAIL: UI/MenuLayout was not created")
		await _finish_smoke_test(1, main, packed)
		return
	if not layout.is_visible_in_tree():
		push_error("MAIN_MENU_SMOKE_FAIL: menu layout is not visible in the scene tree")
		await _finish_smoke_test(1, main, packed)
		return

	var content := layout.get("content") as Control
	if content == null:
		push_error("MAIN_MENU_SMOKE_FAIL: menu content was not attached")
		await _finish_smoke_test(1, main, packed)
		return

	var main_panel := content.get_node_or_null("Main") as Control
	var start_button := content.get_node_or_null("Main/VBoxContainer/BtnStart") as Button
	if main_panel == null or not main_panel.visible:
		push_error("MAIN_MENU_SMOKE_FAIL: main menu panel is missing or hidden")
		await _finish_smoke_test(1, main, packed)
		return
	if start_button == null or not start_button.is_visible_in_tree():
		push_error("MAIN_MENU_SMOKE_FAIL: start button is missing or hidden")
		await _finish_smoke_test(1, main, packed)
		return

	var backdrop := layout.get_node_or_null("Sector07DepthBackdrop")
	if backdrop == null:
		push_error("MAIN_MENU_SMOKE_FAIL: menu backdrop was not installed")
		await _finish_smoke_test(1, main, packed)
		return

	var viewport_rect := main.get_viewport().get_visible_rect()
	var menu_rect := layout.get_global_rect()
	var button_rect := start_button.get_global_rect()
	if menu_rect.size.x <= 0.0 or menu_rect.size.y <= 0.0 or not viewport_rect.intersects(menu_rect):
		push_error("MAIN_MENU_SMOKE_FAIL: menu layout has no visible area inside the viewport")
		await _finish_smoke_test(1, main, packed)
		return
	if button_rect.size.x <= 0.0 or button_rect.size.y <= 0.0 or not viewport_rect.intersects(button_rect):
		push_error("MAIN_MENU_SMOKE_FAIL: start button has no visible area inside the viewport")
		await _finish_smoke_test(1, main, packed)
		return

	print("MAIN_MENU_SMOKE_STAGE: menu and start button occupy the viewport after intro duration")
	print("MAIN_MENU_SMOKE_OK: intro overlay absent; layout, content, main panel, start button, and backdrop remain visible")
	await _finish_smoke_test(0, main, packed)

func _finish_smoke_test(exit_code: int, main_node: Node, packed_scene: PackedScene) -> void:
	# Explicitly detach and free the instantiated scene before SceneTree exits.
	# The previous smoke test called quit() while the full menu tree was alive,
	# producing ObjectDB and Resource warnings even though the checks passed.
	current_scene = null
	if is_instance_valid(main_node):
		if main_node.get_parent() != null:
			main_node.get_parent().remove_child(main_node)
		main_node.free()
	main_node = null
	packed_scene = null
	await process_frame
	await process_frame
	print("MAIN_MENU_SMOKE_STAGE: scene resources released")
	quit(exit_code)
