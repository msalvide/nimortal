extends SceneTree
## Screenshots (1920 x 1080) and the picture of the feature graphic for the
## Play listing, taken from the real game (Task 25, 2026-12-29).
## Needs a window (no --headless). From the repository root:
##   <godot> --path app --audio-driver Dummy -s <absolute path of this file> -- <absolute path of store/>

const LANGUAGES := ["en", "es"]

var _store: String
var _main: Node
var _ui: Control


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_store = OS.get_cmdline_user_args()[0]
	# Never the player's settings file.
	root.get_node("Settings").path = "user://store_images_%d.cfg" % OS.get_process_id()
	# Borderless: a window with borders cannot be larger than the PC screen.
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	# Full resolution instead of the 1280 x 720 of the game.
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	root.scaling_3d_scale = 1.0
	root.msaa_3d = Viewport.MSAA_8X

	await _open_main()
	await _shot("1_board")
	for id in [28, 29, 30]:
		_main._symbolSelected(_main.get_node("symbols/%d" % id))
	await _shot("2_select")
	_main._end_game("playerLose")
	await create_timer(3.6).timeout
	await _shot("3_guardian")

	await _open_main()
	_ui.visible = false
	var camera: Camera3D = _main.get_node("Camera3D")
	for v in _main.get_node("symbols").get_children():
		v.set_lit(false, false)
	camera.position = _main.cameraEntry
	_main.get_node("temple/temple/templeDL").position += Vector3(0, 0, 0.3)
	_main.get_node("temple/temple/templeDR").position += Vector3(0, 0, -0.3)
	await _shot("4_doors")

	# Picture for the feature graphic: the board without buttons, vessels lit.
	await _open_main()
	_ui.visible = false
	await _save("graphics/feature_source.png")

	root.get_node("SceneManager").go_to_finalScene()
	await create_timer(4.5).timeout
	current_scene.get_node("CanvasLayer").visible = false
	await _shot("5_fountain")

	for lang in LANGUAGES:
		TranslationServer.set_locale(lang)
		await _open_main()
		_ui.get_node("settingButton").pressed.emit()
		var tabs: TabContainer = _ui.get_node("settingsPanel/box/items/tabs")
		tabs.current_tab = 1
		await _save("screenshots/%s/6_help.png" % lang)
	quit()


func _open_main() -> void:
	root.get_node("SceneManager").go_to_main()
	await create_timer(1.8).timeout
	_main = current_scene
	_ui = _main.get_node("CanvasLayer").get_child(0)


## Pictures without text: the same in both languages.
func _shot(name: String) -> void:
	for lang in LANGUAGES:
		await _save("screenshots/%s/%s.png" % [lang, name])


func _save(path: String) -> void:
	await create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	image.save_png(_store.path_join(path))
