# 05 — Problemas, discrepancias y recomendaciones

Idioma: [English](../en/05_issues_and_recommendations.md) · **Español** · [Índice](README.md)

Escala de gravedad: **Alta** = comportamiento erróneo o cierre inesperado en uso normal; **Media** = comportamiento erróneo en algunas situaciones, o un riesgo serio para la publicación en móviles; **Baja** = limpieza, mantenibilidad, problema visual menor.

## 1. Discrepancias entre los documentos preliminares y la implementación

| # | Afirmación de la fuente | Implementación | Etiqueta |
|---|---|---|---|
| D1 | `CLAUDE.md`: las filas tienen capacidades 9, 8, 9, 8. | `vasesMaxByRow = [8, 9, 8, 9]` indexado desde el templo; equivale a 9, 8, 9, 8 contando desde la cámara. En ningún sitio se indica el sentido del recuento. Además, una vasija extra no jugable hace que la tercera fila vista desde la cámara *parezca* tener 9 vasijas. | [Código] |
| D2 | `CLAUDE.md`: tablero por defecto con 7, 6, 3, 2 activas. | `symbolsForRows = [2, 3, 6, 7]` en el orden del código = 7, 6, 3, 2 desde la cámara. Segura (suma nim 0), como se indica. | [Código] [Sim] |
| D3 | `appStatus.md`: `deleteButton` "pressing it deselects all currently selected vessels". | El botón delete **apaga** las vasijas seleccionadas: es el botón que confirma la jugada del jugador. No existe una función "deseleccionar todo". | [Código] |
| D4 | `appStatus.md`: `randomButton` "When active, the game board resets with a randomized configuration". | El botón es un interruptor; pulsarlo no reinicia. La siguiente pulsación de reset construye un tablero aleatorio mientras el interruptor esté activado. | [Código] |
| D5 | `appStatus.md`: en `finalScene`, `quitButton` "returns the game to the start screen". | En `finalScene` es el botón **reset** el que vuelve a la escena principal; el botón quit llama a `get_tree().quit()` (y antes da un error, ver B3). | [Código] |
| D6 | `appStatus.md`: las etiquetas de resultado "are currently set to be invisible". | `resultLabel` está oculta en la escena y en el reset, pero `_end_game()` pone `visible = true` con "YOU WIN"/"YOU LOSE". | [Código] |
| D7 | `appStatus.md`: "When a game session ends, the application transitions to different scenes based on the outcome." | Solo la victoria cambia de escena. La derrota se queda en `main` (cámara en el Guardián) hasta el reset. | [Código] |
| D8 | `appStatus.md`: `settingButton` "currently non-functional". | Correcto; además está colocado en x = 2260 px, fuera del lienzo de 1280 px, así que no es visible. | [Código] / [Inferido] |
| D9 | `CLAUDE.md` (flujo de trabajo): "State clearly which events, guards, or actions are being added or modified in XState." | El proyecto no usa XState (una biblioteca de JavaScript); el estado está implícito en GDScript. | [Código] |
| D10 | `CLAUDE.md`: la pila tecnológica incluye Blender 5.3.0. | No hay archivos de Blender en el repositorio (`Blender/` está vacío). | [Código] |
| D11 | Nombre provisional "Nimortal", versión 0.1.1 (`appStatus.md`). | `config/name = "nim_v04"`; no hay `config/version`. | [Código] |
| D12 | `CLAUDE.md`: el solver juega al azar en posiciones seguras; teoría como se describe. | Confirmado. | [Código] [Sim] |

## 2. Defectos y riesgos

| # | Gravedad | Problema | Evidencia | Etiqueta |
|---|---|---|---|---|
| B1 | Alta | **Material de vasija compartido.** Todas las instancias de vasija comparten un único `StandardMaterial3D` (sub-recurso sin `resource_local_to_scene`). Resaltar una vasija (`emission_enabled`, color) cambia todas; y como el código *invierte* `emission_enabled`, seleccionar dos vasijas de una fila vuelve a apagar el resaltado. El resaltado rojo del solver también se aplicaría a todas las vasijas. | `vase.tscn` líneas 43–48, 62; `main.gd` 102–104, 154–156, 175–176 | [Código] / [Inferido] — confirmar en ejecución |
| B2 | Alta | **Nodo de vasija extra** `vase` en `main.tscn`, fuera de `symbols`. Hacer clic en él provoca un error de script (no se encuentra `symbols/vase/...` → acceso a una propiedad sobre null). También es una 9.ª vasija visual sin explicación en la fila 2 del código. | `main.tscn` línea 191; `main.gd` 99 | [Código] / [Inferido] |
| B3 | Alta | **Quit en la escena final da error.** La escena principal desacoplada sigue escuchando `EventBus.Quit` y llama a `get_tree()` fuera del árbol (null) antes que el manejador propio de la escena final. Causa probable del cierre inesperado indicado. | `main.gd` 64, 279–280; `finalScene.gd` 17, 30–31; `sceneManager.gd` | [Inferido] / [No verificado] |
| B4 | Media | **Las instancias de escena se pierden en memoria y siguen conectadas.** `SceneManager` nunca registra la escena principal original, crea un segundo `main` al volver y nunca libera las escenas desacopladas; todas conservan sus conexiones a `EventBus` (Reset/Quit se ejecutan en escenas desacopladas). | `sceneManager.gd` 10–33 | [Código] / [Inferido] |
| B5 | Media | **Un reset durante la secuencia de victoria no la cancela.** Tras ganar, la entrada está activada; si se pulsa reset durante la animación de cámara/Guardián, el tablero se reinicia pero `playerWin` termina igualmente y arranca puertas + fundido + escena final. Los tweens en curso nunca se detienen. | `main.gd` 200–212, 297–345 | [Inferido] |
| B6 | Media | **Segunda visita a la escena final**: reutiliza la instancia antigua: sin fundido de entrada ni temporizador nuevo; el estado del vídeo depende del comportamiento de autoplay/pausa de `VideoStreamPlayer`. | `sceneManager.gd` 36–53; `finalScene.gd` 14–25 | [Inferido] / [No verificado] |
| B7 | Media | **La expresión del Guardián no se restaura** en el reset (se queda en el último fotograma de `playerWin`/`playerLose`); `loseBack`/`winBack` existen pero no se usan. | `main.gd` `_reset` | [Código] |
| B8 | Media | **Falta un archivo fuente**: `images/exitActive.png` (textura de botón quit pulsado). Funciona solo gracias a la importación en caché de `.godot/`; se pierde en una copia limpia o al reconstruir la caché. | `UI.tscn` línea 12 | [Código] |
| B9 | Media | **Tiempo de arranque y rendimiento en móviles**: 309 MB de escenas en texto, geometría de varios millones de triángulos, 13.600 partículas, renderizador Mobile, MSAA 4× + FXAA. | documento 04 | [Código] / [Inferido] |
| B10 | Media | **Salir en Android** con `get_tree().quit()` provocó cierres en la app anterior (playbook §3). | `main.gd` 280; `finalScene.gd` 31 | [Inferido] |
| B11 | Baja | El estado del tablero se guarda tres veces (`emitting`, cantidades, listas de ids); el fin de partida se lee de los indicadores de partículas. Fácil de romper si cambia el efecto de fuego (p. ej. shader en lugar de partículas). | `main.gd` | [Código] |
| B12 | Baja | `_play()` entraría en un bucle infinito con el tablero vacío; la protección de `_on_timer_play_timeout` no sirve. Hoy es inalcanzable. | `main.gd` 166–171, 282–284 | [Código] |
| B13 | Baja | `!a == b` depende de la precedencia de Godot 4 (`!` por debajo de `==`); es correcto pero fácil de malinterpretar. | `main.gd` 106, 148 | [Código] / [Inferido] |
| B14 | Baja | `timerSymbolsOff` se conecta y desconecta en cada turno (un comentario en español explica el error "already connected"); `CONNECT_ONE_SHOT` lo expresaría directamente. | `main.gd` 196, 290 | [Código] |
| B15 | Baja | Escena final: el rectángulo negro del fundido solo cubre parte de la pantalla; los offsets de la raíz y la posición de `settingButton` sugieren un diseño anterior de 2560×1440. | `finalScene.tscn`, `UI.tscn` | [Código] / [Inferido] |
| B16 | Baja | Vídeo pausado a los 8 s de 10 s. | Timer de `finalScene.tscn` | [Código] |
| B17 | Baja | El resaltado de la rama segura no fija `emission_intensity` (conserva el último valor). | `main.gd` 175–176 | [Código] |
| B18 | Baja | Código muerto y salida de depuración: variables sin usar, `print("hola ", …)`, `print("Intentando ir a B...")`, código comentado. | `main.gd`, `sceneManager.gd`, `nimGuardian.gd` | [Código] |
| B19 | Baja | Recursos sin usar (todos los `.glb`, HDRI, la mayoría de las texturas, `buttonBox.tscn`, `finalScene.ogv`, `sourceLight.png`) y archivos `.import` huérfanos. | documento 01 §6 | [Código] |
| B20 | Baja | Textos de resultado sin localizar; el texto por defecto de la etiqueta "YOU\nLOST" difiere del "YOU \nLOSE" del código. | `UI.tscn`, `main.gd` 205, 209 | [Código] |
| B21 | Baja | Existen `.gitignore`/`.gitattributes` pero la carpeta no es un repositorio Git: no hay historial de versiones. | raíz del proyecto | [Código] |

## 3. Lista de comprobaciones en ejecución (no realizadas)

Estas comprobaciones requieren la app en ejecución (editor o dispositivo) y deliberadamente no se hicieron. Orden sugerido:

1. Seleccionar una vasija y luego una segunda de la misma fila: ¿brillan solo las seleccionadas, todas o ninguna? (B1)
2. Hacer clic en la vasija del centro de la tercera fila desde la cámara. (B2)
3. Ganar una partida y pulsar quit en la escena final, desde el editor y desde una build exportada. (B3)
4. Ganar, pulsar reset en la escena final y volver a ganar: fundido de entrada, temporizador y vídeo en la segunda visita. (B4, B6)
5. Pulsar reset mientras se reproduce la animación `playerWin` del Guardián. (B5)
6. Medir el tiempo de arranque con y sin las escenas del Guardián/templo; perfilar el tiempo por fotograma en un móvil de gama media/baja. (B9)
7. Comprobar cómo se ven los valores de luz por defecto y la emisión de 0,20 nits con unidades de luz físicas. (documento 04 §2)
8. Borrar `.godot/` en una **copia** del proyecto y abrirla: confirmar la falta de `exitActive.png`. (B8)

## 4. Preguntas abiertas para el responsable del proyecto

1. ¿El nodo `vase` extra de `main.tscn` es intencionado (decoración) o un resto?
2. ¿Qué sentido de recuento deben usar los documentos oficiales para las filas (desde la cámara o desde el templo)?
3. ¿Debe el botón delete mantener su significado actual (confirmar la jugada)? `appStatus.md` lo describe de otro modo.
4. ¿Debe el interruptor random reiniciar el tablero inmediatamente?
5. En la escena final, ¿quit debe salir de la app o volver a la pantalla de inicio?
6. ¿Debe ser visible la etiqueta de resultado?
7. ¿Es intencionado pausar el vídeo de 10 s a los 8 s?

## 5. Recomendaciones (solo orientativas)

Esta tarea no autoriza ninguna implementación. Las recomendaciones están ordenadas por valor esperado.

### 5.1 Corrección

1. **Estado de resaltado por vasija:** hacer que el material de la vasija sea local a cada instancia (`resource_local_to_scene`, o un `material_override`/`instance uniform` por instancia en un shader) y fijar el resaltado a partir del indicador `selected` en lugar de invertirlo. (B1)
2. **Eliminar o aislar la vasija extra** (o hacer que `_symbolSelected` ignore los nodos que no son hijos de `symbols`). (B2)
3. **Gestión de escenas:** usar `get_tree().change_scene_to_packed()`/`change_scene_to_file()` (libera la escena anterior), o bien que `SceneManager` registre la escena principal inicial y desconectar las señales de `EventBus` en `_exit_tree()`. Gestionar la salida en un único lugar. (B3, B4, B6)
4. **Cancelar las secuencias de fin de partida en el reset:** guardar referencias a los tweens en curso y detenerlos; parar la animación del Guardián y devolverlo a una pose neutra (animación `RESET` o `loseBack`/`winBack`); ignorar `GuardianAnimationFinished` después de un reset. (B5, B7)
5. **Una única fuente de verdad para el tablero:** una clase pequeña en GDScript puro (p. ej. cantidades + listas de ids + `nim_sum()`, `is_safe()`, `best_move()`, `random_move()`) que la escena use solo para mostrar. Se puede probar con tests headless, como recomienda el playbook (`app/tests/`). (B11, B12)
6. Recuperar `images/exitActive.png` de su ubicación original. (B8)

### 5.2 Rendimiento y preparación para móviles

1. Investigar primero el coste del arranque: comparar la carga de `main.tscn` sin el Guardián/templo; considerar recursos binarios `.scn`/`.res` o referenciar las escenas `.glb` importadas en lugar de mallas incrustadas en texto; considerar la carga en hilos con una pantalla de carga. (B9)
2. Reducir el número de polígonos (decimar en Blender o usar el LOD de mallas de Godot), sobre todo la vasija (×35) y el Guardián. (B9)
3. Evaluar el fuego basado en shader que menciona `appStatus.md` en lugar de `GPUParticles3D`, o reducir el número de partículas. (B9)
4. Decidir el renderizador para Android (playbook: `gl_compatibility`) y después ajustar MSAA/FXAA/anisótropo y sombras para él. (B9)
5. Aplicar el método de salida en Android del playbook y empezar pronto la configuración de exportación (nombre de paquete, preset de depuración, plantilla Gradle). (B10)

### 5.3 Mantenibilidad

1. Poner el proyecto bajo Git (los archivos de ignorados ya existen) antes de cualquier refactorización. (B21)
2. Sacar los recursos sin usar de `res://` (o añadir `.gdignore` a una carpeta de archivo) para acortar importaciones y exportaciones; borrar los `.import` huérfanos solo después de confirmar que las fuentes no hacen falta. (B19)
3. Registrar `config/version` y el nombre definitivo de la aplicación en `project.godot`. (D11)
4. Hacer explícito el estado del juego (un `enum` o una pequeña máquina de estados) en lugar de depender del bloqueo de entrada y de los temporizadores. (§7 del documento 02)
5. Sustituir los `print` de depuración por un indicador de depuración; eliminar el código muerto. (B18)
6. Añadir localización (EN/ES) para todos los textos visibles por el usuario. (B20)
7. Actualizar las descripciones de `appStatus.md`/`CLAUDE.md` donde difieren del código (D1–D9), una vez que el responsable decida qué comportamiento es el correcto.

### 5.4 Opciones de diseño de juego (a consideración del responsable)

- Aleatorizar la elección del solver entre las filas ganadoras y entre las vasijas de una fila, para que su juego parezca menos mecánico (sigue siendo óptimo).
- Niveles de dificultad: p. ej. que el solver haga la jugada óptima solo con probabilidad *p*.
- Permitir que el jugador elija quién empieza; mostrar la suma nim o una pista como ayuda para aprender.
