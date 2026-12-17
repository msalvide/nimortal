// NOTE: Shader automatically converted from Godot Engine 4.5.1.stable's StandardMaterial3D.

shader_type spatial;
render_mode unshaded;

// --- TEXTURAS ---
// Los hints por defecto (white, roughness_normal, etc.) evitan errores si dejas un espacio vacío
uniform sampler2D albedo_tex : source_color, hint_default_white;
uniform sampler2D normal_tex : hint_normal;
uniform sampler2D roughness_tex : hint_roughness_r;
uniform sampler2D ao_tex : hint_default_white;

// --- INTENSIDADES Y AJUSTES ---
uniform float intensidad_normal : hint_range(0.0, 5.0) = 1.0;
uniform float intensidad_roughness : hint_range(0.0, 2.0) = 1.0;
uniform float intensidad_ao : hint_range(0.0, 1.0) = 1.0;

// Activa esto si en el espacio de Roughness pusiste un mapa Specular/Glossiness
uniform bool es_mapa_specular = false;

// --- TRANSFORMACIÓN UV ---
uniform float rotacion_grados : hint_range(0.0, 360.0) = 0.0;
uniform vec2 desplazamiento = vec2(0.0, 0.0);
uniform vec2 escala = vec2(1.0, 1.0);

vec2 rotar_uv(vec2 uv, float angulo) {
    float rad = radians(angulo);
    mat2 rot_matrix = mat2(
        vec2(cos(rad), -sin(rad)),
        vec2(sin(rad), cos(rad))
    );
    return (rot_matrix * (uv - 0.5)) + 0.5;
}

void fragment() {
    vec2 uv_mod = (UV * escala) + desplazamiento;
    uv_mod = rotar_uv(uv_mod, rotacion_grados);

    // 1. Albedo
    ALBEDO = texture(albedo_tex, uv_mod).rgb;

    // 2. Normal Map e Intensidad
    NORMAL_MAP = texture(normal_tex, uv_mod).rgb;
    NORMAL_MAP_DEPTH = intensidad_normal;

    // 3. Roughness (o conversión desde Specular)
    float rough_val = texture(roughness_tex, uv_mod).r;
    if (es_mapa_specular) {
        rough_val = 1.0 - rough_val; // Invierte el mapa si es Specular/Gloss
    }
    ROUGHNESS = clamp(rough_val * intensidad_roughness, 0.0, 1.0);

    // 4. Ambient Occlusion (AO)
    AO = texture(ao_tex, uv_mod).r;
    AO_LIGHT_AFFECT = intensidad_ao;
}
