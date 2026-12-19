extends Control

## Exit, reset and settings show their lit picture whenever they can be used
## (Task 16, 2026-12-19; settings Task 18), so pressing them would show no change:
## they darken a little while held instead. Used by UI.tscn and UI_finalScene.tscn
## (the final scene has only exit and reset).
const HELD := Color(0.75, 0.75, 0.75)

func _ready() -> void:
	for path in ["quitButton", "HBoxContainer/resetButton", "settingButton"]:
		var b := get_node_or_null(path) as BaseButton
		if b:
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

## Settings (Task 18, 2026-12-19): a placeholder screen for now. While it is
## open its dimmed background takes every tap, so the game cannot be played.
func _on_setting_button_pressed() -> void:
	$settingsPanel.visible = true

func _on_close_settings_pressed() -> void:
	$settingsPanel.visible = false
