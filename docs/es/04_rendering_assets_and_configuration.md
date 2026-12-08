# 04 — Renderizado, recursos y configuración

Idioma: [English](../en/04_rendering_assets_and_configuration.md) · **Español** · [Índice](README.md)

## 1. Ajustes de renderizado (`project.godot` → `[rendering]`)

| Clave | Valor | Significado | Etiqueta |
|---|---|---|---|
| `renderer/rendering_method` | `mobile` | Renderizador Forward Mobile (Vulkan en escritorio/Android; D3D12/Metal donde corresponda). **No** es el renderizador Compatibility (OpenGL) que `GODOT_ANDROID_PLAYBOOK.md` recomienda para móviles de gama baja. | [Código] |
| `lights_and_shadows/use_physical_light_units` | `true` | Luces en lux, emisión en nits, exposición de cámara a partir de parámetros físicos. | [Código] |
| `anti_aliasing/quality/msaa_3d` | `2` | MSAA 4× para 3D. | [Código] |
| `anti_aliasing/quality/screen_space_aa` | `1` | FXAA, además del MSAA. | [Código] |
| `anti_aliasing/screen_space_roughness_limiter/amount` | `4.0` | Intensidad del limitador de rugosidad (por defecto 0,25). | [Código] |
| `anti_aliasing/screen_space_roughness_limiter/limit` | `1.0` | Valor máximo del limitador (por defecto 0,18). | [Código] |
| `textures/default_filters/anisotropic_filtering_level` | `3` | Filtrado anisótropo 8× (por defecto 4×). | [Código] |
| `textures/canvas_textures/default_texture_filter` | `0` | Filtrado Nearest para texturas 2D/UI (escalado pixelado de las imágenes de los botones). | [Código] |
| `textures/decals/filter`, `textures/light_projectors/filter` | `0` | Nearest (no se usan decals ni proyectores). | [Código] |
| `textures/lossless_compression/force_png` | `true` | Texturas sin pérdida guardadas como PNG en lugar de WebP. | [Código] |

Pantalla: viewport base 1280 × 720, `stretch/mode = "viewport"` (la escena se renderiza a 1280×720 y se escala), relación de aspecto por defecto (`keep`), sin ajuste de orientación (horizontal por defecto). [Código]

## 2. Entorno e iluminación

- **No existe ningún recurso `WorldEnvironment` / `Environment`** en ninguna escena. El fondo, la luz ambiental y el tone mapping son los valores por defecto del motor; los cuatro cielos HDRI de `textures/environment/` no se usan. [Código]
- La cámara no tiene ningún recurso `CameraAttributes`, así que, con unidades de luz físicas, la exposición es la que trae el motor por defecto. No se observó el efecto visual de los valores bajos de luz (0,5–1,0 lux) ni de la emisión de selección de 0,20 nits. [Código] / [No verificado]
- Luces en `main.tscn`: [Código]

| Luz | Intensidad | Sombras | Notas |
|---|---|---|---|
| `DirectionalLight3D` | 0,5 lux | sí, ortogonal, distancia máx. 5, normal bias 0,929 | |
| `DirectionalLight3D2` | 1,0 lux, ligeramente cian | sí, ortogonal, distancia máx. 70 | |
| `DirectionalLight3D3` | 0,7 lux | no (distancia máx. 0) | apunta hacia abajo en vertical |

- Elementos emisivos: `entryLight` (quad fino detrás de las puertas del templo, emisión `Color(2,2,2)`), el resaltado de las vasijas (emisión verde/roja en el material de mármol compartido) y los fuegos de partículas aditivos. [Código]

## 3. Cámara

`Camera3D` en (71, 14, 0), mirando a lo largo de −X y unos 10° hacia abajo, **FOV 12°** (aspecto de teleobjetivo, poca distorsión de perspectiva). Posiciones usadas por los tweens: [Código]

| Nombre | Posición | Uso |
|---|---|---|
| `cameraOrigin` | (71, 14, 0) | Vista de juego; se restaura en reset (0,5 s, `TRANS_BACK`). |
| `cameraGuardian` | (32, 12, 0), rotación y + 0,55° | Primer plano del Guardián al final de una partida (1 s, `TRANS_CIRC`). |
| `cameraEntry` | (43.4, 9.2, 0) | Vista de la entrada del templo (2 s). |
| `cameraEntryGo` | (31, 7.5, 0) | Aproximación final mientras la pantalla funde a negro (3 s). |

## 4. Materiales y shader

### 4.1 `texture_UV_transform.gdshader`

Un shader `spatial`, convertido desde un StandardMaterial3D (comentario de cabecera: Godot 4.5.1), que añade una transformación de UV: [Código]

$$uv' = R_\theta\big((UV \cdot escala + desplazamiento) - 0.5\big) + 0.5$$

| Uniform | Tipo / hint | Función |
|---|---|---|
| `albedo_tex` | `sampler2D`, `source_color`, blanco por defecto | Albedo |
| `normal_tex` | `hint_normal` | Mapa de normales (`NORMAL_MAP`) |
| `roughness_tex` | `hint_roughness_r` | Rugosidad desde el canal rojo |
| `ao_tex` | blanco por defecto | Oclusión ambiental (ningún material la asigna) |
| `intensidad_normal` | 0–5 | `NORMAL_MAP_DEPTH` |
| `intensidad_roughness` | 0–2 | Multiplicador, limitado a [0, 1] |
| `intensidad_ao` | 0–1 | `AO_LIGHT_AFFECT` |
| `es_mapa_specular` | bool | Invierte el mapa de rugosidad (para mapas specular/gloss) |
| `rotacion_grados` | 0–360 | Rotación de UV alrededor de (0.5, 0.5) |
| `desplazamiento` | vec2 | Desplazamiento de UV |
| `escala` | vec2 | Escala de UV |

Lo usan: `floor.tscn` (escala 10 × 10), las 7 partes de `pilono.tscn` (cada una con su propio desplazamiento/escala/rotación) y `stairs.tscn` (solo albedo). [Código]

### 4.2 Materiales StandardMaterial3D

| Propietario | Texturas | Notas | Etiqueta |
|---|---|---|---|
| Vasija (`vase.tscn`) | `marble_110` basecolor, normal (escala 7,1), roughness | Sub-recurso **compartido por todas las instancias de vasija** (sin `resource_local_to_scene`); el código lo modifica para resaltar. | [Código] / [Inferido] |
| Montaña | `marble_cliff_05` diff, normal, rough | | [Código] |
| Partes del Guardián | materiales casi todos sin textura (`normal_enabled` sin textura en algunos) | Coincide con `appStatus.md`: las texturas finales aún no están aplicadas. | [Código] |
| `mountainEntry` | material por defecto | | [Código] |

## 5. Partículas (`fatuo`)

`GPUParticles3D`, 400 partículas por vasija, billboards aditivos sin sombreado. El lifetime lo fija el código: 4,5 s cuando una vasija se activa, 1,0 s cuando se apaga (para que el fuego se desvanezca rápido) y 0,1 s durante el reset. Con 35 instancias (34 + la vasija extra), puede haber hasta 13.600 partículas vivas cuando las 34 vasijas jugables están activas (la extra nunca emite). [Código] `appStatus.md` ya identifica esto como un riesgo en móviles y menciona un fuego alternativo basado en shader guardado fuera del proyecto. [Código]

## 6. Mallas y tamaño de los archivos de escena

Las mallas están incrustadas en los `.tscn` como texto base64 (formato de escena 4). Los recuentos de vértices siguientes se leen de los archivos de escena e incluyen las mallas de sombra separadas cuando existen. [Código]

| Escena | Tamaño del archivo | Vértices (todas las superficies) | Instancias en `main` |
|---|---|---|---|
| `guardian.tscn` | 227 MB | 1.737.078 (9 superficies) | 1 |
| `pilono.tscn` | 66 MB | 1.188.159 (14 superficies) | 1 |
| `buttonBox.tscn` | 40 MB | 527.258 | 0 (no se usa) |
| `mountain.tscn` | 8,5 MB | 137.291 | 1 |
| `vase.tscn` | 6,8 MB | 102.689 (malla de render 51.489; 102.396 triángulos) | 35 |
| `stairs.tscn` | 71 KB | 1.864 | 1 |
| `floor.tscn` | 3 KB | 32 | 1 |

Solo las 35 vasijas suponen ≈ 3,6 millones de triángulos por fotograma (antes del culling). Junto con el Guardián y el templo, la escena está en el rango de varios millones de triángulos. [Código] (coste de render no medido: [No verificado])

## 7. Vídeo

| Archivo | Códec | Resolución | Fotogramas por segundo | Duración | Se usa |
|---|---|---|---|---|---|
| `videos/0001-0240.ogv` | Theora | 1280 × 720 | 24 fps | 10,0 s (240 fotogramas) | sí, `finalScene` |
| `videos/finalScene.ogv` | Theora | 2550 × 1440 | 24 fps | 10,0 s | no |

Metadatos leídos con `ffprobe` (solo lectura). El temporizador de `finalScene` pausa la reproducción a los 8 s, así que los últimos 2 s (48 fotogramas) nunca se muestran y el fotograma del segundo 8 queda en pantalla. No está documentado si es intencionado. [Código] El contenido visual de los vídeos no se vio. [No verificado]

## 8. Audio

No hay audio: ni archivos de audio, ni nodos `AudioStreamPlayer`, ni configuración de buses de audio. `appStatus.md` indica la música y los efectos de sonido como pendientes. [Código]

## 9. Consideraciones de rendimiento

| Observación | Impacto probable | Etiqueta |
|---|---|---|
| ≈ 309 MB de datos de escena en **texto** analizados al cargar `main.tscn` (mallas base64 decodificadas en el hilo principal, sin carga en hilos) | Causa principal más probable del arranque lento indicado en `appStatus.md` | [Código] / [Inferido] |
| Escena de varios millones de triángulos; 35 vasijas de 102k triángulos | Carga de vértices en la GPU, sobre todo en móviles | [Código] / [Inferido] |
| 13.600 partículas GPU, overdraw aditivo | Coste de fill-rate en móviles | [Inferido] |
| Dos luces direccionales con sombras | Pasadas de sombra adicionales | [Inferido] |
| MSAA 4× + FXAA + anisótropo 8× | Más de lo necesario en móviles de gama baja | [Inferido] |
| Renderizador Mobile (Vulkan) | No disponible o más lento en algunos Android de gama baja; el playbook recomienda `gl_compatibility` | [Inferido] |
| Los 25 `.glb` se importan aunque no se usen (≈ 173 MB de fuentes, más en `.godot/imported/`) | Importaciones más largas; se exportarían si no se excluyen | [Código] / [Inferido] |

No se tomó ninguna medida; son riesgos que hay que confirmar con un perfilado. [No verificado]

## 10. Requisitos para abrir y ejecutar el proyecto

| Requisito | Detalle | Etiqueta |
|---|---|---|
| Godot | 4.5.1 stable (la versión registrada por el editor). Versiones 4.x más nuevas pueden convertir el proyecto al abrirlo. | [Código] |
| Ruta del proyecto | Abrir `app/project.godot` (el proyecto Godot está en `app/`, no en la raíz del repositorio). | [Código] |
| Disco | ≈ 1,7 GB con la caché; ≈ 770 MB sin `.godot/`. | [Código] |
| Primera apertura sin `.godot/` | Godot reimporta todos los recursos (largo). La textura `images/exitActive.png` no se puede reimportar porque falta su archivo fuente: en una copia limpia se perdería la textura de botón pulsado de quit. | [Código] / [Inferido] |
| Blender | No hace falta para ejecutar; las fuentes `.blend` no están en el repositorio. | [Código] |
| Plugins/addons externos | Ninguno (no existe `addons/`). | [Código] |
| Exportación | Sin presets de exportación; la exportación a Android (plantilla Gradle, keystore, AAB) no está configurada. | [Código] |
| Ajustes específicos de plataforma | Ninguno en `project.godot` (sin overrides de Android/iOS). | [Código] |

## 11. Relación con `GODOT_ANDROID_PLAYBOOK.md`

El playbook se escribió para "Join the Points!" (Godot 4.7.2). Puntos relevantes para el estado actual de este proyecto: [Código] / [Inferido]

| Punto del playbook | Estado en este proyecto |
|---|---|
| Usar `gl_compatibility` para móviles de gama baja | Usa `mobile`. |
| `get_tree().quit()` provoca un cierre (SIGABRT) en Android; mejor enviar la tarea a segundo plano | `main._quit()` y `finalScene._quit()` llaman a `get_tree().quit()`. |
| Tiempo de arranque: override del paquete de certificados TLS | No está configurado; es menor comparado con el coste de cargar las escenas. |
| Plantilla de build Gradle, presets de exportación, nombre de paquete, preset de depuración | Nada configurado todavía. |
| Trampa del manifiesto con el bloqueo en vertical | Esta app es horizontal; al exportar habrá que comprobar la declaración equivalente de la característica de pantalla horizontal. [No verificado] |
| Textos EN + ES con test de traducción | Los textos están fijados en inglés en el código (`YOU WIN`, `YOU LOSE`); no hay localización. |
| Tests headless en `app/tests/` | No existen tests. |
| Orden de inicialización de AdMob, intersticial cada 4 tableros | `appStatus.md` prevé anuncios cada cuatro resets; no existe código de anuncios. |
| Versión del motor | 4.5.1 aquí frente a 4.7.2 en el playbook; algunos pasos del playbook pueden variar ligeramente. |
