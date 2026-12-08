extends Control

@onready var transition = $transition
@onready var video = $transition/VideoStreamPlayer

#var main = preload("res://scenes/main.tscn")

var UI = preload("res://scenes/UI_finalScene.tscn")
var UI_instance

var resetButton

# Called when the node enters the scene tree for the first time.
func _ready() -> void:
	
	EventBus.Reset.connect(_reset)
	EventBus.Quit.connect(_quit)
	UI_instance = UI.instantiate()
	resetButton = UI_instance.get_node("HBoxContainer/resetButton")
	$CanvasLayer.add_child(UI_instance)
	transition.play("fade_in")
	$Timer.start()

func _on_timer_timeout() -> void:
	video.paused = true
	
func _reset():
	SceneManager.go_to_main()
	
func _quit():
	get_tree().quit()
