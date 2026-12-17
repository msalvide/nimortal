extends "res://tests/game_test.gd"
## Reset: from the final scene, doors, Guardian face (B7).


func _check_default_board(main: Node, label: String) -> void:
	check(main.symbolsForRows == [2, 3, 6, 7], "%s: counts %s, expected the default board" % [label, main.symbolsForRows])
	check(lit_ids(main).size() == 18, "%s: %d lit vessels, expected 18" % [label, lit_ids(main).size()])


func test_reset_from_final_scene() -> void:
	await load_main()
	scene_manager().go_to_finalScene()
	await wait_for_scene("finalScene")
	await wait(1.0)
	event_bus().Reset.emit()
	await tree.process_frame
	var main = await wait_for_scene("main")
	await wait(0.5)
	_check_default_board(main, "after reset from the final scene")
	check(not input_disabled(), "input disabled after returning to the game")


func test_reset_closes_doors() -> void:
	var main = await load_main()
	var dl: Node3D = main.get_node("temple/temple/templeDL")
	var dr: Node3D = main.get_node("temple/temple/templeDR")
	dl.position += Vector3(0, 0, 0.3)
	dr.position += Vector3(0, 0, -0.3)
	main._reset()
	await wait(1.5)
	check(dl.position.is_equal_approx(main.doorLOrigen), "left door not closed: %s" % dl.position)
	check(dr.position.is_equal_approx(main.doorROrigen), "right door not closed: %s" % dr.position)
	_check_default_board(main, "after _reset")


func test_reset_restores_guardian_face() -> void:
	var main = await load_main()
	var face: MeshInstance3D = main.get_node("guardian/nimGuardian")
	main._activeGuardianAnimation("playerWin")
	await wait(2.5)  # camera tween 1 s, then the animation runs
	var moved := 0.0
	for i in face.get_blend_shape_count():
		moved += absf(face.get_blend_shape_value(i))
	check(moved > 0.01, "the Guardian's face did not move during playerWin (test setup)")
	main._reset()
	await wait(0.2)
	var left := 0.0
	for i in face.get_blend_shape_count():
		left += absf(face.get_blend_shape_value(i))
	check(left < 0.001, "the Guardian's face is not neutral after reset (sum of blend shapes %.3f)" % left)
	check(face.rotation.is_zero_approx(), "the Guardian's head is still turned after reset: %s" % face.rotation)
	check(not guardian_player(main).is_playing(), "Guardian animation still playing after reset")
