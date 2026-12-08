# 02 — Arquitectura Godot

Idioma: [English](../en/02_godot_architecture.md) · **Español** · [Índice](README.md)

## 1. `project.godot`

| Sección | Clave | Valor | Significado | Etiqueta |
|---|---|---|---|---|
| application | `config/name` | `"nim_v04"` | Nombre interno (distinto del nombre provisional "Nimortal"). | [Código] |
| application | `run/main_scene` | `res://scenes/main.tscn` | Escena de inicio. | [Código] |
| application | `config/features` | `"4.5", "Mobile"` | Godot 4.5, renderizador Mobile. | [Código] |
| application | `config/icon` | `res://icon.svg` | Icono por defecto de Godot. | [Código] |
| application | `config/version` | *(ausente)* | La versión "0.1.1" de `appStatus.md` no está registrada en el proyecto. | [Código] |
| autoload | `EventBus` | `*res://scripts/EventBus.gd` | Singleton (`*` = variable global activada). | [Código] |
| autoload | `SceneManager` | `*res://scripts/sceneManager.gd` | Singleton. | [Código] |
| display | `window/size/viewport_width/height` | 1280 × 720 | Resolución base, horizontal. | [Código] |
| display | `window/stretch/mode` | `viewport` | Todo el fotograma se renderiza a 1280×720 y luego se escala a la ventana/pantalla. | [Código] |
| rendering | ver documento 04 | | | |
| input | *(no hay sección `[input]`)* | | No hay acciones de entrada propias; la entrada se lee directamente como eventos de ratón. | [Código] |
| physics | *(no hay sección)* | por defecto | Solo se usa para el picking con ratón de `Area3D` (el object picking está activado por defecto). | [Código] / [Inferido] |
| audio | *(no hay sección)* | por defecto | No hay audio en el proyecto (ni `AudioStreamPlayer` ni archivos de audio). | [Código] |

El ejecutable del motor registrado en `.godot/editor/project_metadata.cfg` es `Godot_v4.5.1-stable_win64.exe`. [Código]

**No hay `export_presets.cfg`** ni directorio `android/`: todavía no se ha configurado ningún destino de exportación. [Código]

## 2. Autoloads

### 2.1 `EventBus` (`scripts/EventBus.gd`)

Un `Node` que solo declara señales:

| Señal | Emitida por | Conectada a | Datos |
|---|---|---|---|
| `SymbolSelected(symbol)` | `vase.gd` (clic izquierdo en el `Area3D` de una vasija) | `main._symbolSelected` | el nodo raíz de la vasija |
| `RandomButton(item)` | `UI.gd` (`randomButton.pressed`) | `main._randomButton` | el botón |
| `SymbolsPlayerDelete(item)` | `UI.gd` (`deleteButton.pressed`) | `main._symbolsPlayerDelete` | el botón (no se usa) |
| `GuardianAnimationFinished(item)` | `nimGuardian.gd` (`AnimationPlayer.animation_finished`) | `main._guardianAnimationFinished` | nombre de la animación |
| `Reset()` | `UI.gd` (`resetButton.pressed`, ambas UI) | `main._reset` **y** `finalScene._reset` | — |
| `Quit()` | `UI.gd` (`quitButton.pressed`, ambas UI) | `main._quit` **y** `finalScene._quit` | — |

Todas las conexiones se hacen en código en `_ready()` y **nunca se desconectan**. [Código] Las consecuencias se analizan en la sección 7 y en el documento 05.

### 2.2 `SceneManager` (`scripts/sceneManager.gd`)

- Guarda `main_instance`, `finalScene_instance` y `current_scene`. [Código]
- En `_ready()` guarda `get_tree().current_scene`, pero en ese momento `main_instance` todavía es `null`; por tanto, la escena principal iniciada por el motor no queda registrada como `main_instance`. [Código]
- `go_to_finalScene()`: carga/instancia `finalScene.tscn` una sola vez, **quita** la escena actual del árbol con `remove_child` (**no se libera**), añade la escena final y fija `get_tree().current_scene`. [Código]
- `go_to_main()`: la primera vez `main_instance` es `null`, así que **instancia un segundo `main.tscn` nuevo** en lugar de reutilizar la escena principal original desacoplada. [Código] (Detalles y consecuencias en la sección 7.)

## 3. Escenas y jerarquías de nodos

### 3.1 `main.tscn` (raíz `main`, `Node3D`, script `main.gd`)

```text
main (Node3D) ─ main.gd
├── mountainEntry (MeshInstance3D, QuadMesh 1.2×2.725, en (5.6, 4.2, 0.1), girado 90° en Y)
│   └── entryLight (MeshInstance3D, QuadMesh fino, material emisivo, emisión Color(2,2,2))
├── pilonoTemple (instancia de pilono.tscn, escala 1.5, en (6.175, 4.511, 0.1))
├── mountain (instancia de mountain.tscn)
├── stairs (instancia de stairs.tscn, en (11.628, 1.54, 0))
├── guardian (instancia de guardian.tscn, escala 1.5, en (7.4, 8, 0))
├── floor (instancia de floor.tscn, en (10.607, 0, 0))
├── symbols (Node3D)                      ← aquí se añaden las 34 vasijas en ejecución
├── timerPlay (Timer, 1.3 s, one-shot)    → main._on_timer_play_timeout
├── timerSymbolsOff (Timer, 1.3 s, one-shot; conectado en código)
├── DirectionalLight3D  (0.5 lux, sombras, distancia máx. 5)
├── DirectionalLight3D2 (1.0 lux, sombras, distancia máx. 70)
├── DirectionalLight3D3 (0.7 lux, sin sombras, apuntando hacia abajo)
├── CanvasLayer                           ← aquí se añade UI.tscn en ejecución
├── Camera3D (current, FOV 12°, en (71, 14, 0), mirando hacia −X y 10° hacia abajo)
├── transition (AnimationPlayer: RESET, fade_in, fade_out) → main._on_transition_animation_finished
│   └── ColorRect (negro, 2550×1440, oculto)
└── vase (instancia de vase.tscn en (16.076, 1.994, 0))   ← vasija extra, ver nota
```

[Código] Nota sobre el último nodo: existe una instancia de vasija extra directamente bajo `main`, fuera de `symbols`. Está en el hueco central de la tercera fila vista desde la cámara (fila índice 2) y nunca se enciende. Al hacer clic en ella se emite `SymbolSelected`, y `_symbolSelected` busca entonces `symbols/vase/...`, que no existe → error de script. [Código] / [Inferido] (documento 05, B2).

Geometría de la escena: el templo está en x ≈ 6 y la cámara en x = 71 mirando a lo largo del eje −X. Las cuatro filas de vasijas suben por la escalinata hacia el templo: la fila 0 del código es la más alta y la más cercana al templo (x ≈ 9,7–12,6, y = 3,66) y la fila 3 del código la más baja y la más cercana a la cámara (x ≈ 16,1–18,0, y = 1,5). [Código]

### 3.2 `vase.tscn` (raíz `vase`, `Node3D`, escala 0.75, script `vase.gd`)

```text
vase (Node3D) ─ vase.gd
└── Area3D                 input_event → vase._on_area_3d_input_event
    ├── CollisionShape3D   (ConvexPolygonShape3D)
    └── vaseFatuo (MeshInstance3D, 51.489 vértices / 102.396 triángulos,
        │          surface_material_override/0 = StandardMaterial3D "marble_110")
        └── fatuo (instancia de fatuo.tscn, y = 0.928, emitting = false)
```

- El material de override es un **sub-recurso sin `resource_local_to_scene`**. En Godot, estos recursos se comparten entre todas las instancias de la escena, así que las 35 vasijas (34 + la extra) muy probablemente comparten **un único** objeto material. El código cambia `emission`/`emission_enabled` en él para resaltar una sola vasija. [Código] / [Inferido] → documento 05, B1.
- `vase.gd`: ante un `InputEventMouseButton` con el botón izquierdo pulsado, emite `EventBus.SymbolSelected(self)`. El toque funciona gracias a la opción por defecto de Godot "emular ratón desde toque". [Código] / [Inferido]

### 3.3 `fatuo.tscn` (raíz `fatuo`, `GPUParticles3D`)

400 partículas, lifetime 3 s (sobrescrito por el código), speed scale 1.5, emisión en caja 0.4 × 0 × 0.4, dirección hacia arriba, sin gravedad, curvas de escala/velocidad/rotación; draw pass = QuadMesh 0.7 × 0.5 con un material sin sombreado, aditivo, en billboard de partícula, con la textura `fatuoCircle.png`. [Código] La propiedad `emitting` de este nodo es también **el registro que usa el juego para saber si una vasija está activa** (documento 03).

### 3.4 `guardian.tscn` (raíz `guardian`, `Node3D`, script `nimGuardian.gd`; 227 MB)

```text
guardian (Node3D) ─ nimGuardian.gd
└── nimGuardian (MeshInstance3D, malla de cabeza "guardian_FBHead_mesh_003", 51 blend shapes)
    ├── AnimationPlayer (root_node "../..", biblioteca: loseBack, playerLose, playerWin, winBack)
    ├── neckdress (MeshInstance3D)
    ├── helmet (MeshInstance3D)
    ├── neckdressSymbol (MeshInstance3D)
    └── helmetSign (MeshInstance3D)
```

- Los 51 blend shapes usan nombres faciales de estilo ARKit (`eyeBlinkLeft`, `jawOpen`, `mouthSmileLeft`, …). [Código]
- Animaciones (importadas del GLB): `playerLose` 3,5 s, `playerWin` 3,5 s, `loseBack` 1,5 s, `winBack` 1,5 s; cada una tiene una pista de rotación sobre `nimGuardian` y una pista por blend shape. [Código]
- El código solo reproduce `playerLose` y `playerWin`; `loseBack`/`winBack` nunca se usan. [Código]
- `nimGuardian.gd` reenvía `animation_finished` como `EventBus.GuardianAnimationFinished(anim_name)`. [Código]

### 3.5 `pilono.tscn` (raíz `pilonoTemple`; 66 MB)

`pilono` (cuerpo de la puerta) con seis hijos `pilonoWL`, `pilonoSL`, `pilonoWR`, `pilonoSR`, `pilonoDL`, `pilonoDR`. Cada parte usa un `ShaderMaterial` con `texture_UV_transform.gdshader` y el conjunto de texturas `marble_55`, cada una con su propio desplazamiento/escala/rotación de UV. `pilonoDL` y `pilonoDR` son las puertas que mueve `main.gd`. [Código]

### 3.6 Otro decorado

| Escena | Contenido | Material | Etiqueta |
|---|---|---|---|
| `mountain.tscn` | malla `mountainWall` (≈ 69k vértices) | StandardMaterial3D, `marble_cliff_05` | [Código] |
| `stairs.tscn` | malla `stairs` | ShaderMaterial (shader UV), solo con albedo `marble_55_basecolor` | [Código] |
| `floor.tscn` | malla caja 26,7 × 0,7 × 42,6 (escala 1.5) | ShaderMaterial, `marble_cliff_05`, escala UV 10 | [Código] |
| `buttonBox.tscn` | malla no usada | material por defecto | [Código] |

### 3.7 `UI.tscn` (raíz `UI`, `Control`, script `UI.gd`)

| Nodo | Tipo | Posición (px, en el lienzo de 1280×720) | Comportamiento | Etiqueta |
|---|---|---|---|---|
| `HBoxContainer` | HBoxContainer | (480, 600)–(800, 700) | contiene los tres botones inferiores | [Código] |
| `randomButton` | TextureButton, **interruptor** (toggle) | en el HBox | `pressed` → `EventBus.RandomButton` | [Código] |
| `deleteButton` | TextureButton, empieza desactivado | en el HBox | `pressed` → `EventBus.SymbolsPlayerDelete` | [Código] |
| `resetButton` | TextureButton | en el HBox | `pressed` → `EventBus.Reset` | [Código] |
| `light` (×3) | TextureRect, totalmente transparente | hijos de los tres botones | el código nunca los cambia | [Código] |
| `resultLabel` | Label, rojo, tamaño 60, oculto | (500, 250) | texto y visibilidad fijados por `main.gd` | [Código] |
| `quitButton` | TextureButton | (50, 50) | `pressed` → `EventBus.Quit` | [Código] |
| `settingButton` | TextureButton, interruptor | **(2260, 50)** | sin señal conectada; fuera del lienzo de 1280 px de ancho, así que no es visible | [Código] / [Inferido] |

### 3.8 `finalScene.tscn` (raíz `finalScene`, `Control`, script `finalScene.gd`)

```text
finalScene (Control; offsets right −2550, bottom −1440)
├── transition (AnimationPlayer: RESET, fade_in 2 s)
│   └── VideoStreamPlayer (stream 0001-0240.ogv, autoplay, expand, ≈ 1314×733 px)
├── ColorRect (negro; rectángulo (639, 361)–(1919, 1081))
├── Timer (8 s, one-shot) → finalScene._on_timer_timeout
└── CanvasLayer           ← aquí se añade UI_finalScene.tscn en ejecución
```

- `UI_finalScene.tscn` reutiliza `UI.gd` y solo tiene `resetButton` y `quitButton`. [Código]
- El `ColorRect` negro que usa `fade_in` solo cubre el área de (639, 361) a (1919, 1081), es decir, la parte inferior derecha de una pantalla de 1280×720, así que el fundido de entrada probablemente cubre solo una parte del vídeo. [Código] / [Inferido]
- El temporizador pausa el vídeo a los 8 s aunque el vídeo dura 10 s (240 fotogramas a 24 fps). [Código]

## 4. Scripts

| Script | Adjunto a | Líneas | Resumen |
|---|---|---|---|
| `EventBus.gd` | autoload | 8 | 6 declaraciones de señales. |
| `sceneManager.gd` | autoload | 53 | Cambio de escenas (sección 2.2). |
| `main.gd` | `main` | 345 | Controlador del juego (documento 03 y este). |
| `vase.gd` | `vase` | 6 | Clic → `SymbolSelected`. |
| `nimGuardian.gd` | `guardian` | 5 | Animación terminada → `GuardianAnimationFinished`. |
| `UI.gd` | `UI`, `UI_finalScene` | 13 | Botones → señales de `EventBus`. |
| `finalScene.gd` | `finalScene` | 31 | Construye la UI, fundido de entrada, temporizador de 8 s, manejadores de reset/quit. |

Mapa de funciones de `main.gd`:

| Función | Disparador | Hace |
|---|---|---|
| `_ready` | escena lista | Conecta 6 señales de `EventBus`, instancia `UI.tscn` en `CanvasLayer`, llama a `_addVases()` y `_reset()`. |
| `_addVases` | `_ready` | Crea 34 instancias de `vase.tscn` en las posiciones fijadas en el código, las nombra `"1"`…`"34"`, fija los metadatos `row` y `selected`. |
| `_reset` | inicio, `Reset` | Limpia los datos, cierra las puertas (tween 1 s), devuelve la cámara (tween 0,5 s), apaga todos los fuegos, construye el tablero por defecto o aleatorio, enciende los fuegos elegidos, imprime la suma nim. |
| `_symbolSelected` | `SymbolSelected` | Alterna la selección de una vasija activa, deselecciona las otras filas, activa/desactiva delete. |
| `_symbolsPlayerDelete` | `SymbolsPlayerDelete` | Aplica la jugada del jugador, comprueba si el jugador gana; si no, arranca `timerPlay`. |
| `_on_timer_play_timeout` | `timerPlay` (1,3 s) | Llama a `_play()`. |
| `_play` | temporizador | El solver (documento 03). |
| `_on_timer_symbols_off_timeout(end)` | `timerSymbolsOff` (1,3 s) | Termina la partida si `end`, quita el resaltado rojo, se desconecta a sí misma. |
| `_symbolsEmittingOff` | anterior | Desactiva la emisión en las vasijas del solver; vuelve a activar la entrada. |
| `_end_game(c)` | victoria/derrota | Reactiva la entrada, fija el texto de la etiqueta y la muestra, inicia la secuencia del Guardián. |
| `_activeGuardianAnimation(p)` | `_end_game` | Tween de cámara hacia el Guardián (1 s) y luego reproduce `playerWin`/`playerLose`. |
| `_guardianAnimationFinished(name)` | `GuardianAnimationFinished` | Si es `playerWin`: `_tweendoors()`. |
| `_tweendoors` | anterior | Cámara a la entrada (2 s) → puertas abiertas + `fade_out` (5 s) → la cámara entra (3 s, después de las puertas). |
| `_on_transition_animation_finished` | `transition.animation_finished` | Rebobina `transition`, llama a `SceneManager.go_to_finalScene()`. |
| `_randomButton` | `RandomButton` | Alterna `randomButtonActive`, una variable que nadie lee. |
| `_quit` | `Quit` | `get_tree().quit()`. |

Declaraciones no usadas en `main.gd`: `symbolsInRow`, `isymbol` (en `_addVases`), `nRows`, `moveLabel`, `light`, `randomButtonActive` (se escribe, nunca se lee), `quitButton` (se asigna, nunca se usa). Quedan varias sentencias `print` de depuración. [Código]

## 5. Señales y conexiones de eventos

Conexiones declaradas en archivos de escena: [Código]

| Escena | Señal | Destino |
|---|---|---|
| `main.tscn` | `timerPlay.timeout` | `main._on_timer_play_timeout` |
| `main.tscn` | `transition.animation_finished` | `main._on_transition_animation_finished` |
| `vase.tscn` | `Area3D.input_event` | `vase._on_area_3d_input_event` |
| `guardian.tscn` | `AnimationPlayer.animation_finished` | `guardian._on_animation_player_animation_finished` |
| `UI.tscn` | 4 × `pressed` (random, delete, reset, quit) | `UI._on_*_pressed` |
| `UI_finalScene.tscn` | 2 × `pressed` (reset, quit) | `UI._on_*_pressed` |
| `finalScene.tscn` | `Timer.timeout` | `finalScene._on_timer_timeout` |

Conexiones hechas en código: las 6 conexiones de `EventBus` de `main.gd`, las 2 de `finalScene.gd` y, en `_play()`, una conexión `timerSymbolsOff.timeout → _on_timer_symbols_off_timeout.bind(endGame)` creada en **cada turno del solver** y eliminada por el manejador. La desconexión con el callable sin bind funciona porque Godot compara el callable base de un callable con bind. [Código] / [Inferido]

## 6. Secuencia de un turno (flujo de eventos)

```mermaid
sequenceDiagram
  participant U as Usuario
  participant V as vase.gd
  participant UI as UI.gd
  participant EB as EventBus
  participant M as main.gd
  participant G as Guardián
  U->>V: clic en vasija activa
  V->>EB: SymbolSelected(vase)
  EB->>M: _symbolSelected (alternar, deseleccionar otras filas)
  U->>UI: pulsa delete
  UI->>EB: SymbolsPlayerDelete
  EB->>M: _symbolsPlayerDelete (fuegos apagados, entrada desactivada)
  alt tablero vacío
    M->>M: _end_game("playerWin")
  else
    M->>M: timerPlay 1,3 s → _play() (el solver resalta en rojo, apaga fuegos)
    M->>M: timerSymbolsOff 1,3 s → resaltado apagado, entrada activada
    opt tablero vacío
      M->>M: _end_game("playerLose")
    end
  end
  M->>G: tween de cámara 1 s → AnimationPlayer.play(playerWin/playerLose)
  G->>EB: GuardianAnimationFinished(nombre)
  EB->>M: si playerWin → _tweendoors → fade_out → go_to_finalScene()
```

## 7. Máquina de estados del juego (tal como está implementada)

No hay una variable de estado explícita; el estado está implícito en los temporizadores, el indicador de entrada del viewport raíz y los indicadores `emitting` de las partículas. La máquina de estados equivalente es: [Código] / [Inferido]

```mermaid
stateDiagram-v2
  [*] --> TurnoJugador: _ready → _reset
  TurnoJugador --> TurnoJugador: clic en vasija activa (seleccionar/deseleccionar)
  TurnoJugador --> EsperaSolver: delete (≥1 seleccionada) / entrada desactivada
  TurnoJugador --> JugadorGana: delete vacía el tablero
  EsperaSolver --> SolverMuestra: timerPlay 1,3 s / _play()
  SolverMuestra --> TurnoJugador: timerSymbolsOff 1,3 s / entrada activada
  SolverMuestra --> JugadorPierde: timerSymbolsOff 1,3 s, tablero vacío
  JugadorPierde --> TurnoJugador: reset
  JugadorGana --> PuertasYFundido: animación playerWin terminada
  JugadorGana --> TurnoJugador: reset (pero la secuencia de puertas empieza igualmente después)
  PuertasYFundido --> EscenaFinal: fade_out terminado / SceneManager.go_to_finalScene
  EscenaFinal --> TurnoJugador: reset / SceneManager.go_to_main (nueva instancia de main)
  EscenaFinal --> [*]: quit
```

Bloqueo de entrada: `get_tree().get_root().set_disable_input(true)` se llama cuando el jugador confirma una jugada; bloquea **toda** la entrada, incluidos los botones de la UI, hasta que `_symbolsEmittingOff()` o `_end_game()` la vuelve a activar (unos 2,6 s por turno del solver). [Código]

### 7.1 Cambio de escenas en detalle

1. Al inicio, el motor instancia `main.tscn` (llamémosla *main A*). `SceneManager.current_scene = main A`; `main_instance = null`. [Código]
2. Al ganar, `go_to_finalScene()` desacopla *main A* (sin liberarla) y añade la escena final. *main A* conserva sus conexiones a `EventBus.Reset`/`Quit`. [Código]
3. En la escena final, **reset** emite `EventBus.Reset`. Los manejadores se ejecutan en orden de conexión: primero *main A* `._reset()` (fuera del árbol) y luego `finalScene._reset()` → `go_to_main()`. Como `main_instance` es `null`, se instancia y añade un `main.tscn` **nuevo** (*main B*); su `_ready()` construye un tablero nuevo. *main A* sigue en memoria, desacoplada. [Código] / [Inferido]
4. En la escena final, **quit** emite `EventBus.Quit`: primero se ejecuta *main A* `._quit()`, que llama a `get_tree()` estando fuera del árbol, lo que devuelve `null` → error "Cannot call method 'quit' on a null value"; después `finalScene._quit()` llama a `get_tree().quit()`. Ejecutando desde el editor, el depurador se detiene en el primer error, lo que parece un cierre inesperado (crash). Esta es la causa más probable del problema "quitButton crashes in finalScene" indicado en `appStatus.md`. [Inferido] / [No verificado]
5. Tras volver a *main B*, la escena final desacoplada y *main A* siguen recibiendo `Reset`/`Quit`. Una victoria posterior llama a `go_to_finalScene()`, que **reutiliza** la instancia existente de la escena final: su `_ready()` no vuelve a ejecutarse, así que no se repiten el fundido de entrada, la preparación de la UI ni el temporizador de 8 s. [Código] / [Inferido]

## 8. Sistemas de animación

| Sistema | Dónde | Uso | Etiqueta |
|---|---|---|---|
| `AnimationPlayer` | `main/transition` | `fade_out` (5 s, capa negra 0→1) antes de la escena final; `fade_in` y `RESET` existen pero `fade_in` nunca se reproduce en `main`. | [Código] |
| `AnimationPlayer` | `guardian/nimGuardian/AnimationPlayer` | Animaciones faciales mediante blend shapes + rotación de la cabeza. | [Código] |
| `AnimationPlayer` | `finalScene/transition` | `fade_in` (2 s). | [Código] |
| `Tween` (código) | `main.gd` | Movimientos de cámara (`TRANS_BACK`/`TRANS_CIRC`), apertura/cierre de puertas. | [Código] |
| `GPUParticles3D` | `fatuo` | Fuego de las vasijas. | [Código] |

Los tweens se crean con `create_tween()` y nunca se guardan ni se detienen; un reset durante una secuencia en curso no detiene los tweens anteriores. [Código]

## 9. Carga e instanciación de recursos

- `preload` al cargar el script: `vase.tscn` y `UI.tscn` (main), `UI_finalScene.tscn` (escena final). [Código]
- `load()` en ejecución: `finalScene.tscn` y `main.tscn` en `SceneManager`. [Código]
- Instancias estáticas en `main.tscn`: `pilono`, `mountain`, `stairs`, `guardian`, `floor` y una `vase`. Cargar `main.tscn` supone, por tanto, analizar ≈ 309 MB de datos de escena en texto (guardian 227 MB + pilono 66 MB + mountain 8,5 MB + vase 6,8 MB + archivos pequeños). [Código] Su efecto en el tiempo de arranque es [Inferido] (documento 04).
- Ningún recurso se carga en segundo plano (no se usa `ResourceLoader.load_threaded_request`). [Código]
