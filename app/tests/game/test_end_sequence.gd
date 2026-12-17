extends "res://tests/game_test.gd"
## End of game: B22 (Guardian waits for the last fire), B5 (input locked during the sequence).


func test_win_sequence() -> void:
	var main = await load_main()
	set_board(main, [[4], [], [], []])
	var vase = main.get_node("symbols/4")
	var t_fire_out := [-1.0]
	vase.fire_out.connect(func(): t_fire_out[0] = Time.get_ticks_msec() / 1000.0)
	vase.set_meta("selected", true)
	var t0 := Time.get_ticks_msec() / 1000.0
	main._symbolsPlayerDelete(null)
	var t_anim := -1.0
	var unlocked_early := false
	while Time.get_ticks_msec() / 1000.0 - t0 < 18.0:
		await tree.process_frame
		var cs := tree.current_scene
		if cs != null and cs.name == "finalScene":
			break
		if cs == main and not input_disabled():
			unlocked_early = true
		if t_anim < 0 and cs == main and guardian_player(main).current_animation == "playerWin":
			t_anim = Time.get_ticks_msec() / 1000.0
	var final = await wait_for_scene("finalScene", 1.0)
	check(final != null, "final scene not reached within 18 s of the winning move")
	check(not unlocked_early, "input was enabled during the win sequence (B5)")
	check(t_fire_out[0] > 0, "the last fire never sent fire_out")
	check(t_anim > 0, "Guardian animation playerWin never started")
	check(t_anim >= t_fire_out[0], "Guardian started %.2f s before the last fire was out (B22)" % (t_fire_out[0] - t_anim))
	check(not input_disabled(), "input still disabled in the final scene")


func test_loss_sequence() -> void:
	var main = await load_main()
	set_board(main, [[4, 5], [], [], []])
	main.get_node("symbols/4").set_meta("selected", true)
	var t0 := Time.get_ticks_msec() / 1000.0
	main._symbolsPlayerDelete(null)
	var saw_lose := false
	var unlocked_during := false
	var t_unlock := -1.0
	while Time.get_ticks_msec() / 1000.0 - t0 < 12.0:
		await tree.process_frame
		var playing := guardian_player(main).current_animation == "playerLose"
		saw_lose = saw_lose or playing
		if not input_disabled():
			if playing or not saw_lose:
				unlocked_during = true
			else:
				t_unlock = Time.get_ticks_msec() / 1000.0 - t0
				break
	check(saw_lose, "Guardian animation playerLose never played")
	check(not unlocked_during, "input was enabled before playerLose ended (B5)")
	check(t_unlock > 0, "input not enabled again after playerLose")
	check(tree.current_scene == main, "scene changed after a loss")
	check(lit_ids(main).is_empty(), "vessels still lit after the solver's winning move")
	check(main.deleteButton.disabled, "delete button enabled after the game ended")
