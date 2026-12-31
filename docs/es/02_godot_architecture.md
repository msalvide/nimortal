# 02 — Arquitectura Godot

Idioma: [English](../en/02_godot_architecture.md) · **Español** · [Índice](README.md)

## 1. `project.godot`

| Sección | Clave | Valor | Significado | Etiqueta |
|---|---|---|---|---|
| application | `config/name` | `"Nimortal"` | Nombre de la aplicación (puesto por el propietario, 2026-12-08). | [Código] |
| application | `run/main_scene` | `res://scenes/main.tscn` | Escena de inicio. | [Código] |
| application | `run/main_scene.perfprobe` | `res://tests/perf_probe/perf_probe.tscn` | Escena de inicio de las compilaciones con la etiqueta `perfprobe` (documento 04 §9). | [Código] |
| application | `config/features` | `"4.7", "GL Compatibility"` | Godot 4.7, renderizador Compatibility (Tareas 7, 25). | [Código] |
| application | `config/quit_on_go_back` | `false` | El botón Atrás de Android no cierra el motor; lo gestiona `SceneManager` (Tarea 3). | [Código] |
| application | `config/icon` | `res://icon/icon.png` | El Guardián (Tarea 25; documento 04 §10). | [Código] |
| application | `config/version` | `"0.9.1"` | El mismo valor que `version/name` en los presets de exportación (Tarea 25). | [Código] |
| autoload | `Settings` | `*res://scripts/settings.gd` | Singleton, primero en la lista para que el idioma quede puesto antes de dibujar texto (Tarea 19). | [Código] |
| autoload | `EventBus` | `*res://scripts/EventBus.gd` | Singleton (`*` = variable global activada). | [Código] |
| autoload | `Store` | `*res://scripts/store.gd` | Singleton, antes de `Ads`, que lo escucha (Tarea 27). | [Código] |
| autoload | `Ads` | `*res://scripts/ads.gd` | Singleton (Tarea 26). | [Código] |
| autoload | `Audio` | `*res://scripts/audio.gd` | Singleton, antes de `SceneManager` (Tarea 21). | [Código] |
| autoload | `SceneManager` | `*res://scripts/sceneManager.gd` | Singleton. | [Código] |
| internationalization | `locale/translations` | `res://locale/es.po` | Textos en español (Tarea 19); los textos en inglés de escenas y código son los identificadores. | [Código] |
| display | `window/size/viewport_width/height` | 1280 × 720 | Resolución base, horizontal. | [Código] |
| display | `window/stretch/mode`, `window/stretch/aspect` | `viewport`, `expand` | El fotograma se renderiza con una altura base de 720 px y se escala; en pantallas más anchas la vista se ensancha en lugar de mostrar barras (Tarea 13, B25). | [Código] [Prueba] |
| rendering | ver documento 04 | | | |
| input | *(sin sección `[input]`)* | | No hay acciones de entrada propias; las vasijas leen eventos de ratón (el toque se emula como ratón por defecto). | [Código] |
| physics | *(sin sección)* | valores por defecto | Solo se usa para la detección con el ratón de `Area3D`. | [Código] |
| audio | *(sin sección)* | valores por defecto | Buses Music y Sounds en `default_bus_layout.tres` (el nombre de archivo por defecto, así que no hace falta ningún ajuste; Tarea 21). | [Código] |

`export_presets.cfg` tiene dos presets Android: "Android debug" (juego, paquete `com.msalvide.nimortal.debug`, `tests/*` excluido) y "Android perf probe" (etiqueta `perfprobe`, mismo paquete). Detalles en el documento 04 §10. [Código]

## 2. Autoloads

### 2.1 `EventBus` (`scripts/EventBus.gd`)

Un `Node` que solo declara señales:

| Señal | Emitida por | Conectada a | Datos |
|---|---|---|---|
| `SymbolSelected(symbol)` | `vase.gd` (clic izquierdo/toque en el `Area3D` de una vasija) | `main._symbolSelected` | el nodo raíz de la vasija |
| `RandomButton(item)` | `UI.gd` (`randomButton.pressed`) | ninguno desde la Tarea 14 (`_reset()` lee `randomButton.button_pressed`) | el botón |
| `SymbolsPlayerDelete(item)` | `UI.gd` (`deleteButton.pressed`) | `main._symbolsPlayerDelete` | el botón (sin uso) |
| `Reset()` | `UI.gd` (`resetButton.pressed`, ambas UI) | `main._reset` **o** `finalScene._reset` (solo existe la escena que está en el árbol) | — |
| `Quit()` | `UI.gd` (`quitButton.pressed`, ambas UI) | `SceneManager.quit_app` | — |

Las conexiones se hacen por código en `_ready()`. Desde la Tarea 3 la escena anterior se **libera** en cada cambio de escena, y Godot elimina las conexiones de un objeto liberado, así que solo la escena actual recibe `Reset`. [Código] [Prueba]

La antigua señal `GuardianAnimationFinished` y el script `nimGuardian.gd` se eliminaron en la Tarea 8: `main.gd` se conecta ahora directamente al `AnimationPlayer` del Guardián, de modo que una nueva exportación de `guardian.tscn` desde Blender no puede romper la secuencia de victoria. [Código]

### 2.2 `SceneManager` (`scripts/sceneManager.gd`)

- `MAIN_SCENE` y `FINAL_SCENE` son constantes `PackedScene` cargadas con `preload`: ambas escenas se cargan una vez y permanecen en memoria. [Código]
- `go_to_main()` / `go_to_finalScene()` llaman a `get_tree().change_scene_to_packed()`: Godot libera la escena actual e instancia la otra, así que cada visita ejecuta de nuevo su `_ready()`. Volver al juego tardó 29 ms en PC (2026-12-08). [Código] [Prueba]
- `quit_app()` es la única salida de la app, conectada a `EventBus.Quit`. En Android llama a `AndroidRuntime.getActivity().moveTaskToBack(true)` (la app pasa a segundo plano, como con Inicio); en otras plataformas, `get_tree().quit()`. Motivo: la salida de Godot en Android hacía fallar la app anterior (playbook §3). Tras `moveTaskToBack` carga una escena principal nueva, así que al reabrir tras Salir o Atrás empieza una partida nueva; Inicio sigue reanudando (propietario, 2026-12-17, Tarea 15). [Código] [Prueba en el A11, 2026-12-08 y 2026-12-17]
- `_notification(NOTIFICATION_WM_GO_BACK_REQUEST)`: el botón Atrás de Android cierra primero una pantalla abierta del grupo `close_on_back` (`close_open_screen()`; la pantalla de ajustes, Tarea 18, opción A del propietario 2026-12-19); si no hay ninguna abierta llama a `quit_app()`, como el botón de salida (decisión del propietario 2026-12-08). [Código] [Prueba]
- `_change_to(scene)` activa la entrada antes de cada cambio de escena: el bloqueo de entrada pertenece al viewport raíz, que sobrevive a las escenas, y el juego lo mantiene activo hasta la escena final (B5, Tarea 12). [Código] [Prueba]

### 2.3 `Settings` (`scripts/settings.gd`, Tarea 19)

- Guarda los ajustes del jugador en `user://settings.cfg` (`ConfigFile`, secciones `general`, `audio` y `purchase`); si el archivo no existe quedan los valores por defecto. [Código] [Prueba]
- Idioma (decisiones del propietario 2026-12-19): `LANGUAGES` = Dispositivo (`""`), English (`en`), Español (`es`); por defecto inglés. `""` sigue el idioma del teléfono (`OS.get_locale()`); un idioma distinto de inglés o español muestra inglés. La opción Dispositivo se mantiene por ahora y puede quitarse más adelante. [Código] [Prueba]
- `set_language(code)` fija `TranslationServer` y guarda; Godot redibuja al instante todo `Control` traducido. Los textos puestos por código (`resultLabel`) los traduce la propia etiqueta, así que el código conserva el texto en inglés. [Código] [Prueba]
- Volúmenes (Tarea 21): `volumes` guarda un valor por bus de audio, de 0 a 1 (`DEFAULT_VOLUMES`: Music 0,5, Sounds 1,0). `set_volume(bus, value)` ajusta el bus (0 lo silencia) y guarda. [Código] [Prueba]
- `path` puede apuntar a otro archivo: el lanzador de pruebas da a cada ejecución su propio `user://test_settings_<proceso>.cfg`, así que no se toca el archivo del jugador y pueden correr varias ejecuciones a la vez. [Prueba]

### 2.4 `Audio` (`scripts/audio.gd`, Tarea 21)

- Un `AudioStreamPlayer` por sonido (bus Sounds) y uno para la música (bus Music), creados en `_ready()`. El autoload sobrevive a las escenas, así que un cambio de escena no corta un sonido. [Código] [Prueba]
- `play(id)`, `stop(id)`, `length(id)`: `id` es una clave de `SOUNDS`. `playerWin` y `playerLose` llevan el nombre de las animaciones del Guardián. `selectVase` suena al 75 % (propietario, 2026-12-27). [Código]
- `play_music(track)` repite en bucle `GAME_MUSIC` o `FINAL_MUSIC`; la pista anterior se desvanece en 1 s. Pedir la pista que ya suena no cambia nada, así que un reset no reinicia la música. [Código] [Prueba]
- `stop_music()` corta la música al instante. Se llama con el gong de una victoria, así que no hay música mientras reacciona el Guardián y se abren las puertas; la escena final inicia la suya (propietario, 2026-12-29). La pista se olvida, así que la música del juego también vuelve tras Salir o Atrás durante una victoria. [Código] [Prueba]
- Qué sonido corresponde a cada evento: documento 04 §11.

### 2.5 `Ads` (`scripts/ads.gd`, Tarea 26)

- AdMob mediante el plugin de Poing Studios (`addons/admob`, v5.1.0), solo en Android. Al empezar: el mensaje de consentimiento de Google donde corresponde, después el SDK de anuncios y después se carga el primer anuncio. [Código]
- Un anuncio a pantalla completa cada 4 partidas (`GAMES_PER_AD`), al empezar la partida nueva. Solo cuentan las partidas en las que el jugador apagó una vasija. Escucha el botón de reset, no el cambio de escena, así que Salir no muestra anuncios. Si no hay anuncio listo, el juego sigue y el anuncio llega tras la siguiente partida jugada. [Código] [Prueba]
- Las compilaciones debug usan el anuncio de prueba de Google. «Opciones de privacidad» solo aparece en Ajustes donde Google lo exige. [Código] [Prueba]
- Quien ha comprado (`Settings.ads_removed`): sin mensaje de consentimiento, sin iniciar el SDK y sin anuncios. Tras un reembolso vuelven los anuncios. [Código] [Prueba]

### 2.6 `Store` (`scripts/store.gd`, Tarea 27)

- Un producto no consumible, `remove_ads`, mediante el plugin oficial de Google Play Billing (`addons/GodotGooglePlayBilling`, v3.3.0). Solo en compilaciones release de Android. [Código]
- `check_purchases()` se ejecuta al empezar y con «Restaurar compra»: la respuesta de Google Play sustituye a `Settings.ads_removed`; sin respuesta se conserva el valor guardado, así que quien ha comprado no ve anuncios sin conexión. [Código] [Prueba]
- `purchase()` abre el diálogo de Google Play y devuelve `DONE`, `CANCELED`, `PENDING` o `ERROR`. Toda compra pagada se confirma (acknowledge); Google reembolsa las demás a los 3 días. [Código] [Prueba]
- `ads_removed_changed` avisa a `Ads` y a la pestaña Ajustes. Las compilaciones debug compran sin pagar y pueden deshacerlo. Las pruebas usan un Google Play simulado; falta probar la tienda real. [Código] [Prueba]

## 3. Escenas y jerarquías de nodos

### 3.1 `main.tscn` (raíz `main`, `Node3D`, script `main.gd`)

```text
main (Node3D) ─ main.gd; export solver_outline_material = ShaderMaterial(outline_solver.gdshader, rojo)
├── mountainEntry (MeshInstance3D, QuadMesh negro sin sombreado 1.2×2.725, en (4.6, 4.2, −0.06), girado hacia la cámara)
│   └── entryLight (MeshInstance3D, QuadMesh blanco fino sin sombreado 0.09×1.45): la franja de luz tras las puertas
├── symbols (Node3D)                      ← las 34 vasijas se añaden aquí en ejecución
├── timerPlay (Timer, 1,3 s, one-shot)    → main._on_timer_play_timeout
├── timerSymbolsOff (Timer, 1,3 s, one-shot; conectado por código en cada turno del solver con `CONNECT_ONE_SHOT`)
├── CanvasLayer                           ← UI.tscn se añade aquí en ejecución
├── Camera3D (actual, FOV 10.01°, en (71, 14, 0), mirando hacia −X y 9,48° hacia abajo; zoom 1,2 desde la Tarea 16, antes 12° / 10°)
├── transition (AnimationPlayer: RESET, fade_in, fade_out) → main._on_transition_animation_finished
│   └── ColorRect (negro, 2550×1440, oculto)
├── mountain (MeshInstance3D, tarjeta low-poly `meshes/carved/mountain_card.obj` en espacio de mundo (transformación identidad), sin sombreado, mountainMaterial.png 2048²; horneada por `Blender/tools/bake_carved.py`, Tarea 16)
├── temple (instancia de temple.tscn, escala 1.3, en (6.30, 4.86, 0))
├── stairs (instancia de stairs.tscn, en (8.88, 0.07, 0))
└── guardian (instancia de guardian.tscn, en (7.82, 7.58, 0); desde la Tarea 24 el busto apoya en la parte delantera del dintel y el símbolo del collar cuelga por delante)
```

[Código] No hay luces ni `WorldEnvironment`: todos los materiales son sin sombreado y la iluminación está horneada en las texturas (rediseño del propietario, 2026-12-17). Se eliminaron la vasija extra del 2026-12-05 y el `floor`.

Geometría de la escena: el templo está en x ≈ 6 y la cámara en x = 71 mirando hacia −X. Las cuatro filas de vasijas suben por la escalera hacia el templo. La fila 0 del código es la más alta y la más cercana al templo (x 10.2–12.5, y 3.85); la fila 3 del código es la más baja y la más cercana a la cámara (x 13.6–15.6, y 0.85). El propietario subió las alturas 0,12 cuando las vasijas pasaron a escala 0.9 (Tarea 13). [Código]

### 3.2 `vase.tscn` (raíz `vase`, `Node3D`, escala 0.9 desde la Tarea 13, script `vase.gd`)

```text
vase (Node3D) ─ vase.gd; export selection_outline_material = ShaderMaterial(selectObjectShader.gdshader, verde)
└── Area3D                 input_event → vase._on_area_3d_input_event
    ├── CollisionShape3D   (ConvexPolygonShape3D)
    └── vaseFatuo (MeshInstance3D, 2.176 triángulos,
        │          surface_material_override/0 = StandardMaterial3D sin sombreado, vaseMaterial.png, local a la escena)
        └── fatuo (MeshInstance3D, QuadMesh, escala 1.2 × 1.8, y = 1.48 (la llama empieza dentro de la boca, Tarea 24),
                   material_override = ShaderMaterial(quadMeshShader.gdshader), local a la escena)
```

- Ambos materiales son `resource_local_to_scene`: cada vasija tiene su propia copia, así que el contorno y el fuego de una vasija no afectan a las demás (B1, corregido por el propietario; material del fuego corregido en la Tarea 6). [Código] [Prueba]
- API de `vase.gd` que usa `main.gd`: [Código]
  - `set_lit(lit, animate = true)`: enciende o apaga el fuego. Con `animate`, el `dissolve_amount` del shader cambia durante 1,0 s; sin él (reset), el cambio es inmediato.
  - `is_lit()`: el estado activo de la vasija (el registro del juego de si una vasija sigue en juego).
  - `set_outline_enabled(enabled, material = null)`: pone como `next_pass` del material un material de contorno (verde por defecto, o el rojo del solver) o lo quita.
  - Señal `fire_out`: se emite cuando termina un apagado animado (B22, Tarea 8).
- `_process()` anima el fuego (`fire_time`) y la disolución, y oculta el quad cuando el fuego se ha apagado, porque un quad invisible sigue costando píxeles. [Código]
- Clic: con el botón izquierdo pulsado, emite `EventBus.SymbolSelected(self)`. [Código]

### 3.3 `guardian.tscn` (raíz `guardian`, `Node3D`; 8,3 MB)

```text
guardian (Node3D)
└── nimGuardian (MeshInstance3D, escala 1.3, malla de la cabeza 20.000 triángulos / 12.352 vértices, 20 blend shapes,
    │            sin sombreado, guardianMaterial.png)
    ├── AnimationPlayer (root_node "../..", biblioteca: playerLose, playerWin)
    ├── neckdress (MeshInstance3D, 6.100 triángulos, meshes/guardian/neckdress.obj, neckdressMaterial.png)
    └── helmet (MeshInstance3D, 6.320 triángulos, meshes/guardian/helmet.obj, helmetMaterial.png)
```

- Las 20 blend shapes son las formas faciales ARKit que usan las animaciones (`jawOpen`, `mouthSmileLeft`, `eyeWideLeft`, …); las otras 31 de la cabeza original se eliminaron en la Tarea 9 porque ninguna animación las movía. [Código]
- `playerWin` y `playerLose`: 3,5 s cada una, 21 pistas (20 blend shapes + una pista de rotación en `nimGuardian`). `playerWin` proviene de la acción `lose` de Blender y `playerLose` de `win` (decisión del propietario). [Código]
- El fotograma 0 de ambas animaciones es la cara neutra, así que `AnimationPlayer.stop()` en `_reset()` devuelve al Guardián a la expresión neutra (verificado en headless después y durante una animación, Tarea 9). [Código] [Prueba]
- Sin script ni conexión dentro de la escena (Tarea 8). [Código]

### 3.4 `temple.tscn` y `templeDoor.tscn`

`temple` (`Node3D`, escala 1.3) → `temple` (`MeshInstance3D`, templo tallado `meshes/carved/temple_carved.obj`, 329 triángulos, sin sombreado, `templeMaterial.png` con las inscripciones y las figuras de los muros; Tareas 16 y 22) con dos hijos `templeDL` y `templeDR`, instancias de `templeDoor.tscn` (una caja de 12 triángulos, `meshes/carved/temple_door.obj`, sin sombreado, textura de bronce oscuro `templeDoorMaterial.png` con el símbolo del templo partido entre las dos puertas; Tarea 17). Las dos puertas comparten la malla, cuya cara frontal usa la mitad izquierda de la textura; `temple.tscn` da a `templeDR` su propio material con `uv1_offset` 0.5 (mitad derecha). `main.gd` desliza las puertas 0,3 unidades en Z para abrirlas y las devuelve en el reset. El OBJ se exporta triangulado: el importador OBJ de Godot divide mal una cara cóncava (tapaba media abertura de la puerta). [Código]

### 3.5 Resto del escenario

| Elemento | Contenido | Material | Etiqueta |
|---|---|---|---|
| `stairs.tscn` | malla `stairs`, 390 triángulos | sin sombreado, `stairsMaterial.png` | [Código] |
| `mountain` (en `main.tscn`) | tarjeta orientada a la cámara, 3.584 triángulos (`meshes/carved/mountain_card.obj`) | sin sombreado, `mountainMaterial.png` (2048²) | [Código] |
| `mountainEntry` / `entryLight` (en `main.tscn`) | quads | negro sin sombreado / blanco sin sombreado | [Código] |

### 3.6 `UI.tscn` (raíz `UI`, `Control`, script `UI.gd`)

| Nodo | Tipo | Posición (px; altura 720, el ancho sigue a la pantalla) | Comportamiento | Etiqueta |
|---|---|---|---|---|
| `HBoxContainer` | VBoxContainer desde la Tarea 16 (se mantiene el nombre: los scripts usan la ruta), separación 20 | anclado a la derecha y centrado en vertical, 75 × 265, a 50 px del borde derecho | contiene los tres botones de acción | [Código] [Prueba] |
| `randomButton` | TextureButton, **interruptor** | en el HBox | `pressed` → `EventBus.RandomButton` | [Código] |
| `deleteButton` | TextureButton, empieza desactivado | en el HBox | `pressed` → `EventBus.SymbolsPlayerDelete` | [Código] |
| `resetButton` | TextureButton | en el HBox | `pressed` → `EventBus.Reset` | [Código] |
| `light` (×3) | TextureRect `lightFrame.png`, modulate alfa 0 | hijos de los tres botones | el código nunca los cambia | [Código] |
| `resultLabel` | Label, oculta | anclada en el centro | texto puesto por `main.gd` ("YOU\nWIN"/"YOU\nLOSE", traducido: GANASTE/PERDISTE); las líneas que la mostraban están comentadas (propietario, D6) | [Código] |
| `quitButton` | TextureButton, 75 × 75 | anclado arriba a la derecha, a 50 px de los bordes superior y derecho (Tarea 16) | `pressed` → `EventBus.Quit` | [Código] [Prueba] |
| `settingButton` | TextureButton, 75 × 75 | anclado abajo a la derecha, a 50 px de los bordes inferior y derecho, simétrico a quit (Tarea 18, propietario 2026-12-19) | `pressed` → `UI._on_setting_button_pressed` abre `settingsPanel`; iluminado cuando se puede usar, oscuro mientras la entrada está bloqueada (`_set_input_locked`) | [Código] [Prueba] |
| `settingsPanel` | ColorRect, negro 60 %, pantalla completa, oculto; grupo `close_on_back` | caja centrada 1020 × 620 (Tarea 20): `TabContainer` **Settings** (Idioma: Dispositivo / English / Español, creados por `UI.gd` desde `Settings.LANGUAGES`; controles deslizantes Música y Sonidos, 0 = apagado, Tarea 21) y **Help** (`help_pages.gd`, Tarea 20: tres páginas creadas en código — La leyenda, Cómo jugar, Botones — con Atrás / Siguiente, contador "n / 3", deslizamiento horizontal ≥ 80 px; Grenze Gotisch peso 600 mediante el tema propio del nodo Help; ids de mensaje en inglés traducidos por `es.po`); `closeButton` | Tareas 18–21; se abre en la pestaña de ajustes, la ayuda en la página 1; recibe todos los toques mientras está abierto; Close o el botón Atrás de Android lo ocultan | [Código] [Prueba] |

### 3.7 `finalScene.tscn` (raíz `finalScene`, `Control`, script `finalScene.gd`)

```text
finalScene (Control, pantalla completa)
├── transition (AnimationPlayer: RESET, fade_in 2 s)
├── world (Node3D, script finalSceneLook.gd: los parámetros de la escena)
│   ├── Camera3D (lente de 45° verticales; fondo con el color medio de la roca)
│   ├── cave, props, statues (MeshInstance3D, meshes/finalScene/*.obj, projected_bake.gdshader)
│   ├── light (un rectángulo plano, fountain_light.gdshader)
│   └── sparkles (malla creada por código, fountain_sparkles.gdshader)
├── ColorRect (negro, pantalla completa, lo usa fade_in)
└── CanvasLayer           ← UI_finalScene.tscn se añade aquí en ejecución
```

- `UI_finalScene.tscn` reutiliza `UI.gd` y solo tiene `resetButton` (vuelve al juego, anclado abajo al centro) y `quitButton` (sale de la app) — decisión del propietario 2026-12-08. Desde la Tarea 16 ambos muestran su imagen iluminada. [Código] [Prueba]
- Imágenes de los botones (Tarea 16, propietario 2026-12-19): salir y reset muestran la imagen iluminada (`*Pressed.png`) cuando un toque funciona y la oscura (`*Normal.png`) mientras están desactivados; `UI.gd` los oscurece al 75 % mientras se mantienen pulsados. Delete se ilumina cuando hay algo seleccionado; random es un interruptor (iluminado cuando está activo). Los hijos `light` (TextureRect) nunca se muestran. [Código] [Prueba]
- Las raíces de la UI ocupan toda la pantalla; la raíz `UI` del juego ignora el ratón (`mouse_filter = ignore`), así que los toques siguen llegando a las vasijas (Tarea 13, comprobado con un clic real). [Código] [Prueba]
- `finalScene.gd` mueve la cámara de (0, 0.41, 4.43), inclinación 9,5°, a (0, 0.36, 4.05), inclinación 10°, en 8 s con inicio y final lentos (seno). Después la cámara se queda quieta, los destellos siguen subiendo y aparece el botón de reset (0,8 s); el botón de salir está desde el principio (propietario, 2026-12-25). [Código] [Prueba]
- **Parámetros de la escena** (nodo `world`, `finalSceneLook.gd`, un script `@tool`: los cambios se ven al momento en el editor y se pueden animar): `light_colour` (fuente, destellos y la luz sobre la cueva y las estatuas), `scene_tint` (color adicional sobre la cueva y las estatuas), `scene_brightness` (0–3, 1 = como se horneó), `sparkle_speed` (0–10, 3 por defecto; 1 = 0,10–0,32 m/s). Ninguno necesita un horneado nuevo. La velocidad se acumula en un valor `rise`, así que cambiarla no produce saltos. [Código] [Prueba]
- El recorrido de la cámara y la lente (45° verticales) quedan fijados por el horneado: cambiarlos exige volver a ejecutar `bake_final_scene.py` (documento 04 §8). [Código]
- Los 700 destellos son una sola malla que crea `finalSceneLook.gd` al empezar; se retira antes de que el editor guarde, así que no está en el archivo de escena. [Código] [Prueba]

## 4. Scripts

| Script | Asociado a | Líneas | Resumen |
|---|---|---|---|
| `EventBus.gd` | autoload | 7 | 5 declaraciones de señales. |
| `sceneManager.gd` | autoload | 68 | Escenas en caché, cambio de escena, salida única, botón Atrás de Android (sección 2.2). |
| `audio.gd` | autoload `Audio` | 89 | Música y sonidos (sección 2.4). |
| `ads.gd` | autoload `Ads` | 163 | Anuncios (sección 2.5). |
| `store.gd` | autoload `Store` | 173 | Compra que quita los anuncios (sección 2.6). |
| `main.gd` | `main` | 369 | Controlador del juego (este documento y el documento 03). |
| `vase.gd` | `vase` | 100 | Vasija: fuego, contorno, clic (sección 3.2). |
| `UI.gd` | `UI`, `UI_finalScene` | 149 | Botones → señales de `EventBus`; ventana de ajustes (abrir, cerrar, botones de idioma, volúmenes, compra); sonido de los botones. |
| `settings.gd` | autoload `Settings` | 74 | Ajustes del jugador en `user://settings.cfg`; idioma y volúmenes (sección 2.3). |
| `finalScene.gd` | `finalScene` | 52 | Crea la UI, fundido de entrada, movimiento de cámara de 8 s y después muestra el botón de reset; reset → `SceneManager.go_to_main()`. |
| `finalSceneLook.gd` | `finalScene/world` | 97 | Colores, brillo, malla y velocidad de los destellos (sección 3.7). |
| `help_pages.gd` | `UI` (pestaña Help) | 227 | Las tres páginas de ayuda (Tarea 20). |
| `tests/perf_probe/perf_probe.gd` | `perf_probe.tscn` | — | Prueba de fps (documento 04 §9); no forma parte de la compilación del juego. |
| `tests/run_tests.gd`, `tests/game_test.gd`, `tests/game/test_*.gd` | — (se ejecutan con `-s`) | — | Pruebas del proyecto (Tarea 14): lanzador, utilidades comunes, 35 pruebas en 10 archivos. No forman parte de la compilación del juego. |

Mapa de funciones de `main.gd`:

| Función | Líneas | Disparador | Hace |
|---|---|---|---|
| `_ready` | 53–75 | escena lista | Conecta 4 señales de `EventBus` y el `animation_finished` del Guardián, instancia `UI.tscn` en `CanvasLayer`, llama a `_addVases()` y `_reset()`, inicia la música del juego. |
| `_addVases` | 77–95 | `_ready` | Crea 34 instancias de `vase.tscn` en las posiciones fijas con una rotación Y aleatoria, las nombra `"1"`…`"34"`, fija los metadatos `row` y `selected`. |
| `_symbolSelected` | 97–113 | `SymbolSelected` | Alterna la selección de una vasija activa (contorno verde), deselecciona otras filas, activa/desactiva delete. |
| `_symbolsPlayerDelete` | 115–144 | `SymbolsPlayerDelete` | Aplica la jugada del jugador; si gana, espera el `fire_out` de la última vasija apagada, detiene la música, hace sonar el gong (`victory`) y luego `_end_game("playerWin")`; si no, arranca `timerPlay`. |
| `_play` | 148–207 | `timerPlay` (1,3 s) | El solver (documento 03): contorno rojo, fuegos apagados, luego `timerSymbolsOff`. |
| `_end_game(c)` | 209–224 | victoria/derrota | Deja la entrada desactivada (B5), pone el texto de la etiqueta (la etiqueta sigue oculta), inicia la secuencia del Guardián. |
| `_set_input_locked(locked)` | 230–237 | jugada, fin del turno del solver, fin de `playerLose` | Entrada raíz activada/desactivada; desactiva salir, reset y ajustes a la vez para que se vean oscuros (Tareas 16, 18). |
| `_reset` | 239–296 | inicio, `Reset` | Limpia datos, detiene al Guardián (cara neutra) y su risa, cierra las puertas (tween 1 s), devuelve la cámara (tween 0,5 s), apaga todos los fuegos al instante, construye el tablero por defecto o aleatorio, enciende los fuegos elegidos. |
| `_on_timer_play_timeout` | 300–304 | `timerPlay` | Llama a `_play()` mientras alguna fila no esté vacía (B12). |
| `_on_timer_symbols_off_timeout(end)` | 306–309 | `timerSymbolsOff` (1,3 s) | Termina la partida si `end`, quita los contornos rojos, conexión de un solo uso (B14). |
| `_symbolsEmittingOff` | 311–317 | anterior | Quita los contornos del solver; reactiva la entrada salvo si la partida ha terminado. |
| `_activeGuardianAnimation(p)` | 319–332 | `_end_game` | Tween de cámara hacia el Guardián (1 s) y luego reproduce la animación `playerWin`/`playerLose` y su sonido. |
| `_guardianAnimationFinished(name)` | 334–338 | `animation_finished` del Guardián | Si `playerWin`: `_tweendoors()`; si `playerLose`: reactiva la entrada. |
| `_tweendoors` | 345–365 | anterior | Cámara a la entrada (2 s) → las puertas se abren durante lo que dura su sonido (2,4 s; propietario, 2026-12-27) → la cámara entra (`CAMERA_ENTRY_S`, 3 s). `fade_out` empieza con las puertas y su velocidad se ajusta para que termine con la cámara (5,4 s). |
| `_on_transition_animation_finished` | 367–369 | `transition.animation_finished` | Rebobina `transition`, llama a `SceneManager.go_to_finalScene()`. |

Declaraciones sin uso que quedan en `main.gd`: `symbolsInRow`/`isymbol` en `_addVases` (`quitButton` se usa desde la Tarea 16 en `_set_input_locked`). Ya no quedan `print` de depuración. [Código] (B18)

## 5. Señales y conexiones de eventos

Conexiones declaradas en los archivos de escena: [Código]

| Escena | Señal | Destino |
|---|---|---|
| `main.tscn` | `timerPlay.timeout` | `main._on_timer_play_timeout` |
| `main.tscn` | `transition.animation_finished` | `main._on_transition_animation_finished` |
| `vase.tscn` | `Area3D.input_event` | `vase._on_area_3d_input_event` |
| `UI.tscn` | 4 × `pressed` (random, delete, reset, quit) | `UI._on_*_pressed` |
| `UI_finalScene.tscn` | 2 × `pressed` (reset, quit) | `UI._on_*_pressed` |

Conexiones hechas por código: [Código]

- `main.gd`: 3 señales de `EventBus`; `guardian/nimGuardian/AnimationPlayer.animation_finished`; en `_play()`, `timerSymbolsOff.timeout → _on_timer_symbols_off_timeout.bind(endGame)` en **cada turno del solver**, de un solo uso (`CONNECT_ONE_SHOT`, B14); `finished` de los tweens de cámara (lambdas).
- `finalScene.gd`: `EventBus.Reset`; `finished` del tween de cámara → `_show_reset_button`. `sceneManager.gd`: `EventBus.Quit`.
- `UI.gd` (solo en `UI.tscn`): `value_changed` de los dos controles deslizantes → `Settings.set_volume`; `pressed` de todos los botones salvo reset, delete y salir, y `tab_clicked` → el sonido de botón.
- `await lastPutOut.fire_out` en `_symbolsPlayerDelete` (espera única a una señal de la vasija).

## 6. Secuencia de un turno (flujo de eventos)

```mermaid
sequenceDiagram
  participant U as Usuario
  participant V as vase.gd
  participant UI as UI.gd
  participant EB as EventBus
  participant M as main.gd
  participant G as AnimationPlayer del Guardián
  U->>V: toca una vasija activa
  V->>EB: SymbolSelected(vase)
  EB->>M: _symbolSelected (contorno verde, deselecciona otras filas)
  U->>UI: pulsa delete
  UI->>EB: SymbolsPlayerDelete
  EB->>M: _symbolsPlayerDelete (los fuegos se apagan, entrada desactivada)
  alt tablero vacío
    V-->>M: fire_out (≈ 1,0 s, última vasija)
    M->>M: _end_game("playerWin")
  else
    M->>M: timerPlay 1,3 s → _play() (contorno rojo, los fuegos se apagan)
    M->>M: timerSymbolsOff 1,3 s → contornos fuera, entrada activada
    opt tablero vacío
      M->>M: _end_game("playerLose")
    end
  end
  M->>G: tween de cámara 1 s → play(playerWin / playerLose)
  G-->>M: animation_finished(name)
  M->>M: si playerWin → _tweendoors → fade_out → SceneManager.go_to_finalScene()
```

Medido en headless (2026-12-17): en una victoria, antes de la Tarea 15 (apagado de 1,5 s; desde la Tarea 15 el fuego se apaga unos 0,5 s antes y todo lo que sigue se adelanta lo mismo): `fire_out` a +1,49 s, cámara a +1,50 s, `playerWin` a +2,50 s; la escena final aparece unos 13,5 s después de la jugada ganadora. La entrada queda bloqueada desde +0,04 s hasta que empieza la escena final (+13,0 s). En una derrota, la entrada queda bloqueada desde la última jugada del jugador hasta que termina `playerLose` (+7,1 s). [Prueba]

## 7. Máquina de estados del juego (tal como está implementada)

No hay una variable de estado explícita. El estado está implícito en los temporizadores, el indicador de entrada del viewport raíz y los indicadores `is_lit()` de las vasijas. La máquina de estados equivalente es: [Código] / [Inferido]

```mermaid
stateDiagram-v2
  [*] --> TurnoJugador: _ready → _reset
  TurnoJugador --> TurnoJugador: toca vasija activa (seleccionar/deseleccionar)
  TurnoJugador --> EsperaSolver: delete (≥1 seleccionada) / entrada desactivada
  TurnoJugador --> ApagadoVictoria: delete vacía el tablero / entrada desactivada
  ApagadoVictoria --> GuardianVictoria: fire_out (la entrada sigue desactivada)
  EsperaSolver --> MuestraSolver: timerPlay 1,3 s / _play()
  MuestraSolver --> TurnoJugador: timerSymbolsOff 1,3 s / entrada activada
  MuestraSolver --> GuardianDerrota: timerSymbolsOff 1,3 s, tablero vacío
  GuardianDerrota --> DerrotaMostrada: playerLose terminada / entrada activada
  DerrotaMostrada --> TurnoJugador: reset
  GuardianVictoria --> PuertasYFundido: playerWin terminada
  PuertasYFundido --> EscenaFinal: fade_out terminado / go_to_finalScene
  EscenaFinal --> TurnoJugador: reset / go_to_main (nueva instancia de main)
  EscenaFinal --> [*]: salir (Android: segundo plano)
```

Bloqueo de la entrada: `_set_input_locked()` (Tarea 16) llama a `get_tree().get_root().set_disable_input()`, que bloquea **toda** la entrada, incluidos los botones de la UI, y a la vez desactiva salir, reset y ajustes (Tarea 18) para que se vean oscuros; el botón Atrás de Android sigue funcionando (es una notificación, no un evento de entrada). Se activa cuando el jugador confirma una jugada. Vuelven a habilitar la entrada `_symbolsEmittingOff()` cuando la partida sigue (unos 2,6 s por turno del solver), `_guardianAnimationFinished()` cuando termina `playerLose`, y `SceneManager._change_to()` cuando empieza la escena final (que tiene sus propios botones). [Código] [Prueba]

B5 corregido (Tarea 12, 2026-12-17): como la entrada queda bloqueada durante toda la secuencia de fin de partida, un reset no puede solaparse con ella. El propietario comprobó en el editor que los botones no hacen nada durante las animaciones. [Código] [Prueba]

### 7.1 Cambio de escena

1. Al inicio, el motor instancia `main.tscn`; `SceneManager` ya ha precargado ambas escenas. [Código]
2. En una victoria, `go_to_finalScene()` → `change_scene_to_packed(FINAL_SCENE)`: `main` se libera con sus conexiones; `finalScene._ready()` crea su UI, reproduce `fade_in` e inicia el movimiento de cámara de 8 s. [Código] [Prueba]
3. Reset en la escena final → `go_to_main()`: se crea un `main` nuevo a partir del `PackedScene` en caché (29 ms en PC). [Prueba]
4. Una segunda victoria vuelve a ejecutar el `_ready()` de la escena final (B6 corregido). [Prueba]
5. Salir desde cualquier sitio → solo `SceneManager.quit_app()` (B3 corregido). [Prueba]

## 8. Sistemas de animación

| Sistema | Dónde | Uso | Etiqueta |
|---|---|---|---|
| `AnimationPlayer` | `main/transition` | `fade_out` (capa negra; 5 s, ralentizado por `_tweendoors` para durar lo mismo que puertas y cámara) antes de la escena final; `fade_in` (3 s) y `RESET` existen pero no se reproducen en `main`. | [Código] |
| `AnimationPlayer` | `guardian/nimGuardian/AnimationPlayer` | Animaciones faciales (blend shapes) + rotación de la cabeza. | [Código] |
| `AnimationPlayer` | `finalScene/transition` | `fade_in` (2 s). | [Código] |
| `Tween` (código) | `finalScene.gd` | Movimiento de cámara (8 s, `TRANS_SINE`), aparición del botón de reset. | [Código] |
| Shader + `_process` | `finalSceneLook.gd`, `fountain_sparkles.gdshader` | Destellos que suben. | [Código] |
| `Tween` (código) | `main.gd` | Movimientos de cámara (`TRANS_BACK`/`TRANS_CIRC`), apertura/cierre de puertas. | [Código] |
| Shader + `_process` | `vase.gd`, `quadMeshShader.gdshader` | Movimiento del fuego y disolución de 1,0 s al encender o apagar un fuego. | [Código] |

Los tweens se crean con `create_tween()` y no se guardan ni se cancelan; desde el bloqueo de entrada (B5) ningún reset puede solaparse con ellos. [Código]

## 9. Carga e instanciación de recursos

- `preload` al arrancar el autoload: `main.tscn` y `finalScene.tscn` (`SceneManager`), así que ambas escenas están en memoria durante toda la sesión. [Código]
- `preload` en `Audio`: los 8 sonidos y las 2 pistas de música (Tarea 21). [Código]
- `preload` en scripts: `vase.tscn` y `UI.tscn` (main), `UI_finalScene.tscn` (escena final). [Código]
- Instancias estáticas en `main.tscn`: `temple`, `stairs`, `guardian`. Los archivos de escena suman ahora 8,6 MB de texto (8,3 MB de ellos el Guardián), frente a ≈ 309 MB el 2026-12-05. La exportación los convierte a binario. [Código]
- Arranque en frío en el A11: 5,3–5,5 s (2026-12-17). [Prueba]
- No hay carga en segundo plano (no se usa `ResourceLoader.load_threaded_request`); no hace falta con este tiempo de arranque. [Código]
