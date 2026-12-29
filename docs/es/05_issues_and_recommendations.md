# 05 — Problemas, discrepancias y recomendaciones

Idioma: [English](../en/05_issues_and_recommendations.md) · **Español** · [Índice](README.md)

Escala de gravedad: **Alta** = comportamiento incorrecto o cierre inesperado en el uso normal; **Media** = comportamiento incorrecto en algunas situaciones, o un riesgo serio para la versión móvil; **Baja** = limpieza, mantenibilidad, problema visual menor.

Estado al 2026-12-17. Las respuestas del propietario del 2026-12-08 están en `05_issues_and_recommendations_response.md` (raíz del repositorio); las tareas que corrigieron cada punto están en `TASKS.md`.

## 1. Discrepancias entre los documentos preliminares y la implementación

| # | Afirmación de origen (2026-12-05) | Implementación / resolución | Estado |
|---|---|---|---|
| D1 | `CLAUDE.md`: las filas tienen capacidades 9, 8, 9, 8. | `vasesMaxByRow = [8, 9, 8, 9]` indexado desde el templo = 9, 8, 9, 8 desde la cámara. Propietario (2026-12-08): las filas se cuentan desde la cámara; indicado en `CLAUDE.md` (Tarea 11). La vasija extra se eliminó. | Resuelto |
| D2 | `CLAUDE.md`: tablero por defecto 7, 6, 3, 2 activas. | `[2, 3, 6, 7]` en orden del código = 7, 6, 3, 2 desde la cámara; seguro. | Confirmado |
| D3 | `appStatus.md`: `deleteButton` "deselecciona todas las vasijas seleccionadas". | **Apaga** las vasijas seleccionadas (confirma la jugada); el propietario lo confirmó. Corregido en la entrada de `appStatus.md` del 2026-12-17. | Resuelto |
| D4 | `appStatus.md`: `randomButton` reinicia el tablero con una configuración aleatoria. | Es un interruptor que se aplica en el siguiente reset; el propietario lo mantiene así. Corregido en `appStatus.md`. | Resuelto |
| D5 | `appStatus.md`: en `finalScene`, `quitButton` vuelve a la pantalla de inicio. | Propietario (2026-12-08): quit sale de la app, reset vuelve al juego; implementado en la Tarea 3. | Resuelto |
| D6 | `appStatus.md`: las etiquetas de resultado son invisibles. | El propietario comentó las líneas que las mostraban; puede que se sustituyan más adelante. | Resuelto |
| D7 | `appStatus.md`: la app cambia de escena según el resultado. | Solo una victoria cambia de escena; una derrota se queda en el Guardián hasta el reset. El propietario lo confirmó; corregido en `appStatus.md`. | Resuelto |
| D8 | `appStatus.md`: `settingButton` sin función. | Tarea 18: visible abajo a la derecha. Tarea 19: ventana con pestañas Ajustes (idioma) y Ayuda (provisional). Tarea 20: páginas de ayuda hechas. Tarea 21: controles de Música y Sonidos. | Contenido según el propietario (2026-12-19): idioma, páginas de ayuda, música y sonidos: todo hecho |
| D9 | `CLAUDE.md`: "…in XState." | Pertenecía a otro proyecto (propietario); línea eliminada de `CLAUDE.md` (Tarea 11). | Resuelto |
| D10 | Blender 5.3.0 en la tecnología, sin archivos `.blend`. | `Blender/` contiene ahora las fuentes y las herramientas. | Resuelto |
| D11 | Nombre "Nimortal", versión 0.1.1. | `config/name = "Nimortal"`, `config/version = "0.9.0"` (Tarea 25). | Corregido |
| D12 | El solver juega al azar en posiciones seguras. | Confirmado. | Confirmado |

## 2. Defectos y riesgos

| # | Gravedad | Problema | Estado (2026-12-17) | Etiqueta |
|---|---|---|---|---|
| B1 | Alta | Todas las vasijas compartían un material: resaltar una cambiaba todas. | **Corregido** por el propietario (material local a la escena); el resaltado es ahora un contorno por vasija. El material del fuego tenía el mismo problema y se corrigió en la Tarea 6. | [Prueba] |
| B2 | Alta | Nodo de vasija extra fuera de `symbols` (error de script al hacer clic). | **Corregido** por el propietario (eliminado). | [Código] |
| B3 | Alta | Salir en la escena final daba error (la escena principal separada seguía conectada). | **Corregido** (Tarea 3): escenas liberadas al cambiar; salida única en `SceneManager`. | [Prueba] |
| B4 | Media | Instancias de escena perdidas que seguían conectadas a `EventBus`. | **Corregido** (Tarea 3): `change_scene_to_packed()`. | [Prueba] |
| B5 | Media | Un reset durante la secuencia de fin de partida no la cancelaba (los tweens y sus callbacks seguían). | **Corregido** (Tarea 12, 2026-12-17): la entrada queda bloqueada desde la jugada ganadora hasta la escena final, y desde la última jugada del solver hasta que termina `playerLose` (decisiones del propietario 2026-12-08 y 2026-12-17); comprobado por el propietario en el editor. | [Prueba] |
| B6 | Media | La segunda visita a la escena final reutilizaba la instancia antigua (sin fundido ni temporizador). | **Corregido** (Tarea 3). | [Prueba] |
| B7 | Media | La expresión del Guardián no se restauraba en el reset. | **Corregido**: `_reset()` detiene el `AnimationPlayer`; el fotograma 0 es la cara neutra (verificado después y durante una animación, Tarea 9). Desde la Tarea 12 no es posible un reset antes de que termine la animación. | [Prueba] |
| B8 | Media | Faltaba el archivo fuente `images/exitActive.png`. | **Corregido** por el propietario (`exitNormal`/`exitPressed`/`exitDisabled`). | [Código] |
| B9 | Media | Tiempo de arranque y rendimiento en móvil. | **Corregido** (Tareas 4–10 y rediseño del propietario): A11 a 60 fps, arranque en frío ≈ 5,4 s; APK de depuración 78 MB, 57 MB desde la Tarea 13. | [Prueba] |
| B10 | Media | Salir con `get_tree().quit()` en Android fallaba en la app anterior. | **Corregido** (Tarea 3), verificado en el A11 (Tarea 4): salir y Atrás envían la app a segundo plano. | [Prueba] |
| B11 | Baja | Estado del tablero guardado tres veces; fin de partida leído del fuego. | **En parte**: desde la Tarea 6 el fuego queda tras la API de la vasija (`set_lit`/`is_lit`); el triple almacenamiento sigue. | [Código] |
| B12 | Baja | `_play()` entraría en bucle infinito con el tablero vacío; guarda ineficaz (línea 300). | **Corregido** (Tarea 14): la guarda mira los conteos del tablero; prueba `test_empty_board_gives_no_move`. | [Prueba] |
| B13 | Baja | `!a == b` depende de la precedencia de Godot 4. | **Corregido** (Tarea 14): `isymbol != ind`. | [Código] |
| B14 | Baja | `timerSymbolsOff` se conecta y desconecta en cada turno. | **Corregido** (Tarea 14): conexión de un solo uso (`CONNECT_ONE_SHOT`), sin desconexión manual. | [Código] |
| B15 | Baja | Escena final: el rectángulo del fundido cubría parte de la pantalla; offsets de un antiguo diseño a 2560×1440; `settingButton` fuera del lienzo; botón de reset de la escena final no centrado. | **Corregido** (Tarea 13): fundido y vídeo a pantalla completa, botón de reset anclado abajo al centro; `settingButton` ver D8. Comprobado por el propietario en el editor y en el A11. | [Prueba] |
| B16 | Baja | Vídeo pausado a los 8 s de 10 s. | **No es un defecto**: intencionado (propietario). Ya no se aplica: el vídeo se sustituyó en la Tarea 24. | [Código] |
| B17 | Baja | Intensidad del resaltado en la rama segura. | **Corregido** (Tarea 6); los resaltados son ahora contornos con un solo rojo. | [Código] |
| B18 | Baja | Código muerto y salida de depuración. | **Corregido** (Tareas 10 y 14): variables sin uso, el manejador sin uso `_randomButton`, todos los `print` y el código comentado de `main.gd` y `quadMeshShader.gdshader` eliminados. Quedan `quitButton` y dos variables locales en `_addVases`, inofensivas. | [Código] |
| B19 | Baja | Recursos sin uso y archivos `.import` huérfanos. | **Corregido** (rediseño del propietario, Tarea 10). | [Código] |
| B20 | Baja | Textos de resultado sin localizar. | Aplazado: la etiqueta está oculta y puede eliminarse (propietario). | [Código] |
| B21 | Baja | Sin control de versiones. | **Corregido** (Tarea 2): Git + LFS, repositorio privado en GitHub. | [Código] |
| B22 | Media | En una victoria, la secuencia final empezaba mientras los últimos fuegos aún se apagaban. | **Corregido** (Tarea 8): `vase.gd` emite `fire_out`; `main.gd` lo espera. | [Prueba] |
| B23 | Media | El botón de salida de la escena final había perdido sus imágenes. | **Corregido** (Tarea 3). | [Prueba] |
| B24 | Media | La llama del shader giraba con la rotación aleatoria de la vasija. | **Corregido** (Tarea 6): billboard en el eje Y. | [Prueba] |
| B25 | Baja | Barras negras a los lados en pantallas anchas de teléfono (juego 16:9, aspecto `keep`, el A11 es 19,5:9). | **Corregido** (Tarea 13): aspecto `expand`, UI anclada, fondo de montaña 1,35× más ancho, el vídeo final cubre la pantalla. Comprobado por el propietario en el A11. | [Prueba] |
| B26 | Baja | Las imágenes de UI son de 2048 × 2048 (30 MB en total) para botones dibujados a ≈ 75 px: tamaño del APK y memoria. | **Corregido** (Tarea 13): importadas con `size_limit = 256`, originales sin cambios; APK de depuración 78 → 57 MB. | [Prueba] |
| B27 | Alta | Tras el rediseño, la secuencia de victoria se detenía tras la animación del Guardián (conexión de script perdida; rutas de las puertas del templo antiguo). | **Corregido** (Tarea 8): `main.gd` escucha el `AnimationPlayer` del Guardián; rutas de las puertas actualizadas. | [Prueba] |
| B28 | Baja | Actualizar `guardian.tscn` desde un `.glb` nuevo es un paso manual (copiar malla y animaciones, restaurar UID, renombrar animaciones). | Abierto; ver 5.3. | [Código] |
| B29 | Baja | `.gitattributes` todavía envía a LFS `guardian.tscn` (ahora 8,3 MB) y el ya eliminado `pilono.tscn` "hasta B9". | Abierto; limpieza opcional. | [Código] |

## 3. Verificación en ejecución

La lista de comprobación del 2026-12-05 se ha ejecutado, salvo donde se indica: [Prueba]

| Comprobación | Resultado |
|---|---|
| Selección de dos vasijas de una fila (B1) | Solo las vasijas seleccionadas tienen contorno (propietario, editor). |
| Vasija extra (B2) | Eliminada. |
| Salir en la escena final, editor y teléfono (B3, B10) | Funciona; en Android la app pasa a segundo plano. |
| Victoria → reset en la escena final → otra victoria (B4, B6) | Fundido, temporizador y vídeo funcionan en la segunda visita. |
| Reset durante la secuencia de fin de partida (B5) | Imposible desde la Tarea 12: los botones no hacen nada durante las animaciones (propietario, editor, 2026-12-17); la entrada se reactiva en el momento correcto (headless). |
| Arranque y fps en un teléfono de gama baja (B9) | Medido en el A11 (documento 04 §9). |
| Valores de luz con unidades físicas | Ya no aplica: no hay luces. |
| Abrir una copia limpia sin `.godot/` (B8) | **No hecho** [No verificado]; la comprobación del clon de la Tarea 2 solo comparó archivos. |
| Expresiones del Guardián tras la conversión low-poly | Propietario: "looks perfect" (Tarea 9). |
| Secuencia de victoria tras el rediseño | Guardián → puertas → escena final → reset (headless y propietario, Tarea 8). |

## 4. Preguntas para el propietario del proyecto

Respondidas el 2026-12-08 (`05_issues_and_recommendations_response.md`):

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿El nodo `vase` extra es intencionado? | No, era una prueba; eliminado. |
| 2 | ¿Sentido de conteo de las filas? | Desde la cámara. |
| 3 | ¿Significado del botón delete? | Quita (apaga) las vasijas. |
| 4 | ¿Debe el interruptor aleatorio reiniciar al momento? | No, se mantiene el interruptor. |
| 5 | ¿Salir en la escena final? | Quit sale de la app; reset vuelve al inicio. |
| 6 | ¿Debe verse la etiqueta de resultado? | No; se sustituirá o eliminará más adelante. |
| 7 | ¿Pausar el vídeo a los 8 s es intencionado? | Sí; el vídeo era una solución provisional, sustituida por la escena final 3D el 2026-12-25 (Tarea 24). |

Aún abiertas:

1. (Respondida el 2026-12-29: compilación para la tienda en curso, Tarea 25.) ¿Ofrecer una compra para quitar los anuncios? A decidir tras el lanzamiento.

## 5. Recomendaciones (solo orientativas)

Nada de esto está autorizado hasta que el propietario lo elija como tarea.

### 5.1 Corrección

1. **Hecho (Tarea 12):** secuencia de fin de partida protegida contra el reset (B5).
2. **Una sola fuente de verdad para el tablero (B11):** una pequeña clase GDScript pura (conteos + listas de ids + `nim_sum()`, `best_move()`, `random_move()`), que la escena use solo para mostrar, con pruebas unitarias junto a las pruebas del proyecto en `app/tests/`. No hecho: el propietario eligió no refactorizar en la Tarea 14 (2026-12-17).
3. **Hecho (Tarea 14):** arreglos pequeños B12, B13, B14, B18.

### 5.2 Móvil y publicación

1. **Hecho (Tarea 13):** tarea de UI — pantallas anchas, tamaño de imágenes, diseño de la escena final (B15, B25, B26); `settingButton` oculto (D8).
2. **Compilación para la tienda:** paquete, ficha y política de privacidad hechos (Tarea 25). Queda: resto de los formularios de la consola, prueba interna, prueba cerrada (12 testers, 14 días), anuncios (Tarea 26), producción como 1.0.0.
3. Mantener el perf probe como criterio de aceptación de cada recurso nuevo (documento 06).
4. **Hecho (Tarea 15):** aspecto del apagado del fuego (más rápido, manchas aleatorias suaves) y llama cónica.

### 5.3 Mantenibilidad

1. **Hecho (Tarea 14):** pruebas del proyecto en `app/tests/` (26 pruebas desde la Tarea 21, un único lanzador; documento 04 §12). Ejecutarlas antes de cada publicación (playbook §8).
2. Hacer repetible la importación del Guardián (B28): un pequeño script headless de Godot en el proyecto que copie la malla y las animaciones de `nimGuardian.glb` a `guardian.tscn`, o una escena heredada del `.glb`.
3. Limpiar las reglas de LFS (B29) en un momento oportuno.
4. Añadir localización (EN/ES) cuando se añadan textos visibles para el usuario (playbook §8).
5. Hacer explícito el estado del juego (un `enum` o una pequeña máquina de estados) en lugar de depender del bloqueo de entrada y de temporizadores (documento 02 §7).

### 5.4 Opciones de diseño del juego (a consideración del propietario)

- Aleatorizar la elección del solver entre las filas ganadoras y entre las vasijas de una fila, para que su juego parezca menos mecánico (sigue siendo óptimo).
- Niveles de dificultad: p. ej., el solver hace la jugada óptima solo con probabilidad *p*.
- Dejar que el jugador elija quién empieza; mostrar la nim-suma o una pista como ayuda para aprender.
