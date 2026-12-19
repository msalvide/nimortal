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


## Android Back (project setting quit_on_go_back = false) first closes an open
## screen of the group "close_on_back" (the settings screen, Task 18,
## 2026-12-19); with none open it acts like the quit
## button (decision of 2026-12-08).
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and not close_open_screen():
		quit_app()


## Hides the first visible node of the group "close_on_back"; false if none is open.
func close_open_screen() -> bool:
	for n in get_tree().get_nodes_in_group("close_on_back"):
		if n.visible:
			n.visible = false
			return true
	return false


func go_to_main() -> void:
	_change_to(MAIN_SCENE)


func go_to_finalScene() -> void:
	_change_to(FINAL_SCENE)


## Every scene starts with input enabled. The flag belongs to the root viewport,
## which outlives the scenes; the game keeps it off during its end sequence
## (B5, Task 12, 2026-12-17).
func _change_to(scene: PackedScene) -> void:
	get_tree().get_root().set_disable_input(false)
	get_tree().change_scene_to_packed(scene)


## Leaves the app. Android: the app goes to the background, like Home, instead
## of quitting. Godot's Android quit ends the process while its render thread
## may still draw a frame; in Join the Points! this aborted every time
## ("pthread_mutex_lock called on a destroyed mutex", SIGABRT; playbook §3).
## A fresh main scene is loaded behind it, so reopening after Exit or Back
## starts a new game (user decision 2026-12-17); Home still resumes.
## Other platforms: normal quit.
func quit_app() -> void:
	if Engine.has_singleton("AndroidRuntime"):
		var activity = Engine.get_singleton("AndroidRuntime").getActivity()
		if activity:
			activity.moveTaskToBack(true)
			go_to_main()
			return
	get_tree().quit()
