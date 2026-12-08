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
	////////////////////////////////////////////////////////////////////
	//vec2 uv = UV + TIME * vec2(fire_speed_x, fire_speed_y);
	vec2 uv = UV + vec2(0.0, fire_time);
	float fire_noise = texture(noise_texture,uv).r;
	float mask = texture(mask_texture, uv).r;

    // --- 1. CONTROL DE LA FORMA DE LA LLAMA (NO SE INVIERTE) ---
    // Esta variable siempre define la 'cima' de la llama en 1.0 (UV.y = 1.0).
    // Esto mantiene la llama orientada correctamente, sin importar el 'dissolve_invert'.
    float flame_shape_y = UV.y;
    
    // El ruido de la llama usa 'flame_shape_y' para su forma:
	float noise = (fire_noise * (fire_filter + flame_shape_y) - fire_filter) * flame_shape_y * fire_power * mask;
    
	vec4 fire_color = mix(edge_color, base_color, fire_noise);
	ALBEDO = fire_color.rgb * mask;

// --- 2. EJE DE CORTE DEL DISSOLVE (SÍ SE INVIERTE) ---
	float noise_d = texture(noise_texture, UV * 2.0 + TIME * 0.5).r;

    // Eje de Corte Normalizado (dissolve_cut_y):
    // Este valor SIEMPRE es 0.0 donde el disuelto comienza (zona cortada primero).
    //float dissolve_cut_y = UV.y;
	
	// Eje de corte: 0 = base, 1 = cima
	float dissolve_cut_y = 1.0 - UV.y;
    
    // Si 'dissolve_invert' es verdadero, invertimos el eje del corte.
    // Esto hace que el corte comience en UV.y=1.0 (cima) e incremente hacia UV.y=0.0 (base).
    //if (dissolve_invert) {
    //    dissolve_cut_y = 1.0 - UV.y;
    //}
	if (dissolve_invert) {
    	dissolve_cut_y = UV.y;
	}    
    // Altura de corte con ruido, usando el eje de corte (dissolve_cut_y):
    float height_control = dissolve_cut_y + (noise_d - 0.5) * dissolve_softness * 2.0;

    // Aplicación del Smoothstep (la misma lógica de normalización de mi respuesta anterior):
    // dissolve_amount = 0.0 -> Corte en 0.0 (fuego encendido)
    // dissolve_amount = 1.0 -> Corte en 1.0 (fuego apagado)
	float dissolve_mask = smoothstep(dissolve_amount, dissolve_amount + dissolve_softness, height_control);
	

	ALPHA = fire_alpha * clamp(noise, 0.0, 1.0) * dissolve_mask;
}
	
	////////////////////////////////////////////////////////////////////
	/*
	vec2 uv = UV + TIME * vec2(fire_speed_x, fire_speed_y);
	float fire_noise = texture(noise_texture,uv).r;
	float mask = texture(mask_texture, uv).r;

    // --- 1. CONTROL DE DIRECCIÓN DE LLAMA (Y EJE DEL DISUELTO) ---
    // Esta variable define qué extremo de la malla es la 'cima' (donde flame_uv_y = 1.0).
    float flame_uv_y = UV.y;
    if (dissolve_invert) {
        // Si invertido: la 'cima ruidosa' (flame_uv_y=1.0) se mueve a la base de la malla (UV.y=0.0).
        flame_uv_y = 1.0 - UV.y;
    }
    
    // El ruido de la llama usa 'flame_uv_y' para su forma.
	float noise = (fire_noise * (fire_filter + flame_uv_y) - fire_filter) * flame_uv_y * fire_power * mask;
    
	vec4 fire_color = mix(edge_color, base_color, fire_noise);
	ALBEDO = fire_color.rgb * mask;

// --- 2. DISSOLVE ORGÁNICO ---
	float noise_d = texture(noise_texture, UV * 2.0 + TIME * 0.5).r;

    // Altura de corte con ruido, usando el eje Y ajustado (flame_uv_y).
    float height_control = flame_uv_y + (noise_d - 0.5) * dissolve_softness * 2.0;

    // **CLAVE:** Invertimos el 'dissolve_amount' solo si el modo NO está invertido.
    // Esto asegura que 1.0 siempre significa "apagado" sin importar la dirección.
    float final_threshold = dissolve_amount;
    
    // Si NO está invertido, disolver DE ARRIBA HACIA ABAJO.
    // Para disolver desde la cima, el corte debe empezar cuando flame_uv_y es 1.0.
    // Usamos 1.0 - flame_uv_y para invertir el eje Y para el smoothstep.
    if (!dissolve_invert) {
        height_control = 1.0 - height_control;
    }
    
    // El smoothstep siempre usa la variable ya ajustada:
	float dissolve_mask = smoothstep(final_threshold, final_threshold + dissolve_softness, height_control);
	

	ALPHA = fire_alpha * clamp(noise, 0.0, 1.0) * dissolve_mask;
	
}
*/
