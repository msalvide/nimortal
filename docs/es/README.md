# Nim (nombre provisional "Nimortal") — Referencia técnica

Idioma: [English](../en/README.md) · **Español**

Fecha del análisis: 2026-12-05 · Estado del proyecto analizado: entrada "Version 0.1.1" de `appStatus.md` (05/12/2026) · Motor: Godot 4.5.1 (renderizador Mobile).

Esta documentación describe la aplicación **tal como está implementada**, no como se pretende que sea. Cuando las descripciones preliminares (`CLAUDE.md`, `appStatus.md`) difieren del código, la diferencia se informa de forma explícita (ver [05 — Problemas, discrepancias y recomendaciones](05_issues_and_recommendations.md)).

## Contenido

| # | Documento | Temas |
|---|---|---|
| 01 | [Visión general y estructura del proyecto](01_overview_and_structure.md) | Qué hace la app, jerarquía de directorios, puntos de entrada, convenciones de nombres, inventario de recursos |
| 02 | [Arquitectura Godot](02_godot_architecture.md) | `project.godot`, autoloads, escenas y jerarquías de nodos, scripts, señales, UI, animación, flujo entre escenas |
| 03 | [Lógica del juego y algoritmo de Nim](03_game_logic_and_algorithm.md) | Modelo del tablero, selección, turnos, fin de partida, tableros por defecto y aleatorio, teoría de Bouton y su implementación |
| 04 | [Renderizado, recursos y configuración](04_rendering_assets_and_configuration.md) | Ajustes del renderizador, luces, materiales, shader, partículas, mallas, vídeo, rendimiento, requisitos para abrir/ejecutar |
| 05 | [Problemas, discrepancias y recomendaciones](05_issues_and_recommendations.md) | Discrepancias con las especificaciones, defectos, riesgos, preguntas abiertas, recomendaciones orientativas |

## Etiquetas de evidencia

Cada afirmación importante lleva una de estas etiquetas:

| Etiqueta | Significado |
|---|---|
| **[Código]** | Verificado leyendo los archivos fuente (`.gd`, `.tscn`, `.godot`, `.import`). |
| **[Sim]** | Verificado mediante una simulación independiente del algoritmo, transcrita línea a línea de `main.gd` (Node.js, ejecutada fuera del proyecto, sin escribir archivos). |
| **[Inferido]** | Deducido del código y del comportamiento documentado del motor Godot, pero no observado en la app en ejecución. |
| **[No verificado]** | No se pudo comprobar (por ejemplo: requiere ejecutar la app, ver un vídeo o probar en un dispositivo). |

## Cómo se hizo este análisis (y sus límites)

- Todos los archivos del proyecto se trataron como **de solo lectura**. Godot y Blender **no se abrieron ni ejecutaron**, porque abrir el editor puede reimportar recursos y reescribir los metadatos de `.godot/` y los archivos `.import`.
- En consecuencia, **ninguna afirmación sobre el comportamiento en ejecución se ha observado en la aplicación funcionando**. Esas afirmaciones llevan la etiqueta [Inferido] o [No verificado]. En el documento 05 hay una lista de comprobaciones en ejecución.
- Los archivos de escena se leyeron como texto. Las escenas muy grandes (hasta 227 MB) se inspeccionaron a través de sus líneas estructurales (recursos, nodos, conexiones), no de los datos de malla incrustados.
- El algoritmo matemático se comprobó de forma exhaustiva sobre todos los tableros posibles (8.100 estados) con una reimplementación fiel [Sim].
- De los dos vídeos `.ogv` solo se inspeccionaron los metadatos (`ffprobe`); su contenido visual no se vio.
- El directorio `Blender/` está vacío: no había archivos fuente `.blend` que analizar.

## Datos rápidos

| Elemento | Valor | Etiqueta |
|---|---|---|
| Motor | Godot 4.5.1 stable (`config/features = "4.5", "Mobile"`) | [Código] |
| Renderizador | `mobile` (Forward Mobile) | [Código] |
| Escena principal | `res://scenes/main.tscn` | [Código] |
| Autoloads | `EventBus`, `SceneManager` | [Código] |
| Scripts | 7 archivos GDScript, ≈ 460 líneas en total (solo `main.gd`: 345) | [Código] |
| Tablero | 4 filas, 34 vasijas jugables ("vases"); capacidades 8, 9, 8, 9 en el orden del código (9, 8, 9, 8 vistas desde la cámara) | [Código] |
| Tablero por defecto | 2, 3, 6, 7 activas en el orden del código (7, 6, 3, 2 desde la cámara); suma nim 0 (segura) | [Código] [Sim] |
| Solver | Estrategia de la suma nim de Bouton; jugada aleatoria cuando el tablero es seguro | [Código] [Sim] |
| Tamaño del proyecto | `app/` ≈ 1,7 GB (930 MB son la caché `.godot/`; 333 MB son escenas de texto) | [Código] |
