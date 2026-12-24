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
	if has_node("settingsPanel"):  # not in UI_finalScene
		_build_language_buttons()

func _on_delete_button_pressed():
	EventBus.SymbolsPlayerDelete.emit($HBoxContainer/deleteButton)

func _on_reset_button_pressed():
	EventBus.Reset.emit()
	
func _on_quit_button_pressed():
	EventBus.Quit.emit()

func _on_random_button_pressed() -> void:
	EventBus.RandomButton.emit($HBoxContainer/randomButton)

## Settings (Tasks 18–19, 2026-12-19): tabs Settings | Help over the dimmed
## game. While it is open its background takes every tap, so the game cannot
## be played; Close or Android Back (SceneManager) closes it.
## Language buttons from Settings.LANGUAGES; names are shown in their own
## language, only "Device" is translated.
func _build_language_buttons() -> void:
	var row: HBoxContainer = $settingsPanel/box/items/tabs/Settings/languages
	var group := ButtonGroup.new()
	for entry in Settings.LANGUAGES:
		var b := Button.new()
		b.name = entry[0] if entry[0] != "" else "device"
		b.text = entry[1]
		b.toggle_mode = true
		b.button_group = group
		b.custom_minimum_size = Vector2(180, 64)
		b.add_theme_font_size_override("font_size", 28)
		if entry[0] != "":
			b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		b.button_pressed = entry[0] == Settings.language
		b.pressed.connect(Settings.set_language.bind(entry[0]))
		row.add_child(b)

func _on_setting_button_pressed() -> void:
	$settingsPanel/box/items/tabs.current_tab = 0
	$settingsPanel/box/items/tabs/Help.show_page(0)  # Help always opens on its first page
	$settingsPanel.visible = true

func _on_close_settings_pressed() -> void:
	$settingsPanel.visible = false
