shader_type spatial;
render_mode unshaded;

// Uniforms de Fuego
uniform sampler2D noise_texture : hint_default_white, filter_nearest, repeat_enable;
uniform sampler2D mask_texture : hint_default_white;
uniform vec4 base_color: source_color = vec4(1.0, 0.75, 0.3, 1.0);
uniform vec4 edge_color: source_color = vec4(1.0, 0.1, 0.0, 1.0);
uniform float fire_alpha: hint_range(0.0, 1.0) = 1.0;
uniform float fire_filter: hint_range(0.0, 3.0) = 0.2;
uniform float fire_power: hint_range(0.0, 20.0) = 10;
uniform float fire_speed_x = 0.0;
uniform float fire_speed_y: hint_range(0.0, 1.0) = 1.0;

// Uniforms del efecto dissolve
uniform float dissolve_amount : hint_range(0.0, 1.0) = 0.0; // 0 = normal, 1 = apagado del todo
uniform float dissolve_softness : hint_range(0.0, 0.5) = 0.05; // Borde suave del corte
uniform bool dissolve_invert = false; // false = abajo→arriba, true = arriba→abajo

uniform float fire_time = 0.0; // Lo controlaremos por script

// Flame outline (Task 15, 2026-12-17): width of the flame at its base and at its
// top, relative to mask_texture. 1.0 and 1.0 = the original vertical outline.
uniform float cone_base_width : hint_range(0.3, 2.0) = 1.0;
uniform float cone_top_width : hint_range(0.3, 2.0) = 1.0;

// The lowest part of the flame narrows to the mouth of the vessel (2026-12-25), so
// that it can start inside the opening without showing beside it.
// base_pinch: width taken away at the very base (0 = none); base_pinch_height: part of the flame.
uniform float base_pinch : hint_range(0.0, 0.6) = 0.0;
uniform float base_pinch_height : hint_range(0.01, 0.3) = 0.08;

// Random fade (Task 15): 0 = pure bottom-to-top cut (original), 1 = random
// patches only. fade_seed shifts the random pattern per vessel (set by vase.gd).
uniform float fade_random : hint_range(0.0, 1.0) = 0.0;
uniform float fade_noise_scale : hint_range(0.25, 4.0) = 1.5;
uniform vec2 fade_seed = vec2(0.0);

// Soft side edge (Task 16, 2026-12-19, user option A). The colour used to be
// darkened by the mask towards the sides while the opacity stayed near full,
// which drew a dark rim. edge_brightness keeps the colour bright up to the
// edge (0 = original darkening, 1 = none); edge_fade fades the opacity over
// that part of the mask (0 = original, larger = wider soft edge).
uniform float edge_brightness : hint_range(0.0, 1.0) = 0.0;
uniform float edge_fade : hint_range(0.0, 1.0) = 0.0;

void vertex() {
	// Billboard around the vertical axis (decision of 2026-12-08, B24): the
	// flame keeps the vessel's position and scale but not its rotation, so the
	// random turn of each vessel does not reach it, and it stays upright.
	// Same construction as Godot's StandardMaterial3D "Y-Billboard".
	vec3 up = vec3(0.0, 1.0, 0.0);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(cross(up, INV_VIEW_MATRIX[2].xyz)), 0.0),
		vec4(up, 0.0),
		vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, up)), 0.0),
		MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec2 uv = UV + vec2(0.0, fire_time);
	float fire_noise = texture(noise_texture,uv).r;
	// Cone: the outline narrows from the base (UV.y = 1) to the top (UV.y = 0).
	float cone_width = mix(cone_top_width, cone_base_width, UV.y);
	cone_width *= 1.0 - base_pinch * smoothstep(1.0 - base_pinch_height, 1.0, UV.y);
	float mask = texture(mask_texture, vec2(0.5 + (UV.x - 0.5) / cone_width, uv.y)).r;

    // --- 1. CONTROL DE LA FORMA DE LA LLAMA (NO SE INVIERTE) ---
    // Esta variable siempre define la 'cima' de la llama en 1.0 (UV.y = 1.0).
    // Esto mantiene la llama orientada correctamente, sin importar el 'dissolve_invert'.
    float flame_shape_y = UV.y;
    
    // El ruido de la llama usa 'flame_shape_y' para su forma:
	float noise = (fire_noise * (fire_filter + flame_shape_y) - fire_filter) * flame_shape_y * fire_power * mask;
    
	vec4 fire_color = mix(edge_color, base_color, fire_noise);
	ALBEDO = fire_color.rgb * mix(mask, 1.0, edge_brightness);

// --- 2. EJE DE CORTE DEL DISSOLVE (SÍ SE INVIERTE) ---
	float noise_d = texture(noise_texture, UV * 2.0 + TIME * 0.5).r;

    // Eje de Corte Normalizado (dissolve_cut_y):
    // Este valor SIEMPRE es 0.0 donde el disuelto comienza (zona cortada primero).
	
	// Eje de corte: 0 = base, 1 = cima
	float dissolve_cut_y = 1.0 - UV.y;
    
    // Si 'dissolve_invert' es verdadero, invertimos el eje del corte.
    // Esto hace que el corte comience en UV.y=1.0 (cima) e incremente hacia UV.y=0.0 (base).
	if (dissolve_invert) {
    	dissolve_cut_y = UV.y;
	}    
    // Altura de corte con ruido, usando el eje de corte (dissolve_cut_y):
    float height_control = dissolve_cut_y + (noise_d - 0.5) * dissolve_softness * 2.0;
	// Random patches (Task 15): a static noise pattern per vessel, normalised from
	// the texture range (about 0.46..1) to 0..1, mixed with the vertical cut.
	float patch = clamp((texture(noise_texture, UV * fade_noise_scale + fade_seed).r - 0.46) / 0.54, 0.0, 1.0);
	height_control = mix(height_control, patch, fade_random);

    // Aplicación del Smoothstep (la misma lógica de normalización de mi respuesta anterior):
    // dissolve_amount = 0.0 -> Corte en 0.0 (fuego encendido)
    // dissolve_amount = 1.0 -> Corte en 1.0 (fuego apagado)
	// The threshold runs from -softness to 1 so that the flame is whole at 0 and gone at 1.
	float threshold = dissolve_amount * (1.0 + dissolve_softness) - dissolve_softness;
	float dissolve_mask = smoothstep(threshold, threshold + dissolve_softness, height_control);
	

	float edge = edge_fade > 0.0 ? smoothstep(0.0, edge_fade, mask) : 1.0;
	ALPHA = fire_alpha * clamp(noise, 0.0, 1.0) * dissolve_mask * edge;
}
