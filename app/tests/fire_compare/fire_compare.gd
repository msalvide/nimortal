extends Node3D
## Task 4 test scene (not part of the game): compares the particle fire
## (scenes/vase.tscn, GPUParticles3D) with the shader fire
## (scenes/vase_alternative.tscn) on a phone.
## 35 vessels at the game's positions, seen from the game's camera with the
## game's three lights; no temple, mountain or Guardian, so the numbers show
## the cost of the fire, not of the whole game.
## The label shows the average frame rate and the worst frame of the last
## 3 s; the same line goes to the log (adb logcat -s godot).

const PARTICLE_VASE: PackedScene = preload("res://scenes/vase.tscn")
const SHADER_VASE: PackedScene = preload("res://scenes/vase_alternative.tscn")

## Copied from main.gd (rows counted from the temple, as in the game code).
const ROWS: Array = [
	[Vector3(9.7, 3.9, 5.4), Vector3(11.4, 3.9, 4.0), Vector3(12.2, 3.9, 2.5), Vector3(12.6, 3.9, 0.75),
	 Vector3(12.6, 3.9, -0.75), Vector3(12.2, 3.9, -2.5), Vector3(11.4, 3.9, -4.0), Vector3(9.7, 3.9, -5.4)],
	[Vector3(12.1, 3.04, 6.0), Vector3(13.1, 3.04, 4.5), Vector3(13.8, 3.04, 3.1), Vector3(14.4, 3.04, 1.5),
	 Vector3(14.5, 3.04, 0.0), Vector3(14.4, 3.04, -1.5), Vector3(13.8, 3.04, -3.1), Vector3(13.1, 3.04, -4.5),
	 Vector3(12.1, 3.04, -6.0)],
	[Vector3(14.9, 2.24, 5.2), Vector3(15.6, 2.24, 3.7), Vector3(16.1, 2.24, 2.3), Vector3(16.3, 2.24, 0.75),
	 Vector3(16.3, 2.24, -0.8), Vector3(16.1, 2.24, -2.3), Vector3(15.6, 2.24, -3.7), Vector3(14.9, 2.24, -5.2)],
	[Vector3(16.1, 1.74, 6.0), Vector3(17.2, 1.74, 4.3), Vector3(17.9, 1.74, 2.9), Vector3(18.0, 1.74, 1.5),
	 Vector3(18.0, 1.74, 0.0), Vector3(18.0, 1.74, -1.5), Vector3(17.9, 1.74, -2.9), Vector3(17.2, 1.74, -4.3),
	 Vector3(16.1, 1.74, -6.0)],
]

const WINDOW_S := 3.0

var _mode := ""
var _frame_times: Array[float] = []
var _window_accum := 0.0

@onready var _vessels: Node3D = $vessels
@onready var _info: Label = $CanvasLayer/info


func _ready() -> void:
	$CanvasLayer/buttons/particles.pressed.connect(_show.bind("particles"))
	$CanvasLayer/buttons/shader.pressed.connect(_show.bind("shader"))
	$CanvasLayer/buttons/none.pressed.connect(_show.bind("none"))
	$CanvasLayer/buttons/vessels_only.pressed.connect(_show.bind("vessels_only"))
	print("[fire_compare] start-up: first frame at about %d ms" % Time.get_ticks_msec())
	_show("particles")


func _show(mode: String) -> void:
	_mode = mode
	for child in _vessels.get_children():
		child.queue_free()
	if mode != "none":
		for row in ROWS:
			for pos in row:
				_vessels.add_child(_make_vessel(mode, pos))
	_frame_times.clear()
	_window_accum = 0.0
	_info.text = "%s: measuring…" % _mode


func _make_vessel(mode: String, pos: Vector3) -> Node3D:
	var vessel: Node3D
	if mode == "particles" or mode == "vessels_only":
		vessel = PARTICLE_VASE.instantiate()
		var fire: GPUParticles3D = vessel.get_node("Area3D/vaseFatuo/fatuo")
		fire.lifetime = 4.5  # value used by main.gd for a lit vessel
		fire.emitting = mode == "particles"
	else:
		vessel = SHADER_VASE.instantiate()
		# vase_alternative.tscn carries its own camera and light so it can be
		# run alone; 35 extra lights would distort the measurement.
		vessel.get_node("Camera3D").free()
		vessel.get_node("DirectionalLight3D").free()
	vessel.position = pos
	vessel.rotation.y = randf_range(0.0, TAU)
	return vessel


func _process(delta: float) -> void:
	_frame_times.append(delta)
	_window_accum += delta
	if _window_accum < WINDOW_S:
		return
	var worst_ms: float = _frame_times.max() * 1000.0
	var avg_fps: float = _frame_times.size() / _window_accum
	var line := "%s | %s | %.1f fps avg | worst frame %.0f ms | %d vessels" % [
		_mode, RenderingServer.get_current_rendering_method(), avg_fps, worst_ms,
		_vessels.get_child_count()]
	_info.text = "%s\n%s" % [line, OS.get_model_name()]
	print("[fire_compare] ", line)
	_frame_times.clear()
	_window_accum = 0.0
