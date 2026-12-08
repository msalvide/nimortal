# 01 — Visión general y estructura del proyecto

Idioma: [English](../en/01_overview_and_structure.md) · **Español** · [Índice](README.md)

## 1. Qué hace la aplicación

La aplicación es una implementación 3D del juego de Nim ambientada frente a un templo en una montaña, custodiado por una cabeza gigante (el "Guardián").

- El tablero está formado por **vasijas** ("vases") colocadas en cuatro filas curvas sobre una escalinata que sube hacia la puerta del templo. Una vasija **activa** emite un "fuego" de partículas (el nodo se llama `fatuo`, de *fuego fatuo*). [Código]
- El jugador humano siempre mueve primero. Hace clic/toca vasijas activas de **una** fila para seleccionarlas y luego pulsa el botón **delete** para apagarlas. [Código]
- Tras una breve pausa, el **solver** (el Guardián) apaga vasijas siguiendo la teoría de Bouton. [Código]
- Quien apaga la última vasija activa gana (juego normal). [Código]
- **El jugador pierde:** la cámara se acerca a un primer plano del Guardián, que reproduce la animación facial `playerLose`. La app se queda en la escena principal; el jugador debe pulsar reset. [Código]
- **El jugador gana:** la cámara va al Guardián (animación `playerWin`), luego a la entrada del templo; las puertas se deslizan y abren, se reproduce un fundido a negro y la app cambia a `finalScene.tscn`, que reproduce un vídeo. [Código]
- Dos modos de tablero: un tablero **por defecto** fijo (una posición segura, así que el jugador no puede ganar contra un solver correcto) y un tablero **aleatorio**, que se elige cuando el interruptor random está activado y se pulsa reset. [Código] [Sim]

## 2. Estructura del repositorio

```text
Nim/                                     (raíz del proyecto; no es un repositorio git)
├── CLAUDE.md                            instrucciones del proyecto y descripción del juego
├── TASKS.md                             lista de tareas (Task 1 = este análisis)
├── appStatus.md                         historia fechada del proyecto (v0.1.1, 05/12/2026)
├── GODOT_ANDROID_PLAYBOOK.md            lecciones de la app "Join the Points!"
├── Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf
├── Blender/                             VACÍO (no hay fuentes .blend en el repositorio)
├── docs/                                esta documentación (en/, es/)
└── app/                                 el proyecto Godot (res://)
    ├── project.godot                    configuración del motor
    ├── icon.svg                         icono por defecto de Godot
    ├── .gitignore / .gitattributes      ajustes de Git (no existe directorio .git)
    ├── scenes/   12 .tscn  (333 MB)     todas las escenas; las mallas están incrustadas como texto
    ├── scripts/   7 .gd                 todo el código del juego
    ├── shaders/   1 .gdshader           shader PBR con transformación de UV
    ├── images/   texturas de botones de la UI, sprite de partículas (28 MB)
    ├── textures/ conjuntos de texturas PBR y cielos HDRI (215 MB)
    ├── glb/      25 modelos .glb exportados desde Blender (173 MB) — ninguno referenciado por una escena
    ├── videos/   2 vídeos .ogv (Theora) (15 MB)
    └── .godot/   caché del editor/importación (930 MB) — generada, ignorada por git
```

Todos los recuentos y tamaños anteriores se midieron el 2026-12-05. [Código]

## 3. Puntos de entrada

| Punto de entrada | Dónde | Papel | Etiqueta |
|---|---|---|---|
| Escena principal | `project.godot` → `run/main_scene="res://scenes/main.tscn"` | Primera escena cargada | [Código] |
| Autoload `EventBus` | `res://scripts/EventBus.gd` | Centro global de señales, creado antes de la escena principal | [Código] |
| Autoload `SceneManager` | `res://scripts/sceneManager.gd` | Intercambia `main` ↔ `finalScene` | [Código] |
| `main.gd::_ready()` | nodo raíz de `main.tscn` | Construye la UI y las 34 vasijas y luego llama a `_reset()` | [Código] |

## 4. Módulos y subsistemas principales

| Subsistema | Archivos | Responsabilidad |
|---|---|---|
| Controlador del juego | `scripts/main.gd` en `main.tscn` | Datos del tablero, selección, jugada del jugador, solver, fin de partida, tweens de cámara/puertas, transición a la escena final. Concentra casi toda la lógica. |
| Bus de eventos | `scripts/EventBus.gd` (autoload) | Declara 6 señales que desacoplan UI, vasijas y Guardián del controlador. |
| Gestor de escenas | `scripts/sceneManager.gd` (autoload) | Mantiene una instancia de cada escena y las intercambia en el árbol. |
| Vasija | `scenes/vase.tscn` + `scripts/vase.gd` + `scenes/fatuo.tscn` | Vasija 3D con área de clic y fuego de partículas; informa de los clics. |
| Guardián | `scenes/guardian.tscn` + `scripts/nimGuardian.gd` | Malla de cabeza con 51 blend shapes faciales y 4 animaciones; informa cuando termina una animación. |
| UI | `scenes/UI.tscn`, `scenes/UI_finalScene.tscn` + `scripts/UI.gd` | Botones con textura que emiten señales de `EventBus`. |
| Escena final | `scenes/finalScene.tscn` + `scripts/finalScene.gd` | Fundido de entrada, reproducción de vídeo, su propia UI. |
| Entorno | `mountain.tscn`, `pilono.tscn`, `stairs.tscn`, `floor.tscn` | Decorado estático; `pilono` contiene las dos puertas del templo que anima el controlador. |
| Shader | `shaders/texture_UV_transform.gdshader` | Material PBR con escala/desplazamiento/rotación de UV, usado por suelo, templo y escalinata. |

Dependencias entre módulos (flechas = "usa / referencia"):

```mermaid
graph LR
  PG[project.godot] --> MAIN[main.tscn / main.gd]
  PG --> EB[EventBus autoload]
  PG --> SM[SceneManager autoload]
  MAIN --> VASE[vase.tscn / vase.gd]
  VASE --> FATUO[fatuo.tscn GPUParticles3D]
  MAIN --> UI[UI.tscn / UI.gd]
  MAIN --> GUARD[guardian.tscn / nimGuardian.gd]
  MAIN --> PIL[pilono.tscn]
  MAIN --> MOUNT[mountain.tscn]
  MAIN --> STAIRS[stairs.tscn]
  MAIN --> FLOOR[floor.tscn]
  PIL --> SH[texture_UV_transform.gdshader]
  STAIRS --> SH
  FLOOR --> SH
  SM --> MAIN
  SM --> FINAL[finalScene.tscn / finalScene.gd]
  FINAL --> UIF[UI_finalScene.tscn / UI.gd]
  FINAL --> VID[videos/0001-0240.ogv]
  VASE -. señales .-> EB
  UI -. señales .-> EB
  UIF -. señales .-> EB
  GUARD -. señales .-> EB
  EB -. señales .-> MAIN
  EB -. señales .-> FINAL
  MAIN --> SM
  FINAL --> SM
```

## 5. Convenciones de nombres (observadas)

| Aspecto | Convención | Ejemplos | Etiqueta |
|---|---|---|---|
| Archivos | camelCase; algunas excepciones | `sceneManager.gd`, `finalScene.tscn`, `UI.gd`, `EventBus.gd` | [Código] |
| Señales | PascalCase | `SymbolSelected`, `SymbolsPlayerDelete` | [Código] |
| Funciones / variables | camelCase con `_` inicial para los manejadores | `_symbolSelected`, `symbolsForRows` | [Código] |
| Vocabulario del dominio | "symbol" es el nombre antiguo de una vasija (código), "vase" el actual (escenas) | `nimSymbol = preload("res://scenes/vase.tscn")` | [Código] |
| Palabras en español | Varios nombres y todos los comentarios están en español | `pilono` (pilono/puerta del templo), `fatuo` (fuego), uniforms del shader `intensidad_normal`, `rotacion_grados`, comentarios `#Cerrar puertas del templo` | [Código] |
| Partes del templo | `pilono` + sufijo: `DL`/`DR` = **puertas** izquierda/derecha (confirmado por el código); `WL`/`WR`, `SL`/`SR` = otras partes izquierda/derecha (significado exacto no confirmado) | `pilonoDL`, `pilonoWR` | [Código] / [No verificado] |
| Nodos de vasija | Nombrados con un id entero global `"1"`…`"34"` | ver documento 03 | [Código] |
| Erratas en nombres de archivo | se mantienen tal como están | `dleteFrame.glb`, `vase3_roughtness.png` | [Código] |

## 6. Inventario de recursos (agrupado)

Referenciado = usado por una escena, un script o `project.godot` (comprobado buscando cada ruta `res://`). [Código]

| Grupo | Archivos | Referenciados | Notas |
|---|---|---|---|
| Escenas | 12 `.tscn` | 11 | `buttonBox.tscn` (40 MB, malla de ≈ 265k vértices) no se usa. |
| Scripts | 7 `.gd` (+ `.uid`) | 7 | |
| Shader | 1 | 1 | |
| Modelos GLB | 25 | **0** | Las escenas contienen copias de las mallas incrustadas como texto, así que los `.glb` son solo fuente/respaldo. Aun así, Godot los importa. |
| Imágenes de UI | 12 PNG + 3 `.import` huérfanos | 11 | `sourceLight.png` no se usa. `exitActive.png` está **referenciado** por `UI.tscn` pero su archivo fuente **falta** (solo existen el `.import` y el `.ctex` en caché). |
| Sprite de partículas | `images/fatuoCircle.png` | sí | |
| Conjuntos de texturas | ≈ 90 archivos en `textures/` | 9 | Usados: `marble_cliff_05_*` (diff, nor_gl, rough) para montaña y suelo; `marble_55_*` (basecolor, normal, roughness) para templo y escalinata; `marble_110_*` (basecolor, normal, roughness) para las vasijas. Todo lo demás (otros mármoles, un `.zip`, un `.usdc`) no se usa. |
| Cielos HDRI | 4 `.exr` | **0** | No existe ningún `WorldEnvironment` en ninguna escena. |
| Vídeos | 2 `.ogv` | 1 | Se usa `0001-0240.ogv` (1280×720, 24 fps, 10,0 s); `finalScene.ogv` (2550×1440, 10,0 s) no. |
| Archivos `.import` huérfanos | p. ej. `glb/helmet.glb.import`, `glb/pilono*.glb.import`, `images/vaseCoin*.png.import`, `textures/mountain/mountain*.jpg.import` | — | Sus archivos fuente se movieron o borraron. |

## 7. Relaciones entre directorios

- `scenes/` depende de `scripts/`, `shaders/`, `images/`, `textures/` y `videos/` mediante entradas `ext_resource` (ruta + UID). [Código]
- `glb/` no está enlazado con las escenas: las mallas se incrustaron en los `.tscn` (los archivos de escena contienen sub-recursos `ArrayMesh` con nombres de los objetos de Blender, p. ej. `guardian_FBHead_mesh_003`, `pilonoDL_Cube_039`). [Código] Cómo se hizo esa incrustación en el editor es [No verificado].
- `.godot/imported/` guarda las versiones importadas de todos los recursos, incluso de aquellos cuyos archivos fuente ya no existen (`exitActive.png`, `vaseCoin.png`, `mountainDiff.jpg`, …). [Código]
- `Blender/` está vacío; las fuentes de Blender (CLAUDE.md menciona Blender 5.3.0) están guardadas en otro lugar. [Código] / [No verificado]
