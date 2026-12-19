extends "res://tests/game_test.gd"
## Settings window and language (Task 19, 2026-12-19). Uses a scratch
## settings file and puts English back at the end.

const SCRATCH := "user://test_settings.cfg"


func _settings() -> Node:
	return tree.root.get_node("Settings")


func _use_scratch_file() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SCRATCH))
	_settings().path = SCRATCH


func _restore() -> void:
	_settings().set_language("en")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SCRATCH))
	_settings().path = _settings().PATH


func test_language_default_and_saved() -> void:
	var s := _settings()
	_use_scratch_file()
	s.load_settings()
	check(s.language == "en", "default language %s, expected en" % s.language)
	check(TranslationServer.get_locale().begins_with("en"), "default locale %s" % TranslationServer.get_locale())
	s.set_language("es")
	check(tr("Settings") == "Ajustes", "Spanish text missing: %s" % tr("Settings"))
	s.language = "en"
	s.load_settings()  # read back from the file
	check(s.language == "es", "language not saved (read back %s)" % s.language)
	s.set_language("")
	s.load_settings()
	check(s.language == "", "device choice not saved (read back '%s')" % s.language)
	check(TranslationServer.get_locale() == TranslationServer.standardize_locale(OS.get_locale()) or TranslationServer.get_locale() == OS.get_locale(), "device locale %s vs OS %s" % [TranslationServer.get_locale(), OS.get_locale()])
	_restore()


func test_window_language_buttons() -> void:
	_use_scratch_file()
	_settings().load_settings()
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	var tabs: TabContainer = ui.get_node("settingsPanel/box/items/tabs")
	var row: Node = ui.get_node("settingsPanel/box/items/tabs/Settings/languages")
	check(row.get_child_count() == 3, "%d language buttons, expected 3" % row.get_child_count())
	check(row.get_node("en").button_pressed and not row.get_node("es").button_pressed, "English not shown as chosen")
	check(tabs.get_tab_title(0) == "Settings" and tabs.get_tab_title(1) == "Help", "tab titles %s / %s" % [tabs.get_tab_title(0), tabs.get_tab_title(1)])
	ui._on_setting_button_pressed()
	row.get_node("es").emit_signal("pressed")
	row.get_node("es").button_pressed = true
	await tree.process_frame
	check(_settings().language == "es", "Español button did not choose Spanish")
	# TabBar translates the titles when it draws them (checked on screenshots)
	check(tabs.get_tab_bar().auto_translate_mode != Node.AUTO_TRANSLATE_MODE_DISABLED and tr(tabs.get_tab_title(0)) == "Ajustes" and tr(tabs.get_tab_title(1)) == "Ayuda", "tab titles would not be translated")
	check(row.get_node("es").text == "Español" and row.get_node("en").text == "English", "language names translated")
	var close: Button = ui.get_node("settingsPanel/box/items/closeButton")
	var device: Button = row.get_node("device")
	check(TranslationServer.translate(device.text) == "Dispositivo", "Device not translated")
	_restore()
