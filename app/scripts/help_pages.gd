extends VBoxContainer
## Help tab of the settings window (Task 20, 2026-12-24, user decisions A and
## 1A–5A): three pages, Back / Next buttons, a page counter and a horizontal
## swipe. Every text is an English message id: Labels and Buttons translate
## themselves through locale/es.po, also when the language changes while the
## window is open. Font Grenze Gotisch (SIL OFL, fonts/OFL.txt) for these pages
## only. The pictures: images/help/legend.webp (Blender/tools/render_help.py)
## and images/help/vessel_selected.png (tests/tools/render_help_vessel.gd).

const FONT_PATH := "res://fonts/GrenzeGotisch-VariableFont_wght.ttf"
const FONT_WEIGHT := 600
const INK := Color(0.98, 0.93, 0.82)        # light text on the dark panel and band
const BAND := Color(0.0, 0.0, 0.0, 0.62)    # behind the legend text
const SWIPE_MIN := 80.0                     # px of horizontal drag to turn a page
const TITLE_SIZE := 34
const TEXT_SIZE := 25

const LEGEND := "On the sacred mountain of the Nim civilization lies the source of eternal life. Face the Guardian of the temple: on each turn, extinguish one or more lit vessels in the same row. Whoever extinguishes the last vessel wins the game. Defeat the Guardian, open the gates, and attain eternal life."
const HOW_TO := [
	"Tap lit vessels in one row to select them.",
	"Tapping a vessel in another row clears the earlier selection.",
	"Press the extinguish button to put them out.",
	"Then the Guardian makes his move.",
	"Whoever puts out the last vessel wins.",
]
const BUTTONS := [
	["res://images/deletePressed.png", "Select one or more vessels from a row and extinguish them."],
	["res://images/resetPressed.png", "Press the reset button to start a new game."],
	["res://images/randomPressed.png", "When the random button is active, each new game will begin with vessels lit up in a random pattern."],
	["res://images/exitPressed.png", "Leave the game."],
	["res://images/settingPressed.png", "Open the settings and this help."],
]

var page := 0
var pages: Array[Control] = []
var _area: Control
var _back: Button
var _next: Button
var _counter: Label
var _press_x := NAN


func _ready() -> void:
	var font := FontVariation.new()
	font.base_font = load(FONT_PATH)
	font.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("weight"): FONT_WEIGHT}
	theme = Theme.new()
	theme.default_font = font
	add_theme_constant_override("separation", 10)
	_area = Control.new()
	_area.name = "pages"
	_area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_area.clip_contents = true
	_area.mouse_filter = Control.MOUSE_FILTER_STOP
	_area.gui_input.connect(_on_area_input)
	add_child(_area)
	for p in [_legend_page(), _how_to_page(), _buttons_page()]:
		p.set_anchors_preset(Control.PRESET_FULL_RECT)
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_area.add_child(p)
		pages.append(p)
	var nav := HBoxContainer.new()
	nav.name = "nav"
	nav.alignment = BoxContainer.ALIGNMENT_CENTER
	nav.add_theme_constant_override("separation", 30)
	_back = _nav_button("back", "Back", show_page.bind(-1, true))
	_counter = _label("", TEXT_SIZE, false, false)
	_counter.name = "counter"
	_counter.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_next = _nav_button("next", "Next", show_page.bind(1, true))
	for c in [_back, _counter, _next]:
		nav.add_child(c)
	add_child(nav)
	show_page(0)


## Shows page n (relative = true: n pages from the current one), clamped.
func show_page(n: int, relative: bool = false) -> void:
	page = clampi(page + n if relative else n, 0, pages.size() - 1)
	for i in pages.size():
		pages[i].visible = i == page
	_counter.text = "%d / %d" % [page + 1, pages.size()]
	_back.disabled = page == 0
	_next.disabled = page == pages.size() - 1


func _on_area_input(event: InputEvent) -> void:
	# touch arrives as emulated mouse events (Godot default on Android)
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_press_x = event.position.x
		elif not is_nan(_press_x):
			var dx: float = event.position.x - _press_x
			_press_x = NAN
			if dx <= -SWIPE_MIN:
				show_page(1, true)
			elif dx >= SWIPE_MIN:
				show_page(-1, true)


func _legend_page() -> Control:
	var p := Control.new()
	p.name = "legend"
	var bg := TextureRect.new()
	bg.texture = load("res://images/help/legend.webp")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(bg)
	var band := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = BAND
	style.set_content_margin_all(18)
	band.add_theme_stylebox_override("panel", style)
	band.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	band.grow_vertical = Control.GROW_DIRECTION_BEGIN
	band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := VBoxContainer.new()
	box.add_child(_label("The legend", TITLE_SIZE, true))
	box.add_child(_label(LEGEND, TEXT_SIZE, true))
	band.add_child(box)
	p.add_child(band)
	return p


func _how_to_page() -> Control:
	var p := HBoxContainer.new()
	p.name = "how_to"
	p.add_theme_constant_override("separation", 24)
	var pic := TextureRect.new()
	pic.texture = load("res://images/help/vessel_selected.png")
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.custom_minimum_size = Vector2(190, 0)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var hand := TextureRect.new()      # the tapping hand, on the vessel's body
	hand.texture = load("res://images/hand.png")
	hand.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	hand.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	hand.anchor_left = 0.42
	hand.anchor_right = 0.78
	hand.anchor_top = 0.68
	hand.anchor_bottom = 0.86
	hand.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.add_child(hand)
	p.add_child(pic)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 12)
	col.add_child(_label("How to play", TITLE_SIZE))
	for line in HOW_TO:
		col.add_child(_bullet(line))
	p.add_child(col)
	return _margin(p)


func _buttons_page() -> Control:
	var p := VBoxContainer.new()
	p.name = "buttons"
	p.alignment = BoxContainer.ALIGNMENT_CENTER
	p.add_theme_constant_override("separation", 8)
	p.add_child(_label("Buttons", TITLE_SIZE))
	for entry in BUTTONS:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 20)
		var icon := TextureRect.new()
		icon.texture = load(entry[0])
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.custom_minimum_size = Vector2(58, 58)
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(icon)
		var text := _label(entry[1], TEXT_SIZE)
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		row.add_child(text)
		p.add_child(row)
	return _margin(p)


func _bullet(text: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var dot := _label("•", TEXT_SIZE, false, false)
	dot.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	row.add_child(dot)
	var l := _label(text, TEXT_SIZE)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	return row


func _label(text: String, font_size: int, centred: bool = false, wrap: bool = true) -> Label:
	var l := Label.new()
	l.text = text
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", INK)
	if centred:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


func _nav_button(node_name: String, text: String, action: Callable) -> Button:
	var b := Button.new()
	b.name = node_name
	b.text = text
	b.custom_minimum_size = Vector2(180, 56)
	b.add_theme_font_size_override("font_size", 26)
	b.pressed.connect(action)
	return b


## Pages 2 and 3 keep their text off the window's edges.
func _margin(content: Control) -> MarginContainer:
	var m := MarginContainer.new()
	m.name = content.name
	content.name = "content"
	for side in ["left", "right"]:
		m.add_theme_constant_override("margin_" + side, 32)
	for side in ["top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, 12)
	m.add_child(content)
	return m
