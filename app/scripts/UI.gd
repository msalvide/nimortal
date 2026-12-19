extends Control

## Exit and reset show their lit picture whenever they can be used (Task 16,
## 2026-12-19), so pressing them would show no change: they darken a little
## while held instead. Used by UI.tscn and UI_finalScene.tscn.
const HELD := Color(0.75, 0.75, 0.75)

func _ready() -> void:
	for path in ["quitButton", "HBoxContainer/resetButton"]:
		var b: BaseButton = get_node(path)
		b.button_down.connect(func(): b.modulate = HELD)
		b.button_up.connect(func(): b.modulate = Color.WHITE)

func _on_delete_button_pressed():
	EventBus.SymbolsPlayerDelete.emit($HBoxContainer/deleteButton)

func _on_reset_button_pressed():
	EventBus.Reset.emit()
	
func _on_quit_button_pressed():
	EventBus.Quit.emit()

func _on_random_button_pressed() -> void:
	EventBus.RandomButton.emit($HBoxContainer/randomButton)
