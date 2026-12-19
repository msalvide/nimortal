extends "res://tests/game_test.gd"
## UI (Task 13; layout and button states updated Task 16): layout on wide screens, taps reach the vessels, final-scene video, exit/reset follow the input lock.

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
		check(not ui.get_node("settingButton").visible, "settingButton visible (D8: hidden until settings exist)")
		var cam: Camera3D = main.get_node("Camera3D")
		for v in main.get_node("symbols").get_children():
			var p := cam.unproject_position(v.global_position + Vector3(0, 0.3, 0))
			check(not col.grow(10.0).has_point(p) and not quit.grow(10.0).has_point(p), "%s: vessel %s under a button at %s" % [size, v.name, p])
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


func test_final_video_covers_screen() -> void:
	await load_main()
	scene_manager().go_to_finalScene()
	var final = await wait_for_scene("finalScene")
	for size in SIZES:
		await _resize(size)
		var r: Rect2 = final.get_node("videoFrame/VideoStreamPlayer").get_global_rect()
		check(r.position.x <= 0.5 and r.position.y <= 0.5 and r.end.x >= size.x - 0.5 and r.end.y >= size.y - 0.5,
				"%s: video rect %s does not cover the screen" % [size, r])
		var reset_row: Rect2 = final.get_node("CanvasLayer").get_child(0).get_node("HBoxContainer").get_global_rect()
		check(absf(reset_row.get_center().x - size.x / 2.0) < 1.0, "%s: final reset button not centred" % [size])
	await _resize(SIZES[0])


## Task 16 (2026-12-19): exit and reset are dark (disabled) exactly while taps are
## ignored: from the player's move until the solver's turn is over.
func test_exit_reset_follow_input_lock() -> void:
	var main = await load_main()
	set_board(main, [[1, 2, 3], [9, 10], [], []])
	check(not main.resetButton.disabled and not main.quitButton.disabled, "exit/reset disabled at the start of a game")
	main.get_node("symbols/1").set_meta("selected", true)
	var t0 := Time.get_ticks_msec() / 1000.0
	main._symbolsPlayerDelete(null)
	var mismatch := false
	var t_unlock := -1.0
	while Time.get_ticks_msec() / 1000.0 - t0 < 8.0:
		await tree.process_frame
		var locked := input_disabled()
		if main.resetButton.disabled != locked or main.quitButton.disabled != locked:
			mismatch = true
		if not locked:
			t_unlock = Time.get_ticks_msec() / 1000.0 - t0
			break
	check(not mismatch, "exit/reset enabled state differs from the input lock")
	check(t_unlock > 0, "input not enabled again within 8 s after the move")
	check(not main.resetButton.disabled and not main.quitButton.disabled, "exit/reset still disabled after the solver's turn")
