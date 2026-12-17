shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque;

uniform vec4 outline_color : source_color = vec4(1.0, 0.15, 0.15, 1.0);
uniform float outline_width : hint_range(0.0, 0.25, 0.005) = 0.03;

void vertex() {
	vec3 n = length(NORMAL) > 0.0001 ? normalize(NORMAL) : normalize(VERTEX);
	VERTEX += n * outline_width;
}

void fragment() {
	ALBEDO = outline_color.rgb;
}