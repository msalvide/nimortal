
extends Node3D

@onready var fatuo = get_node("Area3D/vaseFatuo/fatuo")

# Movimiento del fuego
var fire_time_accum: float = 0.0
var fire_base_speed: float = 1.0
var current_speed: float = 1.0

# Estado del fuego
var fire_enabled: bool = true
var dissolving: bool = false

# Configuración del dissolve
var dissolve_duration: float = 1.5
var dissolve_amount: float = 0.0
var dissolve_target: float = 0.0

# Curva de desaceleración del fuego
var movement_curve: float = 1.5


func _ready() -> void:

	fatuo.material_override.set_shader_parameter(
		"dissolve_amount", 0.0
	)

	fatuo.material_override.set_shader_parameter(
		"dissolve_invert", false
	)

	fatuo.material_override.set_shader_parameter(
		"fire_time", 0.0
	)


func _process(delta: float) -> void:

	# -----------------------------------------
	# 1. ANIMACIÓN DEL DISSOLVE
	# -----------------------------------------

	if dissolving:

		var direction = sign(dissolve_target - dissolve_amount)

		dissolve_amount += direction * delta / dissolve_duration

		dissolve_amount = clamp(
			dissolve_amount, 0.0, 1.0
		)

		if is_equal_approx(dissolve_amount, dissolve_target):
			dissolve_amount = dissolve_target
			dissolving = false

		fatuo.material_override.set_shader_parameter(
			"dissolve_amount", dissolve_amount
		)

	# -----------------------------------------
	# 2. INTENSIDAD Y VELOCIDAD DEL FUEGO
	# -----------------------------------------

	# 1.0 = fuego completamente encendido
	# 0.0 = fuego completamente apagado

	var fire_intensity = 1.0 - dissolve_amount

	# La velocidad depende de la intensidad
	current_speed = fire_base_speed * pow(
		fire_intensity, movement_curve
	)

	# -----------------------------------------
	# 3. ACTUALIZACIÓN DEL MOVIMIENTO
	# -----------------------------------------

	fire_time_accum += delta * current_speed

	fire_time_accum = fmod(fire_time_accum, 1.0)

	fatuo.material_override.set_shader_parameter(
		"fire_time", fire_time_accum
	)


func _on_area_3d_input_event(
	camera: Node,
	event: InputEvent,
	event_position: Vector3,
	normal: Vector3,
	shape_idx: int
) -> void:

	if event is InputEventMouseButton:

		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:

			fire_enabled = !fire_enabled

			if fire_enabled:

				# ENCENDER: abajo hacia arriba

				fatuo.material_override.set_shader_parameter(
					"dissolve_invert", true
				)

				dissolve_target = 0.0

			else:

				# APAGAR: abajo hacia arriba

				fatuo.material_override.set_shader_parameter(
					"dissolve_invert", false
				)

				dissolve_target = 1.0

			dissolving = true
