extends Node
## Task 5 test scene (not part of the game): runs the real game scene and
## switches parts of it off, measuring the frame rate of each configuration
## on the phone. No taps needed: the sweep runs by itself and prints one line
## per configuration to the log (adb logcat -s godot), then a summary.
## Every configuration starts again from the full scene.
## Updated in Task 10 (2026-12-17) for the low-poly scene: no lights or
## shadows any more (textures are baked), new temple node, Guardian close-up.

const MAIN_SCENE: PackedScene = preload("res://scenes/main.tscn")
const SETTLE_S := 2.0
const MEASURE_S := 5.0
const SCENERY := ["guardian", "temple", "mountain", "mountainEntry", "stairs"]
const CONFIGS := [
	"full scene",
	"no Guardian",
	"no temple",
	"no mountain",
	"no stairs",
	"no vessels",
	"vessels without fire",
	"no MSAA",
	"3D at 100 % resolution",
	"3D at 85 % resolution",
	"3D at 75 % resolution",
	"3D at 50 % resolution",
	"vessels + fire only",
	"vessels only, no fire",
	"nothing (camera only)",
	"Guardian close-up, animation playing",
]

var _main: Node3D
var _saved := {}
var _results: Array[String] = []

@onready var _info: Label = $overlay/info


func _ready() -> void:
	_main = MAIN_SCENE.instantiate()
	add_child(_main)
	await get_tree().create_timer(3.0).timeout  # let main finish its reset
	for n in SCENERY + ["symbols"]:
		_saved[n] = _main.get_node(n).visible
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
	if config == "full scene" or config.begins_with("3D at"):  # Task 16: look of each 3D resolution
		get_viewport().get_texture().get_image().save_png("user://shot_%s.png" % config.left(9).replace(" ", "_").replace("%", "pc"))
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
			_hide(["temple"])
		"no mountain":
			_hide(["mountain", "mountainEntry"])
		"no stairs":
			_hide(["stairs"])
		"no vessels":
			_hide(["symbols"])
		"vessels without fire":
			_set_fire(false)
		"no MSAA":
			get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		"3D at 100 % resolution":
			get_viewport().scaling_3d_scale = 1.0
		"3D at 85 % resolution":
			get_viewport().scaling_3d_scale = 0.85
		"3D at 75 % resolution":
			get_viewport().scaling_3d_scale = 0.75
		"3D at 50 % resolution":
			get_viewport().scaling_3d_scale = 0.5
		"vessels + fire only":
			_hide(SCENERY)
		"vessels only, no fire":
			_hide(SCENERY)
			_set_fire(false)
		"nothing (camera only)":
			_hide(SCENERY + ["symbols"])
		"Guardian close-up, animation playing":
			# camera where main.gd puts it at the end of a game; the 3.5 s animation
			# restarts when it ends, so the blend shapes work during the whole measure
			var cam: Camera3D = _main.get_node("Camera3D")
			cam.position = _main.cameraGuardian
			cam.rotation.y = _main.cameraRotationInitial.y + deg_to_rad(0.55)
			_guardian_ap().play("playerLose")
			_guardian_ap().animation_finished.connect(_replay)


func _hide(names: Array) -> void:
	for n in names:
		_main.get_node(n).visible = false


func _set_fire(on: bool) -> void:
	for vessel in _main.get_node("symbols").get_children():
		vessel.get_node("Area3D/vaseFatuo/fatuo").visible = on


func _guardian_ap() -> AnimationPlayer:
	return _main.get_node("guardian/nimGuardian/AnimationPlayer")


func _replay(_anim: StringName) -> void:
	_guardian_ap().play("playerLose")


func _restore() -> void:
	for n in SCENERY + ["symbols"]:
		_main.get_node(n).visible = _saved[n]
	if _guardian_ap().animation_finished.is_connected(_replay):
		_guardian_ap().animation_finished.disconnect(_replay)
	_guardian_ap().stop()
	var cam: Camera3D = _main.get_node("Camera3D")
	cam.position = _main.cameraOrigin
	cam.rotation.y = _main.cameraRotationInitial.y
	_set_fire(true)
	get_viewport().msaa_3d = ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	get_viewport().scaling_3d_scale = ProjectSettings.get_setting("rendering/scaling_3d/scale", 1.0)
