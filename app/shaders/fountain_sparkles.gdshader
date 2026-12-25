shader_type spatial;
// Task 24: small rhombs that rise inside the light column. One mesh, moved here;
// each corner carries its rhomb's centre (VERTEX), its corner offset (UV) and
// COLOR = speed, twinkle phase, twinkle rate.
// ALPHA puts them in the transparent pass, after the light column (render_priority 1),
// so that its haze does not wash out their colour.
render_mode unshaded, cull_disabled, shadows_disabled;

uniform vec3 sparkle_colour : source_color = vec3(0.95, 0.98, 1.0);
// Seconds of rise so far; finalSceneLook.gd adds to it, so that the speed can change without jumps.
uniform highp float rise = 0.0;
uniform float bottom = 0.34;
uniform float top = 3.5;

void vertex() {
	float height = top - bottom;
	float y = mod(VERTEX.y - bottom + rise * mix(0.10, 0.32, COLOR.r), height);
	float size = 0.75 + 0.25 * sin(6.2832 * (COLOR.g + TIME * mix(0.2, 0.7, COLOR.b)));
	size *= smoothstep(0.0, 0.12, y) * smoothstep(0.0, 0.12, height - y);
	VERTEX = vec3(VERTEX.x, bottom + y, VERTEX.z) + vec3(UV * size, 0.0);
}

void fragment() {
	ALBEDO = sparkle_colour;
	ALPHA = 1.0;
}
