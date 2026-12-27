extends Node3D
## A vessel of the board, with its shader fire (Task 6, 2026-12-08).
## main.gd only uses set_lit() and is_lit(): how the fire is drawn stays
## inside this script and scene.
## Clicking the vessel asks the game to select it (EventBus.SymbolSelected).

## Emitted when an animated put-out ends and the fire is fully gone (B22, 2026-12-17).
signal fire_out

@onready var fatuo: MeshInstance3D = get_node("Area3D/vaseFatuo/fatuo")

@export var selection_outline_material: Material
@onready var vase_fatuo: MeshInstance3D = $Area3D/vaseFatuo

# Fire movement
var fire_time_accum: float = 0.0
var fire_base_speed: float = 1.0
var current_speed: float = 1.0

# Fire state
var fire_enabled: bool = false
var dissolving: bool = false

# Dissolve (fade in / fade out)
var dissolve_duration: float = 1.0  # seconds (user decision 2026-12-17, Task 15; was 1.5 s)
var dissolve_amount: float = 1.0  # 0 = full fire, 1 = no fire
var dissolve_target: float = 1.0

# Deceleration curve of the fire while it goes out
var movement_curve: float = 1.5

func _ready() -> void:
	_set_dissolve(1.0)
	fatuo.material_override.set_shader_parameter("dissolve_invert", false)
	fatuo.material_override.set_shader_parameter("fire_time", 0.0)
	# Task 15: each vessel fades with its own random pattern.
	fatuo.material_override.set_shader_parameter("fade_seed", Vector2(randf(), randf()))
	fatuo.visible = false
	
func set_outline_enabled(enabled: bool, custom_outline_material: Material = null) -> void:
	if vase_fatuo == null:
		return
	var mat := vase_fatuo.get_surface_override_material(0)
	if mat == null:
		return
	if enabled:
		mat.next_pass = custom_outline_material if custom_outline_material != null else selection_outline_material
	else:
		mat.next_pass = null
	
## Lights or puts out the fire. animate = true: fade over dissolve_duration;
## false: at once (used when the board is reset).
func set_lit(lit: bool, animate: bool = true) -> void:
	fire_enabled = lit
	# dissolve_invert as in the original script: true while lighting, false while going out.
	fatuo.material_override.set_shader_parameter("dissolve_invert", lit)
	dissolve_target = 0.0 if lit else 1.0
	if lit:
		fatuo.visible = true
	if animate:
		dissolving = true
	else:
		dissolving = false
		_set_dissolve(dissolve_target)
		fatuo.visible = lit

func is_lit() -> bool:
	return fire_enabled

func _process(delta: float) -> void:
	if not fatuo.visible:
		return  # fire fully out: nothing to animate
	# 1. Dissolve animation
	if dissolving:
		var direction = sign(dissolve_target - dissolve_amount)
		_set_dissolve(clamp(dissolve_amount + direction * delta / dissolve_duration, 0.0, 1.0))
		if is_equal_approx(dissolve_amount, dissolve_target):
			_set_dissolve(dissolve_target)
			dissolving = false
			if not fire_enabled:
				fatuo.visible = false  # an invisible quad still costs pixels
				fire_out.emit()

	# 2. Fire speed follows its intensity (1 = fully lit, 0 = out)
	var fire_intensity = 1.0 - dissolve_amount
	current_speed = fire_base_speed * pow(fire_intensity, movement_curve)

	# 3. Fire movement
	fire_time_accum = fmod(fire_time_accum + delta * current_speed, 1.0)
	fatuo.material_override.set_shader_parameter("fire_time", fire_time_accum)

func _set_dissolve(value: float) -> void:
	dissolve_amount = value
	fatuo.material_override.set_shader_parameter("dissolve_amount", value)

func _on_area_3d_input_event(_camera: Node, event: InputEvent, _event_position: Vector3,
		_normal: Vector3, _shape_idx: int) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			EventBus.SymbolSelected.emit(self)
