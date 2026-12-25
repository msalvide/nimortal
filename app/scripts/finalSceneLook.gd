@tool
extends Node3D
## Colour controls of the final scene (Task 24, 2026-12-25). Select the node
## "world" in finalScene.tscn: the changes show at once in the editor, and the
## values can be animated. No new bake is needed.

## Light with which the pictures were baked (LIGHT in Blender/tools/build_final_scene.py, as sRGB).
const BAKED_LIGHT := Color(0.906, 0.959, 1.0)
## Average colour of the rock: seen only through tiny gaps of the reduced cave mesh.
const ROCK := Color(0.12, 0.125, 0.13)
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


func _ready() -> void:
	_apply()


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
