@tool
extends Node3D
## Controls of the final scene: colours, brightness and speed of the sparkles (Task 24, 2026-12-25). Select the node
## "world" in finalScene.tscn: the changes show at once in the editor, and the
## values can be animated. No new bake is needed.

## Light with which the pictures were baked (LIGHT in Blender/tools/build_final_scene.py, as sRGB).
const BAKED_LIGHT := Color(0.906, 0.959, 1.0)
## Average colour of the rock: seen only through tiny gaps of the reduced cave mesh.
const ROCK := Color(0.12, 0.125, 0.13)
const SPARKLES := 700
const PICTURES := ["cave", "props", "statues"]

## Colour of the fountain: its glow, the sparkles and the light it throws on cave and statues.
@export_color_no_alpha var light_colour := BAKED_LIGHT:
	set(value):
		light_colour = value
		_apply()
## Extra colour over cave, floor and statues only; white changes nothing.
@export_color_no_alpha var scene_tint := Color.WHITE:
	set(value):
		scene_tint = value
		_apply()
## Brightness of cave, floor and statues; 1 is as baked.
@export_range(0.0, 3.0, 0.01) var scene_brightness := 1.0:
	set(value):
		scene_brightness = value
		_apply()

## Speed of the rising sparkles: 1 is slow (0.10 to 0.32 metres per second), 3 is three times that.
@export_range(0.0, 10.0, 0.1) var sparkle_speed := 3.0

var _rise := 0.0


func _ready() -> void:
	$sparkles.mesh = _sparkle_mesh()
	_material("sparkles").set_shader_parameter("rise", 0.0)  # the material outlives the scene
	_apply()


func _process(delta: float) -> void:
	_rise += delta * sparkle_speed
	_material("sparkles").set_shader_parameter("rise", _rise)


## Editor only: the mesh and the position of the sparkles do not go into the scene file.
func _notification(what: int) -> void:
	if what == NOTIFICATION_EDITOR_PRE_SAVE:
		$sparkles.mesh = null
		_material("sparkles").set_shader_parameter("rise", null)
	elif what == NOTIFICATION_EDITOR_POST_SAVE:
		$sparkles.mesh = _sparkle_mesh()


func _apply() -> void:
	if not is_node_ready():
		return
	var light := _linear(light_colour)
	var tint := light / _linear(BAKED_LIGHT) * _linear(scene_tint) * scene_brightness
	for part: String in PICTURES:
		_material(part).set_shader_parameter("tint", tint)
	var rock := _linear(ROCK) * tint
	$Camera3D.environment.background_color = Color(rock.x, rock.y, rock.z).linear_to_srgb()
	_material("light").set_shader_parameter("light_colour", light)
	_material("sparkles").set_shader_parameter("sparkle_colour", light_colour.lerp(Color.WHITE, 0.5))


func _material(part: String) -> ShaderMaterial:
	return get_node(part).material_override


func _linear(colour: Color) -> Vector3:
	var c := colour.srgb_to_linear()
	return Vector3(c.r, c.g, c.b)


## One mesh with all the rhombs; the shader fountain_sparkles moves them.
func _sparkle_mesh() -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 24
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in SPARKLES:
		var angle := rng.randf() * TAU
		var radius := 0.36 * sqrt(rng.randf())
		var centre := Vector3(radius * cos(angle), rng.randf_range(0.34, 3.5), radius * sin(angle))
		var tall := rng.randf_range(0.014, 0.036)
		var wide := tall * rng.randf_range(0.45, 0.7)
		var motion := Color(rng.randf(), rng.randf(), rng.randf())
		for corner: Vector2 in [Vector2(-wide, 0), Vector2(0, tall), Vector2(wide, 0), Vector2(0, -tall)]:
			st.set_color(motion)
			st.set_uv(corner)
			st.add_vertex(centre)
		for k: int in [0, 1, 2, 0, 2, 3]:
			st.add_index(i * 4 + k)
	return st.commit()
