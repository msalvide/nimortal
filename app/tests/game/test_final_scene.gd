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
	check(first > 4.4, "the camera did not start at the far end (z = %.2f)" % first)
	check(is_equal_approx(last, 4.05), "the camera did not stop at the near end (z = %.2f)" % last)
	check(shown_at > 7.0 and shown_at < 9.5, "reset button shown after %.1f s, expected about 8 s" % shown_at)
	final.resetButton.pressed.emit()
	await tree.process_frame
	check(await wait_for_scene("main") != null, "the reset button did not go back to the game")


## The colour controls (scripts/finalSceneLook.gd) reach the materials.
func test_colour_controls() -> void:
	scene_manager().go_to_finalScene()
	await tree.process_frame
	var final = await wait_for_scene("finalScene")
	var world: Node3D = final.get_node("world")
	var cave: ShaderMaterial = world.get_node("cave").material_override
	var glow: ShaderMaterial = world.get_node("light").material_override
	check(cave.get_shader_parameter("tint").is_equal_approx(Vector3.ONE), "the default look changes the baked picture: %s" % cave.get_shader_parameter("tint"))
	world.scene_brightness = 0.5
	check(cave.get_shader_parameter("tint").is_equal_approx(Vector3.ONE * 0.5), "scene_brightness does not reach the cave")
	world.light_colour = Color(1, 0, 0)
	check(glow.get_shader_parameter("light_colour").is_equal_approx(Vector3(1, 0, 0)), "light_colour does not reach the fountain")
	check(cave.get_shader_parameter("tint").z < 0.001, "light_colour does not reach the cave")
	world.light_colour = world.BAKED_LIGHT
	world.scene_brightness = 1.0


## Camera, lens and picture values must be those of the last bake
## (Blender/final_scene_bake/projector.json, outside the app folder).
func test_values_match_the_bake() -> void:
	var path := ProjectSettings.globalize_path("res://").path_join("../Blender/final_scene_bake/projector.json")
	var bake = JSON.parse_string(FileAccess.get_file_as_string(path))
	check(bake is Dictionary, "cannot read %s" % path)
	if not bake is Dictionary:
		return
	scene_manager().go_to_finalScene()
	await tree.process_frame
	var final = await wait_for_scene("finalScene")
	var position := Vector3(bake.position[0], bake.position[1], bake.position[2])
	var tan_half := Vector2(bake.tan_half[0], bake.tan_half[1])
	for part in ["cave", "props", "statues"]:
		var m: ShaderMaterial = final.get_node("world/" + part).material_override
		check(m.get_shader_parameter("projector_position").distance_to(position) < 0.001, "%s: projector_position" % part)
		check(m.get_shader_parameter("tan_half").distance_to(tan_half) < 0.001, "%s: tan_half" % part)
		check(absf(m.get_shader_parameter("projector_pitch_deg") - bake.pitch_up_deg) < 0.01, "%s: projector_pitch_deg" % part)
	check(absf(final.camera.fov - bake.view_fov_deg) < 0.01, "camera lens %.1f, baked for %.1f" % [final.camera.fov, bake.view_fov_deg])
	for end in [["cam_start", final.START_POSITION, final.START_PITCH_DEG], ["cam_end", final.END_POSITION, final.END_PITCH_DEG]]:
		var c: Dictionary = bake.cameras[end[0]]
		check(end[1].distance_to(Vector3(c.position[0], c.position[1], c.position[2])) < 0.001, "%s: position" % end[0])
		check(absf(end[2] - c.pitch_up_deg) < 0.01, "%s: pitch" % end[0])


## The sparkles rise faster with a higher sparkle_speed, without jumping when it changes.
func test_sparkle_speed() -> void:
	scene_manager().go_to_finalScene()
	await tree.process_frame
	var final = await wait_for_scene("finalScene")
	var world: Node3D = final.get_node("world")
	var m: ShaderMaterial = world.get_node("sparkles").material_override
	var rates: Array[float] = []
	for speed in [1.0, 4.0]:
		world.sparkle_speed = speed
		var before: float = m.get_shader_parameter("rise")
		var t0 := Time.get_ticks_usec()
		await wait(0.4)
		rates.append((m.get_shader_parameter("rise") - before) / ((Time.get_ticks_usec() - t0) / 1_000_000.0))
	check(absf(rates[0] - 1.0) < 0.2, "speed 1 gives a rate of %.2f" % rates[0])
	check(absf(rates[1] - 4.0) < 0.8, "speed 4 gives a rate of %.2f" % rates[1])
