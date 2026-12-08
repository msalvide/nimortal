extends Control

func _on_delete_button_pressed():
	EventBus.SymbolsPlayerDelete.emit($HBoxContainer/deleteButton)

func _on_reset_button_pressed():
	EventBus.Reset.emit()
	
func _on_quit_button_pressed():
	EventBus.Quit.emit()

func _on_random_button_pressed() -> void:
	EventBus.RandomButton.emit($HBoxContainer/randomButton)
