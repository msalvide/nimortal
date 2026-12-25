shader_type spatial;
// Task 24: light column of the fountain: one flat rectangle through its axis, facing the camera.
// Glass edge, inner haze and wide halo are computed from the distance to the axis.
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;

// Both colours are linear values, without the source_color hint.
uniform vec3 light_colour = vec3(1.0, 0.56, 0.20);
// Colour behind the column; the glow is added to it in linear light, as in Blender.
uniform vec3 behind = vec3(0.073, 0.030, 0.0086);
uniform float glass = 2.2;
uniform float haze = 0.22;
uniform float halo = 0.26;

varying vec2 at;  // metres: x from the axis, y above the floor

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xy;
}

// How much the wall of a cylinder faces the camera: 1 on the axis, 0 at the edge.
float facing(float x, float radius) {
	return sqrt(max(0.0, 1.0 - x * x / (radius * radius)));
}

void fragment() {
	float radius = 0.44 - 0.0076 * (at.y - 0.32);
	float inside = clamp((radius - abs(at.x)) / 0.012, 0.0, 1.0) * step(0.32, at.y);  // soft over about 1.5 pixels
	float light = halo * pow(facing(at.x, 1.15), 5.0) * smoothstep(0.0, 0.5, at.y);
	light += inside * glass * pow(1.0 - facing(at.x, radius), 5.0);
	light += haze * pow(facing(at.x, radius - 0.08), 0.8) * step(0.32, at.y);
	// This pass adds ALBEDO directly to the screen colours (measured in Godot 4.5.1,
	// Compatibility): give it the difference that the light makes there.
	vec3 g = vec3(1.0 / 2.2);
	ALBEDO = pow(behind + light_colour * light, g) - pow(behind, g);
}
