extends Control
## Final scene (Task 24, 2026-12-25): the player won. The camera moves slowly
## towards the fountain between the four statues; when it stops, the reset
## button appears and the sparkles keep rising.
## Everything is baked for this camera path (shaders/projected_bake.gdshader):
## changing the path or the lens needs a new bake with Blender/tools/bake_final_scene.py.
## Colours, brightness and sparkle speed: node "world", scripts/finalSceneLook.gd.

const UI := preload("res://scenes/UI_finalScene.tscn")

## Camera path, from Blender/final_scene_bake/projector.json: far, then near.
const START_POSITION := Vector3(0, 0.41, 4.43)
const START_PITCH_DEG := 9.5
const END_POSITION := Vector3(0, 0.36, 4.05)
const END_PITCH_DEG := 10.0
const MOVE_S := 8.0
const BUTTON_FADE_S := 0.8

var resetButton: TextureButton

@onready var transition: AnimationPlayer = $transition
@onready var camera: Camera3D = $world/Camera3D


func _ready() -> void:
	EventBus.Reset.connect(_reset)
	var ui := UI.instantiate()
	resetButton = ui.get_node("HBoxContainer/resetButton")
	resetButton.visible = false
	$CanvasLayer.add_child(ui)
	transition.play("fade_in")
	Audio.play_music(Audio.FINAL_MUSIC)
	_move_camera()


func _move_camera() -> void:
	camera.position = START_POSITION
	camera.rotation_degrees = Vector3(START_PITCH_DEG, 0, 0)
	var move := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	move.tween_property(camera, "position", END_POSITION, MOVE_S)
	move.parallel().tween_property(camera, "rotation_degrees:x", END_PITCH_DEG, MOVE_S)
	move.finished.connect(_show_reset_button)


func _show_reset_button() -> void:
	resetButton.modulate.a = 0.0
	resetButton.visible = true
	create_tween().tween_property(resetButton, "modulate:a", 1.0, BUTTON_FADE_S)


func _reset() -> void:
	SceneManager.go_to_main()
