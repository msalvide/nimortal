extends Node
## Task 5 test scene (not part of the game): runs the real game scene and
## switches parts of it off, measuring the frame rate of each configuration
## on the phone. No taps needed: the sweep runs by itself and prints one line
## per configuration to the log (adb logcat -s godot), then a summary.
## Every configuration starts again from the full scene.

const MAIN_SCENE: PackedScene = preload("res://scenes/main.tscn")
const SETTLE_S := 2.0
const MEASURE_S := 5.0
const SCENERY := ["guardian", "pilonoTemple", "mountain", "mountainEntry", "stairs", "floor"]
const CONFIGS := [
	"full scene",
	"no Guardian",
	"no temple",
	"no mountain",
	"no stairs + floor",
	"no vessels",
	"vessels without fire",
	"no shadows",
	"1 light, no shadows",
	"no MSAA",
	"3D at 50 % resolution",
	"vessels + fire only",
	"vessels only, no fire, no shadows",
	"nothing (camera only)",
]

var _main: Node3D
var _lights: Array[DirectionalLight3D] = []
var _saved := {}
var _results: Array[String] = []

@onready var _info: Label = $overlay/info


func _ready() -> void:
	_main = MAIN_SCENE.instantiate()
	add_child(_main)
	for c in _main.get_children():
		if c is DirectionalLight3D:
			_lights.append(c)
	await get_tree().create_timer(3.0).timeout  # let main finish its reset
	for n in SCENERY + ["symbols"]:
		_saved[n] = _main.get_node(n).visible
	for l in _lights:
		_saved[l.name] = [l.visible, l.shadow_enabled]
	print("[perf_probe] start; renderer %s; %s" % [
		RenderingServer.get_current_rendering_method(), OS.get_model_name()])
	for config in CONFIGS:
		await _run(config)
	print("[perf_probe] ===== summary (avg fps / worst frame) =====")
	for line in _results:
		print("[perf_probe] ", line)
	_info.text = "Done. Results in the log."


func _run(config: String) -> void:
	_restore()
	_apply(config)
	_info.text = "%s…" % config
	await get_tree().create_timer(SETTLE_S).timeout
	var frames := 0
	var worst := 0.0
	var start := Time.get_ticks_usec()
	var last := start
	while last - start < MEASURE_S * 1_000_000:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		worst = maxf(worst, (now - last) / 1000.0)
		last = now
		frames += 1
	var fps := frames / ((last - start) / 1_000_000.0)
	var line := "%-36s %5.1f fps  worst %4.0f ms" % [config, fps, worst]
	_results.append(line)
	print("[perf_probe] ", line)
	_info.text = line


func _apply(config: String) -> void:
	match config:
		"no Guardian":
			_hide(["guardian"])
		"no temple":
			_hide(["pilonoTemple"])
		"no mountain":
			_hide(["mountain", "mountainEntry"])
		"no stairs + floor":
			_hide(["stairs", "floor"])
		"no vessels":
			_hide(["symbols"])
		"vessels without fire":
			_set_fire(false)
		"no shadows":
			_set_shadows(false)
		"1 light, no shadows":
			_set_shadows(false)
			for i in range(1, _lights.size()):
				_lights[i].visible = false
		"no MSAA":
			get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		"3D at 50 % resolution":
			get_viewport().scaling_3d_scale = 0.5
		"vessels + fire only":
			_hide(SCENERY)
		"vessels only, no fire, no shadows":
			_hide(SCENERY)
			_set_fire(false)
			_set_shadows(false)
		"nothing (camera only)":
			_hide(SCENERY + ["symbols"])


func _hide(names: Array) -> void:
	for n in names:
		_main.get_node(n).visible = false


func _set_fire(on: bool) -> void:
	for vessel in _main.get_node("symbols").get_children():
		vessel.get_node("Area3D/vaseFatuo/fatuo").visible = on


func _set_shadows(on: bool) -> void:
	for l in _lights:
		l.shadow_enabled = on


func _restore() -> void:
	for n in SCENERY + ["symbols"]:
		_main.get_node(n).visible = _saved[n]
	for l in _lights:
		l.visible = _saved[l.name][0]
		l.shadow_enabled = _saved[l.name][1]
	_set_fire(true)
	get_viewport().msaa_3d = ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	get_viewport().scaling_3d_scale = 1.0
