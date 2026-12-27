# Nim (nombre provisional "Nimortal") — Referencia técnica

Idioma: [English](../en/README.md) · **Español**

Fecha de revisión: 2026-12-27 (Tarea 21) · Estado del proyecto: versión 0.1.1 en desarrollo, tras las Tareas 2–20 y 22–24, con la Tarea 21 en sus últimas comprobaciones · Motor: Godot 4.5.1 (renderizador Compatibility).

Esta documentación describe la aplicación **tal como está implementada**. Se escribió por primera vez el 2026-12-05 (Tarea 1) a partir de un análisis de solo lectura. El 2026-12-17 se revisó tras los cambios de las Tareas 2–10: Git, gestión de escenas, primeras compilaciones para teléfono, fuego por shader, rediseño low-poly sin luces, Guardián low-poly y limpieza. La versión del 2026-12-05 está en el historial de Git (commit `ab9933b`). Donde las descripciones preliminares (`CLAUDE.md`, `appStatus.md`) diferían del código, la diferencia y la decisión del propietario se registran en [05 — Problemas, discrepancias y recomendaciones](05_issues_and_recommendations.md). El 2026-12-19 se actualizaron los documentos 02, 03, 04 y 06 para la Tarea 16 (templo tallado y tarjeta del acantilado, cámara acercada, columna de botones a la derecha, 3D al 75 %, borde suave del fuego), y 02 y 04 para la Tarea 17 (puertas de bronce, símbolo quitado del muro), y 02, 04 y 05 para la Tarea 18 (botón de ajustes y pantalla provisional, Atrás la cierra), y 01–05 para la Tarea 19 (ventana de ajustes con pestañas, selección de idioma, autoload `Settings`). El 2026-12-24 se actualizaron 02, 04 y 05 para la Tarea 20 (páginas de ayuda), y 02 y 04 para la Tarea 23 (textura del Guardián). El 2026-12-25 se actualizaron para la Tarea 24 (escena final 3D), y el 2026-12-27 01–05 para la Tarea 21 (música y sonidos).

## Contenido

| # | Documento | Temas |
|---|---|---|
| 01 | [Visión general y estructura del proyecto](01_overview_and_structure.md) | Qué hace la app, jerarquía de directorios, puntos de entrada, convenciones de nombres, inventario de recursos |
| 02 | [Arquitectura Godot](02_godot_architecture.md) | `project.godot`, autoloads, escenas y jerarquías de nodos, scripts, señales, UI, animación, flujo entre escenas |
| 03 | [Lógica del juego y algoritmo de Nim](03_game_logic_and_algorithm.md) | Modelo del tablero, selección, turnos, fin de partida, tableros por defecto y aleatorio, teoría de Bouton y su implementación |
| 04 | [Renderizado, recursos y configuración](04_rendering_assets_and_configuration.md) | Ajustes del renderizador, materiales, shaders, fuego, mallas, herramientas de Blender, escena final, rendimiento, exportación Android, requisitos |
| 05 | [Problemas, discrepancias y recomendaciones](05_issues_and_recommendations.md) | Discrepancias y su resolución, defectos con su estado, preguntas abiertas, recomendaciones |
| 06 | [Presupuesto artístico del rediseño low-poly](06_art_budget.md) | Límites de luces, materiales, triángulos y texturas en el teléfono de referencia, y el resultado medido |

## Etiquetas de evidencia

Cada afirmación importante lleva una de estas etiquetas:

| Etiqueta | Significado |
|---|---|
| **[Código]** | Verificado leyendo los archivos fuente (`.gd`, `.gdshader`, `.tscn`, `.godot`, `.cfg`). |
| **[Prueba]** | Observado en la app en ejecución: una ejecución headless de Godot con las escenas reales (scripts desechables, fuera del proyecto), una comprobación del propietario en el editor o una medición en el teléfono de referencia. Se indica la fecha cuando importa. |
| **[Sim]** | Verificado mediante una simulación independiente del algoritmo, transcrita línea a línea de `main.gd` (Node.js, ejecutada fuera del proyecto, 2026-12-05). |
| **[Inferido]** | Deducido del código y del comportamiento documentado de Godot, pero no observado. |
| **[No verificado]** | No se pudo comprobar. |

## Cómo se produjo esta documentación (y sus límites)

- 2026-12-05 (Tarea 1): solo se leyeron los archivos del proyecto; no se ejecutaron Godot ni Blender.
- Las Tareas 2–10 (2026-12-08 a 2026-12-17) ejecutaron el proyecto. Godot 4.5.1 se usó en modo headless (importación, exportación, scripts de prueba) con el editor cerrado. El propietario probó en el editor. Las compilaciones de depuración se midieron en el teléfono de referencia, un Samsung Galaxy A11 (Adreno 506, Android 12 de 32 bits). Esos resultados llevan la etiqueta [Prueba]. Las ejecuciones headless no dibujan nada, así que comprueban el comportamiento y los tiempos, no el aspecto. El aspecto lo comprobó el propietario.
- Las comprobaciones del algoritmo [Sim] se hicieron sobre el código del 2026-12-05. La lógica del solver no ha cambiado desde entonces: solo cambió la forma de resaltar y apagar las vasijas (comparado por lectura, 2026-12-17).
- Las escenas se leyeron como texto; las mallas se contaron con sus entradas `index_count`/`vertex_count`.

## Datos rápidos

| Elemento | Valor | Etiqueta |
|---|---|---|
| Motor | Godot 4.5.1 estable (`config/features = "4.5", "GL Compatibility"`) | [Código] |
| Renderizador | `gl_compatibility` (OpenGL ES 3 / OpenGL 3.3), también en teléfonos | [Código] |
| Nombre | `config/name = "Nimortal"`; la versión 0.1.1 solo está en los presets de exportación | [Código] |
| Escena principal | `res://scenes/main.tscn` (`res://tests/perf_probe/perf_probe.tscn` con la etiqueta de característica `perfprobe`) | [Código] |
| Autoloads | `Settings`, `EventBus`, `Audio`, `SceneManager` | [Código] |
| Scripts | 10 archivos GDScript, 1.141 líneas (`main.gd`: 368); 6 shaders; pruebas del proyecto (lanzador + 8 archivos de prueba) y el perf probe en `tests/` | [Código] |
| Tablero | 4 filas, 34 vasijas; capacidades 9, 8, 9, 8 contando desde la cámara (orden del código 8, 9, 8, 9) | [Código] |
| Tablero por defecto | 7, 6, 3, 2 activas contando desde la cámara; nim-suma 0 (segura) | [Código] [Sim] |
| Solver | Estrategia de nim-suma de Bouton; jugada aleatoria si el tablero es seguro | [Código] [Sim] |
| Escena | Sin luces; todas las superficies sin sombreado (unshaded) con texturas horneadas; ≈ 111 k triángulos; escena final ≈ 48 k | [Código] |
| Teléfono de referencia (2026-12-27) | 54–58 fps en la vista principal con el 3D al 75 %, 60 fps en la escena final, arranque en frío ≈ 5,1 s (Tarea 16), APK de depuración 63,5 MB (Tarea 21), pantalla completa en 19,5:9 | [Prueba] |
| Repositorio | GitHub privado `msalvide/nimortal`, rama `main`, Git LFS para binarios | [Código] |
| Tamaño del proyecto | `app/` 60 MB sin la caché `.godot/` (938 MB) | [Código] |
