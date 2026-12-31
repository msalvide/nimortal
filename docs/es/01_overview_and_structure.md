# 01 — Visión general y estructura del proyecto

Idioma: [English](../en/01_overview_and_structure.md) · **Español** · [Índice](README.md)

## 1. Qué hace la aplicación

La aplicación es una versión 3D del juego de Nim. Transcurre frente a un templo excavado en una montaña, custodiado por una cabeza gigante (el "Guardián").

- El tablero está formado por **vasijas** ("vases") colocadas en cuatro filas curvas sobre una escalinata que sube hacia la puerta del templo. Una vasija **activa** muestra un fuego dibujado por un shader sobre un pequeño quad (el nodo se llama `fatuo`, de *fuego fatuo*). [Código]
- El jugador humano siempre mueve primero. Toca vasijas activas de **una** fila para seleccionarlas (contorno verde) y luego pulsa el botón **delete** para apagarlas. [Código]
- Tras una breve pausa, el **solver** (el Guardián) apaga vasijas siguiendo la teoría de Bouton; su elección se muestra con un contorno rojo. [Código]
- Quien apaga la última vasija activa gana (juego normal). [Código]
- **El jugador pierde:** la cámara se acerca a un primer plano del Guardián, que reproduce la animación facial `playerLose` (una sonrisa burlona). La app se queda en la escena principal; el jugador pulsa reset. [Código] [Prueba]
- **El jugador gana:** cuando el último fuego se ha apagado, la cámara va hacia el Guardián (animación `playerWin`: sorpresa y luego enfado). Después se mueve hacia la entrada del templo; las puertas se deslizan y muestran una fina franja de luz. La pantalla funde a negro y la app pasa a `finalScene.tscn`: una cueva con cuatro estatuas alrededor de una fuente de luz, en 3D en vivo; la cámara avanza despacio hacia la fuente durante 8 s y después aparece el botón de reset (Tarea 24). [Código] [Prueba]
- Dos modos de tablero: un tablero **por defecto** fijo (una posición segura, de modo que el jugador no puede ganar contra el solver) y un tablero **aleatorio**, que se construye en el siguiente reset mientras el interruptor aleatorio está activo. [Código] [Sim]

## 2. Estructura del repositorio

```text
Nim/                                     raíz del repositorio Git (GitHub privado msalvide/nimortal)
├── CLAUDE.md                            instrucciones del proyecto y descripción del juego
├── TASKS.md                             lista de tareas con decisiones y resultados (Tareas 1–11)
├── appStatus.md                         historial fechado del proyecto (nunca se borra, solo se añade)
├── ongoing_conversation.md              registro diario de trabajo
├── 05_issues_and_recommendations_response.md   respuestas del propietario al documento 05 (2026-12-08)
├── GODOT_ANDROID_PLAYBOOK.md            lecciones para apps Godot en Google Play
├── Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf
├── .gitignore / .gitattributes          exclusiones (copias de Blender, compilaciones, claves) y reglas de Git LFS
├── build/                               APK exportados y registros (excluido de Git)
├── Blender/                             fuentes de Blender
│   ├── Nimortal.blend                   escena completa (123 MB)
│   ├── guardian.blend                   solo el Guardián, cabeza densa original (36 MB)
│   ├── guardian_lowpoly.blend           Guardián de 20 k triángulos (generado por una herramienta)
│   ├── textures/                        texturas horneadas (29 MB)
│   ├── finalScene_*.blend               estatuas vestidas de la escena final (Tarea 24)
│   ├── final_scene_bake/                imágenes horneadas, mallas y valores de cámara de la escena final (5,8 MB)
│   └── tools/                           scripts de Blender para el Guardián, el templo, las puertas, las imágenes de ayuda y la escena final (documento 04 §7)
├── audio_sources/                       archivos de audio originales, con fuentes y licencias en README.md (14 MB, Tarea 21)
├── docs/                                esta documentación (en/, es/)
└── app/                                 el proyecto Godot (res://)
    ├── project.godot                    configuración del motor
    ├── export_presets.cfg               2 presets Android (juego de depuración, perf probe)
    ├── icon.svg                         icono por defecto de Godot
    ├── scenes/    9 .tscn  (8,3 MB)     el Guardián ocupa 8,3 MB; las demás son pequeñas
    ├── scripts/  10 .gd                 todo el código del juego
    ├── audio/     8 .wav, 2 .ogg (6 MB)  sonidos y música que usa el juego (Tarea 21)
    ├── default_bus_layout.tres          buses de audio Music y Sounds
    ├── shaders/   6 .gdshader           fuego, contorno del jugador, contorno del solver, 3 para la escena final
    ├── images/   12 PNG (30 MB)         botones de la UI (originales de 2048 × 2048; importados a 256 × 256)
    ├── textures/ 11 PNG (13 MB)         una textura horneada por objeto, 3 imágenes para la escena final
    ├── glb/guardian/nimGuardian.glb     destino de exportación del Guardián desde la herramienta de Blender (ninguna escena lo usa)
    ├── tests/                           pruebas del proyecto (run_tests.gd, game_test.gd, game/test_*.gd) y perf_probe/ (escena de prueba de fps); no se exportan en la compilación del juego
    └── .godot/                          caché del editor/importación (938 MB) — generada, excluida de Git
```

Tamaños medidos el 2026-12-17. [Código]

## 3. Puntos de entrada

| Punto de entrada | Dónde | Función | Etiqueta |
|---|---|---|---|
| Escena principal | `project.godot` → `run/main_scene="res://scenes/main.tscn"` | Primera escena cargada | [Código] |
| Escena principal del perf probe | `run/main_scene.perfprobe` | Se usa en su lugar cuando el preset de exportación tiene la etiqueta `perfprobe` | [Código] |
| Autoload `Settings` | `res://scripts/settings.gd` | Ajustes del jugador (idioma, volúmenes) en `user://settings.cfg`, se carga primero (Tarea 19) | [Código] [Prueba] |
| Autoload `EventBus` | `res://scripts/EventBus.gd` | Centro global de señales, creado antes de la escena principal | [Código] |
| Autoload `Store` | `res://scripts/store.gd` | Compra única que quita los anuncios, Google Play Billing (Tarea 27) | [Código] [Prueba] |
| Autoload `Ads` | `res://scripts/ads.gd` | Anuncio a pantalla completa cada 4 partidas jugadas, AdMob (Tarea 26) | [Código] [Prueba] |
| Autoload `Audio` | `res://scripts/audio.gd` | Música y sonidos (Tarea 21) | [Código] [Prueba] |
| Autoload `SceneManager` | `res://scripts/sceneManager.gd` | Cambia de escena `main` ↔ `finalScene`, gestiona la salida y el botón Atrás de Android | [Código] |
| `main.gd::_ready()` | nodo raíz de `main.tscn` | Conecta señales, crea la UI y las 34 vasijas y luego llama a `_reset()` | [Código] |

## 4. Módulos y subsistemas principales

| Subsistema | Archivos | Responsabilidad |
|---|---|---|
| Controlador del juego | `scripts/main.gd` en `main.tscn` | Datos del tablero, selección, jugada del jugador, solver, fin de partida, tweens de cámara y puertas, transición a la escena final. Contiene casi toda la lógica. |
| Bus de eventos | `scripts/EventBus.gd` (autoload) | Declara 5 señales que desacoplan la UI y las vasijas del controlador. |
| Gestor de escenas | `scripts/sceneManager.gd` (autoload) | Mantiene ambas escenas cargadas como `PackedScene`, cambia de escena con `change_scene_to_packed()`, salida única de la app. |
| Vasija | `scenes/vase.tscn` + `scripts/vase.gd` | Vasija 3D con área de clic, fuego por shader (`set_lit()`/`is_lit()`, señal `fire_out`) y resaltado por contorno. |
| Guardián | `scenes/guardian.tscn` | Malla de la cabeza con 20 blend shapes faciales, casco y collar, 2 animaciones. Sin script: `main.gd` escucha su `AnimationPlayer`. |
| Templo | `scenes/temple.tscn` + `scenes/templeDoor.tscn` | Puerta del templo con dos instancias de puerta `templeDL`/`templeDR` que el controlador desliza para abrirlas. |
| Escenario | `scenes/stairs.tscn`; `mountain`, `mountainEntry`, `entryLight` dentro de `main.tscn` | Estático, sin sombreado, texturas horneadas. |
| UI | `scenes/UI.tscn`, `scenes/UI_finalScene.tscn` + `scripts/UI.gd` | Botones de textura que emiten señales de `EventBus`. |
| Escena final | `scenes/finalScene.tscn` + `scripts/finalScene.gd`, `scripts/finalSceneLook.gd` | Fundido de entrada, movimiento de cámara, UI propia; colores, brillo y velocidad de los destellos. |
| Shaders | `quadMeshShader.gdshader`, `selectObjectShader.gdshader`, `outline_solver.gdshader`; `projected_bake.gdshader`, `fountain_light.gdshader`, `fountain_sparkles.gdshader` | Fuego con disolución; contornos verde y rojo; escena final: imágenes horneadas, columna de luz, destellos que suben. |
| Perf probe | `tests/perf_probe/` | Mide los fps de la escena real con partes apagadas (documento 04 §9). |
| Herramientas de Blender | `Blender/tools/*.py` | Reconstruyen el Guardián low-poly y su `.glb` (documento 04 §7). |

Dependencias entre módulos (flechas = "usa / referencia"):

```mermaid
graph LR
  PG[project.godot] --> MAIN[main.tscn / main.gd]
  PG --> ST[Settings autoload]
  PG --> EB[EventBus autoload]
  PG --> STO[Store autoload]
  PG --> ADS[Ads autoload]
  STO --> ADS
  PG --> AU[Audio autoload]
  PG --> SM[SceneManager autoload]
  MAIN --> VASE[vase.tscn / vase.gd]
  VASE --> FIRE[quadMeshShader.gdshader]
  VASE --> SEL[selectObjectShader.gdshader]
  MAIN --> SOL[outline_solver.gdshader]
  MAIN --> UI[UI.tscn / UI.gd]
  MAIN --> GUARD[guardian.tscn]
  MAIN --> TEMPLE[temple.tscn]
  TEMPLE --> DOOR[templeDoor.tscn]
  MAIN --> STAIRS[stairs.tscn]
  SM --> MAIN
  SM --> FINAL[finalScene.tscn / finalScene.gd]
  FINAL --> UIF[UI_finalScene.tscn / UI.gd]
  FINAL --> LOOK[finalSceneLook.gd / 3 shaders]
  VASE -. señales .-> EB
  UI -. señales .-> EB
  UIF -. señales .-> EB
  EB -. señales .-> MAIN
  EB -. señales .-> FINAL
  EB -. Quit .-> SM
  GUARD -. animation_finished .-> MAIN
  MAIN --> SM
  FINAL --> SM
```

## 5. Convenciones de nombres (observadas)

| Aspecto | Convención | Ejemplos | Etiqueta |
|---|---|---|---|
| Archivos | camelCase; algunas excepciones | `sceneManager.gd`, `finalScene.tscn`, `UI.gd`, `EventBus.gd`, `outline_solver.gdshader` | [Código] |
| Señales | PascalCase en `EventBus`; snake_case en la vasija | `SymbolSelected`, `SymbolsPlayerDelete`; `fire_out` | [Código] |
| Funciones / variables | camelCase en `main.gd`, con `_` inicial en los manejadores; snake_case en el código más nuevo (`vase.gd`, `sceneManager.gd`) | `_symbolSelected`, `symbolsForRows`; `set_lit`, `quit_app` | [Código] |
| Vocabulario del dominio | "symbol" es el nombre antiguo de una vasija (código), "vase" el actual (escenas) | `nimSymbol = preload("res://scenes/vase.tscn")` | [Código] |
| Palabras en español | Algunos nombres y muchos comentarios están en español | `fatuo` (fuego), comentario `#Cerrar puertas del templo`, comentarios de `quadMeshShader.gdshader` | [Código] |
| Puertas del templo | `templeDL` / `templeDR` = puerta izquierda / derecha vista desde la cámara (`DL` está en +Z, que es la izquierda de la pantalla) | `temple/templeDL` | [Código] |
| Nodos de vasija | Nombrados con un id entero global `"1"`…`"34"` | ver documento 03 | [Código] |
| Animaciones del Guardián | Nombradas desde el lado del **jugador** en Godot y desde el del **Guardián** en Blender: `playerWin` ← `lose` de Blender, `playerLose` ← `win` de Blender (decisión del propietario, 2026-12-17) | `guardian.tscn` | [Código] |
| Filas | Se cuentan **desde la cámara** en todos los documentos del proyecto (decisión del propietario, 2026-12-08); el código las indexa desde el templo | documento 03 §1 | [Código] |

## 6. Inventario de recursos

Referenciado = usado por una escena, un script o `project.godot` (comprobado buscando cada ruta `res://` y cada UID el 2026-12-17, Tarea 10). [Código]

| Grupo | Archivos | Referenciados | Notas |
|---|---|---|---|
| Escenas | 9 `.tscn` (+ `perf_probe.tscn`) | todas | Las mallas están incrustadas en las escenas; la mayor es `guardian.tscn` (8,3 MB). |
| Scripts | 9 `.gd` (+ `perf_probe.gd`) | todos | |
| Shaders | 6 | todos | |
| Texturas horneadas | 11 PNG en `textures/` (de 512 × 1024 a 2048²) | todas | Una por objeto: guardián, casco, collar, montaña, escalinata, templo, puertas del templo, vasija; y 3 imágenes de 2048 × 1024 para la escena final (cueva, accesorios, estatuas). La iluminación está pintada en ellas (no hay luces en la escena). |
| Imágenes de UI | 12 PNG en `images/` | todas | Originales de 2048 × 2048 (30 MB en total); importados con `size_limit = 256`, así que el juego usa copias de 256 × 256 para botones dibujados a 75–192 px (Tarea 13, B26). |
| GLB | `glb/guardian/nimGuardian.glb` (6 MB) | no | Salida de `Blender/tools/export_guardian_glb.py`; se conserva como fuente de la malla y las animaciones del Guardián. Godot lo importa, y el filtro de exportación "all resources" muy probablemente lo incluye en el APK [Inferido]. |
| Prueba | `tests/perf_probe/` | solo compilación perf probe | Excluido de la compilación del juego (`exclude_filter="tests/*"`). |
| Prueba | `tests/run_tests.gd`, `tests/game_test.gd`, `tests/game/` | se ejecutan con `-s` (headless) | Pruebas del proyecto (Tarea 14); excluidas de la compilación del juego (`tests/*`). |

Eliminado desde el 2026-12-05 (sigue en el historial de Git): las escenas densas `pilono.tscn`, `mountain.tscn`, `floor.tscn`, `buttonBox.tscn` y `fatuo.tscn`; los 25 `.glb` sin uso; los juegos de texturas PBR; los 4 cielos HDRI; el segundo vídeo `finalScene.ogv`; el vídeo de la escena final `0001-0240.ogv` (Tarea 24); `texture_UV_transform.gdshader`; `sourceLight.png`; los archivos `.import` huérfanos (Tareas 6 y 10, y el rediseño del propietario). [Código]

## 7. Relaciones entre directorios

- `scenes/` depende de `scripts/`, `shaders/`, `images/`, `meshes/` y `textures/` mediante entradas `ext_resource` (ruta + UID). [Código]
- `Blender/` → `app/`: el propietario modela y hornea las texturas en `Nimortal.blend` y luego exporta los objetos; las mallas terminan incrustadas en los `.tscn`. El Guardián tiene su propio camino: `guardian.blend` → `tools/decimate_guardian.py` → `guardian_lowpoly.blend` → `tools/export_guardian_glb.py` → `app/glb/guardian/nimGuardian.glb` → `guardian.tscn` (documento 04 §7). [Código]
- `app/.godot/imported/` contiene las versiones importadas de cada recurso; Godot la regenera y no está en Git. [Código]
- `build/` contiene los APK exportados y los registros de exportación; excluido de Git. [Código]
