extends SceneTree
## Renders the Guardian of the game on a transparent background, for the app
## icon (Task 25, 2026-12-29). Called by make_icon.sh; needs a window (no --headless).
## User argument: the PNG to write.


func _initialize() -> void:
	_render.call_deferred()


func _render() -> void:
	# Never the player's settings file.
	root.get_node("Settings").path = "user://icon_tmp_%d.cfg" % OS.get_process_id()
	root.get_node("SceneManager").go_to_main()
	await create_timer(2.0).timeout
	var main := current_scene
	root.transparent_bg = true
	root.scaling_3d_scale = 1.0
	root.msaa_3d = Viewport.MSAA_8X
	main.get_node("CanvasLayer").visible = false
	var camera: Camera3D = main.get_node("Camera3D")
	for n in main.get_children():
		if n is Node3D and n != camera:
			n.visible = n.name == "guardian"
	camera.rotation.x = 0.0
	camera.position = Vector3(21.0, 7.53, 0.0)
	await create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	quit()
