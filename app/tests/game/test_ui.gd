extends "res://tests/game_test.gd"
## UI (Task 13; layout and button states updated Tasks 16 and 18): layout on wide screens, taps reach the vessels, final scene, exit/reset/settings follow the input lock, settings placeholder screen.

const SIZES := [Vector2i(1280, 720), Vector2i(1560, 720), Vector2i(1600, 720)]


func _resize(size: Vector2i) -> void:
	tree.root.size = size
	await tree.process_frame
	await tree.process_frame


func test_layout_on_wide_screens() -> void:
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	for size in SIZES:
		await _resize(size)
		var w := tree.root.get_visible_rect().size.x
		check(is_equal_approx(w, size.x), "%s: visible width %.0f (stretch aspect should be expand)" % [size, w])
		# Task 16 (2026-12-19): buttons in a column on the right, exit in the top-right corner
		var col: Rect2 = ui.get_node("HBoxContainer").get_global_rect()
		check(absf(col.end.x - (w - 50.0)) < 1.0, "%s: button column right edge %.1f, expected %.1f" % [size, col.end.x, w - 50.0])
		check(absf(col.get_center().y - 360.0) < 1.0, "%s: button column centre y %.1f, expected 360" % [size, col.get_center().y])
		var quit: Rect2 = ui.get_node("quitButton").get_global_rect()
		check(quit.position.is_equal_approx(Vector2(w - 125.0, 50.0)), "%s: quit button at %s" % [size, quit.position])
		check(quit.end.y < col.position.y - 50.0, "%s: quit button too close to the column (%s / %s)" % [size, quit, col])
		# Task 18 (2026-12-19): settings in the bottom-right corner, mirroring quit
		var sett: Rect2 = ui.get_node("settingButton").get_global_rect()
		check(ui.get_node("settingButton").visible, "%s: settings button hidden" % size)
		check(sett.position.is_equal_approx(Vector2(w - 125.0, 720.0 - 125.0)), "%s: settings button at %s" % [size, sett.position])
		check(sett.position.y > col.end.y + 50.0, "%s: settings button too close to the column (%s / %s)" % [size, sett, col])
		var cam: Camera3D = main.get_node("Camera3D")
		for v in main.get_node("symbols").get_children():
			var p := cam.unproject_position(v.global_position + Vector3(0, 0.3, 0))
			check(not col.grow(10.0).has_point(p) and not quit.grow(10.0).has_point(p) and not sett.grow(10.0).has_point(p), "%s: vessel %s under a button at %s" % [size, v.name, p])
			check(p.x > 0 and p.x < w and p.y > 0 and p.y < 720, "%s: vessel %s off screen at %s" % [size, v.name, p])
	await _resize(SIZES[0])


func test_tap_reaches_vessel() -> void:
	var main = await load_main()
	var cam: Camera3D = main.get_node("Camera3D")
	var vase: Node3D = main.get_node("symbols/4")
	var p := cam.unproject_position(vase.global_position + Vector3(0, 0.3, 0))
	for pressed in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = pressed
		e.position = p
		e.global_position = p
		tree.root.push_input(e)
		await tree.physics_frame
		await tree.process_frame
	await wait(0.2)
	check(vase.get_meta("selected", false), "a tap on vessel 4 at %s did not select it (UI may be swallowing taps)" % p)
	check(not main.deleteButton.disabled, "delete button not enabled after selecting a vessel")


## Task 24 (2026-12-25): 3D final scene instead of the video.
func test_final_scene_layout() -> void:
	await load_main()
	scene_manager().go_to_finalScene()
	var final = await wait_for_scene("finalScene")
	check(tree.root.get_camera_3d() == final.get_node("world/Camera3D"), "the final scene's camera is not the current one")
	for part in ["cave", "props", "statues", "light", "sparkles"]:
		var node: MeshInstance3D = final.get_node("world/" + part)
		check(node.mesh != null and node.mesh.get_faces().size() > 0, "final scene: %s has no mesh" % part)
	for size in SIZES:
		await _resize(size)
		var reset_row: Rect2 = final.get_node("CanvasLayer").get_child(0).get_node("HBoxContainer").get_global_rect()
		check(absf(reset_row.get_center().x - size.x / 2.0) < 1.0, "%s: final reset button not centred" % [size])
	await _resize(SIZES[0])


## Task 16 (2026-12-19): exit and reset are dark (disabled) exactly while taps are
## ignored: from the player's move until the solver's turn is over.
func test_exit_reset_follow_input_lock() -> void:
	var main = await load_main()
	set_board(main, [[1, 2, 3], [9, 10], [], []])
	check(not main.resetButton.disabled and not main.quitButton.disabled and not main.settingButton.disabled, "exit/reset/settings disabled at the start of a game")
	main.get_node("symbols/1").set_meta("selected", true)
	var t0 := Time.get_ticks_msec() / 1000.0
	main._symbolsPlayerDelete(null)
	var mismatch := false
	var t_unlock := -1.0
	while Time.get_ticks_msec() / 1000.0 - t0 < 8.0:
		await tree.process_frame
		var locked := input_disabled()
		if main.resetButton.disabled != locked or main.quitButton.disabled != locked or main.settingButton.disabled != locked:
			mismatch = true
		if not locked:
			t_unlock = Time.get_ticks_msec() / 1000.0 - t0
			break
	check(not mismatch, "exit/reset/settings enabled state differs from the input lock")
	check(t_unlock > 0, "input not enabled again within 8 s after the move")
	check(not main.resetButton.disabled and not main.quitButton.disabled and not main.settingButton.disabled, "exit/reset/settings still disabled after the solver's turn")


## Task 18 (2026-12-19): the settings placeholder opens, takes the taps meant
## for the game while open, and closes again.
func _tap(p: Vector2) -> void:
	for pressed in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = pressed
		e.position = p
		e.global_position = p
		tree.root.push_input(e)
		await tree.physics_frame
		await tree.process_frame


func test_settings_placeholder() -> void:
	await _resize(SIZES[0])   # run alone, the headless window is 64 x 64
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	var panel: Control = ui.get_node("settingsPanel")
	var cam: Camera3D = main.get_node("Camera3D")
	# a lit vessel not under a button or the tab bar of the window (Task 20: the
	# window now covers most of the board, so the vessel may be under the box
	# itself; dimmed background or box, either must take the tap)
	ui._on_setting_button_pressed()   # laid out only while shown
	await tree.process_frame
	await tree.process_frame
	var avoid: Array[Rect2] = []
	for n in panel.find_children("*", "BaseButton", true, false):
		if (n as Control).is_visible_in_tree():
			avoid.append((n as Control).get_global_rect().grow(10.0))
	for n in panel.find_children("*", "Slider", true, false):
		avoid.append((n as Control).get_global_rect().grow(10.0))
	avoid.append(ui.get_node("settingsPanel/box/items/tabs").get_tab_bar().get_global_rect().grow(10.0))
	ui._on_close_settings_pressed()
	var vase: Node3D = null
	var p := Vector2.ZERO
	for v in main.get_node("symbols").get_children():
		var q := cam.unproject_position(v.global_position + Vector3(0, 0.3, 0))
		if v.is_lit() and q.x > 100 and q.x < 1000 and not avoid.any(func(r: Rect2): return r.has_point(q)):
			vase = v
			p = q
			break
	check(vase != null, "no lit vessel clear of the settings window's buttons")
	if vase == null:
		return
	check(not panel.visible, "settings screen open at the start")
	# control: with the screen closed a tap selects the vessel, a second one deselects it
	await _tap(p)
	await wait(0.2)
	check(vase.get_meta("selected", false), "control tap on vessel %s at %s did not select it" % [vase.name, p])
	await _tap(p)
	await wait(0.2)
	await _tap(ui.get_node("settingButton").get_global_rect().get_center())
	check(panel.visible, "settings screen not opened by the settings button")
	await _tap(p)
	await wait(0.2)
	check(not vase.get_meta("selected", false), "a tap reached vessel %s through the settings screen" % vase.name)
	await _tap(ui.get_node("settingsPanel/box/items/closeButton").get_global_rect().get_center())
	check(not panel.visible, "settings screen not closed by Close")
	await _tap(p)
	await wait(0.2)
	check(vase.get_meta("selected", false), "a tap on vessel %s did not select it after closing the settings screen" % vase.name)


## Task 18 (2026-12-19, user option A): Android Back closes the settings screen
## first; with nothing open it falls through to quitting (not called here).
func test_back_closes_settings() -> void:
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	var panel: Control = ui.get_node("settingsPanel")
	check(not scene_manager().close_open_screen(), "Back would close a screen although none is open")
	panel.visible = true
	check(scene_manager().close_open_screen(), "Back did not find the open settings screen")
	check(not panel.visible, "settings screen still open after Back")
	check(tree.current_scene == main, "Back left the game scene")
