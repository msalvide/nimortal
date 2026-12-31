# 01 — Overview and project structure

Language: **English** · [Español](../es/01_overview_and_structure.md) · [Index](README.md)

## 1. What the application does

The application is a 3D version of the game of Nim. It is set in front of a temple carved into a mountain, guarded by a giant head (the "Guardian").

- The board is made of **vessels** ("vases") placed in four curved rows on a staircase that rises towards the temple gate. An **active** vessel shows a fire drawn by a shader on a small quad (the node is called `fatuo`, from Spanish *fuego fatuo*, will-o'-the-wisp). [Code]
- The human player always moves first. The player taps active vessels of **one** row to select them (green outline), then presses the **delete** button to put them out. [Code]
- After a short pause the **solver** (the Guardian) puts out vessels following Bouton's theory; its choice is shown with a red outline. [Code]
- Whoever puts out the last active vessel wins (normal play). [Code]
- **Player loses:** the camera moves to a close-up of the Guardian, which plays the `playerLose` facial animation (a mocking smile). The app stays in the main scene; the player presses reset. [Code] [Test]
- **Player wins:** once the last fire has gone out, the camera moves to the Guardian (`playerWin` animation: surprise, then anger). Then it moves to the temple entrance; the doors slide open and show a thin strip of light. The screen fades to black and the app switches to `finalScene.tscn`: a cave with four statues around a fountain of light, live 3D; the camera moves slowly towards the fountain for 8 s, then the reset button appears (Task 24). [Code] [Test]
- Two board modes: a fixed **default** board (a safe position, so the player cannot win against the solver) and a **random** board, built at the next reset while the random toggle is on. [Code] [Sim]

## 2. Repository layout

```text
Nim/                                     Git repository root (private GitHub msalvide/nimortal)
├── CLAUDE.md                            project instructions and game description
├── TASKS.md                             task list with decisions and results (Tasks 1–11)
├── appStatus.md                         dated project history (never deleted, only added to)
├── ongoing_conversation.md              daily work log
├── 05_issues_and_recommendations_response.md   owner's answers to document 05 (2026-12-08)
├── GODOT_ANDROID_PLAYBOOK.md            lessons for Godot apps on Google Play
├── Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf
├── .gitignore / .gitattributes          ignores (Blender backups, builds, keys) and Git LFS rules
├── build/                               exported APKs and logs (ignored by Git)
├── Blender/                             Blender sources
│   ├── Nimortal.blend                   whole scene (123 MB)
│   ├── guardian.blend                   Guardian only, original dense head (36 MB)
│   ├── guardian_lowpoly.blend           Guardian, 20 k triangles (made by a tool)
│   ├── textures/                        baked textures (29 MB)
│   ├── finalScene_*.blend               dressed statues of the final scene (Task 24)
│   ├── final_scene_bake/                baked pictures, meshes and camera values of the final scene (5.8 MB)
│   └── tools/                           Blender scripts for the Guardian, temple, doors, help pictures and final scene (document 04 §7)
├── audio_sources/                       original audio files, with sources and licences in README.md (14 MB, Task 21)
├── docs/                                this documentation (en/, es/)
└── app/                                 the Godot project (res://)
    ├── project.godot                    engine configuration
    ├── export_presets.cfg               2 Android presets (debug game, perf probe)
    ├── icon.svg                         default Godot icon
    ├── scenes/    9 .tscn  (8.3 MB)     the Guardian is 8.3 MB; the others are small
    ├── scripts/  10 .gd                 all game code
    ├── audio/     8 .wav, 2 .ogg (6 MB)  sounds and music used by the game (Task 21)
    ├── default_bus_layout.tres          audio buses Music and Sounds
    ├── shaders/   6 .gdshader           fire, player outline, solver outline, 3 for the final scene
    ├── images/   12 PNG (30 MB)         UI buttons (2048 × 2048 sources; imported at 256 × 256)
    ├── textures/ 11 PNG (13 MB)         one baked texture per object, 3 pictures for the final scene
    ├── glb/guardian/nimGuardian.glb     Guardian export target of the Blender tool (not used by a scene)
    ├── tests/                           project tests (run_tests.gd, game_test.gd, game/test_*.gd) and perf_probe/ (frame-rate test scene); not exported in the game build
    └── .godot/                          editor/import cache (938 MB) — generated, ignored by Git
```

Sizes measured on 2026-12-17. [Code]

## 3. Entry points

| Entry point | Where | Role | Label |
|---|---|---|---|
| Main scene | `project.godot` → `run/main_scene="res://scenes/main.tscn"` | First scene loaded | [Code] |
| Perf-probe main scene | `run/main_scene.perfprobe` | Used instead when the export preset has the `perfprobe` feature tag | [Code] |
| Autoload `Settings` | `res://scripts/settings.gd` | Player settings (language, volumes) in `user://settings.cfg`, loaded first (Task 19) | [Code] [Test] |
| Autoload `EventBus` | `res://scripts/EventBus.gd` | Global signal hub, created before the main scene | [Code] |
| Autoload `Store` | `res://scripts/store.gd` | One-time purchase that removes the ads, Google Play Billing (Task 27) | [Code] [Test] |
| Autoload `Ads` | `res://scripts/ads.gd` | Full-screen ad every 4 played games, AdMob (Task 26) | [Code] [Test] |
| Autoload `Audio` | `res://scripts/audio.gd` | Music and sounds (Task 21) | [Code] [Test] |
| Autoload `SceneManager` | `res://scripts/sceneManager.gd` | Changes scene `main` ↔ `finalScene`, handles quit and Android Back | [Code] |
| `main.gd::_ready()` | root node of `main.tscn` | Connects signals, builds the UI and the 34 vessels, then calls `_reset()` | [Code] |

## 4. Core modules and subsystems

| Subsystem | Files | Responsibility |
|---|---|---|
| Game controller | `scripts/main.gd` on `main.tscn` | Board data, selection, player move, solver, end of game, camera and door tweens, transition to the final scene. It holds almost all the logic. |
| Event bus | `scripts/EventBus.gd` (autoload) | Declares 5 signals that decouple UI and vessels from the controller. |
| Scene manager | `scripts/sceneManager.gd` (autoload) | Keeps both scenes loaded as `PackedScene`s, changes scene with `change_scene_to_packed()`, single quit for the app. |
| Vessel | `scenes/vase.tscn` + `scripts/vase.gd` | 3D vessel with click area, shader fire (`set_lit()`/`is_lit()`, `fire_out` signal) and outline highlight. |
| Guardian | `scenes/guardian.tscn` | Head mesh with 20 facial blend shapes, helmet and neck dress, 2 animations. No script: `main.gd` listens to its `AnimationPlayer`. |
| Temple | `scenes/temple.tscn` + `scenes/templeDoor.tscn` | Temple gate with two door instances `templeDL`/`templeDR` that the controller slides open. |
| Scenery | `scenes/stairs.tscn`; `mountain`, `mountainEntry`, `entryLight` inside `main.tscn` | Static, unshaded, baked textures. |
| UI | `scenes/UI.tscn`, `scenes/UI_finalScene.tscn` + `scripts/UI.gd` | Texture buttons that emit `EventBus` signals. |
| Final scene | `scenes/finalScene.tscn` + `scripts/finalScene.gd`, `scripts/finalSceneLook.gd` | Fade-in, camera move, its own UI; colours, brightness and sparkle speed. |
| Shaders | `quadMeshShader.gdshader`, `selectObjectShader.gdshader`, `outline_solver.gdshader`; `projected_bake.gdshader`, `fountain_light.gdshader`, `fountain_sparkles.gdshader` | Fire with dissolve; green and red outlines; final scene: baked pictures, light column, rising sparkles. |
| Perf probe | `tests/perf_probe/` | Measures the frame rate of the real scene with parts switched off (document 04 §9). |
| Blender tools | `Blender/tools/*.py` | Rebuild the low-poly Guardian and its `.glb` (document 04 §7). |

Module dependencies (arrows = "uses / references"):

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
  VASE -. signals .-> EB
  UI -. signals .-> EB
  UIF -. signals .-> EB
  EB -. signals .-> MAIN
  EB -. signals .-> FINAL
  EB -. Quit .-> SM
  GUARD -. animation_finished .-> MAIN
  MAIN --> SM
  FINAL --> SM
```

## 5. Naming conventions (observed)

| Aspect | Convention | Examples | Label |
|---|---|---|---|
| Files | camelCase; a few exceptions | `sceneManager.gd`, `finalScene.tscn`, `UI.gd`, `EventBus.gd`, `outline_solver.gdshader` | [Code] |
| Signals | PascalCase on `EventBus`; snake_case on the vessel | `SymbolSelected`, `SymbolsPlayerDelete`; `fire_out` | [Code] |
| Functions / variables | camelCase in `main.gd`, with a leading `_` for handlers; snake_case in the newer code (`vase.gd`, `sceneManager.gd`) | `_symbolSelected`, `symbolsForRows`; `set_lit`, `quit_app` | [Code] |
| Domain vocabulary | "symbol" is the old name of a vessel (code), "vase" the current one (scenes) | `nimSymbol = preload("res://scenes/vase.tscn")` | [Code] |
| Spanish words | Some names and many comments are in Spanish | `fatuo` (fire), comment `#Cerrar puertas del templo`, comments in `quadMeshShader.gdshader` | [Code] |
| Temple doors | `templeDL` / `templeDR` = left / right door as seen from the camera (`DL` is at +Z, which is the left of the screen) | `temple/templeDL` | [Code] |
| Vessel nodes | Named by a global integer id `"1"`…`"34"` | see document 03 | [Code] |
| Guardian animations | Named from the **player's** side in Godot, from the **Guardian's** side in Blender: `playerWin` ← Blender `lose`, `playerLose` ← Blender `win` (owner's decision, 2026-12-17) | `guardian.tscn` | [Code] |
| Rows | Counted **from the camera** in all project documents (owner's decision, 2026-12-08); the code indexes them from the temple | document 03 §1 | [Code] |

## 6. Asset inventory

Referenced = used by a scene, script or `project.godot` (checked by searching every `res://` path and UID on 2026-12-17, Task 10). [Code]

| Group | Files | Referenced | Notes |
|---|---|---|---|
| Scenes | 9 `.tscn` (+ `perf_probe.tscn`) | all | Meshes are embedded in the scenes; the largest is `guardian.tscn` (8.3 MB). |
| Scripts | 9 `.gd` (+ `perf_probe.gd`) | all | |
| Shaders | 6 | all | |
| Baked textures | 11 PNG in `textures/` (512 × 1024 to 2048²) | all | One per object: guardian, helmet, neck dress, mountain, stairs, temple, temple doors, vessel; and 3 pictures of 2048 × 1024 for the final scene (cave, props, statues). The lighting is painted in (no lights in the scene). |
| UI images | 12 PNG in `images/` | all | 2048 × 2048 sources (30 MB in total); imported with `size_limit = 256`, so the game uses 256 × 256 copies for buttons drawn at 75–192 px (Task 13, B26). |
| GLB | `glb/guardian/nimGuardian.glb` (6 MB) | no | Output of `Blender/tools/export_guardian_glb.py`; kept as the source of the Guardian's mesh and animations. Godot imports it, and the export filter "all resources" very probably puts it in the APK [Inferred]. |
| Test | `tests/perf_probe/` | perf-probe build only | Excluded from the game build (`exclude_filter="tests/*"`). |
| Test | `tests/run_tests.gd`, `tests/game_test.gd`, `tests/game/` | run with `-s` (headless) | Project tests (Task 14); excluded from the game build (`tests/*`). |

Removed since 2026-12-05 (still in the Git history): the dense scenes `pilono.tscn`, `mountain.tscn`, `floor.tscn`, `buttonBox.tscn` and `fatuo.tscn`; the 25 unused `.glb` files; the PBR texture sets; the 4 HDRI skies; the second video `finalScene.ogv`; the final-scene video `0001-0240.ogv` (Task 24); `texture_UV_transform.gdshader`; `sourceLight.png`; the orphan `.import` files (Tasks 6 and 10, and the owner's redesign). [Code]

## 7. Relationships between directories

- `scenes/` depends on `scripts/`, `shaders/`, `images/`, `meshes/` and `textures/` through `ext_resource` entries (path + UID). [Code]
- `Blender/` → `app/`: the owner models and bakes the textures in `Nimortal.blend`, then exports the objects; the meshes end up embedded in the `.tscn` files. The Guardian has its own path: `guardian.blend` → `tools/decimate_guardian.py` → `guardian_lowpoly.blend` → `tools/export_guardian_glb.py` → `app/glb/guardian/nimGuardian.glb` → `guardian.tscn` (document 04 §7). [Code]
- `app/.godot/imported/` holds the imported versions of every asset; it is regenerated by Godot and not in Git. [Code]
- `build/` holds the exported APKs and export logs; ignored by Git. [Code]
