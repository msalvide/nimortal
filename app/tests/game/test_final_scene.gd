extends "res://tests/game_test.gd"
## Final scene (Task 24): the camera goes towards the fountain (at the origin),
## then the reset button appears.


func test_camera_move_and_reset_button() -> void:
	scene_manager().go_to_finalScene()
	await tree.process_frame
	var final = await wait_for_scene("finalScene")
	var camera: Camera3D = final.get_node("world/Camera3D")
	var first := camera.position.z
	var last := first
	var t0 := Time.get_ticks_msec()
	var shown_at := -1.0
	while (Time.get_ticks_msec() - t0) / 1000.0 < 12.0:
		await tree.process_frame
		check(camera.position.z <= last + 0.0001, "the camera moved away from the fountain")
		last = camera.position.z
		if final.resetButton.visible:
			shown_at = (Time.get_ticks_msec() - t0) / 1000.0
			break
	check(first > 5.8, "the camera did not start at the far end (z = %.2f)" % first)
	check(is_equal_approx(last, 5.40), "the camera did not stop at the near end (z = %.2f)" % last)
	check(shown_at > 7.0 and shown_at < 9.5, "reset button shown after %.1f s, expected about 8 s" % shown_at)
	final.resetButton.pressed.emit()
	await tree.process_frame
	check(await wait_for_scene("main") != null, "the reset button did not go back to the game")
