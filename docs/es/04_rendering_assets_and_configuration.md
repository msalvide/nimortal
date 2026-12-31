# 04 — Renderizado, recursos y configuración

Idioma: [English](../en/04_rendering_assets_and_configuration.md) · **Español** · [Índice](README.md)

## 1. Ajustes de renderizado (`project.godot` → `[rendering]`)

| Clave | Valor | Significado | Etiqueta |
|---|---|---|---|
| `renderer/rendering_method` | `gl_compatibility` | Renderizador Compatibility (OpenGL 3.3 en escritorio, OpenGL ES 3 en Android), como recomienda el playbook para teléfonos de gama baja (Tarea 7). | [Código] |
| `renderer/rendering_method.mobile` | `gl_compatibility` | Necesario: sin él, los teléfonos usarían el renderizador `mobile` por defecto. | [Código] |
| `textures/vram_compression/import_etc2_astc` | `true` | Compresión de texturas ETC2/ASTC, necesaria para exportar a Android (Tarea 4). | [Código] |
| `anti_aliasing/quality/msaa_3d` | `2` | MSAA 4× para 3D (el valor 2 = 4×; las notas de la Tarea 7 dicen "2×" por error). Sin coste medible en el A11. | [Código] [Prueba] |
| `scaling_3d/scale` | `0.75` | 3D dibujado al 75 % de la resolución y escalado (Tarea 16, propietario 2026-12-19): vista principal en el A11 37,1 fps al 100 %, 47,6 fps al 75 %. La UI sigue a resolución completa. | [Código] [Prueba] |
| `lights_and_shadows/use_physical_light_units` | `true` | Ya no tiene efecto visible: no hay luces y todos los materiales son sin sombreado. | [Código] / [Inferido] |
| `anti_aliasing/screen_space_roughness_limiter/*` | amount 4.0, limit 1.0 | No tiene efecto en materiales sin sombreado. | [Código] / [Inferido] |
| `textures/default_filters/anisotropic_filtering_level` | `3` | Filtrado anisótropo 8× (ayuda a la textura de la escalinata vista en ángulo bajo). | [Código] |
| `textures/canvas_textures/default_texture_filter` | `0` | Filtrado nearest para texturas 2D/UI (las imágenes de botón importadas a 256² se dibujan a 75–192 px). | [Código] |
| `textures/decals/filter`, `textures/light_projectors/filter` | `0` | Nearest (no se usan decals ni proyectores). | [Código] |
| `textures/lossless_compression/force_png` | `true` | Texturas sin pérdida guardadas como PNG en lugar de WebP. | [Código] |

El FXAA (`screen_space_aa`) se eliminó en la Tarea 7: el renderizador Compatibility no lo admite y solo registraba un aviso. [Código]

Pantalla: viewport base de 1280 × 720, `stretch/mode = "viewport"`, aspecto `expand`, horizontal. Las pantallas más anchas muestran más escena a los lados en lugar de barras negras; la UI está anclada (salir arriba a la derecha, los tres botones de acción en columna a la derecha, Tarea 16) y la tarjeta del acantilado cubre 20:9 en todas las posiciones de cámara (Tareas 13 y 16, B25). [Código] [Prueba]

## 2. Entorno e iluminación

- **Sin luces y sin `WorldEnvironment`.** Todos los materiales del juego son sin sombreado (`shading_mode = 0`) y muestran una textura en la que el propietario horneó la iluminación en Blender (rediseño, 2026-12-17). Esto sigue el presupuesto artístico (documento 06): en el teléfono de referencia, las luces y las sombras en tiempo real eran el mayor coste por píxel. [Código] [Prueba]
- La oscuridad de la entrada del templo es un quad negro sin sombreado (`mountainEntry`). La "fuente de la vida eterna" que se ve al abrirse las puertas es un quad blanco fino sin sombreado (`entryLight`) delante de él. [Código]
- Los resaltados son contornos (sección 4.2), no emisión. [Código]

## 3. Cámara

`Camera3D` en (71, 14, 0), mirando a lo largo de −X y 9,48° hacia abajo, **FOV 10,01°** (aspecto de teleobjetivo, poca distorsión de perspectiva). La Tarea 16 (propietario, 2026-12-19) acercó la cámara 1,2× (antes 12° y 10° hacia abajo): las vasijas ocupan el 61 % del ancho en lugar del 51 %, la parte superior del Guardián queda 20 px por debajo del borde superior y los botones pasaron al lado derecho para dejar sitio. El zoom vale para todas las posiciones de cámara de abajo. Posiciones que usan los tweens de `main.gd`: [Código] [Prueba]

| Nombre | Posición | Uso |
|---|---|---|
| `cameraOrigin` | (71, 14, 0) | Vista de juego; se restaura en el reset (0,5 s, `TRANS_BACK`). |
| `cameraGuardian` | (32, 12, 0), rotación y + 0,55° | Primer plano del Guardián al final de una partida (1 s, `TRANS_CIRC`). |
| `cameraEntry` | (43.4, 9.2, 0) | Vista de la entrada del templo (2 s). |
| `cameraEntryGo` | (31, 7.5, 0) | Aproximación final mientras la pantalla funde a negro (3 s). |

## 4. Materiales y shaders

### 4.1 Materiales horneados sin sombreado

| Propietario | Material | Textura | Etiqueta |
|---|---|---|---|
| Vasija (`vase.tscn`) | `StandardMaterial3D`, sin sombreado, **local a la escena** | `vaseMaterial.png` 1024² | [Código] |
| Templo (`temple.tscn`) | sin sombreado | `templeMaterial.png` 1024² (horneado con Cycles, iluminación incluida; Tarea 16). La parte trasera del dintel y el suelo del nicho los pinta `fix_lintel_band.py`: están a la misma altura y el horneado los dejaba negros (Tarea 24) | [Código] |
| Puertas del templo (`templeDoor.tscn`) | sin sombreado; puerta derecha `uv1_offset` 0.5 (`temple.tscn`) | `templeDoorMaterial.png` 512 × 1024, los frentes de las dos puertas lado a lado (horneado con Cycles por `bake_doors.py`; Tarea 17) | [Código] |
| Escalinata | sin sombreado | `stairsMaterial.png` 1024² | [Código] |
| Tarjeta de la montaña (en `main.tscn`) | sin sombreado | `mountainMaterial.png` 2048² (render desde la cámara de juego; Tarea 16) | [Código] |
| Cabeza, casco y collar del Guardián | sin sombreado | `guardianMaterial.png`, `helmetMaterial.png`, `neckdressMaterial.png`, 1024² cada una (Tarea 23: mármol blanco, vetas cálidas, símbolos tallados en naranja; `bake_guardian.py`) | [Código] |
| `mountainEntry` / `entryLight` | negro sin sombreado / blanco sin sombreado | — | [Código] |
| Escena final: cueva, accesorios, estatuas | `projected_bake.gdshader`, sin sombreado | `finalScene_cave.png`, `finalScene_props.png`, `finalScene_statues.png`, 2048 × 1024 cada una (sección 8) | [Código] |

### 4.2 Shaders de contorno (`selectObjectShader.gdshader`, `outline_solver.gdshader`)

Ambos son el mismo shader de "casco invertido" (inverted hull): `unshaded, cull_front`; el vértice se desplaza hacia fuera según su normal en `outline_width`, y el fragmento pinta `outline_color`. `vase.gd::set_outline_enabled()` lo asigna como `next_pass` del material de la vasija, de modo que dibuja un borde de color alrededor de la vasija. [Código]

| Shader | Instancia | Color | Grosor | Uso |
|---|---|---|---|---|
| `selectObjectShader` | `vase.tscn` → `selection_outline_material` | verde (0, 0.77, 0) | 0.05 | Selección del jugador |
| `outline_solver` | `main.tscn` → `solver_outline_material` | rojo (1, 0.15, 0.16) | 0.05 | Elección del solver (mismo rojo para una jugada ganadora y una aleatoria, Tarea 6 / B17) |

El alfa de `outline_color` (0,49) no se usa: el shader solo escribe `ALBEDO`, así que el contorno es opaco. [Código]

### 4.3 Shader del fuego (`quadMeshShader.gdshader`)

Un shader `spatial`, `unshaded`, en un quad por vasija (`fatuo`), con un `ShaderMaterial` **local** por vasija (Tarea 6). [Código]

- **Billboard alrededor del eje vertical** (Tarea 6, B24): `MODELVIEW_MATRIX` se reconstruye solo a partir de la posición y la escala del modelo, como el "Y-Billboard" de Godot. Por eso la rotación aleatoria de la vasija no gira la llama, y la llama se mantiene vertical. [Código] [Prueba]
- **Llama:** una textura de ruido desplazada con `fire_time` (que controla `vase.gd`), con forma dada por una curva de máscara y `fire_filter`/`fire_power`, coloreada entre `edge_color` y `base_color`. Desde la Tarea 15 el contorno es cónico: `cone_base_width` 1.3 en la base, `cone_top_width` 0.6 en la punta (propietario, 2026-12-17). [Código] [Prueba] Desde la Tarea 16 el borde lateral es suave (propietario, 2026-12-19, versión 2 de 3): `edge_brightness` 1.0 mantiene el color brillante hasta el borde (la máscara lo oscurecía mientras la opacidad seguía casi completa, lo que dibujaba un borde violeta oscuro) y `edge_fade` 0.5 desvanece la opacidad en la mitad exterior de la máscara. Ambos valen 0 por defecto (el aspecto anterior). Sin coste medible en el A11 (47,6 → 47,3 fps). [Código] [Prueba] Desde la Tarea 24 el 8 % inferior de la llama se estrecha hasta la boca (`base_pinch` 0.25, `base_pinch_height` 0.08) y el quad está 0,08 más bajo, así que no se ve hueco entre el borde y el fuego. [Código] [Prueba]
- **Disolución:** `dissolve_amount` 0 = fuego completo, 1 = sin fuego; `dissolve_invert` elige el sentido (encender o apagar). Desde la Tarea 15 el corte de abajo arriba se mezcla con un patrón aleatorio fijo por vasija (`fade_random` 0.5, `fade_noise_scale` 1.5, `fade_seed` puesto por `vase.gd`) con bordes suaves (`dissolve_softness` 0.3), así que desaparecen manchas suaves mientras el apagado sube. `vase.gd` lo mueve durante 1,0 s (antes 1,5 s) y frena la llama a medida que se desvanece. Todos los valores los eligió el propietario el 2026-12-17 a partir de imágenes comparativas. [Código] [Prueba]

## 5. Fuego (historia)

El fuego de partículas (`GPUParticles3D`, 400 partículas por vasija) se abandonó en la Tarea 6. En el A11 costaba ≈ 95 ms por fotograma y se veía mal. Lo sustituyó el fuego por shader. Su quad se oculta cuando el fuego se ha apagado del todo, porque un quad invisible sigue costando píxeles. [Código] [Prueba]

## 6. Mallas y tamaños de los archivos de escena

Las mallas están incrustadas en los `.tscn`, salvo el templo tallado y la tarjeta del acantilado (Tarea 16) y la puerta del templo (Tarea 17), que son archivos OBJ en `app/meshes/carved/` creados por `Blender/tools/bake_carved.py` y `bake_doors.py`. El símbolo del templo en el muro sobre el Guardián se quitó en la Tarea 17 (`SYMBOL_ON = False` en `build_carved_poc.py`): ahora está en las puertas. Tarea 22: la fachada lleva las inscripciones y figuras del propietario (`templeInscriptions.png`, `templeWalls.png`, mapas UV hechos a mano), y sus 18 agujeros cuadrados al azar se cambiaron por 4 fijos (0,276 m, alineados con la parte alta de los canales de los mástiles). Los triángulos se leen de los archivos de escena y OBJ (solo la malla de render). [Código] Tarea 23: el casco y el collar del Guardián son archivos OBJ en `app/meshes/guardian/` creados por `bake_guardian.py`. Tarea 24: la escena final usa tres archivos OBJ en `app/meshes/finalScene/` (sección 8).

| Elemento | Archivo (tamaño) | Triángulos | Instancias | Total |
|---|---|---|---|---|
| Vasija | `vase.tscn` (129 KB) | 2.176 + quad del fuego 2 | 34 | 74.052 |
| Cabeza del Guardián | `guardian.tscn` (7,5 MB) | 20.000 (12.352 vértices, 20 blend shapes) | 1 | 20.000 |
| Casco / collar del Guardián | `app/meshes/guardian/helmet.obj`, `neckdress.obj` (Tarea 23) | 6.320 / 6.100 | 1 | 12.420 |
| Templo | `meshes/carved/temple_carved.obj` (27 KB) | 329 | 1 | 329 |
| Puertas del templo | `meshes/carved/temple_door.obj` (1 KB) | 12 | 2 | 24 |
| Escalinata | `stairs.tscn` (23 KB) | 390 | 1 | 390 |
| Tarjeta de la montaña, entrada, luz | `meshes/carved/mountain_card.obj` (316 KB), `main.tscn` | 3.584 + 32 + 2 | 1 | 3.618 |
| **Escena** | | | | **≈ 111 k** |

El 2026-12-05 la escena tenía ≈ 3,5 M de triángulos y ≈ 309 MB de escenas de texto. [Código]

La mayor parte del archivo del Guardián son los datos de las blend shapes. La cabeza está en el límite superior del presupuesto artístico, y con el casco y el collar el Guardián lo supera (documento 06). Aun así funciona al límite de fotogramas. [Código] [Prueba]

Límite conocido de la cabeza low-poly (Tarea 9): el interior de la boca abierta muestra algunos triángulos dentados de cerca. [Prueba]

## 7. Fuentes de Blender y herramientas

| Archivo | Contenido |
|---|---|
| `Blender/Nimortal.blend` | La escena completa, con los modelos low-poly y las texturas horneadas (propietario). |
| `Blender/guardian.blend` | Solo el Guardián, cabeza densa original: 143.820 triángulos, 51 shape keys ARKit, acciones NLA `win`/`lose` (84 fotogramas a 24 fps = 3,5 s), sin texturas (propietario). |
| `Blender/guardian_lowpoly.blend` | Salida de `decimate_guardian.py`: 20.000 triángulos, 10.047 vértices, 20 shape keys, NLA `win`/`lose`. |
| `Blender/NimortalCarved.blend` | Templo tallado y acantilado (Tareas 16, 17 y 22) y, desde la Tarea 23, la referencia del Guardián (cabeza densa, casco, collar) con sus materiales de mármol blanco: fuente del templo, la tarjeta del acantilado, las puertas y el Guardián horneados (`bake_carved.py`, `bake_doors.py`, `bake_guardian.py`). Después de cada `bake_carved.py`, ejecutar una vez `fix_lintel_band.py` (Tarea 24). La fachada está editada a mano (mapas UV de las inscripciones del propietario; agujeros movidos una vez con `facade_holes.py`, Tarea 22): `build_carved_poc.py` rechaza la construcción completa o `--temple-only` sin `--force`, que reconstruirían la fachada y perderían ese trabajo. `--cliff-only` y `--ground-only` siguen funcionando. |
| `Blender/finalScene_reference_01.blend` | Los dos cuerpos base (hombre, mujer) con sus rigs, casco, gorro alto y collares (propietario; Human Base Meshes de Blender). |
| `Blender/finalScene_male_pose1_v3.blend`, `finalScene_male_pose2.blend`, `finalScene_female_pose1.blend`, `finalScene_female_pose2.blend` | Las cuatro estatuas vestidas, creadas por `build_statue_robes.py` y aprobadas por el propietario (Tarea 24). |
| `Blender/final_scene_bake/` | Resultado de `bake_final_scene.py`: imágenes, mallas y `projector.json` (valores de la cámara). |
| `Blender/textures/` | Texturas horneadas; `textures/images/` guarda las imágenes de inscripciones y figuras del propietario. |

Herramientas (Blender 5.3, headless; Tarea 9): [Código] [Prueba]

```text
blender -b Blender/guardian.blend --python Blender/tools/decimate_guardian.py -- 20000 Blender/guardian_lowpoly.blend
blender -b Blender/guardian_lowpoly.blend --python Blender/tools/export_guardian_glb.py -- app/glb/guardian/nimGuardian.glb
```

- `decimate_guardian.py` conserva solo las shape keys que anima alguna acción (20 de 51). Guarda los desplazamientos de cada key como atributos de punto, diezma la malla (Decimate → Collapse) hasta el objetivo y reconstruye las keys a partir de los desplazamientos transportados. Copia los valores estáticos de las keys y los tiempos de los strips del NLA. El archivo de origen no se modifica.
- `export_guardian_glb.py` silencia el NLA en memoria y exporta un `.glb` con las shape keys y una animación por acción (`export_animation_mode='ACTIONS'`, muestreo forzado, materiales provisionales: Godot usa su propio material sin sombreado).
- Lecciones (Tarea 9): en modo glTF "NLA tracks", el exportador redujo la mayoría de las pistas de shape keys a una sola clave constante. Diezmar sin copiar los valores estáticos de las shape keys dejó una sonrisa siempre puesta. El modo ACTIONS con el NLA silenciado da animaciones idénticas a las originales (diferencia máxima 0,0 en 21 pistas).
- **Paso manual:** `guardian.tscn` es una escena montada a mano, no una escena heredada del `.glb`. En la Tarea 9, su malla de la cabeza y sus animaciones se copiaron del `.glb` con scripts headless desechables (no se conservan en el proyecto). Tras guardar hicieron falta dos arreglos: los UID se restauraron a mano y las animaciones se renombraron (`playerWin` ← `lose`, `playerLose` ← `win`). Un Guardián nuevo necesita el mismo paso (documento 05, recomendación).

Textura del Guardián (Tarea 23, 2026-12-24): [Código] [Prueba]

```text
blender -b Blender/NimortalCarved.blend --python Blender/tools/guardian_material.py -- [--veins grey|warm|mixed] [--save] [--render DIR]
blender -b Blender/NimortalCarved.blend --python Blender/tools/bake_guardian.py -- [samples]
```

- `guardian_material.py` crea los tres materiales del Guardián: mármol blanco procedural (vetas de ruido en cresta, ocre dorado, en el espacio de objeto de `nimGuardian` para que las vetas sigan de una pieza a otra; 25 % en la cara; `VEIN_OFFSET` aparta las vetas de los símbolos) y los símbolos (`nimGuardianSign_smooth.png`, `vaseRelieve.png` mediante el `UVMap_simbolo` del propietario) tallados 4 mm y rellenos con el naranja de los grabados de las vasijas. Casco con sombreado suave, aristas de más de 35° marcadas.
- `bake_guardian.py` da al casco y al collar un mapa UV "bake" con la zona del símbolo como isla propia a ≈ 4× la densidad de texel, hornea DIFFUSE (las piezas no se dan sombra entre sí: caras ocultas en Blender se ven en el juego) por una oclusión ambiental de 6 cm al 60 %, 2048² → 1024², y exporta ambas mallas como OBJ en espacio local. La cabeza se hornea en su propio mapa UV, que comparte la cabeza low-poly. Unos 4 min. El .blend no se guarda.
- `merge_guardian.py` (de un solo uso, hecho) trajo el Guardián desde la copia del propietario a este archivo.

Recursos de las páginas de ayuda (Tarea 20, 2026-12-24): [Código] [Prueba]

| Archivo | Creado con | Notas |
|---|---|---|
| `app/images/help/legend.webp` | `blender -b Blender/NimortalCarved.blend --python Blender/tools/render_help.py` | Imagen fija 1600 × 900 desde `CameraRender`, Cycles CUDA, 96 muestras + denoise. WebP: Godot no pudo cargar el JPEG de Blender. Volver a renderizar si cambia el templo. |
| `app/images/help/vessel_selected.png` | `<godot> --path app -s res://tests/tools/render_help_vessel.gd` (con ventana; headless no dibuja) | 360 × 720, transparente; vasija encendida y seleccionada. `tests/*` no se exporta. |
| `app/images/hand.png` | propietario | Mano dibujada sobre la vasija. |
| `app/fonts/GrenzeGotisch-VariableFont_wght.ttf` + `OFL.txt` | fuente elegida por el propietario; SIL Open Font License 1.1 | Solo la usan las páginas de ayuda. `OFL.txt` va en el APK (`include_filter`). |

## 8. Escena final (Tarea 24)

Una cueva con cuatro estatuas alrededor de una fuente de luz, en 3D en vivo y sin luces. Sustituyó al vídeo `0001-0240.ogv`, borrado el 2026-12-25 (sigue en el historial de Git). [Código] [Prueba]

**Cómo funciona.** La cámara se mueve menos de medio metro, así que Blender renderiza cada capa una sola vez desde un punto intermedio (el proyector), y `projected_bake.gdshader` vuelve a proyectar la imagen sobre una malla reducida. Las mallas no necesitan UV. La imagen solo es correcta cerca de este recorrido de cámara. Frente a la escena completa de Blender, el 0,12 % y el 0,17 % de los píxeles difieren más de un 12 % al principio y al final del movimiento. [Código] [Prueba]

| Capa | Malla (`app/meshes/finalScene/`) | Triángulos | Imagen (`app/textures/`) |
|---|---|---|---|
| Cueva | `cave.obj` (208 KB) | 6.000 | `finalScene_cave.png` |
| Base de la fuente, suelo, pedestales, rocas | `props.obj` (352 KB) | 8.999 | `finalScene_props.png` |
| Cuatro estatuas | `statues.obj` (1,3 MB) | 32.000 | `finalScene_statues.png` |
| Columna de luz | un rectángulo | 2 | ninguna: `fountain_light.gdshader` calcula borde de cristal, neblina y halo |
| Destellos | 700 rombos en una malla, creada por código | 1.400 | ninguna: `fountain_sparkles.gdshader` |

Para volver a crearla (Blender 5.3, headless), en este orden: [Código]

```text
blender -b Blender/finalScene_reference_01.blend --python Blender/tools/build_statue_robes.py -- <pose> <out.blend> <render folder> [cloth.blend]
blender -b Blender/finalScene_<pose>.blend --python Blender/tools/statue_join.py -- <name> <statue folder>/<name>.blend <triangles>
blender -b --factory-startup --python Blender/tools/build_final_scene.py -- <statue folder> <scene.blend> <render folder> 100 45
blender -b --factory-startup <scene.blend> --python Blender/tools/bake_final_scene.py -- Blender/final_scene_bake
```

- `<pose>` es `male_pose1`, `male_pose2`, `female_pose1` o `female_pose2`; las poses están en `statue_poses.py`. El tercer paso escribe el archivo de escena; el que se usa en el juego es `Blender/finalScene_cave_v3_lens45.blend`.
- Después, copiar las imágenes y mallas de `Blender/final_scene_bake/` a `app/textures/finalScene_*.png` y `app/meshes/finalScene/`. Si cambió la cámara o la lente, copiar los valores de `projector.json` a los tres materiales, la cámara y `finalScene.gd`; `test_final_scene.gd` falla si no coinciden.
- Aspecto (propietario, 2026-12-25): luz blanca fría, roca gris, estatuas entre mármol blanco y piedra envejecida, vetas tenues solo en las túnicas, suelo mojado, sin estalagmitas. Los colores, el brillo y la velocidad de los destellos se cambian en Godot (documento 02 §3.7).
- Lecciones: en el renderizador Compatibility, `blend_add` suma ALBEDO directamente a los colores de la pantalla, así que el shader de luz calcula él mismo la diferencia. Con unidades físicas de luz activadas, el fondo se multiplica por 30.000 salvo que `background_intensity` sea 1.

## 9. Rendimiento (medido)

Teléfono de referencia: Samsung Galaxy A11 (SM-A115M, Snapdragon 450 / Adreno 506, 2,9 GB de RAM, Android 12, espacio de usuario de **32 bits**, 720 × 1560). APK de depuración, renderizador Compatibility. [Prueba]

### 9.1 Evolución

| Fecha (tarea) | Estado | Fotogramas/s | Arranque en frío | APK de depuración |
|---|---|---|---|---|
| 2026-12-08 (Tarea 4) | Escena densa, 3 luces, partículas; Compatibility | 2–3 fps | 9,2 s | 481 MB |
| 2026-12-08 (Tarea 6) | Fuego por shader | 3–4 fps | — | — |
| 2026-12-17 (Tarea 7) | Rediseño low-poly del propietario, sin luces, Guardián denso | 60 fps (límite) | 8,3 s | 244 MB |
| 2026-12-17 (Tarea 9) | Guardián low-poly | 60 fps (límite) | 5,5 / 5,6 / 5,4 s | 93 MB |
| 2026-12-17 (Tarea 10) | Archivos sin uso eliminados | 60 fps (límite) | 5,5 / 5,5 / 5,3 s | 78 MB |
| 2026-12-17 (Tarea 13) | Imágenes de UI importadas a 256 px | no medido | no medido | 57 MB |
| 2026-12-19 (Tarea 16) | Templo tallado, tarjeta del acantilado 2048², cámara acercada, 3D al 75 %, borde suave del fuego | 47,3 fps (escena completa) | ≈ 5,1 s (5,23 / 5,23 / 4,84) | 58,4 MB |
| 2026-12-25 (Tarea 24) | Escena final 3D en lugar del vídeo | juego 57–59 fps, escena final 60 fps (51 y 53 en sus dos primeros segundos), leídos con `--print-fps` | no medido | 57,8 MB |
| 2026-12-27 (Tarea 21) | Música y sonidos | juego 54–58 fps (`--print-fps`, primera compilación con audio) | no medido | 63,5 MB |

Arranque en frío = desde la línea "Start proc" hasta la primera línea "reset" de Godot en `logcat` (hasta la Tarea 10). Ese `print` se eliminó en la Tarea 14 (B18); desde la Tarea 16 la marca final es `OnGodotMainLoopStarted` (`logcat -v epoch`), que llega un poco antes, así que las dos series son parecidas pero no idénticas. El renderizador Mobile era aproximadamente la mitad de rápido y arrancaba en 16,8 s (Tarea 4). [Prueba]

### 9.2 Perf probe

`app/tests/perf_probe/` ejecuta el `main.tscn` real y mide cada configuración durante 5 s tras 2 s de estabilización. Escribe una línea por configuración y un resumen en el registro (`adb logcat -s godot`). Se compila con el preset "Android perf probe" (etiqueta `perfprobe`). Configuraciones desde la Tarea 10: escena completa; sin Guardián; sin templo; sin montaña; sin escalinata; sin vasijas; vasijas sin fuego; sin MSAA; 3D al 50 % de resolución; solo vasijas + fuego; solo vasijas, sin fuego; nada (solo cámara); primer plano del Guardián con su animación en marcha. [Código]

Resultado en el A11, 2026-12-17: todas las configuraciones al límite de 60 fps (escena completa 58,6 fps, peor fotograma 19 ms; primer plano del Guardián con animación 59,8 fps, un fotograma de 40 ms). La medición de la escena densa de la Tarea 5 (417 ms por fotograma) está en `TASKS.md` y en el documento 06. [Prueba]

Resultado en el A11, 2026-12-19 (Tarea 16, 3D al 75 %, cámara acercada, borde suave del fuego): escena completa 47,3 fps; solo vasijas y fuego 60; primer plano del Guardián con animación 60. El mismo build con el 3D al 100 % / 85 % / 50 %: 37,1 / 40,2 / 60,2 fps; sin MSAA 58,6. La escena ya iba a ≈ 45 fps antes de montar la escena tallada (commit `39754f8`, 45,4 fps): la caída desde 58,6 (Tarea 10) ocurrió entre las Tareas 10 y 16 y no se rastreó. [Prueba]

### 9.3 Puntos de tamaño pendientes

- Imágenes de UI: corregido en la Tarea 13 (importadas a 256 × 256; APK de depuración 78 → 57 MB). [Prueba]
- `glb/guardian/nimGuardian.glb` (6 MB) no lo usa ninguna escena pero muy probablemente se exporta. [Código] / [Inferido]

## 10. Exportación a Android

| Elemento | Valor | Etiqueta |
|---|---|---|
| Presets | "Android" (paquete de la tienda, Tarea 25), "Android debug" (juego; `exclude_filter="tests/*"`), "Android perf probe" (`custom_features="perfprobe"`) | [Código] |
| Paquete | `com.msalvide.nimortal` para "Android" (permanente tras la primera subida; propietario, 2026-12-29); `com.msalvide.nimortal.debug` para los otros dos, para que las compilaciones de prueba convivan con la versión de la tienda | [Código] |
| Versión | `version/name="0.9.0"`, `version/code=1` | [Código] |
| Arquitecturas | "Android": `armeabi-v7a` y `arm64-v8a`. Presets de depuración: solo `armeabi-v7a`, porque el A11 usa Android de 32 bits. | [Código] [Prueba] |
| Compilación Gradle | Solo "Android": AAB, SDK mínimo 24, SDK objetivo 36. La plantilla va en `app/android/` (fuera de Git): si falta, añadir `--install-android-build-template` al comando de exportación. | [Código] |
| Icono | `app/icon/` (capas del lanzador) y `store/graphics/icon_512.png` (ficha de Play), hechos a partir del juego con `sh store/tools/make_icon.sh <godot>` | [Código] |
| Material de la tienda | `store/`: textos de la ficha EN/ES, capturas, gráfico de funciones, plantillas de la política de privacidad, respuestas para Play Console; los scripts que los generan están en `store/tools/` | [Código] |
| Filtro de exportación | `all_resources`; "Android debug" incluye además `fonts/OFL.txt` (Tarea 20) | [Código] |
| Exportación headless | `Godot_v4.7.2-stable_win64_console.exe --headless --path app --export-debug "Android debug" ../build/<nombre>.apk`, con el editor cerrado | [Prueba] |
| Fotogramas/s sin código | Desde Godot 4.7 las opciones no se pueden pasar desde `adb`: poner `command_line/extra_args="--print-fps"` en el preset de exportación de una compilación de prueba, iniciarla con `adb shell am start -n com.msalvide.nimortal.debug/com.godot.game.GodotAppLauncher` y leer `adb logcat -s godot`. Para abrir una escena directamente, ponerla como escena principal de la compilación de prueba (`--scene` se rechaza). No confirmar en Git ninguno de los dos cambios. | [Prueba] |

## 11. Audio

Tarea 21 (2026-12-27). El código está en `Audio` (documento 02 §2.4). Los archivos de `app/audio/` son copias hechas para el juego; los originales del propietario, con enlaces, autores y licencias (Pixabay Content License o CC0), están en `audio_sources/` y no van en el APK. [Código]

| Archivo en `app/audio/` | Suena cuando | Duración |
|---|---|---|
| `backgroundMusic.ogg` | juego, en bucle, hasta el gong de una victoria | 212 s |
| `finalSceneMusic.ogg` | escena final, en bucle | 193 s |
| `selectVase.wav` | se selecciona o deselecciona una vasija encendida; jugada del solver | 0,15 s |
| `deleteVase.wav` | el jugador o el solver apagan vasijas | 1,8 s |
| `buttonsUI.wav` | aleatorio, ajustes, cerrar, idioma, pestañas, Atrás / Siguiente de la ayuda | 0,33 s |
| `reset.wav` | reset, en el juego y en la escena final | 1,6 s |
| `victory.wav` | se apaga el último fuego del jugador (gong) | 3,0 s |
| `playerWin.wav`, `playerLose.wav` | con la animación del Guardián del mismo nombre | 1,76 s, 4,56 s |
| `templeDoors.wav` | se abren las puertas; se mueven mientras dura | 2,4 s |

- Sonidos: WAV de 16 bits, mono, recortados con `ffmpeg`, pico a −3 dB (`templeDoors` −3,5 dB). Música: OGG Vorbis; la del juego no tiene cambios, la final tiene menos graves y más medios y agudos, para que se oiga bien en el altavoz de un teléfono (propietario, 2026-12-29; comando de `ffmpeg` en `audio_sources/README.md`); `Audio` reproduce la del juego a −3,0 dB y la final a −0,5 dB (≈ −13,4 y −12,6 LUFS; por encima de 500 Hz −20,4 y −21,2 LUFS). [Código]
- Para sustituir un sonido, poner el archivo nuevo en `app/audio/` con el mismo nombre; las puertas y el fundido de pantalla siguen la duración de `templeDoors.wav`. [Código]
- En el A11 el audio se detiene cuando la app pasa a segundo plano (Inicio) y continúa al volver. [Prueba]
- Si el programa se cierra con música sonando, Godot registra "resources still in use at exit". Solo ocurre al salir y no tiene efecto. [Prueba]

## 12. Requisitos para abrir y ejecutar el proyecto

| Requisito | Detalle | Etiqueta |
|---|---|---|
| Godot | 4.7.2 estable (4.5.1 hasta 2026-12-29; Tarea 25). Versiones 4.x más nuevas pueden convertir el proyecto al abrirlo. | [Código] |
| Ruta del proyecto | Abrir `app/project.godot` (el proyecto Godot está en `app/`). | [Código] |
| Código fuente | `git clone` del repositorio privado más `git lfs pull` (imágenes, `.glb`, `.blend`, `guardian.tscn` están en LFS). | [Código] |
| Disco | ≈ 60 MB para `app/` sin la caché; la primera apertura lo importa todo y crea `.godot/` (≈ 940 MB). | [Código] |
| Blender | 5.3, solo para cambiar el arte o ejecutar las herramientas del Guardián. | [Código] |
| Plugins/addons externos | Ninguno. | [Código] |
| Android | JDK 17, SDK de Android y keystore de depuración en los ajustes del editor de Godot; plantillas de exportación de Godot 4.7.2. | [Prueba] |
| Editor cerrado | La importación/exportación headless y los cambios hechos por herramientas en `project.godot` o en escenas requieren el editor cerrado (puede sobrescribirlos). | [Prueba] |
| Pruebas del proyecto | Desde la raíz del repositorio: `Godot_v4.7.2-stable_win64_console.exe --headless --path app -s res://tests/run_tests.gd` (añadir `-- solver` u otra parte del nombre de archivo para ejecutar solo algunas pruebas). Imprime PASS/FAIL por prueba y sale con código 1 si alguna falla (≈ 75 s en una sola ejecución; los grupos pueden correr a la vez en procesos separados). Las pruebas que miden tiempo pueden fallar con el PC ocupado, por ejemplo durante una exportación: repetirlas solas. Revisar también el registro por líneas `ERROR` del motor. | [Prueba] |

## 13. Relación con `GODOT_ANDROID_PLAYBOOK.md`

El playbook se escribió para *Join the Points!* (Godot 4.7.2); los §9–§10 se añadieron a partir de este proyecto. [Código]

| Punto del playbook | Estado en este proyecto |
|---|---|
| Usar `gl_compatibility` en teléfonos de gama baja | Hecho (Tarea 7). |
| `get_tree().quit()` falla en Android; pasar la tarea a segundo plano | Hecho en `SceneManager.quit_app()`; salida y Atrás comprobados en el A11 (Tareas 3/4). |
| Plantilla de compilación Gradle, paquete de la tienda, keystore de publicación, AAB | Sí (Tarea 25, 2026-12-29): paquete firmado `build/nimortal-0.9.0-1.aab`, 75 MB; se hace con `--export-release "Android"`. La clave de subida es del propietario y no está en el proyecto. |
| Ambas ABI para la tienda | Sí, en el preset "Android" (Tarea 25). |
| Declaración de orientación horizontal en el manifiesto | Comprobado en el paquete: `screenOrientation="landscape"` (Tarea 25). [Prueba] |
| Textos EN + ES con prueba de traducción | Aún no: los únicos textos (`YOU WIN`/`YOU LOSE`) están ocultos. |
| Pruebas headless en `app/tests/` | Sí desde la Tarea 14: 35 pruebas desde la Tarea 27 (solver, fin de partida, reset, UI, ajustes, ayuda, escena final, audio, anuncios, compra), un único lanzador: `<godot> --headless --path app -s res://tests/run_tests.gd` (código de salida 1 si algo falla). Se ejecutan antes de cada publicación. |
| AdMob, anuncios cada 4 partidas | Hecho (Tarea 26, 2026-12-31): anuncio a pantalla completa al empezar una partida nueva, `app/scripts/ads.gd`; publicado en la prueba cerrada con la 0.9.1. |
| Compra que quita los anuncios | En curso (Tarea 27): código y botones de Ajustes hechos (documento 02 §2.6); faltan el producto, los formularios de la consola y la prueba real; prevista para la 0.9.2. |
| Versión del motor | 4.7.2, la misma que en el playbook (desde la Tarea 25). |
