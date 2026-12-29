extends "res://tests/game_test.gd"
## Music and sounds (Task 21, 2026-12-27): which sound each event plays, the
## music of each scene, and the volumes. What it sounds like is checked by ear.


func _audio() -> Node:
	return tree.root.get_node("Audio")


func _sound(id: String) -> AudioStreamPlayer:
	return _audio().get_node(id)


func _silence() -> void:
	for id in _audio().SOUNDS:
		_audio().stop(id)


func _playing() -> Array:
	return _audio().SOUNDS.keys().filter(func(id): return _sound(id).playing)


func _expect(ids: Array, event: String) -> void:
	check(_playing() == ids, "%s: playing %s, expected %s" % [event, _playing(), ids])
	_silence()


func test_moves_and_buttons() -> void:
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	_silence()
	var dark = main.get_node("symbols/1")
	main._symbolSelected(dark)
	_expect([], "tap on a dark vessel")
	var lit = main.get_node("symbols/4")
	main._symbolSelected(lit)
	_expect(["selectVase"], "select")
	main._symbolSelected(lit)
	_expect(["selectVase"], "deselect")
	main._symbolSelected(lit)
	_silence()
	ui.get_node("HBoxContainer/deleteButton").pressed.emit()
	_expect(["deleteVase"], "put out")
	await main.get_node("timerPlay").timeout
	await tree.process_frame
	_expect(["selectVase", "deleteVase"], "solver's move")
	await main.get_node("timerSymbolsOff").timeout
	ui.get_node("settingButton").pressed.emit()
	_expect(["buttonsUI"], "settings button")
	ui.get_node("settingsPanel/box/items/closeButton").pressed.emit()
	_expect(["buttonsUI"], "close button")
	ui.get_node("HBoxContainer/resetButton").pressed.emit()
	_expect(["reset"], "reset button")


func test_end_sounds_and_music() -> void:
	var main = await load_main()
	await wait(_audio().MUSIC_FADE_S + 0.3)
	var music := _sound("music")
	check(music.playing and music.stream == _audio().GAME_MUSIC and music.stream.loop, "game music not looping")
	check(is_equal_approx(music.volume_db, -3.0), "game music at %.1f dB" % music.volume_db)
	var position := music.get_playback_position()
	_audio().play_music(_audio().GAME_MUSIC)
	await wait(0.2)
	check(music.get_playback_position() >= position, "asking for the same music restarted it")
	set_board(main, [[4], [], [], []])
	main.get_node("symbols/4").set_meta("selected", true)
	main._symbolsPlayerDelete(null)
	var heard := {}
	var music_after_gong := false
	var door: Node3D = main.get_node("temple/temple/templeDL")
	var sound_end := 0
	var door_end := 0
	var t0 := Time.get_ticks_msec()
	while tree.current_scene == main and Time.get_ticks_msec() - t0 < 18000:
		for id in _playing():
			if id == "victory" and not heard.has(id):
				check(not main.get_node("symbols/4").fatuo.visible, "the gong sounds before the last fire is out")
			heard[id] = true
		if heard.has("victory") and tree.current_scene == main and music.playing:
			music_after_gong = true
		if _sound("templeDoors").playing:
			sound_end = Time.get_ticks_msec()
		if heard.has("templeDoors") and not door.position.is_equal_approx(main.doorLopen):
			door_end = Time.get_ticks_msec()
		await tree.process_frame
	check(heard.has("playerWin") and heard.has("templeDoors") and not heard.has("playerLose"), "sounds of a win: %s" % [heard.keys()])
	var order := heard.keys()
	check(heard.has("victory") and order.find("victory") < order.find("playerWin"), "no gong before the Guardian: %s" % [order])
	check(absi(door_end - sound_end) < 200, "the doors stop %d ms after their sound" % (door_end - sound_end))
	check(not music_after_gong, "music still playing after the gong")
	await wait_for_scene("finalScene")
	await wait(_audio().MUSIC_FADE_S + 0.3)
	check(music.playing and music.stream == _audio().FINAL_MUSIC and music.stream.loop, "final music not looping")
	check(is_equal_approx(music.volume_db, -0.5), "final music at %.1f dB" % music.volume_db)
	main = await load_main()
	main._end_game("playerLose")
	await wait(1.3)
	check(_playing().has("playerLose"), "no laugh after a loss")
	main._reset()
	check(not _playing().has("playerLose"), "the laugh goes on after a reset")
	main._set_input_locked(false)
	# Android Back during a win goes straight back to the game.
	_audio().stop_music()
	_audio().play_music(_audio().GAME_MUSIC)
	await wait(0.2)
	check(music.playing and music.stream == _audio().GAME_MUSIC, "game music does not come back after stop_music()")


func test_volumes() -> void:
	var s := tree.root.get_node("Settings")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(s.path))
	s.load_settings()
	check(s.volumes == s.DEFAULT_VOLUMES, "default volumes %s" % s.volumes)
	var main = await load_main()
	var sliders: Node = main.get_node("CanvasLayer").get_child(0).get_node("settingsPanel/box/items/tabs/Settings/volumes")
	check(is_equal_approx(sliders.get_node("Music").value, 0.5), "music slider at %.2f" % sliders.get_node("Music").value)
	sliders.get_node("Music").value = 0.0
	sliders.get_node("Sounds").value = 0.5
	var music := AudioServer.get_bus_index("Music")
	var sounds := AudioServer.get_bus_index("Sounds")
	check(AudioServer.is_bus_mute(music) and not AudioServer.is_bus_mute(sounds), "0 is not off, or it mutes the other bus")
	check(absf(AudioServer.get_bus_volume_linear(sounds) - 0.5) < 0.01, "sounds slider does not reach the bus")
	s.volumes = {"Music": 1.0, "Sounds": 1.0}
	s.load_settings()  # read back from the file
	check(s.volumes["Music"] == 0.0 and is_equal_approx(s.volumes["Sounds"], 0.5), "volumes not saved: %s" % s.volumes)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(s.path))
	s.load_settings()
