# 01 — Overview and project structure

Language: **English** · [Español](../es/01_overview_and_structure.md) · [Index](README.md)

## 1. What the application does

The application is a 3D implementation of the game of Nim set in front of a mountain temple guarded by a giant head (the "Guardian").

- The board is made of **vessels** ("vases") placed in four curved rows on a staircase that rises towards the temple gate. An **active** vessel emits a particle "fire" (the node is called `fatuo`, from Spanish *fuego fatuo*, will-o'-the-wisp). [Code]
- The human player always moves first. The player clicks/taps active vessels of **one** row to select them, then presses the **delete** button to extinguish them. [Code]
- After a short pause the **solver** (the Guardian) extinguishes vessels following Bouton's theory. [Code]
- Whoever extinguishes the last active vessel wins (normal play). [Code]
- **Player loses:** the camera moves to a close-up of the Guardian, which plays the `playerLose` facial animation. The app stays in the main scene; the player must press reset. [Code]
- **Player wins:** the camera moves to the Guardian (`playerWin` animation), then to the temple entrance; the temple doors slide open, a fade to black plays, and the app switches to `finalScene.tscn`, which plays a video. [Code]
- Two board modes: a fixed **default** board (a safe position, so the player cannot win against a correct solver) and a **random** board chosen when the random toggle is on and reset is pressed. [Code] [Sim]

## 2. Repository layout

```text
Nim/                                     (project root; not a git repository)
├── CLAUDE.md                            project instructions and game description
├── TASKS.md                             task list (Task 1 = this analysis)
├── appStatus.md                         dated project history (v0.1.1, 05/12/2026)
├── GODOT_ANDROID_PLAYBOOK.md            lessons from the app "Join the Points!"
├── Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf
├── Blender/                             EMPTY (no .blend sources in the repository)
├── docs/                                this documentation (en/, es/)
└── app/                                 the Godot project (res://)
    ├── project.godot                    engine configuration
    ├── icon.svg                         default Godot icon
    ├── .gitignore / .gitattributes      Git settings (no .git directory exists)
    ├── scenes/   12 .tscn  (333 MB)     all scenes; meshes are embedded as text
    ├── scripts/   7 .gd                 all game code
    ├── shaders/   1 .gdshader           UV-transform PBR shader
    ├── images/   UI button textures, particle sprite (28 MB)
    ├── textures/ PBR texture sets and HDRI skies (215 MB)
    ├── glb/      25 .glb models exported from Blender (173 MB) — none referenced by any scene
    ├── videos/   2 .ogv (Theora) videos (15 MB)
    └── .godot/   editor/import cache (930 MB) — generated, git-ignored
```

All file counts and sizes above were measured on 2026-12-05. [Code]

## 3. Entry points

| Entry point | Where | Role | Label |
|---|---|---|---|
| Main scene | `project.godot` → `run/main_scene="res://scenes/main.tscn"` | First scene loaded | [Code] |
| Autoload `EventBus` | `res://scripts/EventBus.gd` | Global signal hub, created before the main scene | [Code] |
| Autoload `SceneManager` | `res://scripts/sceneManager.gd` | Swaps `main` ↔ `finalScene` | [Code] |
| `main.gd::_ready()` | root node of `main.tscn` | Builds the UI and the 34 vessels, then calls `_reset()` | [Code] |

## 4. Core modules and subsystems

| Subsystem | Files | Responsibility |
|---|---|---|
| Game controller | `scripts/main.gd` on `main.tscn` | Board data, selection, player move, solver, end of game, camera/door tweens, transition to the final scene. It concentrates almost all the logic. |
| Event bus | `scripts/EventBus.gd` (autoload) | Declares 6 signals that decouple UI, vessels and Guardian from the controller. |
| Scene manager | `scripts/sceneManager.gd` (autoload) | Keeps one instance of each scene and swaps them in the tree. |
| Vessel | `scenes/vase.tscn` + `scripts/vase.gd` + `scenes/fatuo.tscn` | 3D vessel with click area and particle fire; reports clicks. |
| Guardian | `scenes/guardian.tscn` + `scripts/nimGuardian.gd` | Head mesh with 51 facial blend shapes and 4 animations; reports when an animation finishes. |
| UI | `scenes/UI.tscn`, `scenes/UI_finalScene.tscn` + `scripts/UI.gd` | Texture buttons that emit `EventBus` signals. |
| Final scene | `scenes/finalScene.tscn` + `scripts/finalScene.gd` | Fade-in, video playback, its own UI. |
| Environment | `mountain.tscn`, `pilono.tscn`, `stairs.tscn`, `floor.tscn` | Static scenery; `pilono` holds the two temple doors that the controller animates. |
| Shader | `shaders/texture_UV_transform.gdshader` | PBR material with UV scale/offset/rotation, used by floor, temple and stairs. |

Module dependencies (arrows = "uses / references"):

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
  VASE -. signals .-> EB
  UI -. signals .-> EB
  UIF -. signals .-> EB
  GUARD -. signals .-> EB
  EB -. signals .-> MAIN
  EB -. signals .-> FINAL
  MAIN --> SM
  FINAL --> SM
```

## 5. Naming conventions (observed)

| Aspect | Convention | Examples | Label |
|---|---|---|---|
| Files | camelCase; a few exceptions | `sceneManager.gd`, `finalScene.tscn`, `UI.gd`, `EventBus.gd` | [Code] |
| Signals | PascalCase | `SymbolSelected`, `SymbolsPlayerDelete` | [Code] |
| Functions / variables | camelCase with leading `_` for handlers | `_symbolSelected`, `symbolsForRows` | [Code] |
| Domain vocabulary | "symbol" is the old name of a vessel (code), "vase" the current one (scenes) | `nimSymbol = preload("res://scenes/vase.tscn")` | [Code] |
| Spanish words | Several names and all comments are Spanish | `pilono` (pylon/temple gate), `fatuo` (fire), shader uniforms `intensidad_normal`, `rotacion_grados`, comments `#Cerrar puertas del templo` | [Code] |
| Temple parts | `pilono` + suffix: `DL`/`DR` = left/right **doors** (confirmed by code); `WL`/`WR`, `SL`/`SR` = other left/right parts (exact meaning not confirmed) | `pilonoDL`, `pilonoWR` | [Code] / [Unverified] |
| Vessel nodes | Named by a global integer id `"1"`…`"34"` | see document 03 | [Code] |
| Typos in file names | kept as found | `dleteFrame.glb`, `vase3_roughtness.png` | [Code] |

## 6. Asset inventory (grouped)

Referenced = used by a scene, script or `project.godot` (checked by searching every `res://` path). [Code]

| Group | Files | Referenced | Notes |
|---|---|---|---|
| Scenes | 12 `.tscn` | 11 | `buttonBox.tscn` (40 MB, ≈ 265k-vertex mesh) is not used. |
| Scripts | 7 `.gd` (+ `.uid`) | 7 | |
| Shader | 1 | 1 | |
| GLB models | 25 | **0** | The scenes contain copies of the meshes embedded as text, so the `.glb` files are only source/backup. They are still imported by Godot. |
| UI images | 12 PNG + 3 orphan `.import` | 11 | `sourceLight.png` unused. `exitActive.png` is **referenced** by `UI.tscn` but its source file is **missing** (only the `.import` file and the cached `.ctex` exist). |
| Particle sprite | `images/fatuoCircle.png` | yes | |
| Texture sets | ≈ 90 files in `textures/` | 9 | Used: `marble_cliff_05_*` (diff, nor_gl, rough) for mountain and floor; `marble_55_*` (basecolor, normal, roughness) for temple and stairs; `marble_110_*` (basecolor, normal, roughness) for vessels. Everything else (other marble sets, a `.zip`, a `.usdc`) is unused. |
| HDRI skies | 4 `.exr` | **0** | No `WorldEnvironment` exists in any scene. |
| Videos | 2 `.ogv` | 1 | `0001-0240.ogv` (1280×720, 24 fps, 10.0 s) is used; `finalScene.ogv` (2550×1440, 10.0 s) is not. |
| Orphan `.import` files | e.g. `glb/helmet.glb.import`, `glb/pilono*.glb.import`, `images/vaseCoin*.png.import`, `textures/mountain/mountain*.jpg.import` | — | Their source files were moved or deleted. |

## 7. Relationships between directories

- `scenes/` depends on `scripts/`, `shaders/`, `images/`, `textures/` and `videos/` through `ext_resource` entries (path + UID). [Code]
- `glb/` is not linked to the scenes: meshes were embedded into the `.tscn` files (the scene files contain `ArrayMesh` sub-resources named after the Blender objects, e.g. `guardian_FBHead_mesh_003`, `pilonoDL_Cube_039`). [Code] How the embedding was done in the editor is [Unverified].
- `.godot/imported/` holds the imported versions of every asset, including those whose source files no longer exist (`exitActive.png`, `vaseCoin.png`, `mountainDiff.jpg`, …). [Code]
- `Blender/` is empty; the Blender sources (CLAUDE.md lists Blender 5.3.0) are stored elsewhere. [Code] / [Unverified]
