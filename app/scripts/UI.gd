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
		_connect_volume_sliders()
		_connect_privacy_button()
		_connect_button_sound()

func _on_delete_button_pressed():
	EventBus.SymbolsPlayerDelete.emit($HBoxContainer/deleteButton)

func _on_reset_button_pressed():
	Audio.play("reset")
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

## Volume sliders (Task 21, 2026-12-27): 0 = off. Releasing the Sounds slider
## plays a sound, to judge the volume by ear.
func _connect_volume_sliders() -> void:
	for bus in Settings.volumes:
		var slider: HSlider = get_node("settingsPanel/box/items/tabs/Settings/volumes/" + bus)
		slider.set_value_no_signal(Settings.volumes[bus])
		slider.value_changed.connect(func(v: float): Settings.set_volume(bus, v))
	$settingsPanel/box/items/tabs/Settings/volumes/Sounds.drag_ended.connect(
			func(_changed: bool): Audio.play("selectVase"))

## Google's form to change the ads consent (Task 26, 2026-12-30): only offered
## where Google requires it (EEA, UK, Switzerland).
func _connect_privacy_button() -> void:
	var b: Button = $settingsPanel/box/items/tabs/Settings/privacyButton
	b.visible = Ads.privacy_options_required()
	b.pressed.connect(Ads.show_privacy_options)
	Ads.privacy_options_changed.connect(b.set_visible)

## Every button clicks, except reset and delete (they have their own sounds)
## and exit (the app closes).
func _connect_button_sound() -> void:
	var click := Audio.play.bind("buttonsUI")
	var silent := [$HBoxContainer/resetButton, $HBoxContainer/deleteButton, $quitButton]
	for b in find_children("*", "BaseButton", true, false):
		if b not in silent:
			b.pressed.connect(click)
	$settingsPanel/box/items/tabs.tab_clicked.connect(func(_tab: int): click.call())

func _on_setting_button_pressed() -> void:
	$settingsPanel/box/items/tabs.current_tab = 0
	$settingsPanel/box/items/tabs/Help.show_page(0)  # Help always opens on its first page
	$settingsPanel.visible = true

func _on_close_settings_pressed() -> void:
	$settingsPanel.visible = false
