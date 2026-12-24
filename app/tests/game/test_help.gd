extends "res://tests/game_test.gd"
## Help pages (Task 20, 2026-12-24): three pages, Back / Next, counter, swipe,
## Spanish texts, font characters.

const HELP := "settingsPanel/box/items/tabs/Help"


func _help(main: Node) -> Node:
	return main.get_node("CanvasLayer").get_child(0).get_node(HELP)


func _swipe(area: Control, dx: float) -> void:
	var y := area.get_global_rect().get_center().y
	var x0 := area.get_global_rect().get_center().x - dx / 2.0
	for step in [[true, x0], [false, x0 + dx]]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = step[0]
		e.position = Vector2(step[1], y)
		e.global_position = e.position
		tree.root.push_input(e)
		await tree.process_frame


func _state(help: Node) -> String:
	return "page %d, counter '%s'" % [help.page, help.get_node("nav/counter").text]


func test_help_pages_navigation() -> void:
	tree.root.size = Vector2i(1280, 720)
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	var help = _help(main)
	check(help.pages.size() == 3, "%d help pages, expected 3" % help.pages.size())
	ui._on_setting_button_pressed()
	var tabs: TabContainer = ui.get_node("settingsPanel/box/items/tabs")
	tabs.current_tab = 1
	await tree.process_frame
	await tree.process_frame
	var back: Button = help.get_node("nav/back")
	var next: Button = help.get_node("nav/next")
	check(help.page == 0 and help.get_node("nav/counter").text == "1 / 3", "start: " + _state(help))
	check(back.disabled and not next.disabled, "start: Back should be off, Next on")
	check(help.pages[0].visible and not help.pages[1].visible and not help.pages[2].visible, "only page 1 should show")
	next.emit_signal("pressed")
	next.emit_signal("pressed")
	check(help.page == 2 and help.get_node("nav/counter").text == "3 / 3" and next.disabled and not back.disabled,
			"after Next twice: " + _state(help))
	next.emit_signal("pressed")
	check(help.page == 2, "Next past the last page: " + _state(help))
	back.emit_signal("pressed")
	check(help.page == 1 and help.pages[1].visible, "after Back: " + _state(help))
	# swipe: right to left = next page, left to right = previous, a short drag nothing
	var area: Control = help.get_node("pages")
	await _swipe(area, -200.0)
	check(help.page == 2, "swipe left: " + _state(help))
	await _swipe(area, 200.0)
	check(help.page == 1, "swipe right: " + _state(help))
	await _swipe(area, -30.0)
	check(help.page == 1, "short drag turned the page: " + _state(help))
	# reopening the window starts the help again at page 1
	ui._on_close_settings_pressed()
	ui._on_setting_button_pressed()
	check(help.page == 0 and tabs.current_tab == 0, "reopened on " + _state(help) + ", tab %d" % tabs.current_tab)
	ui._on_close_settings_pressed()


func test_help_texts_and_font() -> void:
	var main = await load_main()
	var help = _help(main)
	var ids: Array = [help.LEGEND, "The legend", "How to play", "Buttons", "Back", "Next"]
	ids.append_array(help.HOW_TO)
	for entry in help.BUTTONS:
		ids.append(entry[1])
		check(load(entry[0]) != null, "button picture %s missing" % entry[0])
	TranslationServer.set_locale("es")
	for id in ids:
		check(tr(id) != id, "no Spanish text for: %s" % id)
	TranslationServer.set_locale("en")
	for id in ids:
		check(not ("level" in id), "'level' used instead of 'row': %s" % id)
	var font: Font = help.theme.default_font
	for c in "áéíóúüñÁÉÍÓÚÑ¿¡•":
		check(font.has_char(c.unicode_at(0)), "help font lacks '%s'" % c)
	check(FileAccess.file_exists("res://fonts/OFL.txt"), "font licence file missing")
