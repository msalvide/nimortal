extends Node
## Switches between the game (main) and the final scene, and leaves the app.
## Autoload: it is never freed, so it is the single place that handles quit.
##
## Scenes are changed with change_scene_to_packed(): Godot frees the old
## scene, and with it its EventBus connections (B3, B4); every visit to a
## scene runs its _ready() again (B6).
## Both scenes are kept loaded here, so going back to the game only builds
## the nodes again: the meshes, textures and materials are not read from disk
## a second time (decision of 2026-12-08; measured 29 ms on PC vs 29 s start-up).

const MAIN_SCENE: PackedScene = preload("res://scenes/main.tscn")
const FINAL_SCENE: PackedScene = preload("res://scenes/finalScene.tscn")


func _ready() -> void:
	EventBus.Quit.connect(quit_app)


## Android Back (project setting quit_on_go_back = false) acts like the quit
## button (decision of 2026-12-08).
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		quit_app()


func go_to_main() -> void:
	get_tree().change_scene_to_packed(MAIN_SCENE)


func go_to_finalScene() -> void:
	get_tree().change_scene_to_packed(FINAL_SCENE)


## Leaves the app. Android: the app goes to the background, like Home, instead
## of quitting. Godot's Android quit ends the process while its render thread
## may still draw a frame; in Join the Points! this aborted every time
## ("pthread_mutex_lock called on a destroyed mutex", SIGABRT; playbook §3).
## Other platforms: normal quit.
func quit_app() -> void:
	if Engine.has_singleton("AndroidRuntime"):
		var activity = Engine.get_singleton("AndroidRuntime").getActivity()
		if activity:
			activity.moveTaskToBack(true)
			return
	get_tree().quit()
