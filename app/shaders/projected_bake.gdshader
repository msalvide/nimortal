shader_type spatial;
// Task 24: baked picture projected from a fixed point (Blender/tools/bake_final_scene.py).
// The place in the picture comes from the 3D position, so the meshes need no UVs.
// Right only near the camera path of the final scene. Values: Blender/final_scene_bake/projector.json
render_mode unshaded, cull_disabled, shadows_disabled;

uniform sampler2D picture : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 projector_position = vec3(0.0, 0.395, 5.625);
uniform float projector_pitch_deg = 7.25;
uniform vec2 tan_half = vec2(0.808052, 0.404026);

varying highp vec3 seen;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - projector_position;
	float a = radians(projector_pitch_deg);
	seen = vec3(p.x, cos(a) * p.y + sin(a) * p.z, -sin(a) * p.y + cos(a) * p.z);
}

void fragment() {
	vec2 uv = seen.xy / (-seen.z * 2.0 * tan_half);
	ALBEDO = texture(picture, vec2(0.5 + uv.x, 0.5 - uv.y)).rgb;
}
